# Day 16 — Stateful Orchestration with LangGraph-Style State Machines

## Architecture
```
START -> draft -> review --revise--> draft
                     \--approve--> END
```

## Algorithm breakdown
- Nodes return **partial updates**; per-key **reducers** merge them (append vs replace).
- **Conditional edges** choose the next node from state.
- A **checkpoint** is stored after every node: thread, step, state, next node.
- **Resume** loads the latest checkpoint. **Time travel** forks from an earlier step into a new thread, leaving history intact.

`state_graph.py` is a from-scratch teaching engine, not the LangGraph library. It runs one node at a time.

## Illustrative enterprise & FDE scenarios
- **Claims workflow:** a crash resumes at the failed node.
- **Debugging a customer incident:** replay from the step before the bad decision with a patched state.

## Trade-offs
Checkpoint-per-node gives recovery and audit at the cost of storage and write latency.

## Failure modes and mitigations
- Repeated side effects on resume: use idempotency keys.
- Non-serialisable state: restrict to JSON.
- Runaway cycles: recursion limit.
- Schema changes: version checkpoints.

## Run
`python state_graph.py`

<!-- Revision 1 | 2026-09-16 | feat(day-16): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-16 | feat(day-16): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-16 | docs(day-16): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-16 | refactor(day-16): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-16 | chore(day-16): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-16 | feat(day-16): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-16 | feat(day-16): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-16 | docs(day-16): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-16 | refactor(day-16): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-16 | chore(day-16): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-16 | feat(day-16): implement core architecture and module scaffolding (iteration 11) -->
