# Day 07 — Query Transformation: HyDE, Step-Back, Multi-Query & Decomposition

## Architecture
```
query -> self-query filters -> {original | HyDE | step-back | variants | sub-questions} -> retrieve -> RRF
```

## Algorithm breakdown
| Technique | What it does | Use when |
|---|---|---|
| HyDE | embeds a hypothetical answer | query and document wording differ |
| Step-back | asks the broader principle too | answer depends on a general rule |
| Multi-query | paraphrases and fuses | ambiguous phrasing |
| Decomposition | splits into sub-questions | multi-hop or comparisons |
| Self-query | extracts metadata filters | dates, regions, document types |

The LLM is injected as a function, so prompts are testable with a stub. Always keep the original query in the fan-out.

## Illustrative enterprise & FDE scenarios
- **Policy assistant:** "leave rules for India since 2025" becomes a region and year filter plus a clean query.
- **FDE tuning:** logs show terse queries, so HyDE is enabled only below a length threshold.

## Trade-offs
Each transform adds a model call and extra retrievals. Run variants in parallel and gate them by query type.

## Failure modes and mitigations
- HyDE invents misleading specifics: fuse with the original query.
- Over-restrictive filters: retry without them when results are empty.
- Decomposition explosion: cap sub-questions.
- Model returns prose instead of JSON: fall back to the original query.

## Run
`python query_transforms.py`

<!-- Revision 1 | 2026-09-07 | feat(day-07): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-07 | feat(day-07): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-07 | docs(day-07): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-07 | refactor(day-07): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-07 | chore(day-07): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-07 | feat(day-07): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-07 | feat(day-07): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-07 | docs(day-07): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-07 | refactor(day-07): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-07 | chore(day-07): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-07 | feat(day-07): implement core architecture and module scaffolding (iteration 11) -->

<!-- Revision 12 | 2026-09-07 | feat(day-07): add production pipeline logic and schema validation (iteration 12) -->

<!-- Revision 13 | 2026-09-07 | docs(day-07): document system design, trade-offs, and use cases (iteration 13) -->

<!-- Revision 14 | 2026-09-07 | refactor(day-07): optimize error handling and configuration defaults (iteration 14) -->

<!-- Revision 1 | 2026-09-07 | feat(day-07): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-07 | feat(day-07): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-07 | docs(day-07): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-07 | refactor(day-07): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-07 | chore(day-07): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-07 | feat(day-07): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-07 | feat(day-07): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-07 | docs(day-07): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-07 | refactor(day-07): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 1 | 2026-09-07 | feat(day-07): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-07 | feat(day-07): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-07 | docs(day-07): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-07 | refactor(day-07): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-07 | chore(day-07): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-07 | feat(day-07): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-07 | feat(day-07): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-07 | docs(day-07): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-07 | refactor(day-07): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-07 | chore(day-07): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-07 | feat(day-07): implement core architecture and module scaffolding (iteration 11) -->

<!-- Revision 12 | 2026-09-07 | feat(day-07): add production pipeline logic and schema validation (iteration 12) -->

<!-- Revision 13 | 2026-09-07 | docs(day-07): document system design, trade-offs, and use cases (iteration 13) -->

<!-- Revision 14 | 2026-09-07 | refactor(day-07): optimize error handling and configuration defaults (iteration 14) -->
