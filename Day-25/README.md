# Day 25 — RAG & Agent Evaluation

## Metrics
| Metric | Question | Definition here |
|---|---|---|
| Context precision | are relevant chunks ranked high? | mean precision@k at relevant positions |
| Context recall | were reference claims retrieved? | supported reference claims / all |
| Faithfulness | is the answer supported? | supported answer claims / all |
| Answer relevance | does it address the question? | similarity to the question |
| Tool selection | right tool? | exact-match accuracy |

These are RAGAS-style metrics implemented from scratch, not the `ragas` library, so scores are not comparable with it. The default judge is lexical; inject an LLM judge and calibrate it against human labels.

## Illustrative enterprise & FDE scenarios
- **Release gate:** CI blocks a prompt change that drops faithfulness.
- **FDE acceptance:** the customer signs off on a golden set built from their tickets.

## Trade-offs
LLM judges cover nuance but cost money and drift. Lexical checks are cheap, stable and shallow.

## Failure modes and mitigations
- Small datasets: report sample counts and inspect failures.
- Judge bias: pin version, randomise order, spot-check.
- Overfitting to the golden set: refresh from production.

## Run
`python eval_harness.py` (exit code 1 when a threshold fails)

<!-- Revision 1 | 2026-09-25 | feat(day-25): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-25 | feat(day-25): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-25 | docs(day-25): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-25 | refactor(day-25): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-25 | chore(day-25): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-25 | feat(day-25): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-25 | feat(day-25): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-25 | docs(day-25): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-25 | refactor(day-25): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-25 | chore(day-25): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-25 | feat(day-25): implement core architecture and module scaffolding (iteration 11) -->

<!-- Revision 12 | 2026-09-25 | feat(day-25): add production pipeline logic and schema validation (iteration 12) -->

<!-- Revision 13 | 2026-09-25 | docs(day-25): document system design, trade-offs, and use cases (iteration 13) -->

<!-- Revision 14 | 2026-09-25 | refactor(day-25): optimize error handling and configuration defaults (iteration 14) -->
