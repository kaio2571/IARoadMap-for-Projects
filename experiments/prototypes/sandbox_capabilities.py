"""Linux sandbox capability probe and fail-closed policy-plan compiler.

The probe tests bubblewrap itself rather than assuming that a separate
unshare binary has equivalent AppArmor/seccomp policy. The plan compiler does
not execute the sandbox or attest external controls.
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
from typing import Callable, Sequence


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
    execution_state: str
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
    libc = ctypes.CDLL(None, use_errno=True)
    result = libc.syscall(444, ctypes.c_void_p(), 0, 1)
    if result < 0:
        error = ctypes.get_errno()
        if error in (errno.ENOSYS, errno.EOPNOTSUPP, errno.EINVAL, errno.EPERM):
            return None
        return None
    return int(result)


def _current_cgroup_v2_path(
    proc_cgroup: Path = Path("/proc/self/cgroup"),
    cgroup_root: Path = Path("/sys/fs/cgroup"),
) -> Path | None:
    try:
        for line in proc_cgroup.read_text(encoding="utf-8").splitlines():
            hierarchy, controllers, relative = line.split(":", 2)
            if hierarchy == "0" and controllers == "":
                relative_path = Path(relative.lstrip("/"))
                if ".." in relative_path.parts:
                    return None
                return cgroup_root / relative_path
    except (OSError, ValueError):
        return None
    return None


def _probe_cgroup_v2(
    *,
    cgroup_root: Path = Path("/sys/fs/cgroup"),
    proc_cgroup: Path = Path("/proc/self/cgroup"),
    access: Callable[[str, int], bool] = os.access,
) -> tuple[bool, bool]:
    mounted = (cgroup_root / "cgroup.controllers").is_file()
    if not mounted:
        return False, False
    current = _current_cgroup_v2_path(proc_cgroup, cgroup_root)
    if current is None:
        return True, False
    try:
        current.relative_to(cgroup_root)
    except ValueError:
        return True, False
    # Delegation is commonly provided on a user/service subtree, not the
    # cgroup v2 mount root. W_OK|X_OK tests the effective access there.
    writable = current.is_dir() and access(str(current), os.W_OK | os.X_OK)
    return True, writable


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
    userns = False
    netns = False
    if bwrap:
        code, output = _run_probe((bwrap, "--version"))
        if code == 0:
            version = output
            # Probe the exact executable and its effective policy (including
            # distro AppArmor restrictions), not the separate unshare tool.
            userns = _run_probe((bwrap, "--unshare-user", "--ro-bind", "/", "/", "--", "true"))[0] == 0
            netns = _run_probe((
                bwrap, "--unshare-user", "--unshare-net",
                "--ro-bind", "/", "/", "--", "true",
            ))[0] == 0
        else:
            errors.append("bubblewrap version probe failed")
    else:
        errors.append("bubblewrap not found")
    if not userns:
        errors.append("bubblewrap user namespace probe failed")
    if not netns:
        errors.append("bubblewrap user+network namespace probe failed")

    seccomp = Path("/proc/sys/kernel/seccomp/actions_avail").is_file()
    if not seccomp:
        errors.append("seccomp actions_avail unavailable")
    cgroup_mount, cgroup_writable = _probe_cgroup_v2()
    if not cgroup_mount:
        errors.append("cgroup v2 controllers file unavailable")
    if not cgroup_writable:
        errors.append("current cgroup v2 subtree is not writable/delegated")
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
        missing.append("bubblewrap user namespace")
    if not capabilities.network_namespace_probe:
        missing.append("bubblewrap network namespace")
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
        "--unshare-net", "--", *profile.command_argv,
    ))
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
        execution_state="PLAN_ONLY_NOT_EXECUTABLE",
        source_snapshot=str(source), scratch_directory=str(scratch),
    )


def capabilities_as_dict(capabilities: SandboxCapabilities) -> dict:
    return asdict(capabilities)
