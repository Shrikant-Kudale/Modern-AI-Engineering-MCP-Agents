# Day 26 — LLMOps Observability: OpenTelemetry & W3C Trace Context

## Architecture
```
agent span -> MCP client span --params._meta{traceparent,tracestate,baggage}--> server span -> collector
```

## Protocol breakdown
- `traceparent` = `00-<32 hex trace id>-<16 hex parent id>-<2 hex flags>`; all-zero ids are invalid.
- MCP 2026-07-28 reserves these keys in `_meta` for trace propagation, so context survives any transport.
- Record model, token counts, latency, tool name and outcome. Do not record prompts by default.
- GenAI semantic conventions are still evolving; pin the version you adopt.

`tracing.py` is dependency-free for teaching; use the OpenTelemetry SDK in production with the included collector config.

## Illustrative enterprise & FDE scenarios
- **Slow answer:** one trace shows the retriever, not the model, caused the delay.
- **FDE handover:** the customer gets dashboards and alert rules.

## Trade-offs
Full tracing aids debugging but costs storage; sample successes and keep errors.

## Failure modes and mitigations
- Broken propagation: test that child trace ids match.
- Cardinality blow-up: no user ids in metric labels.
- Sensitive baggage: allowlist keys; never trust baggage for authorisation.
- Noisy alerts: require a minimum sample count.

## Run
`python tracing.py`

<!-- Revision 1 | 2026-09-26 | feat(day-26): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-26 | feat(day-26): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-26 | docs(day-26): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-26 | refactor(day-26): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-26 | chore(day-26): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-26 | feat(day-26): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-26 | feat(day-26): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-26 | docs(day-26): document system design, trade-offs, and use cases (iteration 8) -->
