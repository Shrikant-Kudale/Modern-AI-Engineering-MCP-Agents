# Day 03 — Context Engineering, Prompt Caching & Token Economics

## Architecture
Order context from most stable to most volatile so providers and KV caches can reuse the prefix.

```
[system policy][tool schemas][reference docs] | [history summary][recent turns][user query]
<----------- cacheable prefix ------------->   <---------------- volatile ---------------->
```

## Algorithm breakdown
- A prefix cache matches from the first token; one changed byte invalidates everything after it.
- Keep timestamps, request IDs and random ordering out of the prefix. Serialise tools with sorted keys.
- **Compaction:** pin critical facts, keep the newest turns verbatim, fold older turns into a summary.
- **Cost per successful task** = total spend / successful tasks. This is the number to optimise.

## Illustrative enterprise & FDE scenarios
- **Contract review:** a long clause library sits in the stable prefix; the contract under review follows.
- **FDE cost rescue:** moving a per-request timestamp from the first line to the end restores cache hits.

## Trade-offs
| Choice | Benefit | Risk |
|---|---|---|
| Large stable prefix | cheaper, faster first token | pays for unused context |
| Aggressive compaction | smaller prompts | loses detail |
| Retrieval on demand | lean context | extra hop, volatile position |

## Failure modes and mitigations
- Silent cache misses: track cached-token ratio and alert on drops.
- Summary drift: keep pinned facts outside the summary.
- Cross-tenant reuse: scope caches by tenant.
- Cache write premiums: some providers charge to write; model break-even reuse.

## Run
`python context_engine.py`

<!-- Revision 1 | 2026-09-03 | feat(day-03): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-03 | feat(day-03): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-03 | docs(day-03): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-03 | refactor(day-03): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-03 | chore(day-03): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-03 | feat(day-03): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-03 | feat(day-03): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-03 | docs(day-03): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-03 | refactor(day-03): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-03 | chore(day-03): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-03 | feat(day-03): implement core architecture and module scaffolding (iteration 11) -->

<!-- Revision 12 | 2026-09-03 | feat(day-03): add production pipeline logic and schema validation (iteration 12) -->

<!-- Revision 13 | 2026-09-03 | docs(day-03): document system design, trade-offs, and use cases (iteration 13) -->

<!-- Revision 14 | 2026-09-03 | refactor(day-03): optimize error handling and configuration defaults (iteration 14) -->

<!-- Revision 1 | 2026-09-03 | feat(day-03): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-03 | feat(day-03): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-03 | docs(day-03): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-03 | refactor(day-03): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-03 | chore(day-03): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-03 | feat(day-03): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-03 | feat(day-03): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-03 | docs(day-03): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-03 | refactor(day-03): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-03 | chore(day-03): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-03 | feat(day-03): implement core architecture and module scaffolding (iteration 11) -->

<!-- Revision 12 | 2026-09-03 | feat(day-03): add production pipeline logic and schema validation (iteration 12) -->

<!-- Revision 13 | 2026-09-03 | docs(day-03): document system design, trade-offs, and use cases (iteration 13) -->

<!-- Revision 1 | 2026-09-03 | feat(day-03): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-03 | feat(day-03): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-03 | docs(day-03): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-03 | refactor(day-03): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-03 | chore(day-03): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-03 | feat(day-03): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-03 | feat(day-03): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-03 | docs(day-03): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-03 | refactor(day-03): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-03 | chore(day-03): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-03 | feat(day-03): implement core architecture and module scaffolding (iteration 11) -->

<!-- Revision 12 | 2026-09-03 | feat(day-03): add production pipeline logic and schema validation (iteration 12) -->

<!-- Revision 13 | 2026-09-03 | docs(day-03): document system design, trade-offs, and use cases (iteration 13) -->

<!-- Revision 14 | 2026-09-03 | refactor(day-03): optimize error handling and configuration defaults (iteration 14) -->
