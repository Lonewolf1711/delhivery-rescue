"""State machine: understand, propose, confirm, write. Code decides; the LLM never does."""
import datetime as dt, hashlib, time
from .replies import R, opener
from .tms import TMSError, TMSUnavailable
from .understand import understand, address, language

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))

def log(c, kind, text=""):
    c["timeline"].append({"at": time.time(), "kind": kind, "text": text})

def say(c, key, **kw):
    text = R[c["lang"]][key].format(**{"name": c["name"], "brand": c["brand"], **kw})
    log(c, "agent", text)
    return text

def new(cid, ndr):
    cu = ndr.get("customer", {})
    lang = cu.get("preferred_language")
    c = {"id": cid, "awb": ndr["awb"], "ndr_id": ndr.get("ndr_id", ""), "brand": ndr.get("brand", ""),
         "reason": ndr.get("reason_code", ""), "city": ndr.get("address", {}).get("city", ""),
         "name": (cu.get("name") or "").split(" ")[0], "lang": lang if lang in R else "en",
         "phone": hashlib.sha256(str(cu.get("phone")).encode()).hexdigest(),
         "status": "open", "outcome": None, "pending": None, "day": None, "slot": None, "seq": 0,
         "tokens": 0, "reminded": False, "created": time.time(), "updated": time.time(), "timeline": []}
    text = opener(c["lang"], c["reason"]).format(name=c["name"], brand=c["brand"])
    log(c, "agent", text)
    return c

def propose(c, action, what, **data):
    c["seq"] += 1
    c["pending"] = {"action": action, "what": what, **data}
    return say(c, "confirm", what=what)

async def write(c, tms, action, d, op):
    a = c["awb"]
    if action == "reattempt": await tms.reattempt(a, d["date"], d["slot"], "Customer confirmed on chat", op)
    elif action == "address_update": await tms.update_address(a, d["line1"], d["landmark"], c["city"], d["pincode"], op)
    elif action == "prepaid": await tms.switch_to_prepaid(a, op)
    elif action == "rto": await tms.mark_rto(a, "Customer refused on chat", op)
    elif action == "opt_out": await tms.opt_out(a, op)

async def finish(c, tms, action, d, ok_reply, **kw):
    try:
        await write(c, tms, action, d, f"{c['id']}:{c['seq']}")
    except (TMSError, TMSUnavailable) as e:
        c["status"] = "needs_human"
        log(c, "error", f"{action}: {type(e).__name__}")
        return say(c, "failed")
    c.update(status="resolved", outcome=action, pending=None, resolved=time.time())
    log(c, "tms_write", action)
    return say(c, ok_reply, **kw)

async def handle(c, text, tms):
    c["updated"] = time.time()
    log(c, "customer", text)
    r, tokens = await understand(text, (c["name"],))
    c["tokens"] += tokens
    intent = r["intent"]
    detected = language(text)
    if detected != "en" or intent not in ("yes", "no", "stop"): c["lang"] = detected
    if c["status"] == "opted_out": return []
    if intent == "stop":
        c["seq"] += 1
        reply = await finish(c, tms, "opt_out", {}, "stop")
        if c["outcome"] != "opt_out": reply = say(c, "stop")  # honour it even if the TMS is down
        c["status"] = "opted_out"
        return [reply]
    if c["status"] in ("needs_human", "human"): return []  # a person owns it now
    p = c["pending"]
    if intent == "yes" and p:
        return [await finish(c, tms, p["action"], p, "done", what=p["what"])]
    if intent == "no" and not p and c["reason"] == "CUSTOMER_REFUSED":
        return [propose(c, "rto", "return to seller / RTO")]
    if intent == "no":
        c["pending"] = None
        return [say(c, "ask_slot")]
    if intent == "abuse":
        c.update(status="closed", pending=None)
        return [say(c, "closed")]
    if intent == "promise": return [say(c, "no_promise")]
    if intent == "offtopic": return [say(c, "redirect")]
    if intent == "refuse": return [propose(c, "rto", "return to seller / RTO")]
    if intent == "prepaid": return [propose(c, "prepaid", "pay online (prepaid)")]
    if intent == "address" or (c["reason"] == "ADDRESS_ISSUE" and intent == "unknown" and "," in text):
        a = address(text)
        if d := c.get("draft"):  # customer is sending only the missing piece
            a = {k: (a[k] if k == "pincode" or "," in a["line1"] else d[k]) or d[k] for k in a}
        c["draft"] = a
        if not (a["pincode"] and a["line1"]): return [say(c, "ask_address")]
        try:
            res = await tms.check_pincode(a["pincode"])
            ok = res.get("serviceable", True)
        except TMSError:
            ok = False
        except TMSUnavailable:
            ok = True  # the address write itself still rejects bad pincodes
        if not ok: return [say(c, "bad_pin")]
        what = ", ".join(filter(None, [a["line1"], a["landmark"], a["pincode"]]))
        return [propose(c, "address_update", what, **a)]
    if intent == "slot":
        if r.get("day") is not None: c["day"] = r["day"]
        if r.get("slot"): c["slot"] = r["slot"]
        c["pending"] = None
        if c["day"] is None or not c["slot"]: return [say(c, "ask_slot")]
        date = dt.datetime.now(IST).date() + dt.timedelta(days=c["day"])
        if not 0 <= c["day"] <= 3 or date.weekday() == 6:
            c["day"] = None
            return [say(c, "bad_date")]
        return [propose(c, "reattempt", f"{date:%d %b}, {c['slot']}", date=date.isoformat(), slot=c["slot"])]
    return [say(c, "ask_address" if c["reason"] == "ADDRESS_ISSUE" else "ask_slot")]