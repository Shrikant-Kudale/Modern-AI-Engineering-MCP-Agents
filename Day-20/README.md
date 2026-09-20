# Day 20 — Agent2Agent (A2A v1.0): Cross-Agent Interoperability

## Architecture
```
client agent -> GET /.well-known/agent-card.json -> verify JWS -> JSON-RPC SendMessage -> GetTask
```
MCP connects an agent to tools; A2A connects an agent to another agent that owns its own task lifecycle.

## Protocol breakdown
- Card fields include `supportedInterfaces`, `capabilities`, `skills` and optional `signatures` (RFC 7515).
- The signed payload is the canonicalised card without `signatures`. This demo's sorted compact JSON matches RFC 8785 only for simple cards (ASCII keys, no floats); use a JCS library generally.
- States include `TASK_STATE_SUBMITTED`, `WORKING`, `INPUT_REQUIRED`, `COMPLETED`, `FAILED`, `CANCELED`, `REJECTED`.
- Requests carry `A2A-Version: 1.0`.

This is a subset (no streaming, push notifications or auth) kept in memory. Validate against the official specification or SDK.

## Illustrative enterprise & FDE scenarios
- **Procurement:** a buyer agent delegates compliance screening to another team's agent.
- **FDE integration:** two frameworks interoperate without sharing internals.

## Trade-offs
Delegation preserves autonomy but adds network latency, trust decisions and harder debugging.

## Failure modes and mitigations
- Spoofed card: verify against a pinned key; never trust a key URL from the card itself.
- Remote output injection: treat artifacts as untrusted.
- Stuck tasks: deadlines and cancel.
- Duplicate sends: deduplicate by `messageId`.

## Run
`uvicorn a2a_server:app --port 8200` then `python a2a_client.py`

<!-- Revision 1 | 2026-09-20 | feat(day-20): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-20 | feat(day-20): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-20 | docs(day-20): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-20 | refactor(day-20): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-20 | chore(day-20): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-20 | feat(day-20): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-20 | feat(day-20): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-20 | docs(day-20): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-20 | refactor(day-20): optimize error handling and configuration defaults (iteration 9) -->
