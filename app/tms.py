"""Client for the Dellivery TMS: rate limit, retries, pagination, idempotent writes."""
import asyncio
import hashlib
import json
import random
import time
from collections import defaultdict, deque

import httpx

BASE_URL = "https://d2fx6o52qv8n2b.cloudfront.net"


class TMSError(Exception):
    """The TMS rejected the request (4xx). Retrying will not help."""

    def __init__(self, status: int, body: str):
        super().__init__(f"TMS {status}: {body}")
        self.status = status


class TMSUnavailable(Exception):
    """All retries failed. A write MAY have succeeded, so verify before telling anyone."""


class RateLimiter:
    """Sliding window: at most `limit` calls in any `window` seconds."""

    def __init__(self, limit: int = 30, window: float = 60.0):
        self.limit, self.window = limit, window
        self.calls: deque[float] = deque()
        self.lock = asyncio.Lock()

    async def acquire(self) -> None:
        async with self.lock:
            while True:
                now = time.monotonic()
                while self.calls and now - self.calls[0] >= self.window:
                    self.calls.popleft()
                if len(self.calls) < self.limit:
                    self.calls.append(now)
                    return
                await asyncio.sleep(self.window - (now - self.calls[0]))


# The limit is per API key, so every client using a key shares one limiter.
_limiters: defaultdict[str, RateLimiter] = defaultdict(RateLimiter)


def idempotency_key(awb: str, action: str, body: dict, op_id: str) -> str:
    """Same intent gives the same key. `op_id` identifies one customer decision."""
    raw = json.dumps([awb, action, body, op_id], sort_keys=True)
    return hashlib.sha256(raw.encode()).hexdigest()


class TMSClient:
    def __init__(self, api_key: str, base_url: str = BASE_URL, max_attempts: int = 5):
        self.limiter = _limiters[api_key]
        self.max_attempts = max_attempts
        self.http = httpx.AsyncClient(
            base_url=base_url,
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=10.0,
        )

    async def close(self) -> None:
        await self.http.aclose()

    async def _request(self, method: str, path: str, **kwargs) -> dict:
        last = "no attempt made"
        for attempt in range(self.max_attempts):
            await self.limiter.acquire()
            delay = min(2 ** attempt, 8) * 0.5 + random.uniform(0, 0.3)
            try:
                res = await self.http.request(method, path, **kwargs)
            except httpx.TransportError as exc:  # timeout or lost response
                last = type(exc).__name__
            else:
                if res.status_code == 429:
                    delay = float(res.headers.get("Retry-After", delay))
                    last = "429"
                elif res.status_code >= 500:
                    last = str(res.status_code)
                elif res.status_code >= 400:
                    raise TMSError(res.status_code, res.text)
                else:
                    return res.json()
            if attempt < self.max_attempts - 1:
                await asyncio.sleep(delay)
        raise TMSUnavailable(f"{method} {path} failed: {last}")

    async def _write(self, awb: str, action: str, body: dict, op_id: str) -> dict:
        # One key for all retries, so a lost response cannot cause a second write.
        headers = {"Idempotency-Key": idempotency_key(awb, action, body, op_id)}
        return await self._request(
            "POST", f"/v1/shipments/{awb}/{action}", json=body, headers=headers
        )

    # Reads
    async def list_ndr(self, status: str = "open", page: int = 1) -> dict:
        params = {"status": status, "page": page, "per_page": 50}
        return await self._request("GET", "/v1/ndr", params=params)

    async def get_ndr(self, awb: str) -> dict:
        return await self._request("GET", "/v1/ndr", params={"awb": awb})

    async def get_shipment(self, awb: str) -> dict:
        return await self._request("GET", f"/v1/shipments/{awb}")

    async def check_pincode(self, pincode: str) -> dict:
        return await self._request("GET", f"/v1/pincodes/{pincode}")

    # Writes
    async def reattempt(self, awb, date, slot, note, op_id):
        body = {"date": date, "slot": slot, "note": note}
        return await self._write(awb, "reattempt", body, op_id)

    async def update_address(self, awb, line1, landmark, city, pincode, op_id):
        body = {"line1": line1, "landmark": landmark, "city": city, "pincode": pincode}
        return await self._write(awb, "address", body, op_id)

    async def switch_to_prepaid(self, awb, op_id):
        return await self._write(awb, "payment-mode", {"mode": "prepaid"}, op_id)

    async def mark_rto(self, awb, reason, op_id):
        return await self._write(awb, "rto", {"reason": reason}, op_id)

    async def opt_out(self, awb, op_id):
        return await self._write(awb, "opt-out", {}, op_id)