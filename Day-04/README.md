# Day 04 — Document Ingestion & Layout-Aware Semantic Chunking

## Architecture
```
file -> layout parser -> typed blocks (heading, paragraph, table, code) -> chunker -> metadata -> index
```

## Algorithm breakdown
| Chunker | Idea | Best for |
|---|---|---|
| Recursive | split on headings, paragraphs, sentences until small enough | general text |
| Semantic | break where adjacent-sentence similarity drops | topic shifts |
| Late chunking | embed all tokens with full context, then pool per span | pronouns, cross-references |
| Parent-child | search small children, return the parent | precision plus context |

Tables repeat their header row in each piece; Python code splits on AST definitions. PDF parsing belongs to a layout engine; this day consumes its Markdown-like output. `late_chunk` takes token vectors from any long-context embedding model.

## Illustrative enterprise & FDE scenarios
- **Manufacturing manuals:** torque tables keep headers, so a value is never retrieved without its unit.
- **Codebase assistant:** function-level chunks carry file path and symbol name.

## Trade-offs
Smaller chunks raise precision and index size; larger ones raise recall and prompt cost. Semantic chunking adds embedding spend at ingestion. Late chunking needs a long-context embedder.

## Failure modes and mitigations
- Multi-column reading order errors: validate parser output on sample pages.
- Orphaned references: prepend the heading path.
- Stale chunks: key by content hash and delete on re-ingestion.
- Permission leakage: copy source ACLs into chunk metadata.

## Run
`python chunkers.py`

<!-- Revision 1 | 2026-09-04 | feat(day-04): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-04 | feat(day-04): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-04 | docs(day-04): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-04 | refactor(day-04): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-04 | chore(day-04): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-04 | feat(day-04): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-04 | feat(day-04): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-04 | docs(day-04): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-04 | refactor(day-04): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-04 | chore(day-04): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-04 | feat(day-04): implement core architecture and module scaffolding (iteration 11) -->

<!-- Revision 12 | 2026-09-04 | feat(day-04): add production pipeline logic and schema validation (iteration 12) -->

<!-- Revision 13 | 2026-09-04 | docs(day-04): document system design, trade-offs, and use cases (iteration 13) -->

<!-- Revision 1 | 2026-09-04 | feat(day-04): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-04 | feat(day-04): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-04 | docs(day-04): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-04 | refactor(day-04): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-04 | chore(day-04): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-04 | feat(day-04): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-04 | feat(day-04): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-04 | docs(day-04): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-04 | refactor(day-04): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-04 | chore(day-04): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 1 | 2026-09-04 | feat(day-04): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-04 | feat(day-04): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-04 | docs(day-04): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-04 | refactor(day-04): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-04 | chore(day-04): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-04 | feat(day-04): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-04 | feat(day-04): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-04 | docs(day-04): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-04 | refactor(day-04): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-04 | chore(day-04): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-04 | feat(day-04): implement core architecture and module scaffolding (iteration 11) -->

<!-- Revision 12 | 2026-09-04 | feat(day-04): add production pipeline logic and schema validation (iteration 12) -->

<!-- Revision 13 | 2026-09-04 | docs(day-04): document system design, trade-offs, and use cases (iteration 13) -->
