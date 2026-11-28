"""Ladybug's own model, served as an OpenAI-compatible API.

`ladybug-1` is not a model we trained: it is a stable, versioned *product* in front of
OpenRouter. We pin the model, the persona, the token limits and the safety rules here,
so every client that speaks the OpenAI protocol can point at

    base_url = https://ladybug-api-3omo.onrender.com/v1
    api_key  = <your Ladybug API key>
    model    = "ladybug-1"

and get a consistent assistant. Swapping OPENROUTER_MODEL upgrades the brain without
breaking a single client.

Endpoints
    GET  /v1/models                  OpenAI-compatible model list
    POST /v1/chat/completions        OpenAI-compatible chat (stream=true supported)
    POST /v1/ai/ladybug              one-shot branded call: {message, history?, system?}
    GET  /v1/ai/ladybug/info         what the model is, and whether it is live
"""
import json
import time
from typing import Any, Literal

import httpx
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from . import ai, config
from .http import client

router = APIRouter(tags=["ladybug"])

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

PERSONA = (
    "You are Ladybug, the assistant built into the Ladybug Cloud Platform and Ladybug API. "
    "You are practical, warm and brief. You answer in the language the user writes in. "
    "You never invent facts, prices, links or file contents: if you do not know, you say so and "
    "offer the next step. You never claim to have run code, opened a file or visited a page unless "
    "the conversation shows it. You do not use em dashes. You keep formatting light: short "
    "paragraphs, and lists only when the user asks for steps."
)

# model id -> (slot, human label)
_CATALOGUE = {
    "ladybug-1": ("main", "Ladybug 1", "General assistant. Best quality."),
    "ladybug-1-mini": ("mini", "Ladybug 1 Mini", "Cheaper and faster, same persona."),
    "ladybug-1-vision": ("vision", "Ladybug 1 Vision", "Reads images as well as text."),
}


def _resolve(model: str) -> tuple[str, str]:
    """Map a public model id to the OpenRouter model that backs it.

    Unknown ids that look like OpenRouter ids ("vendor/model") pass straight through, so the
    same endpoint can reach any of OpenRouter's models without us shipping a new release.
    """
    name = (model or config.LADYBUG_MODEL_NAME).strip()
    if name in _CATALOGUE:
        slot = _CATALOGUE[name][0]
        return {
            "main": config.OPENROUTER_MODEL,
            "mini": config.OPENROUTER_MINI_MODEL,
            "vision": config.OPENROUTER_VISION_MODEL,
        }[slot], name
    if "/" in name:
        return name, name
    raise HTTPException(404, f"Unknown model '{name}'. Try {', '.join(_CATALOGUE)} "
                             "or a full OpenRouter id such as 'meta-llama/llama-3.3-70b-instruct:free'.")


def _live() -> bool:
    return bool(config.OPENROUTER_API_KEY)


def _with_persona(messages: list[dict], system: str = "") -> list[dict]:
    """Put our persona first, unless the caller already supplied a system message."""
    msgs = list(messages)
    if not any(m.get("role") == "system" for m in msgs):
        msgs.insert(0, {"role": "system", "content": (system or PERSONA)})
    return msgs


def _body(model: str, messages: list[dict], temperature: float, max_tokens: int,
          stream: bool, extra: dict[str, Any] | None = None) -> dict:
    body = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "stream": stream,
    }
    if extra:
        body.update({k: v for k, v in extra.items() if v is not None})
    return body


async def _call_openrouter(body: dict) -> dict:
    r = await client().post(OPENROUTER_URL, headers=ai.openrouter_headers(), json=body, timeout=90)
    if r.status_code == 402:
        raise HTTPException(402, "Ladybug's OpenRouter credit is used up. Top up at openrouter.ai/credits, "
                                 "or set OPENROUTER_MODEL to a ':free' model.")
    if r.status_code == 429:
        raise HTTPException(429, "Ladybug is busy right now (provider rate limit). Try again in a moment.")
    if r.status_code >= 400:
        raise HTTPException(502, f"Ladybug model error ({r.status_code}): {r.text[:250]}")
    return r.json()


async def _offline_reply(messages: list[dict], temperature: float, max_tokens: int) -> dict:
    """No OpenRouter key: answer through the shared provider chain so the endpoint still works."""
    system = next((m["content"] for m in messages if m.get("role") == "system"), PERSONA)
    user = next((m["content"] for m in reversed(messages) if m.get("role") == "user"), "")
    if isinstance(user, list):  # multimodal content parts
        user = " ".join(p.get("text", "") for p in user if isinstance(p, dict))
    out = await ai.complete(user, system, max_tokens, temperature)
    return {
        "id": f"chatcmpl-lb-{int(time.time() * 1000)}",
        "object": "chat.completion",
        "created": int(time.time()),
        "model": config.LADYBUG_MODEL_NAME,
        "choices": [{"index": 0, "message": {"role": "assistant", "content": out["text"]},
                     "finish_reason": "stop"}],
        "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
        "provider": out.get("provider"),
    }


class ChatMessage(BaseModel):
    role: Literal["system", "user", "assistant", "tool"]
    content: Any = ""
    name: str | None = None
    tool_call_id: str | None = None


class ChatCompletionReq(BaseModel):
    model: str = ""
    messages: list[ChatMessage] = Field(min_length=1)
    temperature: float = Field(0.6, ge=0, le=2)
    max_tokens: int = Field(1024, ge=1, le=8192)
    stream: bool = False
    top_p: float | None = None
    stop: str | list[str] | None = None
    tools: list[dict] | None = None
    tool_choice: Any = None
    response_format: dict | None = None


@router.get("/v1/models")
async def models():
    """OpenAI-compatible list, so SDKs and consoles can discover our model by name."""
    created = int(time.time())
    return {
        "object": "list",
        "data": [
            {"id": mid, "object": "model", "created": created, "owned_by": "ladybug",
             "description": label, "context_window": 128000 if mid != "ladybug-1-mini" else 32000}
            for mid, (_, label, _) in _CATALOGUE.items()
        ],
    }


@router.get("/v1/models/{model_id}")
async def model_info(model_id: str):
    resolved, public = _resolve(model_id)
    return {"id": public, "object": "model", "owned_by": "ladybug",
            "backed_by": resolved, "live": _live()}


@router.post("/v1/chat/completions")
async def chat_completions(r: ChatCompletionReq):
    """OpenAI-compatible chat. Works with the openai SDK, LangChain, Cursor, n8n and plain curl."""
    resolved, public = _resolve(r.model)
    messages = _with_persona([m.model_dump(exclude_none=True) for m in r.messages])
    extra = {"top_p": r.top_p, "stop": r.stop, "tools": r.tools,
             "tool_choice": r.tool_choice, "response_format": r.response_format}

    if not _live():
        if r.stream:
            return _offline_stream(messages, r.temperature, r.max_tokens)
        return await _offline_reply(messages, r.temperature, r.max_tokens)

    body = _body(resolved, messages, r.temperature, r.max_tokens, r.stream, extra)
    if not r.stream:
        data = await _call_openrouter(body)
        data.setdefault("model", public)
        return data

    return StreamingResponse(_proxy_stream(body), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


async def _proxy_stream(body: dict):
    """Pass OpenRouter's SSE straight through, and finish with [DONE] even if the upstream dies."""
    try:
        async with client().stream("POST", OPENROUTER_URL, headers=ai.openrouter_headers(),
                                   json=body, timeout=120) as r:
            if r.status_code >= 400:
                text = (await r.aread()).decode("utf-8", "replace")[:250]
                yield f'data: {json.dumps({"error": {"message": f"Ladybug model error ({r.status_code}): {text}"}})}\n\n'
                yield "data: [DONE]\n\n"
                return
            async for chunk in r.aiter_text():
                if chunk:
                    yield chunk
    except httpx.HTTPError as e:
        yield f'data: {json.dumps({"error": {"message": f"Ladybug model unreachable ({type(e).__name__})"}})}\n\n'
    yield "data:"


def _offline_stream(messages: list[dict], temperature: float, max_tokens: int):
    async def gen():
        try:
            out = await _offline_reply(messages, temperature, max_tokens)
        except HTTPException as e:  # every provider was busy: report it inside the stream, not as a broken socket
            yield f'data: {json.dumps({"error": {"message": str(e.detail)}})}\n\n'
            yield "data: [DONE]\n\n"
            return
        text = out["choices"][0]["message"]["content"]
        base = {"id": out["id"], "object": "chat.completion.chunk", "created": out["created"],
                "model": config.LADYBUG_MODEL_NAME}
        yield f'data: {json.dumps({**base, "choices": [{"index": 0, "delta": {"role": "assistant"}, "finish_reason": None}]})}\n\n'
        for i in range(0, len(text), 120):
            piece = {"index": 0, "delta": {"content": text[i:i + 120]}, "finish_reason": None}
            yield f'data: {json.dumps({**base, "choices": [piece]})}\n\n'
        yield f'data: {json.dumps({**base, "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}]})}\n\n'
        yield "data:"

    return StreamingResponse(gen(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


class LadybugReq(BaseModel):
    message: str = Field(min_length=1, max_length=20000)
    history: list[ChatMessage] = Field(default_factory=list)
    system: str = ""
    temperature: float = Field(0.6, ge=0, le=2)
    max_tokens: int = Field(1024, ge=1, le=8192)


@router.post("/v1/ai/ladybug")
async def ladybug_chat(r: LadybugReq):
    """Bot-friendly one-shot call: a message plus optional history, and a plain answer back."""
    messages = [m.model_dump(exclude_none=True) for m in r.history]
    messages.append({"role": "user", "content": r.message})
    messages = _with_persona(messages, r.system)

    if not _live():
        out = await _offline_reply(messages, r.temperature, r.max_tokens)
        return {"text": out["choices"][0]["message"]["content"], "model": config.LADYBUG_MODEL_NAME,
                "provider": out.get("provider") or "fallback", "live": False}

    data = await _call_openrouter(_body(_resolve("ladybug-1")[0], messages, r.temperature,
                                        r.max_tokens, False))
    choice = (data.get("choices") or [{}])[0]
    return {
        "text": (choice.get("message") or {}).get("content", ""),
        "model": config.LADYBUG_MODEL_NAME,
        "provider": "openrouter",
        "backed_by": _resolve("ladybug-1")[0],
        "usage": data.get("usage"),
        "live": True,
    }


@router.get("/v1/ai/ladybug/info")
async def ladybug_info():
    """Public description of the model: name, brain, persona and whether a key is configured."""
    return {
        "model": config.LADYBUG_MODEL_NAME,
        "live": _live(),
        "backed_by": config.OPENROUTER_MODEL if _live() else None,
        "aliases": {k: v[1] for k, v in _CATALOGUE.items()},
        "openai_compatible": {"base_url": "/v1", "path": "/v1/chat/completions", "auth": "X-API-Key or Bearer"},
        "persona": PERSONA,
    }
