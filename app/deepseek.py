"""DeepSeek V3 (RapidAPI "DeepSeek V3", host `deepseek-v31.p.rapidapi.com`).

One route, an OpenAI-compatible chat completion:

    POST https://<host>/    {"model": "...", "messages": [{"role": "user", "content": "..."}]}
    headers: X-RapidAPI-Key, X-RapidAPI-Host
    -> {"choices": [{"message": {"content": "..."}}], "model": "deepseek-v3.2", "usage": {...}}

Verified live: the `model` field is accepted but ignored (the answer always says `deepseek-v3.2`).
The BASIC plan is token-metered and tiny (1,000 tokens), so this is a backup model, not the
default: a spent quota answers 429 with RapidAPI's own message, which we pass on.

Our routes (`/v1/deepseek`): `POST /chat` (form: prompt, system, temperature, max_tokens),
`POST /completions` (OpenAI body in, OpenAI body out) and `GET /status`.

Set `DEEPSEEK_API_KEY` (comma / space / newline separated keys are rotated). Optional:
`DEEPSEEK_HOST`, `DEEPSEEK_TIMEOUT` (default 120s).
"""
import os
import uuid
from typing import Any

import httpx
from fastapi import APIRouter, Form, HTTPException

from .http import client
from .keypool import KeyPool

HOST = os.getenv("DEEPSEEK_HOST", "deepseek-v31.p.rapidapi.com").strip()
BASE = f"https://{HOST}/"
POOL = KeyPool.from_env("DEEPSEEK_API_KEY", "DEEPSEEK_KEYS_FILE")
TIMEOUT = float(os.getenv("DEEPSEEK_TIMEOUT", "120"))

router = APIRouter(prefix="/v1/deepseek", tags=["deepseek"])


def enabled() -> bool:
    return POOL.enabled()


def _flatten(content: Any) -> str:
    if isinstance(content, list):
        return "\n".join(p.get("text", "") for p in content if isinstance(p, dict) and p.get("type", "text") == "text").strip()
    return content if isinstance(content, str) else ("" if content is None else str(content))


def _messages(prompt: str | None, messages: list[dict] | None, system: str | None) -> list[dict]:
    if messages:
        out = [{"role": m.get("role", "user"), "content": _flatten(m.get("content"))}
               for m in messages if isinstance(m, dict)]
        out = [m for m in out if m["content"].strip()]
    elif prompt and prompt.strip():
        out = [{"role": "user", "content": prompt.strip()}]
    else:
        raise HTTPException(400, "send either `prompt` or `messages`")
    if not out:
        raise HTTPException(400, "messages must contain at least one {role, content} pair")
    if system:
        out.insert(0, {"role": "system", "content": system})
    return out


async def ask(prompt: str | None = None, messages: list[dict] | None = None, system: str | None = None,
              temperature: float | None = None, max_tokens: int | None = None, model: str = "deepseek-chat") -> dict:
    convo = _messages(prompt, messages, system)
    payload: dict[str, Any] = {"model": model or "deepseek-chat", "messages": convo}
    if temperature is not None:
        payload["temperature"] = temperature
    if max_tokens is not None:
        payload["max_tokens"] = max_tokens

    keys = POOL.ordered(3)
    if not keys:
        raise HTTPException(503, "DeepSeek is not configured (DEEPSEEK_API_KEY)")
    last: HTTPException | None = None
    for key in keys:
        hdrs = {"X-RapidAPI-Key": key, "X-RapidAPI-Host": HOST, "Content-Type": "application/json"}
        try:
            r = await client().post(BASE, json=payload, headers=hdrs, timeout=TIMEOUT)
        except httpx.TimeoutException:
            raise HTTPException(504, f"DeepSeek timed out after {int(TIMEOUT)}s") from None
        except httpx.HTTPError as exc:
            raise HTTPException(502, f"DeepSeek unreachable: {exc}") from None
        if r.status_code == 429:
            POOL.mark_cool(key, 1800, "quota or rate limit reached")
            last = HTTPException(429, "DeepSeek quota is used up: upgrade the RapidAPI plan or add another "
                                      "key to DEEPSEEK_API_KEY")
            continue
        if r.status_code in (401, 403):
            POOL.mark_cool(key, 3600, f"key rejected ({r.status_code})")
            last = HTTPException(502, "DeepSeek rejected the key (401/403): check DEEPSEEK_API_KEY "
                                      "and the RapidAPI subscription")
            continue
        try:
            data = r.json()
        except ValueError:
            raise HTTPException(502, f"DeepSeek sent non-JSON: {r.text[:200]}") from None
        if r.status_code >= 400:
            raise HTTPException(502, f"DeepSeek HTTP {r.status_code}: {str(data)[:200]}")
        try:
            text = (data["choices"][0]["message"]["content"] or "").strip()
        except (KeyError, IndexError, TypeError):
            text = ""
        if not text:
            raise HTTPException(502, f"DeepSeek returned no text: {str(data)[:200]}")
        return {"model": data.get("model") or model, "text": text, "usage": data.get("usage"), "raw": data}
    raise last or HTTPException(503, "DeepSeek is not configured (DEEPSEEK_API_KEY)")


@router.get("/status")
async def status() -> dict:
    return {"configured": POOL.configured(), "enabled": POOL.enabled(), "host": HOST, **POOL.status()}


@router.post("/chat")
async def chat(prompt: str = Form(...), system: str | None = Form(None), temperature: float | None = Form(None),
               max_tokens: int | None = Form(None)) -> dict:
    return await ask(prompt=prompt, system=system, temperature=temperature, max_tokens=max_tokens)


@router.post("/completions")
async def completions(body: dict) -> dict:
    """OpenAI-shaped body in, OpenAI-shaped body out."""
    out = await ask(prompt=body.get("prompt"), messages=body.get("messages"),
                    system=body.get("system") or body.get("system_prompt"), temperature=body.get("temperature"),
                    max_tokens=body.get("max_tokens"), model=body.get("model") or "deepseek-chat")
    return {"id": f"chatcmpl-lb-{uuid.uuid4().hex[:16]}", "object": "chat.completion", "model": out["model"],
            "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": out["text"]}}],
            "usage": out.get("usage")}
