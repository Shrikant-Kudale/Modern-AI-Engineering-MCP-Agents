# Day 21 — Model Routing, Speculative Decoding & Semantic Caching

## Architecture
```
query -> semantic cache --hit--> answer
           \--miss--> complexity router -> small SLM | frontier model -> cache
```

## Algorithm breakdown
- **Router:** transparent features (length, reasoning cues, code) give a score. Train a classifier once you have labelled outcomes.
- **Semantic cache:** cosine similarity above a threshold, scoped by tenant and model version, with TTL. Numbers must match exactly, because "refund 10" and "refund 1000" embed closely.
- **Speculative decoding:** a draft model proposes k tokens and the target verifies them in one pass. With acceptance probability a, expected tokens per target pass = (1 - a^(k+1)) / (1 - a). It speeds decoding without changing the target distribution when verification is exact.

The cache here is in memory; use a vector-capable store such as Redis for multiple replicas.

## Illustrative enterprise & FDE scenarios
- **Support deflection:** repeated FAQs served from cache.
- **FDE cost review:** route by complexity and show quality per tier.

## Trade-offs
Lower thresholds raise hit rate and wrong-answer risk. Cheap routing saves money until misroutes cause retries.

## Failure modes and mitigations
- False hits: guard numbers, tune on labelled pairs.
- Cross-tenant leakage: tenant in the key.
- Stale answers: TTL and invalidation on source change.
- Personalised answers: do not cache.

## Run
`python router_cache.py`

<!-- Revision 1 | 2026-09-21 | feat(day-21): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-21 | feat(day-21): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-21 | docs(day-21): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-21 | refactor(day-21): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-21 | chore(day-21): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-21 | feat(day-21): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-21 | feat(day-21): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-21 | docs(day-21): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-21 | refactor(day-21): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-21 | chore(day-21): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-21 | feat(day-21): implement core architecture and module scaffolding (iteration 11) -->

<!-- Revision 12 | 2026-09-21 | feat(day-21): add production pipeline logic and schema validation (iteration 12) -->

<!-- Revision 13 | 2026-09-21 | docs(day-21): document system design, trade-offs, and use cases (iteration 13) -->
