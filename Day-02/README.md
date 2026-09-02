# Day 02 — Structured Outputs, Constrained Decoding & Function Calling

## Architecture
```
model -> constrained decoder (grammar/schema) -> parser -> Pydantic validation -> tool executor
              ^                                               |
              +------------- repair prompt (bounded) ---------+
```

## Algorithm breakdown
- **Constrained decoding** masks tokens that would leave the grammar. It guarantees syntax, not truth.
- **JSON Schema 2020-12** is the wire contract (`schemas/refund_tool.schema.json`). `additionalProperties: false` rejects invented arguments.
- **Pydantic v2** adds cross-field rules a schema expresses poorly.
- **Repair loop:** feed back only the error list, at most N attempts.
- `grammar_fsm.py` shows the masking idea on a tiny finite-state grammar.

## Illustrative enterprise & FDE scenarios
- **Refund automation:** the model proposes; the validator enforces currency, positive amount and approval threshold before any API call.
- **FDE intake:** turning free-text tickets into typed records exposes missing source fields early.

## Trade-offs
| Method | Syntax guarantee | Latency | Notes |
|---|---|---|---|
| Prompt only | none | lowest | brittle |
| Validate + retry | after retries | +1 call per failure | portable |
| Constrained decoding | yes | small mask overhead | needs engine support; over-tight grammars hurt reasoning |

## Failure modes and mitigations
- Valid but wrong values: add business rules and authorisation outside the model.
- Truncated JSON: check the stop reason and raise the output limit.
- Retry storms: cap attempts and route to a human queue.
- Injection through arguments: never build SQL or shell strings from them.

## Run
`python structured_tools.py` and `python grammar_fsm.py`

<!-- Revision 1 | 2026-09-02 | feat(day-02): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-02 | feat(day-02): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-02 | docs(day-02): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-02 | refactor(day-02): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-02 | chore(day-02): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-02 | feat(day-02): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-02 | feat(day-02): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-02 | docs(day-02): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-02 | refactor(day-02): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 1 | 2026-09-02 | feat(day-02): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-02 | feat(day-02): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-02 | docs(day-02): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-02 | refactor(day-02): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-02 | chore(day-02): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-02 | feat(day-02): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-02 | feat(day-02): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-02 | docs(day-02): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-02 | refactor(day-02): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 1 | 2026-09-02 | feat(day-02): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-02 | feat(day-02): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-02 | docs(day-02): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-02 | refactor(day-02): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-02 | chore(day-02): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-02 | feat(day-02): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-02 | feat(day-02): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-02 | docs(day-02): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-02 | refactor(day-02): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-02 | chore(day-02): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-02 | feat(day-02): implement core architecture and module scaffolding (iteration 11) -->

<!-- Revision 12 | 2026-09-02 | feat(day-02): add production pipeline logic and schema validation (iteration 12) -->

<!-- Revision 13 | 2026-09-02 | docs(day-02): document system design, trade-offs, and use cases (iteration 13) -->

<!-- Revision 14 | 2026-09-02 | refactor(day-02): optimize error handling and configuration defaults (iteration 14) -->
