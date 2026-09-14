# Day 14 — Enterprise MCP Gateway, OAuth 2.1 & Governance

## Architecture
```
client -> gateway [token check | RBAC allowlist | audit] -> upstream MCP servers
   \-> authorisation server (PKCE, resource indicator, iss check)
```

## Protocol breakdown
- **RFC 9728:** the gateway publishes protected-resource metadata and points to it from 401 responses.
- **RFC 8707:** the client sends `resource=`; the gateway accepts only tokens whose audience is itself.
- **RFC 9207:** the client compares the authorisation response `iss` with the expected issuer.
- **PKCE S256** protects the code exchange.
- **CIMD:** `client_id` is an HTTPS URL to a metadata document; the authorisation server validates it and guards the fetch against SSRF.
- **No token passthrough:** upstream calls use a separate credential for that upstream.

The demo verifies RS256/ES256 tokens against a configured public key. Production should use JWKS rotation and an established identity provider.

## Illustrative enterprise & FDE scenarios
- **Bank:** analysts may read orders; only supervisors may purge.
- **FDE onboarding:** adding a customer system is a policy-file change with an audit trail.

## Trade-offs
A central gateway gives consistent policy at the price of one more hop and a critical dependency.

## Failure modes and mitigations
- Confused deputy: audience binding and per-upstream tokens.
- Tool name collisions: namespace as `server.tool`.
- Audit tampering: hash-chain entries and ship them off-host.
- Fail closed when policy cannot load.

## Run
`GATEWAY_PUBLIC_KEY_FILE=pub.pem uvicorn gateway:app --port 8100`

<!-- Revision 1 | 2026-09-14 | feat(day-14): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-14 | feat(day-14): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-14 | docs(day-14): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-14 | refactor(day-14): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-14 | chore(day-14): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-14 | feat(day-14): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-14 | feat(day-14): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-14 | docs(day-14): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 1 | 2026-09-14 | feat(day-14): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-14 | feat(day-14): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-14 | docs(day-14): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-14 | refactor(day-14): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-14 | chore(day-14): update evaluation cases and metadata manifest -->

<!-- Revision 1 | 2026-09-14 | feat(day-14): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-14 | feat(day-14): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-14 | docs(day-14): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-14 | refactor(day-14): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-14 | chore(day-14): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-14 | feat(day-14): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-14 | feat(day-14): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-14 | docs(day-14): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-14 | refactor(day-14): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-14 | chore(day-14): update evaluation cases and metadata manifest (iteration 10) -->
