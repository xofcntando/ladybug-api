"""Shazam song recognition (RapidAPI, host `shazam-song-recognition-api.p.rapidapi.com`).

Turns a few seconds of audio into "what song is this". Two REST endpoints, both discovered
from the provider's playground (the guessed `/songs/v2/detect` style paths do not exist):

    GET  https://<host>/recognize/url?url=<public audio url>
    POST https://<host>/recognize/file          (multipart, field name `file`)
    headers: X-RapidAPI-Key, X-RapidAPI-Host

Both answer with Shazam's own document:

    {"matches": [{"id": "...", "offset": 47.9, "timeskew": 0.0}],
     "tagid": "...", "retryms": 12000, "track": {"title": "Yellow", "subtitle": "Coldplay",
     "images": {"coverart": "..."}, "url": "https://www.shazam.com/track/215300/yellow",
     "genres": {"primary": "Alternative"}, "sections": [{"metadata": [...]}], "hub": {...}}}

No match yet is not an error: the service returns `matches: []` plus `retryms`, telling you
how long to wait before asking again (usually because the clip starts with silence). We
honour that once by default.

Set `SHAZAM_API_KEY` (comma / space / newline separated keys are rotated). Optional:
`SHAZAM_HOST`, `SHAZAM_MAX_MB` (upload cap, default 12).
"""
import asyncio
import os
from typing import Any

import httpx
from fastapi import APIRouter, File, Form, HTTPException, Query, UploadFile

from .http import client
from .keypool import KeyPool

HOST = os.getenv("SHAZAM_HOST", "shazam-song-recognition-api.p.rapidapi.com").strip()
BASE = f"https://{HOST}"
POOL = KeyPool.from_env("SHAZAM_API_KEY", "SHAZAM_KEYS_FILE")
MAX_MB = float(os.getenv("SHAZAM_MAX_MB", "12"))

router = APIRouter(prefix="/v1/shazam", tags=["shazam"])


def enabled() -> bool:
    return POOL.enabled()


def _headers() -> dict:
    keys = POOL.ordered(1)
    if not keys:
        raise HTTPException(503, "Shazam is not configured (SHAZAM_API_KEY)")
    return {"X-RapidAPI-Key": keys[0], "X-RapidAPI-Host": HOST}


def _check(r: httpx.Response, hdrs: dict) -> dict:
    if r.status_code == 429:
        POOL.mark_cool(hdrs["X-RapidAPI-Key"], 600, "quota reached")
        raise HTTPException(429, "Shazam quota reached for this key")
    if r.status_code in (401, 403):
        POOL.mark_cool(hdrs["X-RapidAPI-Key"], 3600, f"key rejected ({r.status_code})")
        raise HTTPException(502, "Shazam rejected the key (401/403): check SHAZAM_API_KEY and the RapidAPI subscription")
    if r.status_code == 422:
        raise HTTPException(422, "Shazam could not read that audio (private, expired, silent or unsupported format)")
    if r.status_code >= 400:
        detail = ""
        try:
            detail = str(r.json().get("message") or "")[:200]
        except ValueError:
            detail = r.text[:200]
        raise HTTPException(502, f"Shazam HTTP {r.status_code}: {detail}")
    try:
        data = r.json()
    except ValueError:
        raise HTTPException(502, f"Shazam sent non-JSON: {r.text[:200]}") from None
    return data if isinstance(data, dict) else {}


def normalize(data: dict) -> dict[str, Any]:
    """Flatten Shazam's document into the handful of fields an app actually shows."""
    track = data.get("track") or {}
    matches = data.get("matches") or []
    out: dict[str, Any] = {
        "success": True,
        "matched": bool(track),
        "tagid": data.get("tagid"),
        "matches": len(matches),
        "retryms": data.get("retryms"),
    }
    if not track:
        out["message"] = "No match yet. Try a longer clip with the music already playing (10-15 s works best)."
        return out

    meta: dict[str, str] = {}
    for section in track.get("sections") or []:
        for item in section.get("metadata") or []:
            title = str(item.get("title") or "").strip().lower()
            text = str(item.get("text") or "").strip()
            if title and text:
                meta.setdefault(title, text)

    images = track.get("images") or {}
    hub = track.get("hub") or {}
    apple = None
    for action in hub.get("actions") or []:
        uri = str(action.get("uri") or "")
        if action.get("type") == "uri" and ("apple" in uri or "music.apple.com" in uri):
            apple = uri
            break

    out.update({
        "title": track.get("title"),
        "artist": track.get("subtitle"),
        "album": meta.get("album"),
        "label": meta.get("label"),
        "released": meta.get("released"),
        "genre": (track.get("genres") or {}).get("primary"),
        "cover": images.get("coverart") or images.get("background"),
        "shazam_url": track.get("url"),
        "apple_music": apple,
        "isrc": track.get("isrc"),
        "artists": [a.get("alias") for a in (track.get("artists") or []) if a.get("alias")],
    })
    return out


async def _recognize_url(url: str, retries: int = 1) -> dict:
    hdrs = _headers()
    data: dict = {}
    for attempt in range(retries + 1):
        try:
            r = await client().get(f"{BASE}/recognize/url", params={"url": url}, headers=hdrs, timeout=60)
        except httpx.HTTPError as e:
            raise HTTPException(504, f"Shazam unreachable ({type(e).__name__})") from None
        data = _check(r, hdrs)
        if data.get("track") or attempt >= retries:
            break
        await asyncio.sleep(min(float(data.get("retryms") or 4000) / 1000, 12))
    return normalize(data)


async def _recognize_file(filename: str, content: bytes, content_type: str | None, retries: int = 1) -> dict:
    if not content:
        raise HTTPException(400, "Empty upload")
    if len(content) > MAX_MB * 1024 * 1024:
        raise HTTPException(413, f"Audio is larger than the {MAX_MB:g} MB limit")
    hdrs = _headers()
    data: dict = {}
    for attempt in range(retries + 1):
        try:
            r = await client().post(f"{BASE}/recognize/file", headers=hdrs, timeout=90,
                                    files={"file": (filename or "clip.mp3", content, content_type or "application/octet-stream")})
        except httpx.HTTPError as e:
            raise HTTPException(504, f"Shazam unreachable ({type(e).__name__})") from None
        data = _check(r, hdrs)
        if data.get("track") or attempt >= retries:
            break
        await asyncio.sleep(min(float(data.get("retryms") or 4000) / 1000, 12))
    return normalize(data)


# ------------------------------------------------------------------ routes
@router.get("/status")
async def status():
    """Is Shazam configured, and what does the first key's quota look like? Never reveals a key."""
    return {"configured": POOL.configured(), "enabled": enabled(), "host": HOST,
            "max_mb": MAX_MB, **POOL.status()}


@router.get("/recognize")
async def recognize_url(url: str = Query(..., description="Public URL of an audio file (mp3, m4a, wav, ogg...)"),
                        retries: int = Query(1, ge=0, le=3, description="Retries when Shazam says 'not yet'")):
    """Identify a song from a link to an audio clip."""
    return await _recognize_url(url, retries)


@router.post("/recognize")
async def recognize(file: UploadFile | None = File(None, description="Audio clip to identify"),
                    url: str | None = Form(None, description="...or a public audio URL instead of a file"),
                    retries: int = Form(1, description="Retries when Shazam says 'not yet'")):
    """Identify a song from an uploaded clip, or from a URL passed as a form field."""
    if file is not None and file.filename:
        content = await file.read()
        return await _recognize_file(file.filename, content, file.content_type, max(0, min(int(retries), 3)))
    if url:
        return await _recognize_url(url, max(0, min(int(retries), 3)))
    raise HTTPException(400, "Send an audio file as `file`, or a public audio link as `url`")
