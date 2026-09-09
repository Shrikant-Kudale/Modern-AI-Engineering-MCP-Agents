# Day 09 — GraphRAG: Knowledge Graph Extraction & Community Summarization

## Architecture
```
documents -> triple extraction -> entity resolution -> graph -> communities -> summaries
query -> local (neighbourhood walk)  |  global (map over community summaries)
```

## Algorithm breakdown
- Extraction yields `(subject, relation, object, source)`. This file parses a controlled sentence form; swap in an LLM extractor with schema validation.
- Communities use deterministic label propagation. Larger systems often use Leiden with hierarchical levels.
- **Local search** expands k hops from entities named in the query.
- **Global search** ranks community summaries for corpus-wide questions.

## Illustrative enterprise & FDE scenarios
- **Supply-chain risk:** "Which products depend on the delayed supplier?" needs two or three hops.
- **Access review:** trace which service accounts reach a sensitive system.

## Trade-offs
Graph construction costs far more than vector indexing and needs maintenance. It pays off for relationship-heavy questions; keep plain retrieval for lookups.

## Failure modes and mitigations
- Duplicate entities: normalise names and keep an alias table.
- Hallucinated edges: require a source on every edge.
- Hub explosion: cap fan-out per hop.
- Cross-permission summaries: build communities within access boundaries.

## Run
`python graphrag.py`

<!-- Revision 1 | 2026-09-09 | feat(day-09): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-09 | feat(day-09): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-09 | docs(day-09): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-09 | refactor(day-09): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-09 | chore(day-09): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-09 | feat(day-09): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-09 | feat(day-09): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-09 | docs(day-09): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-09 | refactor(day-09): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-09 | chore(day-09): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-09 | feat(day-09): implement core architecture and module scaffolding (iteration 11) -->

<!-- Revision 12 | 2026-09-09 | feat(day-09): add production pipeline logic and schema validation (iteration 12) -->

<!-- Revision 13 | 2026-09-09 | docs(day-09): document system design, trade-offs, and use cases (iteration 13) -->

<!-- Revision 1 | 2026-09-09 | feat(day-09): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-09 | feat(day-09): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-09 | docs(day-09): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-09 | refactor(day-09): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-09 | chore(day-09): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-09 | feat(day-09): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-09 | feat(day-09): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-09 | docs(day-09): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 1 | 2026-09-09 | feat(day-09): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-09 | feat(day-09): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-09 | docs(day-09): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-09 | refactor(day-09): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-09 | chore(day-09): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-09 | feat(day-09): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-09 | feat(day-09): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-09 | docs(day-09): document system design, trade-offs, and use cases (iteration 8) -->
