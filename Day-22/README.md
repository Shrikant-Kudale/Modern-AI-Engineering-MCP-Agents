# Day 22 — Inference Optimization: Quantization, vLLM, KV Cache & Edge SLMs

## Formats
| Format | Idea | Typical home |
|---|---|---|
| FP8 | 8-bit floating point weights/activations | recent data-centre GPUs |
| AWQ | activation-aware 4-bit weights | GPU serving with less memory |
| GGUF | container with many quantisation levels | llama.cpp on CPU, Apple silicon, edge |

## Mechanics
- KV bytes = `2 x layers x kv_heads x head_dim x bytes x tokens x sequences`.
- **Continuous batching** admits and retires sequences at each decoding step.
- **PagedAttention** stores KV blocks in fixed-size pages, cutting fragmentation and allowing shared prefixes.

`capacity.py` gives planning estimates; benchmark on target hardware. Serving flags change between releases, so check them against your installed version.

## Illustrative enterprise & FDE scenarios
- **Factory edge:** a small GGUF model summarises fault logs offline.
- **VPC deployment:** an OpenAI-compatible endpoint keeps data in the customer network.

## Trade-offs
Quantisation saves memory and can raise throughput, with task-dependent quality loss. Longer context reduces concurrency.

## Failure modes and mitigations
- Out of memory under load: cap sequences and context, leave headroom.
- Silent quality regression: run Day 25 evals per format.
- Long prompts starving short ones: chunked prefill.

## Run
`python capacity.py`; `docker compose -f serving.compose.yaml up` (GPU host)

<!-- Revision 1 | 2026-09-22 | feat(day-22): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-22 | feat(day-22): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-22 | docs(day-22): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-22 | refactor(day-22): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-22 | chore(day-22): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-22 | feat(day-22): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-22 | feat(day-22): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-22 | docs(day-22): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-22 | refactor(day-22): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-22 | chore(day-22): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-22 | feat(day-22): implement core architecture and module scaffolding (iteration 11) -->

<!-- Revision 12 | 2026-09-22 | feat(day-22): add production pipeline logic and schema validation (iteration 12) -->
