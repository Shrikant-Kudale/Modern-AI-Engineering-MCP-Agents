# Day 30 — Capstone: Enterprise FDE Support & Operations Copilot

## Architecture
```
ticket -> guardrails (Day 24) -> planner
   -> hybrid retrieval (Day 6) + graph walk (Day 9)
   -> MCP tool server (Days 11-12)
   -> specialist handoff using an A2A-shaped task
   -> approval gate (Day 18) for mutations -> output check -> response
eval suite (Day 25) -> release gate
```

## Design breakdown
`copilot.py` composes earlier days' modules. Planning is rule-based so behaviour is deterministic without a model key. The MCP tool server is called in process over its real HTTP handler. The specialist is an **in-process stand-in** that returns an A2A-shaped task; replace it with Day 20's client for a network handoff.

## Illustrative case study (composite, not a real customer)
A support desk asks about a delayed order. The copilot reads the order, traces the supplier dependency, cites the policy, and proposes a goodwill credit that waits for a supervisor.

## Trade-offs
A deterministic planner is testable but narrow; a model planner is flexible and needs evals plus the same gates.

## Failure modes and mitigations
- Injected ticket text: tainted sessions cannot propose mutations.
- Tool failure: report it; never invent order data.
- Over-limit credit: schema and policy checks before approval.
- Prototype limits: no authentication, in-memory approvals, localhost only.

## Run
`uvicorn app:app --port 8400`, `python eval_suite.py`

<!-- Revision 1 | 2026-09-30 | feat(day-30): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-30 | feat(day-30): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-30 | docs(day-30): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-30 | refactor(day-30): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-30 | chore(day-30): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-30 | feat(day-30): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-30 | feat(day-30): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-30 | docs(day-30): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-30 | refactor(day-30): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-30 | chore(day-30): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-30 | feat(day-30): implement core architecture and module scaffolding (iteration 11) -->
