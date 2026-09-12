# Day 12 — Building a Production-Style Python MCP Server

## Architecture
```
client -> FastAPI /mcp -> schema validation -> parameterised SQL (read-only connection) -> SQLite
```
Built on Day 11's `mcp_core.py`.

## Design breakdown
- **Tools** are narrow and intention-revealing (`get_order`, `search_orders`), never `run_sql`.
- **Schemas** (JSON Schema 2020-12) bound strings, enums and page sizes.
- **Resources:** `orders://{id}` returns one record with `ttlMs=15000`, `cacheScope=private`.
- **Cache hints:** `public` only for content identical for every caller.
- Reads use a read-only SQLite URI, so injection or bugs cannot write.

## Illustrative enterprise & FDE scenarios
- **Order-status assistant:** agents answer from live records without database credentials.
- **FDE week one:** read-only tools ship first; mutations wait for approvals (Day 13/18).

## Trade-offs
Longer TTLs reduce load but serve stale data. Rich tools reduce round trips but widen permissions.

## Failure modes and mitigations
- Unbounded results: cap `limit`.
- Cross-tenant leakage: derive tenant from the authenticated principal, not arguments (Day 14).
- Database locked: set a timeout and return a retryable tool error.
- This demo has no authentication: keep it on localhost.

## Run
`uvicorn server:app --port 8000` or `docker compose up --build`

<!-- Revision 1 | 2026-09-12 | feat(day-12): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-12 | feat(day-12): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-12 | docs(day-12): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-12 | refactor(day-12): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-12 | chore(day-12): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-12 | feat(day-12): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-12 | feat(day-12): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-12 | docs(day-12): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 1 | 2026-09-12 | feat(day-12): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-12 | feat(day-12): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-12 | docs(day-12): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-12 | refactor(day-12): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-12 | chore(day-12): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-12 | feat(day-12): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-12 | feat(day-12): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-12 | docs(day-12): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-12 | refactor(day-12): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 1 | 2026-09-12 | feat(day-12): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-12 | feat(day-12): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-12 | docs(day-12): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-12 | refactor(day-12): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-12 | chore(day-12): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-12 | feat(day-12): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-12 | feat(day-12): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-12 | docs(day-12): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-12 | refactor(day-12): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-12 | chore(day-12): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-12 | feat(day-12): implement core architecture and module scaffolding (iteration 11) -->
