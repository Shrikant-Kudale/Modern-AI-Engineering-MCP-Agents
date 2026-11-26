# Handover Runbook

## Ownership
Record the service owner, on-call rota, escalation contact and vendor support route before go-live.

## Incident steps
1. Check fallback share, error rate and latency dashboards.
2. If wrong answers or unsafe actions: disable write tools, keep read-only service.
3. If provider outage: confirm fallback tier is serving and post a degraded notice.
4. If spend spike: lower tenant caps and inspect loops by trace id.
5. Record timeline, impact and follow-ups within two working days.

## Change procedure
Run the Day 25 eval gate, deploy to a canary, compare for 24 hours, then roll out. Roll back by redeploying the previous prompt, model and index versions together.

## Handover acceptance
- [ ] Customer engineer deployed unaided
- [ ] Customer engineer performed a rollback drill
- [ ] Alerts reach the customer rota
- [ ] Secrets rotated and vendor access removed
