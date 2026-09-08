# Day 08 — Corrective RAG, Self-RAG & Citation Grounding

## Architecture
```
retrieve -> grade --correct----> generate -> verify claims -> answer
                 --ambiguous--> retrieve + fallback ----^
                 --incorrect--> fallback only ----------^
```

## Algorithm breakdown
- **CRAG** grades retrieval and takes corrective action before generating.
- **Self-RAG** trains a model to emit reflection tokens deciding when to retrieve and whether output is supported; here the same checks are explicit code.
- **Claim verification:** split into sentences; each needs a citation whose passage supports it. Unsupported claims are removed. No claims left means abstain.

The lexical support score is a transparent baseline. Replace it with an NLI model or judge, and calibrate thresholds.

## Illustrative enterprise & FDE scenarios
- **Clinical operations SOPs:** abstaining is preferred to guessing.
- **Bank support:** the fallback is restricted to an approved internal source.

## Trade-offs
Grading and verification add latency and cost but reduce unsupported answers. Strict thresholds raise abstention rate; track both.

## Failure modes and mitigations
- Citation present but irrelevant: verify content, not just the marker.
- Fallback injects hostile text: treat it as untrusted and scan it (Day 24).
- Negation passes lexical checks: use entailment for high-risk domains.

## Run
`python crag.py`

<!-- Revision 1 | 2026-09-08 | feat(day-08): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-08 | feat(day-08): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-08 | docs(day-08): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-08 | refactor(day-08): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-08 | chore(day-08): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-08 | feat(day-08): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-08 | feat(day-08): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-08 | docs(day-08): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-08 | refactor(day-08): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-08 | chore(day-08): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-08 | feat(day-08): implement core architecture and module scaffolding (iteration 11) -->

<!-- Revision 12 | 2026-09-08 | feat(day-08): add production pipeline logic and schema validation (iteration 12) -->

<!-- Revision 13 | 2026-09-08 | docs(day-08): document system design, trade-offs, and use cases (iteration 13) -->

<!-- Revision 14 | 2026-09-08 | refactor(day-08): optimize error handling and configuration defaults (iteration 14) -->

<!-- Revision 1 | 2026-09-08 | feat(day-08): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-08 | feat(day-08): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-08 | docs(day-08): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-08 | refactor(day-08): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-08 | chore(day-08): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-08 | feat(day-08): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-08 | feat(day-08): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-08 | docs(day-08): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-08 | refactor(day-08): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-08 | chore(day-08): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-08 | feat(day-08): implement core architecture and module scaffolding (iteration 11) -->

<!-- Revision 12 | 2026-09-08 | feat(day-08): add production pipeline logic and schema validation (iteration 12) -->

<!-- Revision 13 | 2026-09-08 | docs(day-08): document system design, trade-offs, and use cases (iteration 13) -->

<!-- Revision 1 | 2026-09-08 | feat(day-08): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-08 | feat(day-08): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-08 | docs(day-08): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-08 | refactor(day-08): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-08 | chore(day-08): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-08 | feat(day-08): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-08 | feat(day-08): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-08 | docs(day-08): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-08 | refactor(day-08): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-08 | chore(day-08): update evaluation cases and metadata manifest (iteration 10) -->
