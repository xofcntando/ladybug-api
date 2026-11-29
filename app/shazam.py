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
import subprocess
import tempfile
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import httpx
from fastapi import APIRouter, File, Form, HTTPException, Query, UploadFile

from .http import client
from .keypool import KeyPool
from .security import assert_public_url

HOST = os.getenv("SHAZAM_HOST", "shazam-song-recognition-api.p.rapidapi.com").strip()
BASE = f"https://{HOST}"
POOL = KeyPool.from_env("SHAZAM_API_KEY", "SHAZAM_KEYS_FILE")
MAX_MB = float(os.getenv("SHAZAM_MAX_MB", "12"))
MAX_VIDEO_MB = float(os.getenv("SHAZAM_MAX_VIDEO_MB", "60"))  # video / long audio is cut to a clip first
CLIP_SECONDS = int(os.getenv("SHAZAM_CLIP_SECONDS", "20"))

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



VIDEO_EXT = {".mp4", ".mov", ".m4v", ".webm", ".mkv", ".avi", ".3gp", ".flv", ".ogv", ".mpg", ".mpeg", ".ts"}
AUDIO_EXT = {".mp3", ".m4a", ".wav", ".ogg", ".oga", ".opus", ".aac", ".flac", ".amr", ".wma", ".weba"}


def is_video(filename: str | None, content_type: str | None) -> bool:
    return (content_type or "").lower().startswith("video/") or Path(filename or "").suffix.lower() in VIDEO_EXT


def _ffmpeg() -> str:
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:  # pragma: no cover - fall back to a system ffmpeg
        return "ffmpeg"


def _extract_clip(content: bytes, filename: str | None, start: float = 0.0) -> bytes:
    """Cut a short mono MP3 clip out of any video or audio file with ffmpeg (blocking)."""
    suffix = Path(filename or "").suffix.lower() or ".bin"
    with tempfile.TemporaryDirectory() as tmp:
        src, dst = Path(tmp) / f"in{suffix}", Path(tmp) / "clip.mp3"
        src.write_bytes(content)
        cmd = [_ffmpeg(), "-y", "-v", "error", "-ss", f"{max(start, 0):g}", "-i", str(src), "-vn", "-sn",
               "-t", str(CLIP_SECONDS), "-ac", "1", "-ar", "44100", "-b:a", "128k", "-threads", "1", str(dst)]
        try:
            subprocess.run(cmd, check=True, capture_output=True, timeout=90)
        except subprocess.TimeoutExpired:
            raise HTTPException(504, "Reading the video took too long, send a shorter clip") from None
        except (subprocess.CalledProcessError, OSError) as e:
            err = (getattr(e, "stderr", b"") or b"").decode("utf-8", "ignore")[-200:]
            raise HTTPException(422, f"Could not read audio from that file ({err.strip() or type(e).__name__})") from None
        out = dst.read_bytes() if dst.exists() else b""
    if len(out) < 2000:
        raise HTTPException(422, "That file has no audible track at that position")
    return out


async def _download(url: str) -> tuple[bytes, str | None]:
    """Fetch a public media URL with a hard size cap. Returns (bytes, content-type)."""
    await assert_public_url(url)
    cap = int(MAX_VIDEO_MB * 1024 * 1024)
    buf = bytearray()
    try:
        async with client().stream("GET", url, timeout=90, follow_redirects=True) as r:
            if r.status_code >= 400:
                raise HTTPException(422, f"Could not fetch that link (HTTP {r.status_code})")
            ctype = r.headers.get("content-type")
            async for chunk in r.aiter_bytes():
                buf += chunk
                if len(buf) > cap:
                    raise HTTPException(413, f"That file is larger than the {MAX_VIDEO_MB:g} MB limit")
    except httpx.HTTPError as e:
        raise HTTPException(504, f"Could not fetch that link ({type(e).__name__})") from None
    return bytes(buf), ctype


async def _recognize_media(filename: str | None, content: bytes, content_type: str | None, retries: int = 1,
                           start: float = 0.0) -> dict:
    """Video, or audio too big to send as is: cut a clip with ffmpeg, then recognise it."""
    if not content:
        raise HTTPException(400, "Empty upload")
    if len(content) > MAX_VIDEO_MB * 1024 * 1024:
        raise HTTPException(413, f"File is larger than the {MAX_VIDEO_MB:g} MB limit")
    clip = await asyncio.get_running_loop().run_in_executor(None, _extract_clip, content, filename, start)
    out = await _recognize_file("clip.mp3", clip, "audio/mpeg", retries)
    out["source"] = {"type": "video" if is_video(filename, content_type) else "audio",
                     "clip_seconds": CLIP_SECONDS, "start": start}
    return out


# ------------------------------------------------------------------ routes
@router.get("/status")
async def status():
    """Is Shazam configured, and what does the first key's quota look like? Never reveals a key."""
    return {"configured": POOL.configured(), "enabled": enabled(), "host": HOST,
            "max_mb": MAX_MB, "max_video_mb": MAX_VIDEO_MB,
            "clip_seconds": CLIP_SECONDS, "accepts": ["audio", "video"], **POOL.status()}


async def _recognize_link(url: str, retries: int, start: float) -> dict:
    """Audio links go straight to Shazam. Video links (or any link with a start offset) are fetched,
    cut to a short clip and recognised, so a direct MP4/MOV/WebM link works too."""
    path = urlparse(url).path
    ext = Path(path).suffix.lower()
    name = path.rsplit("/", 1)[-1]
    if ext in VIDEO_EXT or start > 0:
        content, ctype = await _download(url)
        return await _recognize_media(name or "video.mp4", content, ctype, retries, start)
    out = await _recognize_url(url, retries)
    if out.get("track") or ext in AUDIO_EXT:
        return out
    # Unknown extension and no match: it may be a video served without a file extension.
    content, ctype = await _download(url)
    if not (ctype or "").lower().startswith(("video/", "audio/", "application/octet-stream")):
        return out
    return await _recognize_media(name or "media.bin", content, ctype, retries, start)


@router.get("/recognize")
async def recognize_url(url: str = Query(..., description="Public URL of an audio OR video file (mp3, m4a, wav, ogg, mp4, mov, webm...)"),
                        retries: int = Query(1, ge=0, le=3, description="Retries when Shazam says 'not yet'"),
                        start: float = Query(0, ge=0, le=3600, description="Seconds into the file to listen from")):
    """Identify a song from a link to a short audio or video clip."""
    return await _recognize_link(url, retries, start)


@router.post("/recognize")
async def recognize(file: UploadFile | None = File(None, description="Audio or video clip to identify"),
                    url: str | None = Form(None, description="...or a public audio/video URL instead of a file"),
                    retries: int = Form(1, description="Retries when Shazam says 'not yet'"),
                    start: float = Form(0, description="Seconds into the file to listen from")):
    """Identify a song from an uploaded audio or video clip, or from a URL passed as a form field."""
    retries = max(0, min(int(retries), 3))
    start = max(0.0, min(float(start), 3600.0))
    if file is not None and file.filename:
        content = await file.read()
        if is_video(file.filename, file.content_type) or start > 0 or len(content) > MAX_MB * 1024 * 1024:
            return await _recognize_media(file.filename, content, file.content_type, retries, start)
        return await _recognize_file(file.filename, content, file.content_type, retries)
    if url:
        return await _recognize_link(url, retries, start)
    raise HTTPException(400, "Send an audio or video file as `file`, or a public link as `url`")
