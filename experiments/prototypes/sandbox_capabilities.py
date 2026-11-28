"""Linux sandbox capability probe and fail-closed policy-plan compiler.

This module probes host capabilities and compiles a plan only. It does not
execute bubblewrap or claim that the resulting plan has been enforced.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import ctypes
import errno
import os
from pathlib import Path
import platform
import shutil
import subprocess
from typing import Sequence


@dataclass(frozen=True)
class SandboxCapabilities:
    platform: str
    bwrap_path: str | None
    bwrap_version: str | None
    user_namespace_probe: bool
    landlock_abi: int | None
    seccomp_available: bool
    cgroup_v2_mounted: bool
    cgroup_v2_writable: bool
    network_namespace_probe: bool
    probe_errors: tuple[str, ...]


@dataclass(frozen=True)
class SandboxProfile:
    profile_id: str
    source_snapshot: str
    scratch_directory: str
    command_argv: tuple[str, ...]
    network_enabled: bool = False


@dataclass(frozen=True)
class SandboxPlan:
    backend: str
    profile_id: str
    argv: tuple[str, ...]
    bwrap_controls: tuple[str, ...]
    external_controls_required: tuple[str, ...]
    source_snapshot: str
    scratch_directory: str


class SandboxUnavailable(RuntimeError):
    pass


def _run_probe(argv: Sequence[str], timeout: float = 2.0) -> tuple[int, str]:
    try:
        result = subprocess.run(
            list(argv), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, timeout=timeout, check=False,
            shell=False, env={"PATH": os.defpath, "LANG": "C"},
        )
        return result.returncode, result.stdout[:4096].decode("utf-8", "replace").strip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 127, type(exc).__name__


def _landlock_abi() -> int | None:
    if platform.system() != "Linux":
        return None
    # landlock_create_ruleset syscall number is 444 on supported Linux ABIs.
    libc = ctypes.CDLL(None, use_errno=True)
    result = libc.syscall(444, ctypes.c_void_p(), 0, 1)  # VERSION query
    if result < 0:
        error = ctypes.get_errno()
        if error in (errno.ENOSYS, errno.EOPNOTSUPP, errno.EINVAL, errno.EPERM):
            return None
        return None
    return int(result)


def probe_linux_capabilities() -> SandboxCapabilities:
    errors: list[str] = []
    if platform.system() != "Linux":
        return SandboxCapabilities(
            platform=platform.system(), bwrap_path=None, bwrap_version=None,
            user_namespace_probe=False, landlock_abi=None, seccomp_available=False,
            cgroup_v2_mounted=False, cgroup_v2_writable=False,
            network_namespace_probe=False, probe_errors=("Linux backend only",),
        )
    bwrap = shutil.which("bwrap")
    version = None
    if bwrap:
        code, output = _run_probe((bwrap, "--version"))
        if code == 0:
            version = output
        else:
            errors.append("bubblewrap version probe failed")
    else:
        errors.append("bubblewrap not found")

    unshare = shutil.which("unshare")
    userns = False
    netns = False
    if unshare:
        userns = _run_probe((unshare, "--user", "--map-root-user", "--", "true"))[0] == 0
        netns = _run_probe((unshare, "--user", "--map-root-user", "--net", "--", "true"))[0] == 0
    else:
        errors.append("unshare utility not found")
    if not userns:
        errors.append("unprivileged user namespace probe failed")
    if not netns:
        errors.append("user+network namespace probe failed")

    seccomp = Path("/proc/sys/kernel/seccomp/actions_avail").is_file()
    cgroup_mount = Path("/sys/fs/cgroup/cgroup.controllers").is_file()
    cgroup_writable = cgroup_mount and os.access("/sys/fs/cgroup", os.W_OK)
    if not seccomp:
        errors.append("seccomp actions_avail unavailable")
    if not cgroup_mount:
        errors.append("cgroup v2 controllers file unavailable")
    if not cgroup_writable:
        errors.append("cgroup v2 root is not writable by this process")
    landlock = _landlock_abi()
    if landlock is None:
        errors.append("Landlock ABI probe unavailable")
    return SandboxCapabilities(
        platform="Linux", bwrap_path=bwrap, bwrap_version=version,
        user_namespace_probe=userns, landlock_abi=landlock,
        seccomp_available=seccomp, cgroup_v2_mounted=cgroup_mount,
        cgroup_v2_writable=cgroup_writable, network_namespace_probe=netns,
        probe_errors=tuple(errors),
    )


def compile_bwrap_plan(capabilities: SandboxCapabilities,
                       profile: SandboxProfile) -> SandboxPlan:
    if capabilities.platform != "Linux":
        raise SandboxUnavailable("Linux backend is unavailable on this platform")
    if profile.network_enabled:
        raise SandboxUnavailable("network-enabled profiles are not implemented; fail closed")
    missing = []
    if not capabilities.bwrap_path or not capabilities.bwrap_version:
        missing.append("bubblewrap")
    if not capabilities.user_namespace_probe:
        missing.append("user namespace")
    if not capabilities.network_namespace_probe:
        missing.append("network namespace")
    if capabilities.landlock_abi is None or capabilities.landlock_abi < 1:
        missing.append("Landlock ABI >= 1")
    if not capabilities.seccomp_available:
        missing.append("seccomp")
    if not capabilities.cgroup_v2_mounted or not capabilities.cgroup_v2_writable:
        missing.append("writable cgroup v2 delegation")
    if missing:
        raise SandboxUnavailable("mandatory controls unavailable: " + ", ".join(missing))
    source = Path(profile.source_snapshot).resolve(strict=True)
    scratch = Path(profile.scratch_directory).resolve(strict=True)
    if not source.is_dir() or not scratch.is_dir():
        raise ValueError("source snapshot and scratch directory must exist")
    if source == scratch or source in scratch.parents or scratch in source.parents:
        raise ValueError("source snapshot and scratch directory must be disjoint")
    if not profile.profile_id or not profile.command_argv:
        raise ValueError("profile ID and fixed command argv are required")
    if not Path(profile.command_argv[0]).is_absolute():
        raise ValueError("command executable must be an absolute path")
    bwrap = capabilities.bwrap_path
    argv = [
        bwrap, "--die-with-parent", "--new-session",
        "--unshare-user", "--unshare-pid", "--unshare-ipc", "--unshare-uts",
        "--ro-bind", "/usr", "/usr",
    ]
    for system_path in ("/bin", "/sbin", "/lib", "/lib64"):
        if Path(system_path).exists():
            argv.extend(("--ro-bind", system_path, system_path))
    argv.extend((
        "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp",
        "--dir", "/workspace", "--ro-bind", str(source), "/workspace/source",
        "--bind", str(scratch), "/workspace/output",
        "--chdir", "/workspace/source", "--clearenv",
        "--setenv", "PATH", "/usr/bin:/bin",
        "--setenv", "HOME", "/workspace/output",
    ))
    if not profile.network_enabled:
        argv.append("--unshare-net")
    argv.extend(("--", *profile.command_argv))
    return SandboxPlan(
        backend="bubblewrap",
        profile_id=profile.profile_id,
        argv=tuple(argv),
        bwrap_controls=(
            "user-namespace", "mount-namespace", "pid-namespace",
            "ipc-namespace", "uts-namespace", "network-namespace",
            "readonly-source", "writable-output-only",
        ),
        external_controls_required=("landlock", "seccomp", "cgroup-v2"),
        source_snapshot=str(source), scratch_directory=str(scratch),
    )


def capabilities_as_dict(capabilities: SandboxCapabilities) -> dict:
    return asdict(capabilities)
