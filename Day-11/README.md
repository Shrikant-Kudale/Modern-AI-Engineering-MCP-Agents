# Day 11 — Model Context Protocol (2026-07-28): Stateless Core & Primitives

## Architecture
```
host -> client --POST /mcp (self-describing JSON-RPC 2.0)--> any server replica
```
There is no initialize handshake or session. Each request carries protocol version and client capabilities in `params._meta`, so a round-robin load balancer works.

## Wire format
| Header | Mirrors | Required for |
|---|---|---|
| `MCP-Protocol-Version` | `_meta` protocol version | every POST |
| `Mcp-Method` | `method` | every request |
| `Mcp-Name` | `params.name` / `params.uri` | `tools/call`, `resources/read`, `prompts/get` |

| Condition | HTTP | JSON-RPC code |
|---|---|---|
| Header/body mismatch | 400 | -32020 |
| Unsupported version | 400 | -32022 |
| Unknown method | 404 | -32601 |
| Invalid Origin | 403 | — |

Servers implement `server/discover`. Discovery, list and resource-read results carry `ttlMs` and `cacheScope`. Primitives: **tools** (actions), **resources** (readable context), **prompts** (templates).

`mcp_core.py` is a compact educational subset reused on later days: no SSE streams, `subscriptions/listen`, pagination or `Mcp-Param-*` headers. Check the current specification and prefer an official SDK for production.

## Illustrative enterprise & FDE scenarios
- **Shared tool platform:** one inventory server serves several assistants.
- **FDE pilot:** a customer API is exposed once and reused by any MCP host.

## Trade-offs
Statelessness simplifies scaling but adds metadata to every request and moves cross-call state into explicit handles.

## Failure modes and mitigations
- Gateway routes on headers the server ignores: reject mismatches.
- DNS rebinding: validate `Origin`, bind to localhost in development.
- Stale tool lists: respect TTLs.

## Run
`uvicorn demo_server:app --port 8000` then `python mcp_client.py`

<!-- Revision 1 | 2026-09-11 | feat(day-11): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-11 | feat(day-11): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-11 | docs(day-11): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-11 | refactor(day-11): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-11 | chore(day-11): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-11 | feat(day-11): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-11 | feat(day-11): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-11 | docs(day-11): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-11 | refactor(day-11): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-11 | chore(day-11): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-11 | feat(day-11): implement core architecture and module scaffolding (iteration 11) -->

<!-- Revision 12 | 2026-09-11 | feat(day-11): add production pipeline logic and schema validation (iteration 12) -->

<!-- Revision 13 | 2026-09-11 | docs(day-11): document system design, trade-offs, and use cases (iteration 13) -->

<!-- Revision 1 | 2026-09-11 | feat(day-11): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-11 | feat(day-11): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-11 | docs(day-11): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-11 | refactor(day-11): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-11 | chore(day-11): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-11 | feat(day-11): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-11 | feat(day-11): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-11 | docs(day-11): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-11 | refactor(day-11): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-11 | chore(day-11): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-11 | feat(day-11): implement core architecture and module scaffolding (iteration 11) -->

<!-- Revision 12 | 2026-09-11 | feat(day-11): add production pipeline logic and schema validation (iteration 12) -->

<!-- Revision 1 | 2026-09-11 | feat(day-11): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-11 | feat(day-11): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-11 | docs(day-11): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-11 | refactor(day-11): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-11 | chore(day-11): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-11 | feat(day-11): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-11 | feat(day-11): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-11 | docs(day-11): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-11 | refactor(day-11): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-11 | chore(day-11): update evaluation cases and metadata manifest (iteration 10) -->
