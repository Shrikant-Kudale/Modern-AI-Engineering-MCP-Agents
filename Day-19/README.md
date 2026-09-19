# Day 19 — Multi-Agent Orchestration: Supervisor, Swarm, Hierarchical & Debate

| Topology | Control | Best for |
|---|---|---|
| Supervisor | one router delegates | clear specialisms |
| Swarm | agents hand off to peers | fluid conversations |
| Hierarchical | supervisors of supervisors | large domains |
| Debate | proposals judged | contested answers |

## Algorithm breakdown
Every topology runs inside a `Budget` (turns) and a loop detector that fingerprints `(agent, state)`. Agents are functions returning an output and an optional handoff. A hierarchical team is a supervisor wrapped as an agent with `as_agent`.

## Illustrative enterprise & FDE scenarios
- **Incident response:** researcher gathers evidence, coder proposes a fix, reviewer approves.
- **Underwriting second opinion:** independent proposals, then a judge.

## Trade-offs
Multi-agent systems multiply tokens and latency. Use them when specialisation or independent checking measurably beats a single agent.

## Failure modes and mitigations
- Ping-pong handoffs: loop detection and budgets.
- Context bloat: pass summaries, not transcripts.
- Correlated errors in debate: vary models or evidence.
- Unclear ownership: one component produces the final answer.

## Run
`python orchestrator.py`

<!-- Revision 1 | 2026-09-19 | feat(day-19): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-19 | feat(day-19): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-19 | docs(day-19): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-19 | refactor(day-19): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-19 | chore(day-19): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-19 | feat(day-19): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-19 | feat(day-19): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-19 | docs(day-19): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-19 | refactor(day-19): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-19 | chore(day-19): update evaluation cases and metadata manifest (iteration 10) -->

<!-- Revision 11 | 2026-09-19 | feat(day-19): implement core architecture and module scaffolding (iteration 11) -->

<!-- Revision 12 | 2026-09-19 | feat(day-19): add production pipeline logic and schema validation (iteration 12) -->
