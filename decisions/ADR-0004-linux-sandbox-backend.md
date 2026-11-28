# ADR-0004 — Linux sandbox backend for the constrained runner

- Status: Proposed
- Date: 2026-11-28
- Decision scope: Linux prototype only

## Context

The constrained runner currently applies fixed argv profiles, POSIX resource limits, timeout and bounded output capture. It does not restrict filesystem or network access and therefore is not a sandbox. A runner that executes repository code must not be trusted to attest its own isolation.

## Decision

Prototype a layered Linux backend with:
- bubblewrap as the primary namespace and filesystem-view builder;
- Landlock as additive filesystem/network restriction where the required ABI is available;
- seccomp as syscall-surface reduction;
- cgroups v2, optionally supervised through systemd, for aggregate resource limits and process lifecycle;
- a separate supervisor and signing authority outside the workload boundary.

The backend interface remains portable; Linux-specific mechanisms are capabilities, not universal assumptions.

## Mandatory behavior

- No silent degradation. If a mandatory control is unavailable, return ISOLATION_UNAVAILABLE and do not execute.
- No shell or model-authored argv, mounts, environment, capabilities, resource limits or policy.
- Source snapshot read-only; only a dedicated scratch/output directory writable.
- No host home, credentials, browser profile, host sockets or network by default.
- Verify effective controls, not merely command-line intent.
- Do not issue a successful isolation receipt until supervisor validates effective policy and workload result.

## Alternatives considered

- POSIX rlimits alone: rejected as sandbox; they do not constrain filesystem/network.
- Landlock alone: insufficient as the only boundary; ABI-dependent and focused on ambient filesystem/TCP rights.
- systemd-only: valuable supervisor/resource-control option, but per-user and kernel availability caveats require runtime verification.
- bubblewrap alone: best initial Linux candidate for namespaces and explicit filesystem view, but still requires seccomp, resource controls, policy validation and adversarial tests.

## Consequences

Positive:
- Explicit least-privilege filesystem view.
- Offline execution profile can be designed by default.
- Defense in depth with independent kernel mechanisms.
- Clear fail-closed behavior.

Costs and risks:
- Toolchain/runtime mount composition is complex.
- User namespace and kernel configuration vary by distribution.
- Landlock ABI and seccomp compatibility require capability probing.
- cgroup v2 delegation may not be available in every user session.
- Design is Linux-specific and not yet tested for escape resistance.

## Acceptance gate

Do not mark the runner trusted until capability probe, effective-policy verification, adversarial tests and independent receipt path are implemented and pass on declared Linux distributions.
