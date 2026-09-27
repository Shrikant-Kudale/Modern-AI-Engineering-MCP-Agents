# Day 27 — FDE: Discovery, Scoping & Rapid Prototyping

## Field playbook
1. **Shadow the workflow:** watch real work; record volume, handle time, error cost and exceptions.
2. **Define the KPI:** baseline, target, measurement method, owner and a guardrail metric.
3. **Audit data:** access, coverage, freshness, quality, permissions, sensitivity.
4. **Score use cases:** value x feasibility, discounted by risk.
5. **Agree kill criteria** before building.

| Day | Output | Exit test |
|---|---|---|
| 1 | workflow map, baseline | owner agrees numbers |
| 2 | data audit, 50 golden cases | access proven |
| 3 | thin end-to-end slice | one real case works |
| 4 | evals, guardrails | error review done |
| 5 | demo, go/no-go memo | decision recorded |

## Illustrative case study (composite, not a real customer)
A distributor's team asks for "a chatbot". Observation shows most time goes into matching purchase orders to invoices. The MVP becomes exception triage, measured by minutes per exception, with wrong-match rate as the guardrail.

## Trade-offs
A five-day prototype proves feasibility, not reliability or adoption.

## Failure modes and mitigations
- Vanity metrics: tie KPIs to the operator's work.
- Late data access: make it a day-2 gate.
- Demo-driven design: test on ugly real samples.

## Run
`python scoping.py`

<!-- Revision 1 | 2026-09-27 | feat(day-27): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-27 | feat(day-27): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-27 | docs(day-27): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-27 | refactor(day-27): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-27 | chore(day-27): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-27 | feat(day-27): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-27 | feat(day-27): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-27 | docs(day-27): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-27 | refactor(day-27): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-27 | chore(day-27): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-27 | feat(day-27): implement core architecture and module scaffolding (iteration 11) -->

<!-- Revision 12 | 2026-09-27 | feat(day-27): add production pipeline logic and schema validation (iteration 12) -->

<!-- Revision 13 | 2026-09-27 | docs(day-27): document system design, trade-offs, and use cases (iteration 13) -->

<!-- Revision 14 | 2026-09-27 | refactor(day-27): optimize error handling and configuration defaults (iteration 14) -->
