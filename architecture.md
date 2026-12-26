# Architecture

## Flow
```
TMS (webhook + polling) -> conversation agent -> web chat (customer)
                                |-> TMS write-back (idempotent)
                                |-> SQLite (conversations + timeline)
                                '-> ops console (list, takeover, metrics)
```

## Components
| File | Role |
|---|---|
| `app/main.py` | FastAPI: webhook, polling and reminder loop, customer chat, ops API, eval hooks |
| `app/agent.py` | State machine: understand, propose, confirm, write. Code decides every action |
| `app/understand.py` | Language and intent detection by rules; optional LLM fallback for unclear messages only |
| `app/replies.py` | Fixed replies per language and per failure reason |
| `app/tms.py` | TMS client: per-key rate limiter, backoff retries, pagination, idempotent writes |
| `app/store.py` | SQLite storage; the timeline of each shipment lives inside its conversation |
| `web/index.html` | Customer chat and ops console in one page |
| `eval/run_eval.py` | Scores the 300 sample conversations offline |

## Key decisions
1. **The LLM never writes replies or chooses actions.** Replies are templates, so the agent cannot promise a refund or discount. The LLM (if a key is set) only classifies an unclear message into a fixed list of intents.
2. **Confirm before every write.** The agent proposes the outcome, waits for YES, then writes. STOP is the exception and acts at once.
3. **Idempotency.** Each customer decision gets one key (conversation id plus decision number plus payload). All retries of that write reuse it, so a lost response cannot create a second re-attempt.
4. **Failure handling.** Retries with backoff on 5xx and timeouts, `Retry-After` on 429, one rate limiter shared per API key (30 per minute). If a write still fails, the conversation moves to `needs_human`.
5. **Polling plus webhook**, because the webhook drops events.

## Safety
- Names and numbers are masked before any LLM call; addresses are parsed locally and never sent to an LLM.
- Phone numbers are stored only as a hash. Logs contain no payloads.
- STOP calls the opt-out endpoint, and an opted-out customer is never messaged again.
- Reminder: one only, then the conversation goes to the ops desk.

## Known limits
- Rule-based understanding can miss unfamiliar phrasing. These messages go to `needs_human`.
- The rules were tuned on the 300 sample conversations.
- One instance only: rate limits and locks are in memory.
- Not built: voice calls, per-brand configuration, real WhatsApp.