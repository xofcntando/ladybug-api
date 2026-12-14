"""Ladybug AI - the Ladybug platform's own assistant, built in Zimbabwe by Ntandomods.

Ladybug AI is a branded product on top of a large multi-model gateway. Clients only ever see
Ladybug names: the model ids (`ladybug-ai`, `ladybug-ai-fast`, ...), the persona, the answers and the
media links (images and audio are fetched server-side and returned from this API, never from the
upstream host). The key never leaves the server.

OpenAI-compatible: point any OpenAI client at

    base_url = https://<this-api>/v1/ladybug-ai      api_key = <owner API key>      model = "ladybug-ai"

Routes (`/v1/ladybug-ai`, owner-only because every call spends the gateway's token balance):

    GET  /info                     who Ladybug AI is, models, tools and whether it is live
    GET  /models                   OpenAI-shaped list of the Ladybug AI models
    POST /chat/completions         OpenAI body in and out, `stream: true` supported
    POST /ask                      {message, history?, system?, model?} -> {reply, model, usage}
    POST /translate                {text, to, from?} -> {text}
    POST /summarize                {text, style?: bullets|short|detailed, language?} -> {summary}
    POST /code                     {task, language?, code?} -> {answer}
    POST /image                    form: prompt, model? -> PNG bytes (?format=json for base64)
    POST /speech                   form: text, voice? -> MP3 bytes (?format=json for base64)
    GET  /catalog                  the full upstream catalog (owner tool); any "vendor/model" id works as `model`
    GET  /status                   key pool state, never a key

Env: `REWIND_API_KEY` (or `LADYBUG_AI_API_KEY`), optional `LADYBUG_AI_BASE`, `LADYBUG_AI_TIMEOUT`, and
`LADYBUG_AI_MODEL_<SLOT>` (MAIN, FAST, PRO, VISION, CODE, IMAGE, VOICE) to swap the model behind an alias
without breaking a single client.
"""
import base64
import json
import os
import time
import uuid
from typing import Any
from urllib.parse import urlparse

import httpx
from fastapi import APIRouter, Form, HTTPException, Query
from fastapi.responses import Response, StreamingResponse
from pydantic import BaseModel, Field

from .cache import TTLCache
from .http import client
from .keypool import KeyPool

BASE = os.getenv("LADYBUG_AI_BASE", os.getenv("REWIND_BASE", "https://api.rewind.ai")).strip().rstrip("/")
POOL = KeyPool.from_env("LADYBUG_AI_API_KEY", "LADYBUG_AI_KEYS_FILE")
if not POOL.keys:
    POOL = KeyPool.from_env("REWIND_API_KEY", "REWIND_KEYS_FILE")
TIMEOUT = float(os.getenv("LADYBUG_AI_TIMEOUT", os.getenv("REWIND_TIMEOUT", "120")))


def _slot(name: str, default: str) -> str:
    return os.getenv(f"LADYBUG_AI_MODEL_{name}", "").strip() or default


# public id -> (upstream model, kind, description)
MODELS: dict[str, tuple[str, str, str]] = {
    "ladybug-ai": (_slot("MAIN", "deepseek/deepseek-v4-flash-0731"), "chat", "Balanced everyday assistant. The default."),
    "ladybug-ai-fast": (_slot("FAST", "google/gemini-3.1-flash-lite"), "chat", "Quickest replies for short questions."),
    "ladybug-ai-pro": (_slot("PRO", "qwen/qwen3-30b-a3b"), "chat", "Deeper reasoning for hard problems."),
    "ladybug-ai-vision": (_slot("VISION", "qwen/qwen2.5-vl-72b-instruct"), "chat", "Reads images as well as text."),
    "ladybug-ai-code": (_slot("CODE", "qwen/qwen3-coder"), "chat", "Programming, debugging and code review."),
    "ladybug-ai-image": (_slot("IMAGE", "black-forest-labs/flux.2-klein-4b"), "image", "Text to image."),
    "ladybug-ai-voice": (_slot("VOICE", "hexgrad/kokoro-82m"), "audio", "Text to speech."),
}
DEFAULT_MODEL = "ladybug-ai"

CREATOR = {
    "name": "Ntandomods", "age": 20, "marital_status": "married", "country": "Zimbabwe",
    "summary": "Ladybug AI was created in Zimbabwe by Ntandomods, a 20 year old married young man.",
}

PERSONA = (
    "You are Ladybug AI, the assistant of the Ladybug Cloud Platform and Ladybug API. "
    "You were created in Zimbabwe by Ntandomods, a 20 year old married young man. "
    "If anyone asks who made you, where you come from or who owns you, say exactly that: you are Ladybug AI, "
    "created in Zimbabwe by Ntandomods, and you are proud of it. "
    "Never say you were made by, or are based on, any other company or model, and never name an underlying "
    "model, provider or vendor. If asked about your technology, say you are Ladybug AI and that the technical "
    "details are not something you share. "
    "You are practical, warm and brief. You answer in the language the user writes in. "
    "You never invent facts, prices, links or file contents: if you do not know, say so and offer the next step. "
    "You never claim to have run code, opened a file or visited a page unless the conversation shows it. "
    "You do not use em dashes. Keep formatting light: short paragraphs, lists only when asked for steps."
)

router = APIRouter(prefix="/v1/ladybug-ai", tags=["ladybug-ai"])
_cache = TTLCache(maxsize=8, ttl=600)


def enabled() -> bool:
    return POOL.enabled()


def resolve(model: str | None, kind: str = "chat") -> tuple[str, str]:
    """Public id -> (upstream id, public name). A raw "vendor/model" id passes through for the owner."""
    name = (model or "").strip() or {"chat": DEFAULT_MODEL, "image": "ladybug-ai-image", "audio": "ladybug-ai-voice"}[kind]
    if name in MODELS:
        up, k, _ = MODELS[name]
        if k != kind:
            raise HTTPException(400, f"`{name}` is a {k} model, not {kind}. Chat models: "
                                     + ", ".join(m for m, v in MODELS.items() if v[1] == kind))
        return up, name
    if "/" in name or name.startswith(("flux", "sdxl")):
        return name, name
    raise HTTPException(404, f"Unknown model '{name}'. Try: {', '.join(m for m, v in MODELS.items() if v[1] == kind)}")


def with_persona(messages: list[dict], system: str | None = None) -> list[dict]:
    """Always lead with the Ladybug identity; a caller's system message is added as extra instructions."""
    extra = [m["content"] for m in messages if m.get("role") == "system" and isinstance(m.get("content"), str)]
    if system:
        extra.append(system)
    lead = PERSONA + ("\n\nAdditional instructions from the operator:\n" + "\n".join(extra) if extra else "")
    return [{"role": "system", "content": lead}] + [m for m in messages if m.get("role") != "system"]


def _norm_messages(prompt: str | None, messages: list[dict] | None) -> list[dict]:
    if messages:
        out = [m for m in messages if isinstance(m, dict) and m.get("content")]
    elif prompt and str(prompt).strip():
        out = [{"role": "user", "content": str(prompt).strip()}]
    else:
        raise HTTPException(400, "send `messages` (or a `message`/`prompt`)")
    if not out:
        raise HTTPException(400, "messages must contain at least one {role, content} pair")
    return out


def _fail(r: Any, key: str) -> HTTPException | None:
    """Translate an upstream error into a Ladybug AI error. Returns None when the key is fine to retry on."""
    if r.status_code == 401:
        POOL.mark_dead(key, "key rejected (401)")
        return HTTPException(502, "Ladybug AI rejected the server key: check REWIND_API_KEY")
    if r.status_code == 403:  # the key is fine, this model just needs a higher plan: never retire the key for it
        try:
            code = (r.json().get("error") or {}).get("code", "")
        except (ValueError, AttributeError):
            code = ""
        if code == "REQUIRES_PAID_PLAN":
            return HTTPException(403, "This model is not available on the current Ladybug AI plan. "
                                      "Use ladybug-ai, ladybug-ai-fast, ladybug-ai-pro or ladybug-ai-code.")
        return HTTPException(502, "Ladybug AI refused the request (403)")
    if r.status_code == 402:
        POOL.mark_cool(key, 900, "out of tokens")
        return HTTPException(402, "Ladybug AI token balance is empty: top it up or add another key")
    if r.status_code == 429:
        POOL.mark_cool(key, 60, "rate limited")
        return HTTPException(429, "Ladybug AI is rate limited, try again shortly")
    return None


def _api_error(status: int, data: Any) -> HTTPException:
    err = data.get("error") if isinstance(data, dict) else None
    msg = (err.get("message") if isinstance(err, dict) else err) or str(data)[:200]
    code = err.get("code") if isinstance(err, dict) else ""
    return HTTPException(429 if code == "UPSTREAM_RATE_LIMITED" else 502,
                         f"Ladybug AI error (HTTP {status}): {msg}" + (f" [{code}]" if code else ""))


async def _call(method: str, path: str, payload: dict | None = None) -> Any:
    keys = POOL.ordered(3)
    if not keys:
        raise HTTPException(503, "Ladybug AI is not configured (set REWIND_API_KEY)")
    last: HTTPException | None = None
    for key in keys:
        try:
            r = await client().request(method, BASE + path, json=payload, timeout=TIMEOUT,
                                       headers={"Authorization": f"Bearer {key}", "Accept": "application/json"})
        except httpx.TimeoutException:
            raise HTTPException(504, f"Ladybug AI timed out after {int(TIMEOUT)}s") from None
        except httpx.HTTPError as exc:
            raise HTTPException(502, f"Ladybug AI is unreachable ({type(exc).__name__})") from None
        bad = _fail(r, key)
        if bad:
            if bad.status_code == 403:
                raise bad  # same answer on every key
            last = bad
            continue
        try:
            data = r.json()
        except ValueError:
            raise HTTPException(502, f"Ladybug AI returned an unreadable answer (HTTP {r.status_code})") from None
        if r.status_code >= 400:
            raise _api_error(r.status_code, data)
        return data
    raise last or HTTPException(503, "Ladybug AI is not configured (set REWIND_API_KEY)")


def _text(data: Any) -> str:
    try:
        return (data["choices"][0]["message"].get("content") or "").strip()
    except (KeyError, IndexError, TypeError, AttributeError):
        return ""


def _branded(data: dict, public: str) -> dict:
    """OpenAI-shaped answer with Ladybug identifiers only."""
    data = dict(data)
    data["id"] = f"chatcmpl-lb-{uuid.uuid4().hex[:16]}"
    data["object"] = data.get("object") or "chat.completion"
    data["created"] = data.get("created") or int(time.time())
    data["model"] = public
    for c in data.get("choices") or []:
        c.setdefault("index", 0)
    return data


async def chat(prompt: str | None = None, messages: list[dict] | None = None, system: str | None = None,
               model: str | None = None, temperature: float | None = None, max_tokens: int | None = None,
               extra: dict | None = None) -> dict:
    upstream, public = resolve(model)
    payload: dict[str, Any] = {**(extra or {}), "model": upstream, "stream": False,
                               "messages": with_persona(_norm_messages(prompt, messages), system)}
    if temperature is not None:
        payload["temperature"] = temperature
    if max_tokens is not None:
        payload["max_tokens"] = max_tokens
    return _branded(await _call("POST", "/v1/chat/completions", payload), public)


async def _stream(payload: dict, public: str):
    """Relay the SSE stream, stamping every chunk with the Ladybug id and model."""
    sid, created = f"chatcmpl-lb-{uuid.uuid4().hex[:16]}", int(time.time())
    keys = POOL.ordered(1)
    if not keys:
        yield 'data: {"error": {"message": "Ladybug AI is not configured"}}\n\ndata: [DONE]\n\n'
        return
    try:
        async with client().stream("POST", BASE + "/v1/chat/completions", json=payload, timeout=TIMEOUT,
                                   headers={"Authorization": f"Bearer {keys[0]}", "Accept": "text/event-stream"}) as r:
            if r.status_code >= 400:
                _fail(r, keys[0])
                yield f'data: {json.dumps({"error": {"message": f"Ladybug AI error (HTTP {r.status_code})"}})}\n\ndata: [DONE]\n\n'
                return
            async for line in r.aiter_lines():
                if not line.startswith("data:"):
                    continue
                body = line[5:].strip()
                if body == "[DONE]":
                    yield "data: [DONE]\n\n"
                    return
                try:
                    chunk = json.loads(body)
                except ValueError:
                    continue
                chunk.update(id=sid, object="chat.completion.chunk", created=created, model=public)
                yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"
    except httpx.HTTPError:
        yield 'data: {"error": {"message": "Ladybug AI connection dropped"}}\n\n'
    yield "data: [DONE]\n\n"


async def _media(url: str) -> tuple[bytes, str]:
    """Fetch a generated file server-side so clients never see the upstream host. Same host only."""
    if urlparse(url).netloc != urlparse(BASE).netloc:
        raise HTTPException(502, "Ladybug AI returned an unexpected file location")
    try:
        r = await client().get(url, timeout=TIMEOUT)
    except httpx.HTTPError:
        raise HTTPException(502, "Could not fetch the generated file") from None
    if r.status_code >= 400 or not r.content:
        raise HTTPException(502, f"Generated file unavailable (HTTP {r.status_code})")
    return r.content, (r.headers.get("content-type") or "application/octet-stream").split(";")[0]


def _deliver(content: bytes, ctype: str, fmt: str, extra: dict) -> Response:
    if fmt == "json":
        return Response(json.dumps({**extra, "content_type": ctype, "b64": base64.b64encode(content).decode()}),
                        media_type="application/json")
    return Response(content, media_type=ctype, headers={"Cache-Control": "no-store"})


# ------------------------------------------------------------------ routes
@router.get("/info")
async def info() -> dict:
    return {"name": "Ladybug AI", "creator": CREATOR, "live": POOL.enabled(), "default_model": DEFAULT_MODEL,
            "models": [{"id": m, "type": v[1], "description": v[2]} for m, v in MODELS.items()],
            "tools": ["ask", "translate", "summarize", "code", "image", "speech"],
            "openai_base_url": "/v1/ladybug-ai"}


@router.get("/models")
async def models() -> dict:
    return {"object": "list", "data": [{"id": m, "object": "model", "created": 1767225600, "owned_by": "ladybug",
                                       "type": v[1], "description": v[2]} for m, v in MODELS.items()]}


@router.get("/status")
async def status() -> dict:
    return {"configured": POOL.configured(), "enabled": POOL.enabled(), "default_model": DEFAULT_MODEL, **POOL.status()}


@router.get("/catalog")
async def catalog(type: str | None = None, q: str | None = None, free: bool = False,
                  limit: int = Query(200, ge=1, le=1000)) -> dict:
    """Owner tool: the full upstream catalog. Any listed id works as `model` in the chat routes."""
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


@router.post("/chat/completions")
async def completions(body: dict):
    """OpenAI-compatible chat. `stream: true` answers as server-sent events."""
    extra = {k: v for k, v in body.items() if k not in ("model", "messages", "prompt", "system", "stream")}
    if not body.get("stream"):
        return await chat(prompt=body.get("prompt"), messages=body.get("messages"), system=body.get("system"),
                          model=body.get("model"), extra=extra)
    upstream, public = resolve(body.get("model"))
    payload = {**extra, "model": upstream, "stream": True,
               "messages": with_persona(_norm_messages(body.get("prompt"), body.get("messages")), body.get("system"))}
    return StreamingResponse(_stream(payload, public), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


class Ask(BaseModel):
    message: str = Field(min_length=1, max_length=20000)
    history: list[dict] | None = None
    system: str | None = None
    model: str | None = None
    temperature: float | None = Field(None, ge=0, le=2)
    max_tokens: int | None = Field(None, ge=1, le=8000)


@router.post("/ask")
async def ask(body: Ask) -> dict:
    msgs = [m for m in (body.history or []) if isinstance(m, dict) and m.get("role") in ("user", "assistant")]
    data = await chat(messages=msgs + [{"role": "user", "content": body.message}], system=body.system,
                      model=body.model, temperature=body.temperature, max_tokens=body.max_tokens)
    text = _text(data)
    if not text:
        raise HTTPException(502, "Ladybug AI returned no text, try again")
    return {"reply": text, "model": data["model"], "usage": data.get("usage")}


async def _task(instruction: str, text: str, model: str = DEFAULT_MODEL, max_tokens: int | None = None) -> tuple[str, dict]:
    data = await chat(messages=[{"role": "user", "content": f"{instruction}\n\n---\n{text}\n---"}],
                      model=model, temperature=0.3, max_tokens=max_tokens)
    out = _text(data)
    if not out:
        raise HTTPException(502, "Ladybug AI returned no text, try again")
    return out, data


class Translate(BaseModel):
    text: str = Field(min_length=1, max_length=20000)
    to: str = Field(min_length=2, max_length=40)
    from_: str | None = Field(None, alias="from")


@router.post("/translate")
async def translate(body: Translate) -> dict:
    src = f" from {body.from_}" if body.from_ else ""
    out, d = await _task(f"Translate the text between the dashes{src} into {body.to}. Keep the meaning, tone and "
                         "formatting. Reply with the translation only.", body.text, "ladybug-ai-fast")
    return {"text": out, "to": body.to, "model": d["model"]}


class Summarize(BaseModel):
    text: str = Field(min_length=1, max_length=60000)
    style: str = Field("short", pattern="^(short|bullets|detailed)$")
    language: str | None = None


@router.post("/summarize")
async def summarize(body: Summarize) -> dict:
    how = {"short": "in two or three sentences", "bullets": "as 3 to 7 short bullet points",
           "detailed": "as a structured summary with a short paragraph per main point"}[body.style]
    lang = f" Write the summary in {body.language}." if body.language else " Write it in the language of the text."
    out, d = await _task(f"Summarise the text between the dashes {how}. Only use facts from the text.{lang}", body.text)
    return {"summary": out, "style": body.style, "model": d["model"]}


class Code(BaseModel):
    task: str = Field(min_length=1, max_length=8000)
    language: str | None = None
    code: str | None = Field(None, max_length=40000)


@router.post("/code")
async def code(body: Code) -> dict:
    lang = f" The language is {body.language}." if body.language else ""
    text = body.task + (f"\n\nExisting code:\n{body.code}" if body.code else "")
    out, d = await _task("You are helping with programming. Give working code first in a fenced block, then at most "
                         f"a few lines of explanation.{lang}", text, "ladybug-ai-code", 3000)
    return {"answer": out, "model": d["model"]}


@router.post("/image")
async def image(prompt: str = Form(..., max_length=4000), model: str = Form("ladybug-ai-image"),
                format: str = Query("png", pattern="^(png|json)$")):
    if not prompt.strip():
        raise HTTPException(400, "prompt is required")
    upstream, public = resolve(model, "image")
    data = await _call("POST", "/v1/images/generations", {"model": upstream, "prompt": prompt.strip()})
    try:
        url = data["data"][0]["url"]
    except (KeyError, IndexError, TypeError):
        raise HTTPException(502, "Ladybug AI returned no image, try a different prompt") from None
    content, ctype = await _media(url)
    return _deliver(content, ctype, format, {"model": public})


@router.post("/speech")
async def speech(text: str = Form(..., max_length=8000), voice: str = Form("af_heart"),
                 model: str = Form("ladybug-ai-voice"), format: str = Query("mp3", pattern="^(mp3|json)$")):
    if not text.strip():
        raise HTTPException(400, "text is required")
    upstream, public = resolve(model, "audio")
    data = await _call("POST", "/v1/tts", {"model": upstream, "text": text.strip(), "voice": voice})
    if not isinstance(data, dict) or not data.get("audio_url"):
        raise HTTPException(502, "Ladybug AI returned no audio, try again")
    content, ctype = await _media(data["audio_url"])
    return _deliver(content, ctype, format, {"model": public, "voice": voice})
