"""Rewind.ai (https://rewind.ai) - one OpenAI-compatible key for 650+ chat, image, audio, video and
embedding models, reached at `https://api.rewind.ai`.

Verified live against the real API:

    GET  /v1/models                  every model with type, access tier and token pricing
    POST /v1/chat/completions        OpenAI body in and out ({"model", "messages", ...})
    POST /v1/images/generations      {"model", "prompt"} -> {"data": [{"url": ...}]}
    POST /v1/tts                     {"model", "text", "voice"} -> {"audio_url": ...}

Our routes (`/v1/rewind`, owner-only, the key never leaves the server):

    GET  /status                     key pool, never a key
    GET  /models?type=&q=&free=      model list (cached 10 min); free=1 keeps the no-cost tier
    POST /chat                       form: prompt, system, model, temperature, max_tokens -> {model, text, usage}
    POST /completions                OpenAI body in, OpenAI body out (non-streaming)
    POST /image                      form: prompt, model -> {url}
    POST /tts                        form: text, voice, model -> {audio_url}

Set `REWIND_API_KEY` (an `sk-rewind-...` key; several, comma separated, are rotated). Optional:
`REWIND_BASE` (default https://api.rewind.ai), `REWIND_MODEL` (default chat model), `REWIND_TIMEOUT`.
"""
import os
from typing import Any

import httpx
from fastapi import APIRouter, Form, HTTPException

from .cache import TTLCache
from .http import client
from .keypool import KeyPool

BASE = os.getenv("REWIND_BASE", "https://api.rewind.ai").strip().rstrip("/")
POOL = KeyPool.from_env("REWIND_API_KEY", "REWIND_KEYS_FILE")
TIMEOUT = float(os.getenv("REWIND_TIMEOUT", "120"))
DEFAULT_MODEL = os.getenv("REWIND_MODEL", "deepseek/deepseek-v4-flash-0731").strip()
IMAGE_MODEL = "black-forest-labs/flux.2-klein-4b"
TTS_MODEL = "hexgrad/kokoro-82m"

router = APIRouter(prefix="/v1/rewind", tags=["rewind"])
_cache = TTLCache(maxsize=8, ttl=600)


def enabled() -> bool:
    return POOL.enabled()


async def _call(method: str, path: str, payload: dict | None = None) -> Any:
    keys = POOL.ordered(3)
    if not keys:
        raise HTTPException(503, "Rewind is not configured (set REWIND_API_KEY)")
    last: HTTPException | None = None
    for key in keys:
        try:
            r = await client().request(method, BASE + path, json=payload, timeout=TIMEOUT,
                                       headers={"Authorization": f"Bearer {key}", "Accept": "application/json"})
        except httpx.TimeoutException:
            raise HTTPException(504, f"Rewind timed out after {int(TIMEOUT)}s") from None
        except httpx.HTTPError as exc:
            raise HTTPException(502, f"Rewind unreachable ({type(exc).__name__})") from None
        if r.status_code in (401, 403):
            POOL.mark_dead(key, f"key rejected ({r.status_code})")
            last = HTTPException(502, "Rewind rejected the key: check REWIND_API_KEY")
            continue
        if r.status_code == 402:
            POOL.mark_cool(key, 900, "out of tokens")
            last = HTTPException(402, "Rewind token balance is empty: top up at rewind.ai or add another key")
            continue
        if r.status_code == 429:
            POOL.mark_cool(key, 60, "rate limited")
            last = HTTPException(429, "Rewind rate limit reached, try again shortly")
            continue
        try:
            data = r.json()
        except ValueError:
            raise HTTPException(502, f"Rewind returned a non-JSON answer (HTTP {r.status_code})") from None
        if r.status_code >= 400:
            err = data.get("error") if isinstance(data, dict) else None
            msg = (err.get("message") if isinstance(err, dict) else err) or str(data)[:200]
            code = err.get("code") if isinstance(err, dict) else ""
            raise HTTPException(429 if code == "UPSTREAM_RATE_LIMITED" else 502,
                                f"Rewind HTTP {r.status_code}: {msg}" + (f" ({code})" if code else ""))
        return data
    raise last or HTTPException(503, "Rewind is not configured (set REWIND_API_KEY)")


def _messages(prompt: str | None, messages: list[dict] | None, system: str | None) -> list[dict]:
    if messages:
        out = [m for m in messages if isinstance(m, dict) and m.get("content")]
    elif prompt and prompt.strip():
        out = [{"role": "user", "content": prompt.strip()}]
    else:
        raise HTTPException(400, "send either `prompt` or `messages`")
    if not out:
        raise HTTPException(400, "messages must contain at least one {role, content} pair")
    if system:
        out = [{"role": "system", "content": system}] + out
    return out


async def chat(prompt: str | None = None, messages: list[dict] | None = None, system: str | None = None,
               model: str | None = None, temperature: float | None = None, max_tokens: int | None = None,
               extra: dict | None = None) -> dict:
    payload: dict[str, Any] = {**(extra or {}), "model": model or DEFAULT_MODEL,
                               "messages": _messages(prompt, messages, system), "stream": False}
    if temperature is not None:
        payload["temperature"] = temperature
    if max_tokens is not None:
        payload["max_tokens"] = max_tokens
    return await _call("POST", "/v1/chat/completions", payload)


def _text(data: dict) -> str:
    try:
        return (data["choices"][0]["message"].get("content") or "").strip()
    except (KeyError, IndexError, TypeError, AttributeError):
        return ""


@router.get("/status")
async def status() -> dict:
    return {"configured": POOL.configured(), "enabled": POOL.enabled(), "base": BASE,
            "default_model": DEFAULT_MODEL, **POOL.status()}


@router.get("/models")
async def models(type: str | None = None, q: str | None = None, free: bool = False, limit: int = 200) -> dict:
    """Model catalog. `type`: chat | image | audio | video | embedding. `free=1`: only the no-cost tier."""
    data = _cache.get("models")
    if data is None:
        data = await _call("GET", "/v1/models")
        _cache.set("models", data)
    rows = data.get("models", []) if isinstance(data, dict) else []
    out = []
    for m in rows:
        if type and m.get("type") != type:
            continue
        if q and q.lower() not in f"{m.get('id', '')} {m.get('name', '')}".lower():
            continue
        if free and m.get("accessTier") == "PAID":
            continue
        out.append({"id": m.get("id"), "name": m.get("name"), "type": m.get("type"), "tier": m.get("accessTier"),
                    "context": (m.get("capabilities") or {}).get("contextLength"), "pricing": m.get("pricing")})
    return {"total": len(rows), "count": len(out[:limit]), "models": out[:limit]}


@router.post("/chat")
async def chat_route(prompt: str = Form(...), system: str | None = Form(None), model: str | None = Form(None),
                     temperature: float | None = Form(None), max_tokens: int | None = Form(None)) -> dict:
    data = await chat(prompt=prompt, system=system, model=model, temperature=temperature, max_tokens=max_tokens)
    text = _text(data)
    if not text:
        raise HTTPException(502, f"Rewind returned no text: {str(data)[:200]}")
    return {"model": data.get("model") or model or DEFAULT_MODEL, "text": text, "usage": data.get("usage")}


@router.post("/completions")
async def completions(body: dict) -> dict:
    """OpenAI-shaped body in, Rewind's OpenAI-shaped answer out. Streaming is not supported here."""
    extra = {k: v for k, v in body.items() if k not in ("model", "messages", "prompt", "system", "stream")}
    return await chat(prompt=body.get("prompt"), messages=body.get("messages"), system=body.get("system"),
                      model=body.get("model"), extra=extra)


@router.post("/image")
async def image(prompt: str = Form(...), model: str = Form(IMAGE_MODEL)) -> dict:
    if not prompt.strip():
        raise HTTPException(400, "prompt is required")
    data = await _call("POST", "/v1/images/generations", {"model": model or IMAGE_MODEL, "prompt": prompt.strip()})
    try:
        return {"model": model, "url": data["data"][0]["url"]}
    except (KeyError, IndexError, TypeError):
        raise HTTPException(502, f"Rewind returned no image: {str(data)[:200]}") from None


@router.post("/tts")
async def tts(text: str = Form(...), voice: str = Form("af_heart"), model: str = Form(TTS_MODEL)) -> dict:
    if not text.strip():
        raise HTTPException(400, "text is required")
    data = await _call("POST", "/v1/tts", {"model": model or TTS_MODEL, "text": text.strip(), "voice": voice})
    if not isinstance(data, dict) or not data.get("audio_url"):
        raise HTTPException(502, f"Rewind returned no audio: {str(data)[:200]}")
    return {"audio_url": data["audio_url"], "format": data.get("format"), "voice": data.get("voice", voice)}
