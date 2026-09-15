# Day 15 — Agentic Design Patterns: ReAct, Plan-and-Execute & Reflection

## Patterns
```
ReAct:        think -> act -> observe -> think ... -> finish
Plan-Execute: plan -> run steps -> replan on failure
Reflection:   draft -> critique -> revise (bounded)
```

## Algorithm breakdown
All three are deterministic loops around a nondeterministic model. The model returns JSON; the harness parses it, validates the tool name, executes, and appends the observation. Termination is enforced by code: step caps, repeated-action detection and replan limits. `calculator` walks an AST and never calls `eval`.

## Illustrative enterprise & FDE scenarios
- **Billing investigation:** ReAct explores records when the path is unknown.
- **Onboarding checklist:** plan-and-execute gives operators a reviewable plan.
- **Proposal drafting:** reflection checks required sections.

## Trade-offs
| Pattern | Model calls | Predictability |
|---|---|---|
| ReAct | one per step | low |
| Plan-and-execute | few | higher, brittle plans |
| Reflection | 2 per round | improves quality with diminishing returns |

## Failure modes and mitigations
- Loops: detect identical actions.
- Hallucinated tools: return an error observation.
- Self-critique approves errors: prefer external checks (tests, schemas).
- Observation injection: treat tool output as data.

## Run
`python agents.py`

<!-- Revision 1 | 2026-09-15 | feat(day-15): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-15 | feat(day-15): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-15 | docs(day-15): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-15 | refactor(day-15): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-15 | chore(day-15): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-15 | feat(day-15): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-15 | feat(day-15): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-15 | docs(day-15): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-15 | refactor(day-15): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-15 | chore(day-15): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 1 | 2026-09-15 | feat(day-15): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-15 | feat(day-15): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-15 | docs(day-15): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-15 | refactor(day-15): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-15 | chore(day-15): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-15 | feat(day-15): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-15 | feat(day-15): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-15 | docs(day-15): document system design, trade-offs, and use cases (iteration 8) -->
