# Day 17 — Agent Memory Systems

| Memory | Holds | Implementation here |
|---|---|---|
| Short-term | recent turns | token-bounded window |
| Episodic | past events | similarity + recency recall |
| Semantic | facts about entities | triple store with supersession |
| Procedural | how to do tasks | versioned skills scored by outcomes |

## Algorithm breakdown
Episodic score = `0.7*similarity + 0.3*0.5^(age/half_life)`. New facts replace older values for the same entity and attribute, keeping history. A skill revision is promoted only when its smoothed success rate beats the active one.

## Illustrative enterprise & FDE scenarios
- **Account support:** remembers that a customer prefers email and what failed last time.
- **Ops runbooks:** a better remediation procedure is promoted from observed outcomes.

## Trade-offs
More memory improves continuity but raises prompt cost, privacy exposure and the chance of stale recall.

## Failure modes and mitigations
- Memory poisoning: record provenance; require review for procedural changes.
- Cross-user leakage: partition every store by user and tenant.
- Right to erasure: support delete by subject.
- Stale facts: timestamps and supersession.

## Run
`python memory.py`

<!-- Revision 1 | 2026-09-17 | feat(day-17): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-17 | feat(day-17): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-17 | docs(day-17): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-17 | refactor(day-17): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-17 | chore(day-17): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-17 | feat(day-17): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-17 | feat(day-17): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-17 | docs(day-17): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-17 | refactor(day-17): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-17 | chore(day-17): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-17 | feat(day-17): implement core architecture and module scaffolding (iteration 11) -->

<!-- Revision 12 | 2026-09-17 | feat(day-17): add production pipeline logic and schema validation (iteration 12) -->
