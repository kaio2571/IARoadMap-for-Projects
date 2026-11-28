# Loop Guard prototype

This is a small, provider-independent executable specification. It does not call an LLM and does not execute shell commands.

## Run

From this directory:

    python -m unittest -v

## Implemented behavior

- Canonical action signatures based on tool, operation, structured arguments, target and relevant pre-state hash.
- Failure signatures based on exit code, normalized error class and conservatively normalized diagnostic text.
- A repeated failed action on the same relevant state requires a strategy change, even if the diagnostic wording changes.
- A small allowlist permits one retry for selected transient error classes.
- A successful action clears the active failure streak for that action while retaining historical records.
- State export/import permits checkpoint round trips.
- No-progress tracking counts only new evidence, newly satisfied requirements, resolved blockers and validated artifacts.

## Deliberate limitations

- The caller must supply a trustworthy relevant-state hash. A poor hash can create false positives or false negatives.
- The transient error allowlist is illustrative and must be calibrated per tool/environment.
- The prototype does not detect semantic loops that use different commands but make no progress. It does detect a repeated failed action on the same state even when its diagnostic text changes.
- The no-progress threshold is configurable and has no production default.
- It does not persist to SQLite or survive process loss unless the caller stores export_state().
- It does not authorize, sandbox or execute actions.
- A new evidence ID is treated as progress; the production verifier must validate evidence quality and uniqueness.
- It has not been evaluated on real agent trajectories.

## Next experiments

1. Replay real command trajectories and measure precision/recall of loop detection.
2. Add state hashing adapters for Git worktrees and filesystem snapshots.
3. Test flaky tests and legitimate repeated verification.
4. Test semantically equivalent commands and shell normalization.
5. Compare fixed thresholds with adaptive thresholds.
6. Persist state transactionally and test crash recovery.

Do not use this prototype as a production safety boundary.


## Identificadores de progresso

IDs passados ao tracker devem identificar eventos únicos. Para requisitos que possam ser reabertos e satisfeitos novamente, use um identificador de transição versionado, por exemplo REQ-12@transition-2, e não apenas o ID estável do requisito.
