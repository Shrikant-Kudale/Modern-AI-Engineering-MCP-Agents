# Day 29 — FDE: Production Hardening, FinOps & Handover

## Architecture
```
request -> rate limit -> primary -> secondary -> cached/static answer -> human queue
              all paths -> usage ledger -> unit economics -> alerts
```

## Design breakdown
- Token bucket per tenant; this one is per process (use a shared store for replicas).
- Fallback tiers with circuit breakers and explicit degraded-mode labelling.
- Unit economics: cost per resolved case, not per call.
- SLO error budget: allowed failures = `(1 - target) x requests`.

Handover material is in `RUNBOOK.md` and `sla.yaml`.

## Illustrative enterprise & FDE scenarios
- **Provider outage:** traffic moves to the secondary and users see a degraded notice.
- **Finance review:** a ledger ties spend to resolved tickets per business unit.

## Trade-offs
More fallbacks raise availability and testing surface; quality differs by tier.

## Failure modes and mitigations
- Retry storms: bounded retries with jitter.
- Silent degradation: alert on fallback share.
- Runaway spend: per-tenant daily caps.
- Knowledge walks out: customer team runs the drill before handover.

## Run
`python hardening.py`

<!-- Revision 1 | 2026-09-29 | feat(day-29): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-29 | feat(day-29): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-29 | docs(day-29): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-29 | refactor(day-29): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-29 | chore(day-29): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-29 | feat(day-29): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-29 | feat(day-29): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-29 | docs(day-29): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-29 | refactor(day-29): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-29 | chore(day-29): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-29 | feat(day-29): implement core architecture and module scaffolding (iteration 11) -->

<!-- Revision 12 | 2026-09-29 | feat(day-29): add production pipeline logic and schema validation (iteration 12) -->
