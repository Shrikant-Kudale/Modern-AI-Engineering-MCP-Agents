# Day 06 — Hybrid Search (BM25 + Dense) & Reciprocal Rank Fusion

## Architecture
```
query -+-> BM25 --------+
       |                +-> RRF -> top-N -> cross-encoder rerank -> top-k
       +-> dense cosine +
```

## Algorithm breakdown
- BM25: `idf(t) * tf*(k1+1) / (tf + k1*(1 - b + b*len/avg_len))`
- RRF: `score(d) = sum_i w_i / (k + rank_i(d))`, usually k=60. It uses ranks only, so incompatible score scales do not matter.
- Reranking reads query and document together; run it on a small candidate set.

The dense encoder here is a hashed character-trigram stand-in; inject a real embedding function and cross-encoder through the constructor and `rerank` argument.

## Illustrative enterprise & FDE scenarios
- **Parts lookup:** `E31` or a SKU needs lexical match; "motor running hot" needs semantics.
- **Legal search:** citations stay exact while paraphrases are still found.

## Trade-offs
| Stage | Latency | Gain |
|---|---|---|
| BM25 only | very low | exact terms |
| + dense | + ANN lookup | paraphrases |
| + reranker | highest, linear in candidates | precision at top |

## Failure modes and mitigations
- Tokeniser splits identifiers: keep hyphens and dots inside tokens.
- Reranker timeout: fall back to fused order.
- Unbalanced retrievers: tune weights on labelled queries.

## Run
`python hybrid_search.py`

<!-- Revision 1 | 2026-09-06 | feat(day-06): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-06 | feat(day-06): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-06 | docs(day-06): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-06 | refactor(day-06): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-06 | chore(day-06): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-06 | feat(day-06): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-06 | feat(day-06): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-06 | docs(day-06): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-06 | refactor(day-06): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-06 | chore(day-06): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-06 | feat(day-06): implement core architecture and module scaffolding (iteration 11) -->

<!-- Revision 12 | 2026-09-06 | feat(day-06): add production pipeline logic and schema validation (iteration 12) -->

<!-- Revision 1 | 2026-09-06 | feat(day-06): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-06 | feat(day-06): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-06 | docs(day-06): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-06 | refactor(day-06): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-06 | chore(day-06): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-06 | feat(day-06): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-06 | feat(day-06): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-06 | docs(day-06): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-06 | refactor(day-06): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-06 | chore(day-06): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 1 | 2026-09-06 | feat(day-06): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-06 | feat(day-06): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-06 | docs(day-06): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-06 | refactor(day-06): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-06 | chore(day-06): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-06 | feat(day-06): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-06 | feat(day-06): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-06 | docs(day-06): document system design, trade-offs, and use cases (iteration 8) -->
