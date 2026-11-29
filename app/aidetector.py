"""AI Content Detector (RapidAPI, host `ai-content-detector-ai-gpt.p.rapidapi.com`).

One REST endpoint, discovered through the provider's MCP tool list:

    POST https://<host>/api/detectText/    {"text": "..."}
    headers: X-RapidAPI-Key, X-RapidAPI-Host

It answers `{"aiWords", "fakePercentage", "isHuman", "otherFeedback", "sentences", "status",
"textWords"}`. `fakePercentage` is the share of the text judged to be written by ChatGPT,
GPT-4 or Gemini. `normalise()` turns that into a stable shape with a plain verdict.

Set `AIDETECTOR_API_KEY` (comma / space / newline separated keys are rotated). Optional:
`AIDETECTOR_HOST`, `AIDETECTOR_CACHE_MINUTES` (default 60), `AIDETECTOR_TIMEOUT`.
"""
import hashlib
import os

import httpx
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from .cache import TTLCache
from .http import client
from .keypool import KeyPool, load_keys

HOST = os.getenv("AIDETECTOR_HOST", "ai-content-detector-ai-gpt.p.rapidapi.com").strip()
URL = f"https://{HOST}/api/detectText/"
POOL = KeyPool(load_keys("AIDETECTOR_API_KEY", "AIDETECTOR_KEYS_FILE") or load_keys("RAPIDAPI_KEY", "RAPIDAPI_KEYS_FILE"))
CACHE_MINUTES = int(os.getenv("AIDETECTOR_CACHE_MINUTES", "60"))
TIMEOUT = float(os.getenv("AIDETECTOR_TIMEOUT", "40"))
MAX_CHARS = 20000

router = APIRouter(prefix="/v1/aidetect", tags=["aidetect"])
_cache = TTLCache(maxsize=512, ttl=CACHE_MINUTES * 60)


class DetectReq(BaseModel):
    text: str = Field(..., min_length=1, max_length=MAX_CHARS)


def enabled() -> bool:
    return POOL.enabled()


def verdict(ai_percent: float) -> str:
    if ai_percent >= 80:
        return "likely AI"
    if ai_percent >= 40:
        return "mixed"
    return "likely human"


def normalise(data: dict, text: str) -> dict:
    """Flatten the provider answer to `{ai_percent, human_percent, verdict, ...}`."""
    try:
        ai = round(float(data.get("fakePercentage") or 0), 2)
    except (TypeError, ValueError):
        ai = 0.0
    ai = max(0.0, min(100.0, ai))
    sentences = [s for s in (data.get("sentences") or []) if isinstance(s, str)]
    words = data.get("textWords")
    return {"ai_percent": ai, "human_percent": round(100 - ai, 2), "verdict": verdict(ai),
            "words": words if isinstance(words, int) else len(text.split()),
            "ai_words": data.get("aiWords") if isinstance(data.get("aiWords"), int) else None,
            "sentences": sentences, "note": data.get("otherFeedback") or None, "raw": data}


def _headers() -> dict:
    keys = POOL.ordered(1)
    if not keys:
        raise HTTPException(503, "AI detector is not configured (AIDETECTOR_API_KEY)")
    return {"X-RapidAPI-Key": keys[0], "X-RapidAPI-Host": HOST,
            "Content-Type": "application/json", "Accept": "application/json"}


async def detect(text: str) -> dict:
    text = (text or "").strip()
    if not text:
        raise HTTPException(400, "text is required")
    ck = hashlib.sha256(text.encode()).hexdigest()
    hit = _cache.get(ck)
    if hit is not None:
        return {**hit, "cached": True}
    hdrs = _headers()
    try:
        r = await client().post(URL, json={"text": text}, headers=hdrs, timeout=TIMEOUT)
    except httpx.HTTPError as e:
        raise HTTPException(504, f"AI detector unreachable ({type(e).__name__})") from None
    if r.status_code == 429:
        POOL.mark_cool(hdrs["X-RapidAPI-Key"], 120, "rate limited")
        raise HTTPException(429, "AI detector rate limit reached, try again in a moment")
    if r.status_code in (401, 403):
        POOL.mark_cool(hdrs["X-RapidAPI-Key"], 3600, f"key rejected ({r.status_code})")
        raise HTTPException(502, "AI detector rejected the key (401/403): check AIDETECTOR_API_KEY")
    if r.status_code >= 400:
        raise HTTPException(502, f"AI detector HTTP {r.status_code}: {r.text[:200]}")
    try:
        data = r.json()
    except ValueError:
        raise HTTPException(502, f"AI detector sent non-JSON: {r.text[:200]}") from None
    if not isinstance(data, dict) or data.get("status") is False:
        raise HTTPException(502, f"AI detector could not score the text: {str(data)[:200]}")
    out = normalise(data, text)
    _cache.set(ck, out)
    return {**out, "cached": False}


# ------------------------------------------------------------------ routes
@router.get("/status")
async def status():
    """Is the detector configured, and what does the key pool look like? Never reveals a key."""
    return {"configured": POOL.configured(), "enabled": enabled(), "host": HOST,
            "max_chars": MAX_CHARS, "cache_minutes": CACHE_MINUTES, **POOL.status()}


@router.post("/text")
async def detect_text(req: DetectReq) -> dict:
    """How much of this text reads as written by ChatGPT, GPT-4 or Gemini."""
    return await detect(req.text)
