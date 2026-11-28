"""Constrained test-runner prototype (NOT a security sandbox).

The runner accepts only named, fixed command profiles. It never invokes a shell,
uses a fixed workspace root, applies POSIX resource limits, bounds captured
output, enforces a timeout, and kills the process group on timeout.

IMPORTANT: resource limits and argv allowlisting do not isolate filesystem or
network access. Do not execute untrusted repository code on a sensitive host.
This prototype does not sign receipts; Evidence Authority remains a separate
component and must not accept model-authored observations as trusted.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import os
from pathlib import Path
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
    workspace_digest: str
    runner_id: str
    timed_out: bool


class RunnerError(RuntimeError):
    pass


def _resource_limits(cpu_seconds: int, address_space_bytes: int):
    def apply():
        try:
            import resource
            resource.setrlimit(resource.RLIMIT_CPU, (cpu_seconds, cpu_seconds + 1))
            resource.setrlimit(resource.RLIMIT_AS, (address_space_bytes, address_space_bytes))
            resource.setrlimit(resource.RLIMIT_FSIZE, (64 * 1024 * 1024, 64 * 1024 * 1024))
            resource.setrlimit(resource.RLIMIT_NOFILE, (64, 64))
            if hasattr(resource, "RLIMIT_CORE"):
                resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        except (ImportError, OSError, ValueError) as exc:
            raise RuntimeError(f"could not apply resource limits: {exc}") from exc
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

    def _workspace_digest(self) -> str:
        digest = hashlib.sha256()
        for path in sorted(self.workspace.rglob("*")):
            relative = path.relative_to(self.workspace).as_posix()
            if path.is_symlink():
                digest.update(b"L\0" + relative.encode("utf-8") + b"\0")
                digest.update(os.readlink(path).encode("utf-8", "surrogateescape"))
            elif path.is_file():
                digest.update(b"F\0" + relative.encode("utf-8") + b"\0")
                file_hash = hashlib.sha256()
                with path.open("rb") as stream:
                    while chunk := stream.read(1024 * 1024):
                        file_hash.update(chunk)
                digest.update(file_hash.digest())
            elif path.is_dir():
                digest.update(b"D\0" + relative.encode("utf-8") + b"\0")
        return digest.hexdigest()

    @staticmethod
    def _bounded_read(stream, limit: int) -> tuple[bytes, bool]:
        data = stream.read(limit + 1)
        return data[:limit], len(data) > limit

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
            list(profile.argv),
            cwd=self.workspace,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            shell=False,
            close_fds=True,
            start_new_session=True,
            preexec_fn=_resource_limits(profile.cpu_seconds, profile.address_space_bytes),
        )
        timed_out = False
        try:
            stdout, stderr = process.communicate(timeout=profile.timeout_seconds)
        except subprocess.TimeoutExpired:
            timed_out = True
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            stdout, stderr = process.communicate()
        finished = time.time_ns()
        output_limit = profile.max_output_bytes
        stdout_truncated = len(stdout) > output_limit
        stderr_truncated = len(stderr) > output_limit
        stdout = stdout[:output_limit]
        stderr = stderr[:output_limit]
        after = self._workspace_digest()
        exit_code = process.returncode if process.returncode is not None else -signal.SIGKILL
        if timed_out:
            exit_code = 124
        return RunnerObservation(
            profile_id=profile.profile_id,
            argv=profile.argv,
            exit_code=exit_code,
            stdout=stdout,
            stderr=stderr,
            stdout_truncated=stdout_truncated,
            stderr_truncated=stderr_truncated,
            started_ns=started,
            finished_ns=finished,
            duration_ns=finished - started,
            workspace_digest=before if before == after else f"CHANGED:{before}:{after}",
            runner_id=self.runner_id,
            timed_out=timed_out,
        )
