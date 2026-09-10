# Day 10 — Multimodal RAG: Vision-Language Document & Diagram Retrieval

## Architecture
```
PDF -> page images -> patch embeddings (multi-vector) --+
    -> OCR/text   -> text embedding --------------------+-> fusion -> top pages -> VLM answer
```

## Algorithm breakdown
- **ColPali-style retrieval** embeds each page image as many patch vectors and scores queries with MaxSim, avoiding lossy OCR for charts and layouts.
- **Two-stage search:** shortlist with a mean-pooled vector, rescore with MaxSim.
- **Visual QA:** send retrieved page images plus the question to a vision model and require page citations.

`multimodal_rag.py` accepts embeddings from any model. Its demo uses hand-made 3-D vectors to show mechanics, not model quality.

## Illustrative enterprise & FDE scenarios
- **Field service:** wiring diagrams are found by what they show.
- **Annual reports:** chart questions return the exact page for analyst verification.

## Trade-offs
| Approach | Storage | Strength |
|---|---|---|
| OCR + text vectors | small | prose |
| Page multi-vector | large (hundreds of vectors per page) | layout, figures |
| Hybrid | largest | robust |

## Failure modes and mitigations
- Low-resolution scans: enforce minimum DPI at ingestion.
- Misread chart values: ask for the page citation and verify numbers against source tables.
- Storage growth: quantise or pool patch vectors.
- Instructions hidden in images: treat extracted text as untrusted.

## Run
`python multimodal_rag.py`

<!-- Revision 1 | 2026-09-10 | feat(day-10): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-10 | feat(day-10): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-10 | docs(day-10): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-10 | refactor(day-10): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-10 | chore(day-10): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-10 | feat(day-10): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-10 | feat(day-10): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-10 | docs(day-10): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-10 | refactor(day-10): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-10 | chore(day-10): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-10 | feat(day-10): implement core architecture and module scaffolding (iteration 11) -->

<!-- Revision 1 | 2026-09-10 | feat(day-10): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-10 | feat(day-10): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-10 | docs(day-10): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-10 | refactor(day-10): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-10 | chore(day-10): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-10 | feat(day-10): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-10 | feat(day-10): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-10 | docs(day-10): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-10 | refactor(day-10): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-10 | chore(day-10): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-10 | feat(day-10): implement core architecture and module scaffolding (iteration 11) -->

<!-- Revision 12 | 2026-09-10 | feat(day-10): add production pipeline logic and schema validation (iteration 12) -->

<!-- Revision 1 | 2026-09-10 | feat(day-10): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-10 | feat(day-10): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-10 | docs(day-10): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-10 | refactor(day-10): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-10 | chore(day-10): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-10 | feat(day-10): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-10 | feat(day-10): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-10 | docs(day-10): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-10 | refactor(day-10): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-10 | chore(day-10): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-10 | feat(day-10): implement core architecture and module scaffolding (iteration 11) -->
