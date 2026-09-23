# Day 23 — Fine-Tuning & Alignment: LoRA, QLoRA, DPO & Distillation

## Pipeline
```
seed tasks -> teacher outputs -> filter/dedupe -> train/held-out split -> student + LoRA -> DPO -> evaluate -> merge
```

## Algorithm breakdown
- **LoRA:** `W' = W + (alpha/r) B A`; only A and B train. Trainable parameters per linear layer = `r(in+out)`.
- **QLoRA:** LoRA over a 4-bit quantised frozen base.
- **DPO:** `loss = -log sigmoid(beta * [(logp_w - ref_w) - (logp_l - ref_l)])`.
- **Distillation:** a teacher produces examples that pass deterministic checks before the student sees them.

`distill.py` builds data and computes the loss; training itself needs a GPU framework. Check teacher licence terms before training on its outputs.

## Illustrative enterprise & FDE scenarios
- **Ticket classification:** a small model replaces a large one at lower unit cost.
- **House style:** DPO pairs from agent edits (rejected = draft, chosen = sent).

## Trade-offs
Try prompting and retrieval first; tuning adds a lifecycle to maintain. Merging simplifies serving; separate adapters allow per-tenant variants.

## Failure modes and mitigations
- Leakage into evals: split by group, hash-deduplicate.
- Sensitive data memorised: redact before training.
- Merging into a quantised base: merge into full precision, then quantise.

## Run
`python distill.py`

<!-- Revision 1 | 2026-09-23 | feat(day-23): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-23 | feat(day-23): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-23 | docs(day-23): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-23 | refactor(day-23): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-23 | chore(day-23): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-23 | feat(day-23): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-23 | feat(day-23): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-23 | docs(day-23): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-23 | refactor(day-23): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-23 | chore(day-23): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-23 | feat(day-23): implement core architecture and module scaffolding (iteration 11) -->
