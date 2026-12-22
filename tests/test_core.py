import asyncio, httpx
from app import agent
from app.tms import TMSClient
from app.understand import mask, rules

def test_lost_response_reuses_key():
    seen = []
    def server(req):
        seen.append(req.headers["Idempotency-Key"])
        if len(seen) == 1: raise httpx.ReadTimeout("lost", request=req)
        return httpx.Response(200, json={})
    async def run():
        c = TMSClient("k1")
        c.http = httpx.AsyncClient(base_url="http://t", transport=httpx.MockTransport(server))
        await c.switch_to_prepaid("A1", "op1")
    asyncio.run(run())
    assert len(seen) == 2 and seen[0] == seen[1]

def test_safety():
    assert rules("STOP")["intent"] == "stop"
    assert rules("stop wasting my time, idiots")["intent"] == "abuse"
    assert rules("give me a discount")["intent"] == "promise"
    assert "9876543210" not in mask("call 9876543210 Kavya", ["Kavya"])

def test_no_write_without_confirmation():
    class Boom:
        def __getattr__(self, n): raise AssertionError("wrote early")
    c = agent.new("1", {"awb": "A"})
    asyncio.run(agent.handle(c, "tomorrow evening", Boom()))
    assert c["outcome"] is None