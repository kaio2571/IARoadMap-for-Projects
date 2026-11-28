# Linux sandbox backends — research and preliminary decision

Date: 2026-11-28  
Status: technical research; no backend selected as production-ready and no sandbox escape testing performed.

## Executive finding

The current Python runner is a constrained process launcher, not a sandbox. POSIX resource limits, fixed argv profiles and output caps do not confine filesystem or network access.

For a Linux-first prototype, the strongest practical direction to test is a layered design:
1. **bubblewrap** for mount/user/PID/IPC/network namespaces and a deliberately constructed filesystem view;
2. **Landlock** as an additional unprivileged, monotonic restriction on filesystem and (depending on ABI) TCP access;
3. **cgroups v2** for aggregate CPU, memory, process and I/O controls;
4. **seccomp** to reduce the syscall surface;
5. an external supervisor for timeout, process-tree termination, output quotas, audit and receipt generation.

This is a research direction, not a claim that stacking these mechanisms automatically creates a secure sandbox. Each kernel feature must be probed, the effective policy inspected, and failure must be closed by default.

## 1. Evidence from primary sources

### Landlock

The Linux kernel documentation describes Landlock as a stackable LSM that lets processes, including unprivileged processes, restrict ambient filesystem and network rights. Rulesets restrict the enforcing thread and its future children. Filesystem rules are available in the original ABI; TCP port rules are available since ABI v4. The documentation recommends detecting the available ABI and using only supported access rights for compatibility.

Implications:
- Useful defense in depth after process setup, especially when the runner can apply restrictions to itself before launching the workload.
- The runtime must query ABI support; absence or insufficient ABI cannot silently be treated as sandbox success.
- Filesystem restrictions are path-hierarchy rules and require careful handle-based setup.
- Network rules in the cited ABI concern TCP ports; they are not a blanket substitute for a network namespace or full network policy.
- Landlock is additive: it cannot grant rights removed by existing access controls.

Primary source: https://www.kernel.org/doc/html/v7.0/userspace-api/landlock.html

### bubblewrap

The bubblewrap project documents a low-level unprivileged sandbox that creates a new mount namespace and allows the caller to construct exactly which filesystem paths are visible. It can also use user, IPC, PID, network and UTS namespaces; paths can be mounted read-only and default to nodev. Its README explains the role of user namespaces for unprivileged use and the use of PR_SET_NO_NEW_PRIVS.

Implications:
- A promising Linux backend for building a minimal filesystem view rather than trying to blacklist dangerous paths.
- The profile should expose only the runtime/toolchain, a read-only source snapshot, and a dedicated writable scratch/output directory.
- A network namespace should be enabled for offline tests; any network-enabled profile must be separately declared and approved.
- Exact mounts, device nodes, proc view, environment, namespace flags and seccomp policy must be explicit and tested.
- Availability of user namespaces and distribution policy must be probed at runtime. No silent fallback to unsandboxed execution.

Primary source: https://github.com/containers/bubblewrap

### systemd execution sandboxing

The systemd.exec manual documents filesystem and process restrictions such as ProtectSystem, ReadOnlyPaths, ReadWritePaths, PrivateTmp, PrivateDevices, ProtectKernelTunables, ProtectControlGroups and RestrictAddressFamilies. It also warns that some restrictions are unavailable in per-user services or may be gracefully disabled when the underlying kernel feature is unavailable. Filesystem restrictions do not necessarily constrain later-created submounts, and privileged processes can undo some restrictions unless capabilities and mount-related syscalls are constrained.

Implications:
- systemd transient units/scopes and cgroup controls are useful for resource accounting and lifecycle supervision.
- systemd sandbox properties can be a backend or an additional layer, but availability depends on system/user manager mode and kernel capabilities.
- The runner must inspect effective properties and refuse to mark a run isolated if required restrictions were not applied.
- A successful systemd-run command is not, by itself, proof that all requested restrictions were active.

Primary source: https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html

## 2. Backend comparison

| Mechanism | Primary strength | Main limitation | Role |
|---|---|---|---|
| bubblewrap | Namespaces and explicit filesystem view | Kernel/userns policy and mount design; not a complete security proof | Preferred Linux sandbox candidate to prototype |
| Landlock | Unprivileged, additive filesystem/TCP restrictions | ABI-dependent; not a complete process/container boundary | Defense in depth |
| systemd | Resource control, lifecycle, multiple hardening knobs | Feature availability differs by manager mode; graceful degradation risks | Supervisor/resource-control backend |
| POSIX rlimits | Simple per-process resource ceilings | No filesystem/network isolation; process-tree aggregation is limited | Additional resource guard, never sandbox claim |
| seccomp | Restricts syscall surface | Policy maintenance and syscall compatibility | Defense in depth |

## 3. Proposed Linux execution profile

Initial candidate profile, to be validated rather than assumed:
- Create a fresh temporary workspace from a verified immutable snapshot.
- Mount the runtime/toolchain read-only.
- Mount source snapshot read-only.
- Expose only a dedicated output/scratch directory as writable.
- Do not expose the user's home, SSH agent, browser profile, credential stores, host /run, host sockets, or repository parent directories.
- Use new user, mount, PID, IPC and network namespaces where supported.
- Default to no network.
- Use minimal /dev, /proc and /tmp.
- Apply Landlock restrictions before executing workload code.
- Apply seccomp after required setup.
- Place workload in a dedicated cgroup v2 subtree with CPU, memory, pids and I/O limits.
- Supervisor owns timeout, process-tree termination, output quota, exit status and evidence capture.
- Destroy writable workspace after extracting explicitly declared artifacts.
- Any unavailable mandatory control yields ISOLATION_UNAVAILABLE; never silently fall back.

Exact allowlisted runtime paths and shared libraries must be derived from the selected toolchain, not guessed.

## 4. Security invariants

1. Workload code cannot read outside its declared input set.
2. Workload code cannot modify the original repository or host state.
3. Network is unavailable unless a separately approved profile enables specific access.
4. Workload cannot access host credentials, sockets, process namespace or devices beyond the minimal profile.
5. Resource exhaustion is bounded across the entire process tree, not only the direct child.
6. Timeout kills the complete workload cgroup/namespace.
7. Every run binds command profile, immutable input snapshot digest, environment profile, sandbox backend/version, effective controls, output hashes and exit result.
8. If runtime cannot verify a mandatory control, it does not issue a successful isolation attestation.
9. Model cannot provide arbitrary argv, environment variables, mounts, capabilities, cgroup values or seccomp rules.
10. Receipts are signed by a separate authority that workload and model cannot access.

## 5. Adversarial validation plan

Before calling this a sandbox, test:
- read attempts for /etc/shadow, HOME, SSH keys, browser profiles, /run/user, host sockets and sibling repositories;
- writes to source snapshot, host home, /tmp and parent directories;
- symlink and hardlink traversal, mount propagation and procfs access;
- outbound TCP/UDP, DNS, Unix sockets and inherited descriptors;
- fork bombs, runaway descendants, CPU loops, memory pressure, disk fill and output floods;
- timeout races and child processes that detach or ignore signals;
- missing user namespaces, disabled Landlock, insufficient Landlock ABI, unavailable bwrap, systemd user-manager restrictions and cgroup delegation failure;
- bypass attempts via executable scripts, interpreters, environment variables and alternate syscall paths;
- confirm effective mount table, namespace IDs, cgroup membership, Landlock ABI and seccomp mode from inside and outside workload.

Acceptance requires tests to demonstrate denied access and positive functionality, plus evidence that each required kernel control was actually active.

## 6. Decision and next step

**Preliminary choice:** prototype bubblewrap as primary Linux isolation backend, with Landlock and seccomp as defense in depth and cgroups v2/systemd as supervisor/resource control. Keep interface backend-neutral so other OS backends can be added later.

Next implementation should be a capability probe and policy compiler, not immediate execution of repository tests:
1. detect bwrap, user namespaces, Landlock ABI, seccomp support and cgroup v2 delegation;
2. produce machine-readable capability report;
3. compile a named profile into an explicit sandbox plan;
4. validate plan before any process starts;
5. add negative tests for missing controls and denied host access;
6. only then execute a harmless fixture inside sandbox.

No production integration until adversarial suite passes.

## References
- Linux kernel, Landlock userspace API (March 2026): https://www.kernel.org/doc/html/v7.0/userspace-api/landlock.html
- containers/bubblewrap project: https://github.com/containers/bubblewrap
- freedesktop.org, systemd.exec manual: https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html
