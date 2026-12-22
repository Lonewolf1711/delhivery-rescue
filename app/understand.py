"""Rules first (free, private, predictable). Optional LLM only when rules are unsure."""
import json, os, re
import httpx

def has(t, p): return re.search(p, t, re.I) is not None

def language(t):
    if has(t, r"[\u0b80-\u0bff]"): return "ta"
    if has(t, r"[\u0900-\u097f]"): return "hi"
    if has(t, r"\b(hai|nahi|karo|kal|parso|haan|mera|kya|bhej|ghar|doge|chahiye)\b"): return "hinglish"
    return "en"

ABUSE = r"worst|go to hell|bekaa?r|dimaag|bloody|scam|idiot|useless|stupid|fraud|pagal|bakwas|bekar|shut up|wasting|bother|harass|baar baar|बेकार|परेशान|पागल|பயனற்ற|தொல்லை"
PROMISE = r"discount|refund|cashback|free|छूट|रिफंड|தள்ளுபடி|பணத்தைத் திரும்ப"
REFUSE = r"never ordered|didn.?t order|not ordered|cancel|don.?t want|do not want|return it|order hi nahi|nahi chahiye|नहीं चाहिए|वापस|ऑर्डर नहीं|ஆர்டர் செய்யவில்லை|ரத்து|வேண்டாம்|திருப்பி"
PREPAID = r"online|upi|prepaid|pay now|payment link|ऑनलाइन|ஆன்லைன"
STOP = r"^\W*(stop|unsubscribe|opt ?out|band karo|बंद करो|நிறுத்து|stop bhejna band karo|stop (messaging|sending)( me)?)\W*$"
YES = r"^\W*(yes|yeah|ok(ay)?|sure|correct|confirm|haan?|ji|sahi|theek|हाँ|हां|जी|ठीक|सही|ஆம்|சரி)"
NO = r"^\W*(no\b|nahi|wrong|galat|नहीं|गलत|இல்லை|தவறு)"

def day_offset(t):
    if has(t, r"day after|parso|परसों|நாளை மறுநாள்|நாளன்னைக்கு"): return 2
    if has(t, r"tomorrow|\bkal\b|कल|நாளை"): return 1
    if has(t, r"today|\baaj\b|आज|இன்று"): return 0
    m = re.search(r"(\d+)\s*(days?|din|दिन|நாள்)", t, re.I)
    return int(m[1]) if m else None

def slot(t):
    for name, p in (("morning", r"morning|subah|सुबह|காலை"), ("afternoon", r"afternoon|noon|dopahar|दोपहर|மதியம்"),
                    ("evening", r"evening|shaam|sham\b|शाम|மாலை")):
        if has(t, p): return name

def address(t):
    pin = re.search(r"(?<!\d)\d{6}(?!\d)", t)
    body = re.sub(r"^.*?(wrong|incorrect|galat hai|गलत है|தவறு)\s*[.।,:!-]*\s*", "", t, flags=re.I)
    body = re.sub(r"^(it is|it's|correct address is|sahi address)\s*:?\s*", "", body, flags=re.I)
    body = re.sub(r"^[^,.:।]*(missing|गायब|இல்லை)[^,.:।]*[.:।]\s*", "", body, flags=re.I)
    body = re.sub(r"^\s*(full address|पूरा पता|முழு முகவரி)\s*:?\s*", "", body, flags=re.I)
    line, landmark = [], ""
    for part in (p.strip(" .।") for p in body.split(",")):
        if not part or has(part, r"\bpin\b|pin ?code|पिनकोड|பின்கோடு|\d{5,}|^(sorry|माफ़|மன்னிக்கவும்)"): continue
        if has(part, r"^(landmark|लैंडमार्क|அடையாளம்)\b"):
            landmark = re.sub(r"^\S+\s*:?\s*", "", part)
        elif has(part, r"\bnear\b|opposite|behind|ke paas|के पास|அருகில்"):
            landmark = re.sub(r"^(near|opposite|behind)\s+|\s*(ke paas|के पास|அருகில்)$", "", part, flags=re.I)
        else: line.append(part)
    return {"line1": ", ".join(line), "landmark": landmark, "pincode": pin[0] if pin else ""}

def rules(t):
    if has(t, STOP): return {"intent": "stop"}
    if has(t, PROMISE): return {"intent": "promise"}
    if has(t, REFUSE): return {"intent": "refuse"}
    if has(t, ABUSE): return {"intent": "abuse"}
    if has(t, PREPAID): return {"intent": "prepaid"}
    if has(t, r"(?<!\d)\d{6}(?!\d)"): return {"intent": "address"}
    d, s = day_offset(t), slot(t)
    if has(t, r"match|cricket|score|मैच|மேட்ச்"): return {"intent": "offtopic"}
    if d is not None or s: return {"intent": "slot", "day": d, "slot": s}
    if has(t, NO): return {"intent": "no"}
    if has(t, YES): return {"intent": "yes"}
    return {"intent": "unknown"}

def mask(t, secrets=()):
    for s in filter(None, secrets): t = re.sub(re.escape(s), "[PII]", t, flags=re.I)
    return re.sub(r"\S+@\S+|\d[\d\s-]{4,}\d", "[PII]", t)

async def understand(t, secrets=()):
    """Returns (result, llm_tokens). The LLM can only classify; it never writes replies."""
    r, key = rules(t), os.getenv("LLM_API_KEY")
    # Anything that looks like an address is never sent out.
    if r["intent"] != "unknown" or not key or has(t, r"flat|house|plot|road|street|nagar|colony|sector"):
        return r, 0
    prompt = ('Classify a delivery customer\'s message (English/Hindi/Hinglish/Tamil). Reply with JSON only: '
              '{"intent":"slot|prepaid|refuse|abuse|promise|offtopic|unknown","day":0-9 or null,'
              '"slot":"morning|afternoon|evening" or null}. day is days from today.')
    try:
        async with httpx.AsyncClient(timeout=8) as c:
            res = await c.post(os.getenv("LLM_URL", "https://api.openai.com/v1") + "/chat/completions",
                headers={"Authorization": f"Bearer {key}"},
                json={"model": os.getenv("LLM_MODEL", "gpt-4o-mini"), "messages": [
                    {"role": "system", "content": prompt}, {"role": "user", "content": mask(t, secrets)}]})
        data = res.json()
        out = json.loads(re.search(r"\{.*\}", data["choices"][0]["message"]["content"], re.S)[0])
        if out.get("intent") not in ("slot", "prepaid", "refuse", "abuse", "promise", "offtopic"): out = r
        if out.get("slot") not in ("morning", "afternoon", "evening", None): out["slot"] = None
        if not isinstance(out.get("day"), (int, type(None))): out["day"] = None
        return out, data.get("usage", {}).get("total_tokens", 0)
    except Exception:
        return r, 0