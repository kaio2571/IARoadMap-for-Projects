"""Constrained test-runner prototype (NOT a security sandbox).

Only named, fixed command profiles are accepted. The runner uses no shell,
pins cwd, sanitizes environment, applies POSIX resource limits, bounds output
while streaming, enforces a timeout, and kills the process group on timeout. RLIMIT_AS bounds
virtual address space, not resident set size (RSS); RLIMIT_NPROC is an
additional per-user process limit where supported. A descendant that calls
setsid() may escape killpg; cgroup-based process supervision is still required.

Resource limits and argv allowlisting do NOT isolate filesystem or network
access. Never run untrusted repository code on a sensitive host. This
prototype does not sign receipts.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import os
from pathlib import Path
import selectors
import signal
import subprocess
import sys
import time
from typing import Mapping


@dataclass(frozen=True)
class CommandProfile:
    profile_id: str
    argv: tuple[str, ...]
    timeout_seconds: int = 120
    cpu_seconds: int = 120
    address_space_bytes: int = 2 * 1024 * 1024 * 1024
    max_output_bytes: int = 2 * 1024 * 1024
    max_processes: int = 128


@dataclass(frozen=True)
class RunnerObservation:
    profile_id: str
    argv: tuple[str, ...]
    exit_code: int
    stdout: bytes
    stderr: bytes
    stdout_truncated: bool
    stderr_truncated: bool
    started_ns: int
    finished_ns: int
    duration_ns: int
    workspace_digest_before: str
    workspace_digest_after: str
    workspace_changed: bool
    runner_id: str
    timed_out: bool


class RunnerError(RuntimeError):
    pass


def _resource_limits(cpu_seconds: int, address_space_bytes: int, max_processes: int):
    def apply():
        import resource
        resource.setrlimit(resource.RLIMIT_CPU, (cpu_seconds, cpu_seconds + 1))
        resource.setrlimit(resource.RLIMIT_AS, (address_space_bytes, address_space_bytes))
        resource.setrlimit(resource.RLIMIT_FSIZE, (64 * 1024 * 1024, 64 * 1024 * 1024))
        resource.setrlimit(resource.RLIMIT_NOFILE, (64, 64))
        if hasattr(resource, "RLIMIT_NPROC"):
            resource.setrlimit(resource.RLIMIT_NPROC, (max_processes, max_processes))
        if hasattr(resource, "RLIMIT_CORE"):
            resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    return apply


class ConstrainedTestRunner:
    def __init__(self, workspace: str | Path, *, runner_id: str,
                 profiles: Mapping[str, CommandProfile] | None = None):
        self.workspace = Path(workspace).resolve(strict=True)
        if not self.workspace.is_dir():
            raise RunnerError("workspace must be a directory")
        if not runner_id or any(ch.isspace() for ch in runner_id):
            raise RunnerError("runner_id must be a non-empty token")
        self.runner_id = runner_id
        self.profiles = dict(profiles or {
            "python-unittest": CommandProfile(
                profile_id="python-unittest",
                argv=(sys.executable, "-m", "unittest", "-v"),
            )
        })
        if not self.profiles or any(key != item.profile_id for key, item in self.profiles.items()):
            raise RunnerError("profile mapping keys must match non-empty profile IDs")
        for profile in self.profiles.values():
            if not profile.argv or not Path(profile.argv[0]).is_absolute():
                raise RunnerError("profile executable must be an absolute path")
            if profile.timeout_seconds < 1 or profile.cpu_seconds < 1:
                raise RunnerError("timeouts and CPU limits must be positive")
            if profile.address_space_bytes < 64 * 1024 * 1024:
                raise RunnerError("address-space limit is too small")
            if profile.max_output_bytes < 1024:
                raise RunnerError("output cap must be at least 1024 bytes")
            if profile.max_processes < 1:
                raise RunnerError("max_processes must be positive")

    def _workspace_digest(self) -> str:
        digest = hashlib.sha256()
        for path in sorted(self.workspace.rglob("*")):
            relative = path.relative_to(self.workspace).as_posix().encode("utf-8", "surrogateescape")
            metadata = path.lstat()
            mode = metadata.st_mode
            if path.is_symlink():
                digest.update(b"L\x00" + relative + b"\x00")
                digest.update(mode.to_bytes(8, "big", signed=False))
                digest.update(os.readlink(path).encode("utf-8", "surrogateescape"))
            elif path.is_file():
                digest.update(b"F\x00" + relative + b"\x00")
                digest.update(mode.to_bytes(8, "big", signed=False))
                digest.update(metadata.st_size.to_bytes(8, "big", signed=False))
                file_hash = hashlib.sha256()
                with path.open("rb") as stream:
                    while chunk := stream.read(1024 * 1024):
                        file_hash.update(chunk)
                digest.update(file_hash.digest())
            elif path.is_dir():
                digest.update(b"D\x00" + relative + b"\x00")
                digest.update(mode.to_bytes(8, "big", signed=False))
        return digest.hexdigest()

    def run(self, profile_id: str) -> RunnerObservation:
        if os.name != "posix":
            raise RunnerError("this prototype currently requires a POSIX runner")
        profile = self.profiles.get(profile_id)
        if profile is None:
            raise RunnerError("command profile is not allowlisted")
        before = self._workspace_digest()
        started = time.time_ns()
        env = {
            "PATH": os.defpath,
            "HOME": str(self.workspace),
            "LANG": "C.UTF-8",
            "LC_ALL": "C.UTF-8",
            "PYTHONNOUSERSITE": "1",
            "PYTHONDONTWRITEBYTECODE": "1",
        }
        process = subprocess.Popen(
            list(profile.argv), cwd=self.workspace, env=env,
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            shell=False, close_fds=True, start_new_session=True,
            preexec_fn=_resource_limits(profile.cpu_seconds, profile.address_space_bytes, profile.max_processes),
        )
        selector = selectors.DefaultSelector()
        streams = {
            process.stdout: [bytearray(), False],
            process.stderr: [bytearray(), False],
        }
        for stream in streams:
            os.set_blocking(stream.fileno(), False)
            selector.register(stream, selectors.EVENT_READ)
        deadline = time.monotonic() + profile.timeout_seconds
        timed_out = False

        while selector.get_map():
            remaining = deadline - time.monotonic()
            if remaining <= 0 and process.poll() is None:
                timed_out = True
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                deadline = time.monotonic() + 2
            events = selector.select(timeout=max(0.0, min(0.1, remaining)) if not timed_out else 0.05)
            for key, _ in events:
                stream = key.fileobj
                chunk = os.read(stream.fileno(), 65536)
                if not chunk:
                    selector.unregister(stream)
                    stream.close()
                    continue
                buffer, truncated = streams[stream]
                room = max(0, profile.max_output_bytes - len(buffer))
                if room:
                    buffer.extend(chunk[:room])
                if len(chunk) > room:
                    streams[stream][1] = True
            if timed_out and time.monotonic() >= deadline:
                for key in list(selector.get_map().values()):
                    stream = key.fileobj
                    selector.unregister(stream)
                    stream.close()
        process.wait()
        finished = time.time_ns()
        after = self._workspace_digest()
        exit_code = 124 if timed_out else int(process.returncode)
        return RunnerObservation(
            profile_id=profile.profile_id, argv=profile.argv, exit_code=exit_code,
            stdout=bytes(streams[process.stdout][0]), stderr=bytes(streams[process.stderr][0]),
            stdout_truncated=streams[process.stdout][1],
            stderr_truncated=streams[process.stderr][1],
            started_ns=started, finished_ns=finished, duration_ns=finished - started,
            workspace_digest_before=before, workspace_digest_after=after,
            workspace_changed=before != after,
            runner_id=self.runner_id, timed_out=timed_out,
        )
