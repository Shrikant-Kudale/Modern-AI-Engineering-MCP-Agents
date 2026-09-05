# Day 05 — Embeddings, Vector Databases & HNSW/PQ Indexing Internals

## Representations
- **Dense:** one vector per chunk; semantic similarity.
- **Sparse:** weighted terms; exact identifiers.
- **ColBERT late interaction:** one vector per token; score = sum over query tokens of the maximum similarity to any document token.

## Algorithm breakdown
- **HNSW:** a layered proximity graph. Search descends greedily through sparse upper layers, then runs a beam of width `ef` on layer 0. `M` sets degree.
- **PQ:** split a vector into `m` sub-vectors, quantise each to one of `k` centroids and store the codes. Queries use a lookup table (asymmetric distance).
- Memory: 768 float32 dimensions = 3072 bytes; PQ with m=96, k=256 = 96 bytes (32x smaller) plus codebooks.

`vector_index.py` is a teaching implementation: neighbour selection is nearest-M rather than the diversity heuristic production libraries use.

## Illustrative enterprise & FDE scenarios
- **Product search:** PQ candidates followed by exact rescoring cuts memory on large catalogues.
- **Air-gapped FDE site:** an in-process index avoids introducing a new database during a pilot.

## Trade-offs
| Knob | Raising it | Cost |
|---|---|---|
| M | better recall | memory |
| ef_construction | better graph | build time |
| ef_search | better recall | latency |
| PQ m | less error | bytes per vector |

## Failure modes and mitigations
- Restrictive metadata filters starve graph search: filter during traversal or fall back to exact search.
- Deletes degrade the graph: tombstone and rebuild.
- Mixing embedding model versions: version the index.
- Unmeasured recall: compare against brute force on a sample.

## Run
`python vector_index.py`

<!-- Revision 1 | 2026-09-05 | feat(day-05): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-05 | feat(day-05): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-05 | docs(day-05): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-05 | refactor(day-05): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-05 | chore(day-05): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-05 | feat(day-05): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-05 | feat(day-05): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-05 | docs(day-05): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-05 | refactor(day-05): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-05 | chore(day-05): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 1 | 2026-09-05 | feat(day-05): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-05 | feat(day-05): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-05 | docs(day-05): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-05 | refactor(day-05): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-05 | chore(day-05): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-05 | feat(day-05): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-05 | feat(day-05): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-05 | docs(day-05): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 1 | 2026-09-05 | feat(day-05): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-05 | feat(day-05): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-05 | docs(day-05): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-05 | refactor(day-05): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-05 | chore(day-05): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-05 | feat(day-05): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-05 | feat(day-05): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-05 | docs(day-05): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-05 | refactor(day-05): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-05 | chore(day-05): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-05 | feat(day-05): implement core architecture and module scaffolding (iteration 11) -->

<!-- Revision 12 | 2026-09-05 | feat(day-05): add production pipeline logic and schema validation (iteration 12) -->

<!-- Revision 13 | 2026-09-05 | docs(day-05): document system design, trade-offs, and use cases (iteration 13) -->
