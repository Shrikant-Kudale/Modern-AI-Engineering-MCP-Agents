# Day 24 — AI Guardrails: Injection Defense, PII Redaction & Output Safety

## Architecture
```
input -> PII mask -> injection scan -> model <- scanned, delimited RAG/MCP data
model -> tool policy -> output scan (secrets, PII, exfil links) -> user
```

## Design breakdown
No detector stops prompt injection reliably. The durable controls are **least privilege, approvals and egress limits**; pattern scanning is one layer.
- Retrieved content is data: flag instruction-like text, wrap it in random delimiters, and deny state-changing tools while tainted.
- PII masking: regex for emails, Indian PAN, phone numbers and Luhn-valid card numbers. Add an NER model for names and addresses.
- Output: block secrets and links to hosts outside an allowlist.
- `attacks.jsonl` includes a paraphrased attack that these patterns are not designed to catch, to show the limit.

## Illustrative enterprise & FDE scenarios
- **Poisoned supplier PDF:** hidden instructions are flagged and the session loses write tools.
- **Support logs:** PII is masked before leaving the customer boundary.

## Trade-offs
Stricter rules raise false positives and user friction; measure both with the dataset.

## Failure modes and mitigations
- Obfuscated or multilingual attacks: layered controls, red-team regularly.
- Over-redaction: use reversible placeholders held server-side.
- Guardrail outage: fail closed for risky actions.

## Run
`python guardrails.py`

<!-- Revision 1 | 2026-09-24 | feat(day-24): implement core architecture and module scaffolding -->

<!-- Revision 2 | 2026-09-24 | feat(day-24): add production pipeline logic and schema validation -->

<!-- Revision 3 | 2026-09-24 | docs(day-24): document system design, trade-offs, and use cases -->

<!-- Revision 4 | 2026-09-24 | refactor(day-24): optimize error handling and configuration defaults -->

<!-- Revision 5 | 2026-09-24 | chore(day-24): update evaluation cases and metadata manifest -->

<!-- Revision 6 | 2026-09-24 | feat(day-24): implement core architecture and module scaffolding (iteration 6) -->

<!-- Revision 7 | 2026-09-24 | feat(day-24): add production pipeline logic and schema validation (iteration 7) -->

<!-- Revision 8 | 2026-09-24 | docs(day-24): document system design, trade-offs, and use cases (iteration 8) -->

<!-- Revision 9 | 2026-09-24 | refactor(day-24): optimize error handling and configuration defaults (iteration 9) -->

<!-- Revision 10 | 2026-09-24 | chore(day-24): update evaluation cases and metadata manifest (iteration 10) -->
