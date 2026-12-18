"""Generic RapidAPI gateway driven by static/rapid_catalog.json.

One route serves every provider in the catalog (OpenAI, Flux, Google Search, two Spotify APIs,
the social video downloader, TikTok, Real-Time Web Search, Simple GPT, Swift AI, Copilot and OpenAI Text to Speech):

    GET|POST /v1/rapid/<provider>/<tool>      e.g. /v1/rapid/spotify/search?term=Jazz
    GET      /v1/rapid/<provider>/status      key pool + last quota headers, never a key
    GET      /v1/rapid                        providers, tool counts, which are configured

GET reads parameters from the query string, POST from a JSON body. The upstream path comes from
the catalog and never from the caller, so this cannot be pointed at another host. Owner-only.

Keys: each provider reads its own env var (OPENAI21_API_KEY, FLUX_API_KEY, GSEARCH_API_KEY,
SPOTIFYDL_API_KEY, SPOTIFY_API_KEY, SOCIALDL_API_KEY, TIKTOK_API_KEY, WEBSEARCH_API_KEY, SIMPLEGPT_API_KEY, SWIFTAI_API_KEY,
CHATGPT26_API_KEY, ADULTGPT_API_KEY, NSFW_API_KEY, PHOTOTOANIME_API_KEY, YTCLOUD_API_KEY, FUNFACTS_API_KEY, COPILOT_API_KEY, OPENAITTS_API_KEY). When that is empty it
falls back to `RAPIDAPI_KEY`, so one RapidAPI key can power all of them. Rebuild the catalog with
scripts/build_rapid_catalog.py.
"""
import json
import re
from pathlib import Path
from typing import Any

import httpx
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse, Response

from .cache import TTLCache
from .http import client
from .keypool import KeyPool, load_keys

CATALOG_PATH = Path(__file__).resolve().parent.parent / "static" / "rapid_catalog.json"
TIMEOUT = 60.0
MAX_BYTES = 25 * 1024 * 1024
CACHE_SECONDS = 600  # GET answers only: the plans are small, so repeat lookups should be free

router = APIRouter(prefix="/v1/rapid", tags=["rapid"])
_cache = TTLCache(maxsize=1024, ttl=CACHE_SECONDS)


def _load() -> dict:
    try:
        return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


CATALOG: dict[str, dict] = _load()
POOLS: dict[str, KeyPool] = {
    pid: KeyPool(load_keys(p["env"]) or load_keys("RAPIDAPI_KEY", "RAPIDAPI_KEYS_FILE"))
    for pid, p in CATALOG.items()
}
LAST_QUOTA: dict[str, dict] = {}


def _tool(provider: str, tool: str) -> tuple[dict, dict]:
    p = CATALOG.get(provider)
    if not p:
        raise HTTPException(404, f"Unknown provider {provider!r}. Known: {', '.join(CATALOG)}")
    for t in p["tools"]:
        if t["id"] == tool:
            return p, t
    raise HTTPException(404, f"Unknown tool {tool!r} for {provider}. See GET /v1/rapid")


# The social downloader validates `lang` against two-letter codes and answers a 400 ZodError for
# anything else, so "English " (the console's free-text box) has to become "en" before it leaves.
LANG_NAMES = {
    "english": "en", "spanish": "es", "espanol": "es", "french": "fr", "francais": "fr", "german": "de",
    "deutsch": "de", "italian": "it", "portuguese": "pt", "portugues": "pt", "russian": "ru", "arabic": "ar",
    "hindi": "hi", "bengali": "bn", "urdu": "ur", "persian": "fa", "farsi": "fa", "pashto": "ps",
    "catalan": "ca", "turkish": "tr", "dutch": "nl", "polish": "pl", "ukrainian": "uk", "greek": "el",
    "hebrew": "iw", "swedish": "sv", "norwegian": "no", "danish": "da", "finnish": "fi", "czech": "cs",
    "hungarian": "hu", "romanian": "ro", "bulgarian": "bg", "serbian": "sr", "croatian": "hr",
    "slovak": "sk", "indonesian": "id", "malay": "ms", "thai": "th", "vietnamese": "vi", "japanese": "ja",
    "korean": "ko", "chinese": "zh", "mandarin": "zh", "swahili": "sw", "tamil": "ta", "telugu": "te",
    "marathi": "mr", "punjabi": "pa", "gujarati": "gu", "afrikaans": "af", "shona": "sn", "zulu": "zu",
}


def normalize_lang(raw: str) -> str:
    """'English ' / 'EN' / 'en-US' -> 'en'. Unknown words pass through so the provider can say why."""
    text = str(raw).strip().lower().replace("+", " ").strip()
    if text in LANG_NAMES:
        return LANG_NAMES[text]
    base = re.split(r"[-_]", text)[0]
    return LANG_NAMES.get(base, base) if len(base) in (2, 3) or base in LANG_NAMES else text


def _coerce(param: dict, raw: Any) -> Any:
    kind = param["type"]
    if isinstance(raw, str):
        raw = raw.strip()  # a stray trailing space/plus from the console must not reach the provider
        if param["k"] == "lang" and raw:
            raw = normalize_lang(raw)
    if raw is None or raw == "":
        return None
    if kind == "number":
        if isinstance(raw, (int, float)) and not isinstance(raw, bool):
            return raw
        try:
            f = float(raw)
        except (TypeError, ValueError):
            raise HTTPException(400, f"`{param['k']}` must be a number") from None
        return int(f) if f.is_integer() else f
    if kind == "boolean":
        if isinstance(raw, bool):
            return raw
        return str(raw).strip().lower() in ("1", "true", "yes", "on")
    if kind == "json":
        if isinstance(raw, (list, dict)):
            return raw
        try:
            return json.loads(raw)
        except (TypeError, ValueError):
            raise HTTPException(400, f"`{param['k']}` must be valid JSON") from None
    return raw if isinstance(raw, str) else str(raw)


def build_request(tool: dict, query: dict, body: dict) -> tuple[dict, dict | None]:
    """Split the caller's values into upstream query params and (for POST) a JSON body."""
    q: dict[str, Any] = {}
    b: dict[str, Any] = {}
    missing = []
    for p in tool["params"]:
        val = _coerce(p, body.get(p["k"], query.get(p["k"])))
        if val is None:
            if p.get("required"):
                missing.append(p["k"])
            continue
        if p["in"] == "header":
            continue  # sent as a request header by header_params()
        if tool["method"] == "POST" and p["in"] == "body":
            b[p["k"]] = val
        else:
            q[p["k"]] = str(val).lower() if isinstance(val, bool) else val
    if missing:
        raise HTTPException(400, "Missing required parameter(s): " + ", ".join(missing))
    return q, (b if tool["method"] == "POST" else None)


def header_params(tool: dict, query: dict, body: dict) -> dict[str, str]:
    """Catalog params with "in": "header" travel as upstream request headers under their "header" name."""
    out: dict[str, str] = {}
    for p in tool["params"]:
        if p["in"] != "header":
            continue
        val = _coerce(p, body.get(p["k"], query.get(p["k"])))
        if val is None:
            if p.get("required"):
                raise HTTPException(400, f"Missing required parameter(s): {p['k']}")
            continue
        out[p.get("header") or p["k"]] = str(val)
    return out


def _headers(provider: str, p: dict, json_body: bool) -> dict:
    keys = POOLS[provider].ordered(1)
    if not keys:
        raise HTTPException(503, f"{p['group']} is not configured (set {p['env']} or RAPIDAPI_KEY)")
    h = {"X-RapidAPI-Key": keys[0], "X-RapidAPI-Host": p["host"], "Accept": "application/json, */*"}
    if json_body:
        h["Content-Type"] = "application/json"
    return h


def _quota(r: Any) -> dict:
    out = {}
    for k in ("limit", "remaining", "reset"):
        v = r.headers.get(f"x-ratelimit-requests-{k}")
        if v is not None:
            out[k] = v
    return out


async def call(provider: str, tool: str, query: dict, body: dict) -> Response:
    p, t = _tool(provider, tool)
    q, jbody = build_request(t, query, body)
    ck = None
    if t["method"] == "GET":
        ck = f"{provider}|{tool}|{json.dumps([q, header_params(t, query, body)], sort_keys=True, default=str)}"
        hit = _cache.get(ck)
        if hit is not None:
            return JSONResponse(hit, headers={"X-Cache": "hit"})
    hdrs = _headers(provider, p, jbody is not None)
    hdrs.update(header_params(t, query, body))
    url = f"https://{p['host']}{t['path']}"
    try:
        r = await client().request(t["method"], url, params=q or None, json=jbody, headers=hdrs, timeout=TIMEOUT)
    except httpx.TimeoutException:
        raise HTTPException(504, f"{p['group']} timed out after {TIMEOUT:g}s") from None
    except httpx.HTTPError as e:
        raise HTTPException(504, f"{p['group']} unreachable ({type(e).__name__})") from None
    quota = _quota(r)
    if quota:
        LAST_QUOTA[provider] = quota
    key = hdrs["X-RapidAPI-Key"]
    if r.status_code == 429:
        POOLS[provider].mark_cool(key, 120, "rate limited")
        raise HTTPException(429, f"{p['group']} rate or monthly limit reached. Quota: {quota or 'unknown'}")
    if r.status_code in (401, 403):
        POOLS[provider].mark_cool(key, 600, f"key rejected ({r.status_code})")
        try:
            msg = str(r.json().get("message") or "")[:160]
        except ValueError:
            msg = r.text[:160]
        raise HTTPException(502, f"{p['group']} rejected the key ({r.status_code}): {msg or 'check the RapidAPI subscription for ' + p['host']}")
    if r.status_code >= 400:
        raise HTTPException(502, f"{p['group']} HTTP {r.status_code}: {r.text[:200]}")
    if len(r.content) > MAX_BYTES:
        raise HTTPException(502, "Provider answer is larger than the 25 MB limit")
    if not r.content:
        raise HTTPException(502, f"{p['group']} returned an empty answer (HTTP {r.status_code}). Try again or change the input.")
    ctype = (r.headers.get("content-type") or "").split(";")[0].strip().lower()
    meta = {"X-Upstream-Remaining": quota["remaining"]} if "remaining" in quota else {}
    if ctype.endswith("json") or r.content[:1] in (b"{", b"["):
        try:
            data = r.json()
        except ValueError:
            data = None
        if data is not None:
            if ck:
                _cache.set(ck, data)
            return JSONResponse(data, headers=meta)
    if ctype.startswith(("image/", "audio/", "video/")) or ctype == "application/octet-stream":
        return Response(r.content, media_type=ctype, headers=meta)
    return JSONResponse({"text": r.text}, headers=meta)


# ------------------------------------------------------------------ routes
@router.get("")
async def providers():
    """Providers in the catalog, with tool counts and whether a key is configured. Never shows a key."""
    return {"providers": [{"id": pid, "group": p["group"], "host": p["host"], "tools": len(p["tools"]),
                           "configured": POOLS[pid].configured(), "env": p["env"], "blurb": p["blurb"]}
                          for pid, p in CATALOG.items()],
            "fallback_env": "RAPIDAPI_KEY"}


@router.get("/{provider}/status")
async def provider_status(provider: str):
    p = CATALOG.get(provider)
    if not p:
        raise HTTPException(404, f"Unknown provider {provider!r}")
    pool = POOLS[provider]
    return {"provider": provider, "group": p["group"], "host": p["host"], "tools": len(p["tools"]),
            "configured": pool.configured(), "enabled": pool.enabled(),
            "last_quota": LAST_QUOTA.get(provider), **pool.status()}


@router.api_route("/{provider}/{tool}", methods=["GET", "POST"])
async def run(provider: str, tool: str, request: Request):
    """Call one catalog tool. GET reads parameters from the query string, POST from a JSON body."""
    body: dict = {}
    if request.method == "POST":
        try:
            parsed = await request.json()
            body = parsed if isinstance(parsed, dict) else {}
        except ValueError:
            body = {}
    query = {k: v for k, v in request.query_params.items() if k != "apikey"}
    return await call(provider, tool, query, body)
