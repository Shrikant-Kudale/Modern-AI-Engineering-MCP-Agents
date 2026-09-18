# Day 18 — Human-in-the-Loop Approvals & Sandboxed Code Execution

## Architecture
```
agent proposes action -> policy -> low risk: run | high risk: pending approval -> human -> execute once
code -> isolated container / microVM (no network, read-only, quotas) -> captured output
```

## Design breakdown
- An approval is bound to a hash of the exact action and arguments, expires, and is consumed once.
- Requesters cannot approve their own actions.
- `sandbox.py` builds a locked-down `docker run`. A plain subprocess is not a security boundary, so there is no unsandboxed fallback. For hostile code prefer microVMs or a user-space kernel runtime.

## Illustrative enterprise & FDE scenarios
- **Payments:** transfers above a threshold wait for a finance approver.
- **Data analysis copilot:** generated code runs with no network or credentials.

## Trade-offs
Gates add delay and reviewer load; set thresholds by reversibility and blast radius.

## Failure modes and mitigations
- Rubber-stamping: show a clear diff and sample audits.
- Changed arguments after approval: hash binding.
- Double execution: atomic state transition.
- Fork bombs and disk fills: PID, memory, CPU, tmpfs and time limits.

## Run
`python approvals.py`; `python sandbox.py` requires Docker.

<!-- Revision 1 | 2026-09-18 | feat(day-18): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-18 | feat(day-18): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-18 | docs(day-18): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-18 | refactor(day-18): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-18 | chore(day-18): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-18 | feat(day-18): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-18 | feat(day-18): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-18 | docs(day-18): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-18 | refactor(day-18): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-18 | chore(day-18): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-18 | feat(day-18): implement core architecture and module scaffolding (iteration 11) -->

<!-- Revision 12 | 2026-09-18 | feat(day-18): add production pipeline logic and schema validation (iteration 12) -->

<!-- Revision 13 | 2026-09-18 | docs(day-18): document system design, trade-offs, and use cases (iteration 13) -->

<!-- Revision 14 | 2026-09-18 | refactor(day-18): optimize error handling and configuration defaults (iteration 14) -->
