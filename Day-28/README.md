# Day 28 — FDE: Legacy ERP/CRM Integration & Shadow Mode

## Architecture
```
legacy DB (cryptic schema) -> anti-corruption adapter -> MCP tool (clean contract)
live case -> human decision (authoritative)
          \-> candidate (shadow, no side effects) -> comparison log -> promotion gate
```

## Design breakdown
- Translate codes, padded strings, `YYYYMMDD` dates and integer paise at the boundary.
- Read-only connection, row limits, and a circuit breaker to protect the legacy system.
- Shadow mode logs agreement and disagreement. Promotion requires enough samples and a Wilson lower bound above target.

## Illustrative case study (composite, not a real customer)
A manufacturer's ERP stores credit holds as single letters. Operators distrust early suggestions, so each disagreement is reviewed weekly; some reveal rules held only in staff knowledge.

## Trade-offs
Shadow mode delays benefit but yields evidence without risk. Replicas protect production at the cost of freshness.

## Failure modes and mitigations
- Unknown codes: surface `unknown`, never guess.
- Legacy overload: breaker, timeouts, caching.
- Human labels wrong: adjudicate disagreements.
- Adoption stalls: show evidence and an easy override.

## Run
`python legacy_server.py` for a demo, or `uvicorn legacy_server:app --port 8001`

<!-- Revision 1 | 2026-09-28 | feat(day-28): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-28 | feat(day-28): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-28 | docs(day-28): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-28 | refactor(day-28): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-28 | chore(day-28): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-28 | feat(day-28): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-28 | feat(day-28): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-28 | docs(day-28): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-28 | refactor(day-28): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-28 | chore(day-28): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-28 | feat(day-28): implement core architecture and module scaffolding (iteration 11) -->

<!-- Revision 12 | 2026-09-28 | feat(day-28): add production pipeline logic and schema validation (iteration 12) -->
