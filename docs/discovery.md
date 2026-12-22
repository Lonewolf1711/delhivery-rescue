# Discovery note

## Users
NDR desk (Fatima's team), ops head (Ritu), TMS engineer (Karan), end customers (English, Hinglish, Hindi, Tamil).

## Today
About 18% of COD shipments fail first attempt. A 40-person desk calls from a spreadsheet and reaches about 35%, often after the parcel is already marked for return. Each RTO costs ₹150–200.

## Success metrics (4 weeks, pilot brands)
| Metric | Now | Target |
|---|---|---|
| RTO rate | 31% | below 24% |
| Re-attempt success | not given | above 70% |
| Median time to resolve | not given | under 2 h |
| First contact after NDR | not given | within 30 min |
| Cost per rescue | not given | ₹10 or less |

## In scope
Chat outreach, re-attempt, address correction with pincode check, prepaid switch, RTO, opt-out, one reminder, human takeover, console.

## Out of scope
Real WhatsApp, voice, discounts or refunds, per-brand configuration.

## Decisions
- Code decides, the LLM only classifies unclear messages. Replies are fixed templates, so no false promises.
- Every write needs customer confirmation (STOP excepted).
- One idempotency key per decision, reused on retries.
- Poll as well as accept webhooks, because webhooks drop events.

## Risks
- Rule-based understanding misses unfamiliar phrasing.
- 30 requests/minute cannot clear a large backlog within 30 minutes.
- Name-based masking cannot catch every piece of PII in free text.
- Undocumented TMS response shapes.
- Templates in Hindi and Tamil need a native speaker's review.

## Week 1 measures
Reply rate, share handed to humans, wrong-outcome rate (sampled by the desk), duplicate re-attempts (must be zero), opt-outs, RTO rate against a control group.