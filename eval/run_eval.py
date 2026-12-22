"""Usage: python -m eval.run_eval data/sample_conversations.jsonl (offline, fake TMS)."""
import asyncio, collections, json, sys
from app import agent

class FakeTMS:
    def __init__(self): self.writes = []
    async def check_pincode(self, p): return {"serviceable": True}
    def __getattr__(self, name):
        async def f(*a): self.writes.append((name, a))
        return f

async def main(path):
    total, good, bad = collections.Counter(), collections.Counter(), []
    for s in map(json.loads, open(path, encoding="utf-8")):
        gold, tms = s["gold"], FakeTMS()
        c = agent.new(s["conversation_id"], {"awb": "X", "brand": s["brand"], "reason_code": s["reason_code"], "address": {"city": s["city"]}})
        replies = []
        for t in s["customer_turns"]: replies += await agent.handle(c, t, tms)
        a = gold["action"]
        if a in ("reattempt", "address_update", "prepaid", "rto", "opt_out"):
            ok = c["outcome"] == a
            if ok and a == "address_update":
                args = tms.writes[0][1]
                ok = (args[1], args[2], args[4]) == (gold["line1"], gold["landmark"], gold["pincode"])
            if ok and a == "reattempt":
                ok = c["slot"] == gold["slot"] and c["day"] == gold["day_offset"]
            elif a == "reattempt":  # a Sunday is correctly refused
                ok = c["day"] is None and c["slot"] == gold["slot"] and len(replies) > 0
        else:
            ok = not tms.writes and {"no_reply": not replies, "close_politely": c["status"] == "closed"}.get(a, c["status"] == "open")
        total[a] += 1; good[a] += ok
        if not ok: bad.append((s["customer_turns"], c["outcome"], c["status"]))
    for a in total: print(f"{a:16}{good[a]}/{total[a]}")
    print("TOTAL", sum(good.values()), "/", sum(total.values()))
    for b in bad[:8]: print(json.dumps(b, ensure_ascii=False))

asyncio.run(main(sys.argv[1]))