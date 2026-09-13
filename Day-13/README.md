# Day 13 — MCP Multi Round-Trip Requests, Elicitation & Tasks

## MRTR flow
```
tools/call (id 1) -> resultType=input_required {inputRequests, requestState}
tools/call (id 2) + inputResponses + requestState -> resultType=complete
```
No open stream and no sticky session. `requestState` is returned by an untrusted client, so it is HMAC-signed and bound to caller, tool, arguments and expiry, and its nonce is single-use.

## Tasks extension (`io.modelcontextprotocol/tasks`)
```
tools/call -> resultType=task {taskId, status, ttlMs, pollIntervalMs}
tasks/get (poll) -> working | input_required | completed | failed | cancelled
tasks/update (answer input)    tasks/cancel (cooperative)
```
A task is persisted before the handle is returned. Clients must declare the extension. This demo covers working, completed, failed and cancelled; `tasks/update` rejects calls because its job never asks for input. Verify details against the extension specification.

## Illustrative enterprise & FDE scenarios
- **Bulk record purge:** an operator confirms in their own client before deletion.
- **Month-end export:** a long report returns a handle that survives reconnects.

## Trade-offs
Signed client-held state needs no server storage but has size limits; single-use nonces reintroduce a small shared store.

## Failure modes and mitigations
- Tampered or replayed state: verify MAC, expiry, binding and nonce.
- Guessable task IDs: random IDs plus owner checks.
- Worker crash: reclaim `working` tasks on start; make jobs idempotent.
- Multiple replicas: replace SQLite and the nonce set with shared storage and a lease.

## Run
`MRTR_SECRET=<32+ random chars> uvicorn tasks_server:app --port 8000` then `python mrtr_client.py`

<!-- Revision 1 | 2026-09-13 | feat(day-13): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-13 | feat(day-13): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-13 | docs(day-13): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-13 | refactor(day-13): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-13 | chore(day-13): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-13 | feat(day-13): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-13 | feat(day-13): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-13 | docs(day-13): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-13 | refactor(day-13): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-13 | chore(day-13): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-13 | feat(day-13): implement core architecture and module scaffolding (iteration 11) -->

<!-- Revision 12 | 2026-09-13 | feat(day-13): add production pipeline logic and schema validation (iteration 12) -->

<!-- Revision 1 | 2026-09-13 | feat(day-13): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-13 | feat(day-13): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-13 | docs(day-13): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-13 | refactor(day-13): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-13 | chore(day-13): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-13 | feat(day-13): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-13 | feat(day-13): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-13 | docs(day-13): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-13 | refactor(day-13): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-13 | chore(day-13): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-13 | feat(day-13): implement core architecture and module scaffolding (iteration 11) -->

<!-- Revision 12 | 2026-09-13 | feat(day-13): add production pipeline logic and schema validation (iteration 12) -->

<!-- Revision 1 | 2026-09-13 | feat(day-13): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-13 | feat(day-13): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-13 | docs(day-13): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-13 | refactor(day-13): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-13 | chore(day-13): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-13 | feat(day-13): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-13 | feat(day-13): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-13 | docs(day-13): document system design, trade-offs, and use cases (iteration 8) -->
