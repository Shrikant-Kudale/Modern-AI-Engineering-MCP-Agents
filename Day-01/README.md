# Day 01 — The 2026 Modern AI Engineering Stack & Compound AI Systems

## Architecture
A compound AI system splits one large model call into stages that can be measured and replaced on their own.

```
request -> router -> retriever -> generator -> verifier -> response
              |          |            |            |
              +------ memory ------ tools ---- telemetry
```

| Component | Contract | Typical failure |
|---|---|---|
| Router | query -> route | sends hard queries to a weak tier |
| Retriever | query -> ranked passages | misses the decisive passage |
| Generator | context -> draft | unsupported claims |
| Verifier | draft + context -> pass/fail | rubber-stamps |
| Memory | session -> facts | stale or leaked state |

## Algorithm breakdown
`compound_system.py` is a typed pipeline: every stage reads and writes a `RunState`, records its latency and tokens, and the verifier can force one escalation to a stronger tier.

`token_budget.py` models cost and latency:
- cost = (uncached_in x P_in + cached_in x P_cache + out x P_out) / 1e6
- latency = TTFT + out / tokens_per_second, summed over serial stages
- expected cost with escalation = C_small + p_escalate x C_large

## Illustrative enterprise & FDE scenarios
- **Insurance claims triage:** an FDE separates "find the policy clause" from "decide coverage" so each can be evaluated against adjuster labels.
- **IT helpdesk:** password and VPN questions stay on a small tier; incident analysis escalates.

## Trade-offs
| Choice | Latency | Cost | Accuracy |
|---|---|---|---|
| Single frontier call | one hop | highest per call | depends on model knowledge |
| Router + RAG | +retrieval | lower on easy traffic | grounded |
| + verifier | +1 hop | +10-30% (estimate; measure) | catches unsupported claims |

## Failure modes and mitigations
- Stage errors compound: evaluate each stage separately, then end to end.
- Escalation loops: cap escalations at one.
- Hidden spend: enforce a per-request token budget and fail closed.

## Run
`python compound_system.py` and `python token_budget.py`

<!-- Revision 2 | 2026-09-01 | feat(day-01): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-01 | docs(day-01): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-01 | refactor(day-01): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-01 | chore(day-01): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-01 | feat(day-01): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-01 | feat(day-01): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-01 | docs(day-01): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-01 | refactor(day-01): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-01 | chore(day-01): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-01 | feat(day-01): implement core architecture and module scaffolding (iteration 11) -->

<!-- Revision 12 | 2026-09-01 | feat(day-01): add production pipeline logic and schema validation (iteration 12) -->

<!-- Revision 1 | 2026-09-01 | feat(day-01): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-01 | feat(day-01): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-01 | docs(day-01): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-01 | refactor(day-01): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-01 | chore(day-01): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-01 | feat(day-01): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-01 | feat(day-01): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-01 | docs(day-01): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 2 | 2026-09-01 | feat(day-01): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-01 | docs(day-01): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-01 | refactor(day-01): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-01 | chore(day-01): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-01 | feat(day-01): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-01 | feat(day-01): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-01 | docs(day-01): document system design, trade-offs, and use cases (iteration 8) -->
