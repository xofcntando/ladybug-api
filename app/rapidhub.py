"""Shared caller for single-purpose RapidAPI services (robomatic, soundcloud, applemusic, splitbeat).

One `Hub` = one RapidAPI host + one key pool (`<PREFIX>_API_KEY`, falling back to `RAPIDAPI_KEY`).
`call()` sends the request with `X-RapidAPI-Key` / `X-RapidAPI-Host`, rotates / cools keys on 401/403/429
and turns every failure into an HTTPException with a short, key-free message.
"""
import os

import httpx
from fastapi import HTTPException

from .http import client
from .keypool import KeyPool, load_keys


class Hub:
    def __init__(self, label: str, prefix: str, default_host: str, timeout: float = 60):
        self.label = label
        self.prefix = prefix
        self.host = os.getenv(f"{prefix}_HOST", default_host).strip()
        self.base = f"https://{self.host}"
        self.timeout = float(os.getenv(f"{prefix}_TIMEOUT", str(timeout)))
        self.pool = KeyPool(load_keys(f"{prefix}_API_KEY", f"{prefix}_KEYS_FILE") or load_keys("RAPIDAPI_KEY", "RAPIDAPI_KEYS_FILE"))

    def status(self, **extra) -> dict:
        return {"configured": self.pool.configured(), "enabled": self.pool.enabled(), "host": self.host, **extra, **self.pool.status()}

    async def call(self, method: str, path: str, *, params=None, data=None, files=None, json=None, raw: bool = False):
        """JSON by default. With `raw=True` a successful answer is returned as `(bytes, content_type)` (images, PDFs)."""
        keys = self.pool.ordered(1)
        if not keys:
            raise HTTPException(503, f"{self.label} is not configured ({self.prefix}_API_KEY)")
        hdrs = {"X-RapidAPI-Key": keys[0], "X-RapidAPI-Host": self.host, "Accept": "application/json"}
        try:
            r = await client().request(method, self.base + path, params=params, data=data, files=files, json=json,
                                       headers=hdrs, timeout=self.timeout)
        except httpx.HTTPError as e:
            raise HTTPException(504, f"{self.label} unreachable ({type(e).__name__})") from None
        if r.status_code == 429:
            self.pool.mark_cool(keys[0], 120, "rate limited")
            raise HTTPException(429, f"{self.label} rate limit reached, try again in a moment")
        if r.status_code in (401, 403):
            self.pool.mark_cool(keys[0], 3600, f"key rejected ({r.status_code})")
            raise HTTPException(502, f"{self.label} rejected the key ({r.status_code}): check {self.prefix}_API_KEY and the RapidAPI subscription")
        ctype = r.headers.get("content-type", "").split(";")[0].strip().lower()
        if raw and r.status_code < 400 and ctype and ctype != "application/json":
            return r.content, ctype
        try:
            body = r.json()
        except ValueError:
            if not raw and r.status_code < 400 and ctype.startswith("text/"):
                return {"text": r.text}
            raise HTTPException(502, f"{self.label} sent non-JSON (HTTP {r.status_code})") from None
        msg = None
        if isinstance(body, dict):
            if body.get("success") is False or body.get("status") is False or body.get("err") or body.get("error"):
                msg = body.get("message") or body.get("err") or body.get("error") or body.get("errorId") or "failed"
            elif "message" in body and len(body) == 1:  # RapidAPI gateway errors: {"message": "..."}
                msg = body["message"]
        if msg or r.status_code >= 400:
            msg = str(msg or f"HTTP {r.status_code}")[:200]
            low = msg.lower()
            if "api key" in low or "subscribed" in low:
                self.pool.mark_cool(keys[0], 3600, msg[:120])
                raise HTTPException(502, f"{self.label}: {msg}")
            raise HTTPException(400 if r.status_code < 500 and r.status_code >= 400 else 502, f"{self.label}: {msg}")
        return body
