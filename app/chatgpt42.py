"""ChatGPT-42 (RapidAPI, host `chatgpt-42.p.rapidapi.com`).

One RapidAPI subscription that fronts a whole family of models. The routes were read off the
provider's MCP tool list (`tools/list` against `https://mcp.rapidapi.com`), because the listing
ships no OpenAPI spec:

    POST /chat                 {"messages": [...], "model": "..."}   -> OpenAI chat.completion
    POST /gpt4o                {"text": "..."}                       -> {"result": "..."}
    POST /gpt5                 {"text": "..."}
    POST /deepseekai           {"text": "..."}
    POST /conversationgpt4-2   {"messages": [...], "system_prompt", "temperature", "web_access"}
    POST /conversationllama3   {"messages": [...]}
    POST /chatgpt              {"text": "..."}
    POST /gpt4                 {"text": "..."}
    POST /texttoimage          {"text": "...", "width", "height"}
    POST /texttoimage3         {"text": "...", "width", "height", "steps"}
    POST /tts                  {"text": "...", "voice": "...", "speed": 1}
    POST /whisperv3            multipart, field `file`
    POST /aitohuman            {"text": "..."}
    headers: X-RapidAPI-Key, X-RapidAPI-Host

The responses are *not* uniform: `/chat` speaks OpenAI (`choices[0].message.content`) while the
older routes answer `{"result": "..."}`. `text_of()` walks both shapes (and a few cousins), so
callers always get a plain `text` back plus the untouched `raw` document.

Set `CHATGPT42_API_KEY` (comma / space / newline separated keys are rotated). Optional:
`CHATGPT42_HOST`, `CHATGPT42_TIMEOUT` (default 120s).
"""
import os
import uuid
from typing import Any

import httpx
from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from .http import client
from .keypool import KeyPool

HOST = os.getenv("CHATGPT42_HOST", "chatgpt-42.p.rapidapi.com").strip()
BASE = f"https://{HOST}"
POOL = KeyPool.from_env("CHATGPT42_API_KEY", "CHATGPT42_KEYS_FILE")
TIMEOUT = float(os.getenv("CHATGPT42_TIMEOUT", "120"))

router = APIRouter(prefix="/v1/chatgpt42", tags=["chatgpt42"])

# friendly model name -> provider path. Every route takes {"messages": [...]}; only /chat also
# wants a "model" field. Sending "text" to /gpt4o and friends answers {"Error": "Invalid Json"}.
MODELS: dict[str, str] = {
    "gpt-4o": "/gpt4o",
    "gpt-4o-mini": "/chat",
    "gpt-5": "/gpt5",
    "gpt-4": "/gpt4",
    "chatgpt": "/chatgpt",
    "deepseek-r1": "/deepseekai",
    "llama-3.3-70b": "/conversationllama3",
    "mata-g-2.1": "/conversationgpt4-2",
    "mata-g-2.0": "/conversationgpt4",
    "reflection": "/chat",
}
# routes that document extra knobs (temperature, max_tokens, system_prompt, web_access)
TUNED = {"/chat", "/conversationgpt4-2", "/conversationgpt4"}
DEFAULT_MODEL = os.getenv("CHATGPT42_MODEL", "gpt-4o").strip() or "gpt-4o"


def enabled() -> bool:
    return POOL.enabled()


def _headers(key: str | None = None) -> dict:
    if key is None:
        keys = POOL.ordered(1)
        if not keys:
            raise HTTPException(503, "ChatGPT-42 is not configured (CHATGPT42_API_KEY)")
        key = keys[0]
    return {"X-RapidAPI-Key": key, "X-RapidAPI-Host": HOST}


def _check(r: httpx.Response, hdrs: dict) -> Any:
    key = hdrs["X-RapidAPI-Key"]
    if r.status_code == 429:
        # RapidAPI answers 429 both for a per-second burst and for a spent monthly quota. Park the
        # key either way, but say which one it was so the owner knows whether to wait or upgrade.
        msg = ""
        try:
            msg = str(r.json().get("message") or "")
        except (ValueError, AttributeError):
            pass
        monthly = "monthly" in msg.lower() or "quota" in msg.lower()
        POOL.mark_cool(key, 3600 if monthly else 30, "monthly quota spent" if monthly else "rate limited")
        raise HTTPException(429, "ChatGPT-42 monthly quota is used up: upgrade the RapidAPI plan or add "
                                 "another key to CHATGPT42_API_KEY" if monthly
                            else "ChatGPT-42 rate limit hit, retry in a few seconds")
    if r.status_code in (401, 403):
        POOL.mark_cool(key, 3600, f"key rejected ({r.status_code})")
        raise HTTPException(502, "ChatGPT-42 rejected the key (401/403): check CHATGPT42_API_KEY "
                                 "and the RapidAPI subscription")
    if r.status_code >= 400:
        detail = ""
        try:
            body = r.json()
            detail = str(body.get("message") or body.get("error") or body)[:200]
        except ValueError:
            detail = r.text[:200]
        raise HTTPException(502, f"ChatGPT-42 HTTP {r.status_code}: {detail}")
    try:
        data = r.json()
    except ValueError:
        raise HTTPException(502, f"ChatGPT-42 sent non-JSON: {r.text[:200]}") from None
    # Several routes report failure with HTTP 200 and {"Error": "..."} / {"status": false}.
    if isinstance(data, dict):
        err = data.get("Error") or data.get("error")
        if isinstance(err, dict):
            err = err.get("message")
        if err or data.get("status") is False:
            raise HTTPException(502, f"ChatGPT-42 error: {str(err or data)[:200]}")
    return data


async def _post(path: str, payload: dict, files: dict | None = None, timeout: float | None = None) -> Any:
    keys = POOL.ordered(3)
    if not keys:
        raise HTTPException(503, "ChatGPT-42 is not configured (CHATGPT42_API_KEY)")
    last: HTTPException | None = None
    for key in keys:  # next key when this one is out of quota or rejected
        hdrs = _headers(key)
        try:
            r = await client().post(BASE + path, json=None if files else payload, data=payload if files else None,
                                    files=files, headers=hdrs, timeout=timeout or TIMEOUT)
        except httpx.TimeoutException:
            raise HTTPException(504, f"ChatGPT-42 timed out after {int(timeout or TIMEOUT)}s") from None
        except httpx.HTTPError as exc:
            raise HTTPException(502, f"ChatGPT-42 unreachable: {exc}") from None
        try:
            return _check(r, hdrs)
        except HTTPException as exc:
            if exc.status_code in (429,) or "rejected the key" in str(exc.detail):
                last = exc
                continue
            raise
    raise last or HTTPException(503, "ChatGPT-42 is not configured (CHATGPT42_API_KEY)")


_TEXT_KEYS = ("result", "response", "text", "output", "reply", "answer", "content", "message", "generated_text")


def text_of(data: Any) -> str:
    """Dig the assistant's prose out of whichever shape this route answered with."""
    if isinstance(data, str):
        return data.strip()
    if isinstance(data, list):
        for item in data:
            got = text_of(item)
            if got:
                return got
        return ""
    if not isinstance(data, dict):
        return ""

    choices = data.get("choices")
    if isinstance(choices, list) and choices:
        first = choices[0]
        if isinstance(first, dict):
            msg = first.get("message")
            if isinstance(msg, dict) and isinstance(msg.get("content"), str):
                return msg["content"].strip()
            if isinstance(first.get("text"), str):
                return first["text"].strip()

    for key in _TEXT_KEYS:
        val = data.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip()
        if isinstance(val, (dict, list)):
            got = text_of(val)
            if got:
                return got

    for key in ("data", "outputs", "response", "result"):
        if key in data:
            got = text_of(data[key])
            if got:
                return got
    return ""


def _flatten(content: Any) -> str:
    """OpenAI allows `content` to be a list of parts; these routes only take a string."""
    if isinstance(content, list):
        return "\n".join(p.get("text", "") if isinstance(p, dict) else str(p) for p in content
                         if not isinstance(p, dict) or p.get("type", "text") == "text").strip()
    return content if isinstance(content, str) else ("" if content is None else str(content))


def _messages(prompt: str | None, messages: list[dict] | None, system: str | None) -> list[dict]:
    if messages:
        out = [{**m, "content": _flatten(m.get("content"))} for m in messages if isinstance(m, dict)]
        out = [m for m in out if m["content"].strip()]
        if system:
            out = [{"role": "system", "content": system}] + out
        if not out:
            raise HTTPException(400, "messages must contain at least one {role, content} pair")
        return out
    if not prompt or not prompt.strip():
        raise HTTPException(400, "send either `prompt` or `messages`")
    out = [{"role": "user", "content": prompt.strip()}]
    if system:
        out = [{"role": "system", "content": system}] + out
    return out


# when a route is down or empty, try these next (most capable first)
FALLBACKS = ["gpt-4o", "chatgpt", "gpt-4", "llama-3.3-70b", "mata-g-2.1"]


def resolve_model(model: str | None) -> str:
    name = (model or DEFAULT_MODEL).strip().lower()
    if name not in MODELS:
        raise HTTPException(400, f"unknown model '{model}'. Use one of: {', '.join(sorted(MODELS))}")
    return name


async def _ask_one(name: str, convo: list[dict], system: str | None, temperature: float | None,
                   max_tokens: int | None, web_access: bool) -> dict:
    path = MODELS[name]
    payload: dict[str, Any] = {"messages": convo}
    if path == "/chat":
        payload["model"] = name
    if path in TUNED:
        if system:
            payload["system_prompt"] = system
        if temperature is not None:
            payload["temperature"] = temperature
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens
        if web_access:
            payload["web_access"] = True
    data = await _post(path, payload)
    text = text_of(data)
    if not text:
        raise HTTPException(502, f"ChatGPT-42 returned no text: {str(data)[:200]}")
    served = data.get("model") if isinstance(data, dict) else None
    return {"model": name, "provider_path": path, "text": text,
            **({"served_by": served} if served else {}), "raw": data}


async def ask(prompt: str | None = None, messages: list[dict] | None = None, model: str = DEFAULT_MODEL,
              system: str | None = None, temperature: float | None = None, max_tokens: int | None = None,
              web_access: bool = False, fallback: bool = True) -> dict:
    """One call, any model. Returns `{model, provider_path, text, raw}`.

    If the chosen route errors out (5xx, empty answer, timeout) and `fallback` is on, the next
    working route answers instead and the result says so in `fallback_from`. Quota and bad-key
    errors are not retried across routes because every route shares the same subscription.
    """
    name = resolve_model(model)
    convo = _messages(prompt, messages, system)
    order = [name] + ([m for m in FALLBACKS if m != name and MODELS[m] != MODELS[name]] if fallback else [])
    first_error: HTTPException | None = None
    for candidate in order:
        try:
            out = await _ask_one(candidate, convo, system, temperature, max_tokens, web_access)
        except HTTPException as exc:
            if exc.status_code in (400, 429, 503) or "rejected the key" in str(exc.detail):
                raise
            first_error = first_error or exc
            continue
        if candidate != name:
            out["fallback_from"] = name
        return out
    raise first_error or HTTPException(502, "ChatGPT-42 returned no answer")


def _image_out(data: Any) -> dict:
    """Image routes answer with a url, a base64 blob, or a list of either."""
    url = base64 = ""
    if isinstance(data, str):
        (url, base64) = (data, "") if data.startswith("http") else ("", data)
    elif isinstance(data, dict):
        for key in ("url", "image_url", "image", "link", "output"):
            val = data.get(key)
            if isinstance(val, str) and val.strip():
                if val.startswith("http"):
                    url = url or val
                elif len(val) > 200:
                    base64 = base64 or val
        for key in ("b64_json", "base64", "image_base64"):
            if isinstance(data.get(key), str):
                base64 = base64 or data[key]
        for key in ("images", "data", "result"):
            val = data.get(key)
            if isinstance(val, list) and val:
                inner = _image_out(val[0])
                url = url or inner["url"]
                base64 = base64 or inner["base64"]
    if not url and not base64:
        raise HTTPException(502, f"ChatGPT-42 returned no image: {str(data)[:200]}")
    return {"url": url, "base64": base64, "raw": data}


@router.get("/status")
async def status() -> dict:
    return {"configured": POOL.configured(), "enabled": POOL.enabled(), "host": HOST,
            "models": sorted(MODELS), "default_model": DEFAULT_MODEL, **POOL.status()}


@router.get("/models")
async def models() -> dict:
    return {"default": DEFAULT_MODEL, "models": [{"name": n, "path": p} for n, p in sorted(MODELS.items())]}


@router.post("/chat")
async def chat(prompt: str | None = Form(None), model: str = Form(DEFAULT_MODEL),
               system: str | None = Form(None), temperature: float | None = Form(None),
               max_tokens: int | None = Form(None), web_access: bool = Form(False),
               fallback: bool = Form(True)) -> dict:
    return await ask(prompt=prompt, model=model, system=system, temperature=temperature,
                     max_tokens=max_tokens, web_access=web_access, fallback=fallback)


@router.post("/completions")
async def completions(body: dict) -> dict:
    """OpenAI-shaped body in, OpenAI-shaped body out (so it can sit behind any SDK)."""
    out = await ask(prompt=body.get("prompt"), messages=body.get("messages"), model=body.get("model", DEFAULT_MODEL),
                    system=body.get("system") or body.get("system_prompt"), temperature=body.get("temperature"),
                    max_tokens=body.get("max_tokens"), web_access=bool(body.get("web_access")),
                    fallback=body.get("fallback", True) is not False)
    return {"id": f"chatcmpl-lb-{uuid.uuid4().hex[:16]}", "object": "chat.completion",
            "model": out["model"], "choices": [{"index": 0, "finish_reason": "stop",
                                                "message": {"role": "assistant", "content": out["text"]}}]}


@router.post("/image")
async def image(prompt: str = Form(...), width: int = Form(1024), height: int = Form(1024),
                steps: int = Form(0), fast: bool = Form(False)) -> dict:
    if not prompt.strip():
        raise HTTPException(400, "prompt is required")
    width = max(64, min(int(width), 2048))
    height = max(64, min(int(height), 2048))
    if fast:
        data = await _post("/texttoimage3", {"text": prompt, "width": width, "height": height,
                                             "steps": steps or 4})
    else:
        data = await _post("/texttoimage", {"text": prompt, "width": width, "height": height})
    return {"prompt": prompt, "width": width, "height": height, **_image_out(data)}


@router.post("/speech")
async def speech(text: str = Form(...), voice: str = Form("en-US-AriaNeural"), speed: float = Form(1.0)) -> dict:
    if not text.strip():
        raise HTTPException(400, "text is required")
    data = await _post("/tts", {"text": text, "voice": voice, "speed": speed})
    audio = ""
    if isinstance(data, str):
        audio = data
    elif isinstance(data, dict):
        for key in ("audio", "audio_url", "url", "result", "base64", "audio_base64"):
            if isinstance(data.get(key), str) and data[key].strip():
                audio = data[key]
                break
    if not audio:
        raise HTTPException(502, f"ChatGPT-42 returned no audio: {str(data)[:200]}")
    return {"voice": voice, "speed": speed, "audio": audio,
            "is_url": audio.startswith("http"), "raw": data}


@router.post("/transcribe")
async def transcribe(file: UploadFile = File(...)) -> dict:
    content = await file.read()
    if not content:
        raise HTTPException(400, "empty upload")
    if len(content) > 25 * 1024 * 1024:
        raise HTTPException(413, "audio is larger than 25 MB")
    data = await _post("/whisperv3", {}, files={"file": (file.filename or "audio.mp3", content,
                                                         file.content_type or "audio/mpeg")},
                       timeout=max(TIMEOUT, 180))
    return {"text": text_of(data), "raw": data}


@router.post("/humanize")
async def humanize(text: str = Form(...)) -> dict:
    if not text.strip():
        raise HTTPException(400, "text is required")
    data = await _post("/aitohuman", {"text": text})
    return {"text": text_of(data), "raw": data}
