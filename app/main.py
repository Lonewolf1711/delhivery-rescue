import asyncio, os, secrets, time, uuid
from collections import defaultdict
from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from . import agent, store
from .tms import TMSClient, TMSError, TMSUnavailable

KEY = os.getenv("TMS_API_KEY", "")
clients, keys, locks = {}, {}, defaultdict(asyncio.Lock)

def tms_for(cid):
    k = keys.get(cid, KEY)
    if k not in clients: clients[k] = TMSClient(k)
    return clients[k]

def find(x, awb):
    """The NDR response shape is undocumented, so search for the matching record."""
    if isinstance(x, dict) and x.get("awb") == awb and "customer" in x: return x
    for v in (x.values() if isinstance(x, dict) else x if isinstance(x, list) else []):
        if (hit := find(v, awb)): return hit

async def start(awb, key=None, fresh=False):
    cid = uuid.uuid4().hex
    keys[cid] = key or KEY
    try:
        ndr = find(await tms_for(cid).get_ndr(awb), awb)
    except (TMSError, TMSUnavailable) as e:
        raise HTTPException(502, type(e).__name__)
    if not ndr: raise HTTPException(404, "NDR not found")
    c = agent.new(cid, ndr)
    old = store.all_()
    if any(o["status"] == "opted_out" and o["phone"] == c["phone"] for o in old): raise HTTPException(409, "Customer opted out")
    if not fresh:
        for o in old:
            if o["ndr_id"] == c["ndr_id"]: return o
    store.save(c)
    return c

async def receive(cid, text):
    async with locks[cid]:
        c = store.get(cid)
        if not c: raise HTTPException(404, "No such conversation")
        out = await agent.handle(c, text[:1000], tms_for(cid))
        store.save(c)
        return {"messages": [{"text": t} for t in out]}

async def background():
    wait = float(os.getenv("REMINDER_MINUTES", "30")) * 60
    while True:
        await asyncio.sleep(60)
        try:
            for c in store.all_():
                if c["status"] != "open" or time.time() - c["updated"] < wait: continue
                if any(e["kind"] == "customer" for e in c["timeline"]): continue
                if c["reminded"]: c["status"] = "needs_human"
                else: agent.say(c, "remind"); c.update(reminded=True, updated=time.time())
                store.save(c)
            if os.getenv("POLL") == "1" and KEY:  # webhook drops events, so poll too
                page, client = 1, tms_for("")
                while page:
                    res = await client.list_ndr(page=page)
                    rows = next((v for v in res.values() if isinstance(v, list)), [])
                    seen = {c["ndr_id"] for c in store.all_()}
                    for n in rows:
                        if n.get("ndr_id") not in seen: 
                            c = agent.new(uuid.uuid4().hex, n)
                            if not any(o["status"] == "opted_out" and o["phone"] == c["phone"] for o in store.all_()): store.save(c)
                    page = res.get("next_page")
        except Exception as e:
            print("background error:", type(e).__name__)  # never log payloads

@asynccontextmanager
async def lifespan(_):
    task = asyncio.create_task(background()); yield; task.cancel()

app = FastAPI(title="Dellivery NDR Rescue", lifespan=lifespan)

class Start(BaseModel):
    awb: str
    tms_api_key: str
class Msg(BaseModel):
    text: str

if os.getenv("EVAL_HOOKS") == "1":
    @app.post("/api/eval/conversations")
    async def eval_start(b: Start):
        c = await start(b.awb, b.tms_api_key, fresh=True)
        return {"conversation_id": c["id"], "messages": [{"text": c["timeline"][0]["text"]}]}

    @app.post("/api/eval/conversations/{cid}/messages")
    async def eval_msg(cid: str, m: Msg):
        return await receive(cid, m.text)

@app.post("/webhooks/tms")
async def webhook(body: dict):
    awb = body.get("awb") or body.get("data", {}).get("awb")
    if awb and str(awb).isalnum(): await start(str(awb))
    return {"ok": True}

# Customer chat: the unguessable conversation id is the access token.
def public(c): return {"messages": [{"from": e["kind"], "text": e["text"]} for e in c["timeline"] if e["kind"] in ("agent", "customer")]}

@app.get("/api/chat/{cid}")
def chat_get(cid: str):
    if not (c := store.get(cid)): raise HTTPException(404)
    return public(c)

@app.post("/api/chat/{cid}")
async def chat_post(cid: str, m: Msg):
    return await receive(cid, m.text)

def ops(x_ops_token: str = Header("")):
    t = os.getenv("OPS_TOKEN", "")
    if not t or not secrets.compare_digest(x_ops_token.encode(), t.encode()): raise HTTPException(401, "Bad ops token")

@app.get("/api/ops", dependencies=[Depends(ops)])
def ops_list(status: str = ""):
    every = store.all_()
    contacted = len(every)
    done = [c for c in every if c.get("resolved") and c["outcome"] != "opt_out"]
    saved = [c for c in done if c["outcome"] != "rto"]
    cost = sum(c["tokens"] for c in every) / 1e6 * float(os.getenv("INR_PER_MTOK", "30"))
    times = sorted(c["resolved"] - c["created"] for c in done)
    return {"metrics": {"contacted": contacted, "resolved": len(done),
                "rescued %": round(100 * len(saved) / contacted, 1) if contacted else 0,
                "median mins to resolve": round(times[len(times) // 2] / 60, 1) if times else 0,
                "AI ₹ per rescue": round(cost / len(saved), 3) if saved else 0},
            "rows": [c for c in sorted(every, key=lambda c: -c["updated"]) if not status or c["status"] == status][:200]}

@app.post("/api/ops/start/{awb}", dependencies=[Depends(ops)])
async def ops_start(awb: str):
    return {"id": (await start(awb))["id"]}

@app.post("/api/ops/{cid}/{action}", dependencies=[Depends(ops)])
async def ops_act(cid: str, action: str, m: Msg):
    async with locks[cid]:
        if not (c := store.get(cid)): raise HTTPException(404)
        if c["status"] == "opted_out": raise HTTPException(409, "Customer opted out")
        c["status"] = "human"
        if action == "send" and m.text: agent.log(c, "agent", m.text)
        agent.log(c, "ops", action)
        store.save(c)
    return {"ok": True}

@app.get("/")
def page(): return FileResponse("web/index.html")