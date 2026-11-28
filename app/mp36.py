"""YouTube MP3 (RapidAPI, host `youtube-mp36.p.rapidapi.com`) - audio backend.

The MCP block people paste into Claude/Cursor is only a wrapper for AI clients. The
service itself is one REST endpoint:

    GET https://youtube-mp36.p.rapidapi.com/dl?id=<videoId>[&cut=1&sStart=HH:MM:SS&sEnd=HH:MM:SS]
    headers: X-RapidAPI-Key, X-RapidAPI-Host

It answers with a small JSON status document:

    {"status": "ok", "title": "...", "duration": 212.06, "filesize": 3876430,
     "progress": 100, "msg": "success", "link": "https://<cdn>/get.php/...mp3?..."}

While a conversion runs the same call answers `{"status": "processing", "progress": 40,
"link": ""}`, so `info()` polls until the link shows up (or the deadline passes).

Unlike YTStream, this service does the MP3 encoding itself, so no ffmpeg pass is needed
here - the CDN hands back a finished 128 kbps file.

Used two ways:

* As an audio backend in the normal engine chain (`media._run`), so `/v1/media/ytmp3`,
  `/v1/yt/mp3`, `/download` and the KnightBot-compatible routes can use it.
* Directly via `/v1/mp36/*`, which returns the CDN link without storing anything.

Set `MP36_API_KEY` (comma / space / newline separated keys are rotated). Optional:
`MP36_HOST`, `MP36_TIMEOUT` (seconds to wait for a conversion, default 120).
"""
import asyncio
import os
import re
import shutil
import tempfile
import time
from pathlib import Path

import httpx
from fastapi import APIRouter, HTTPException, Query

from .http import client
from .keypool import KeyPool

HOST = os.getenv("MP36_HOST", "youtube-mp36.p.rapidapi.com").strip()
BASE = f"https://{HOST}/dl"
POOL = KeyPool.from_env("MP36_API_KEY", "MP36_KEYS_FILE")
TIMEOUT = int(os.getenv("MP36_TIMEOUT", "120"))  # seconds spent waiting for a conversion
POLL = float(os.getenv("MP36_POLL", "3"))

router = APIRouter(prefix="/v1/mp36", tags=["mp36"])

VID_RE = re.compile(r"(?:v=|youtu\.be/|shorts/|embed/|live/)([A-Za-z0-9_-]{11})")
DONE = {"ok", "success", "finished", "complete", "completed"}
BUSY = {"processing", "inprocess", "in process", "in_process", "pending", "queued", "loading"}


def enabled() -> bool:
    return POOL.enabled()


def video_id(url: str) -> str | None:
    text = (url or "").strip()
    m = VID_RE.search(text)
    if m:
        return m.group(1)
    return text if re.fullmatch(r"[A-Za-z0-9_-]{11}", text) else None


def _canonical(url: str) -> str:
    vid = video_id(url)
    return f"https://www.youtube.com/watch?v={vid}" if vid else url


def _headers() -> dict:
    keys = POOL.ordered(1)
    if not keys:
        raise HTTPException(503, "YouTube MP3 is not configured (MP36_API_KEY)")
    return {"X-RapidAPI-Key": keys[0], "X-RapidAPI-Host": HOST, "Accept": "application/json"}


def _status(data: dict) -> str:
    return str(data.get("status") or "").strip().lower()


def _done(data: dict) -> bool:
    return bool(data.get("link")) and (_status(data) in DONE or int(data.get("progress") or 0) >= 100)


async def _call(vid: str, cut: bool = False, start: str | None = None, end: str | None = None) -> dict:
    """One `/dl` request. Never polls, never retries."""
    hdrs = _headers()
    params: dict = {"id": vid}
    if cut:
        params.update({"cut": 1, "sStart": start or "00:00:00", "sEnd": end or "00:01:00"})
    try:
        r = await client().get(BASE, params=params, headers=hdrs, timeout=60)
    except httpx.HTTPError as e:
        raise HTTPException(504, f"YouTube MP3 unreachable ({type(e).__name__})") from None
    if r.status_code == 429:
        POOL.mark_cool(hdrs["X-RapidAPI-Key"], 600, "quota reached")
        raise HTTPException(429, "YouTube MP3 quota reached for this key")
    if r.status_code in (401, 403):
        POOL.mark_cool(hdrs["X-RapidAPI-Key"], 3600, f"key rejected ({r.status_code})")
        raise HTTPException(502, "YouTube MP3 rejected the key (401/403): check MP36_API_KEY and the RapidAPI subscription")
    if r.status_code >= 400:
        raise HTTPException(502, f"YouTube MP3 HTTP {r.status_code}: {r.text[:200]}")
    try:
        data = r.json()
    except ValueError:
        raise HTTPException(502, f"YouTube MP3 sent non-JSON: {r.text[:200]}") from None
    if not isinstance(data, dict):
        raise HTTPException(502, "YouTube MP3 sent an unexpected payload")
    return data


async def info(url: str, cut: bool = False, start: str | None = None, end: str | None = None) -> dict:
    """`/dl` response with the finished link. Polls while the service reports a conversion."""
    vid = video_id(url)
    if not vid:
        raise HTTPException(400, "YouTube MP3 needs a YouTube video id or URL")
    deadline = time.monotonic() + TIMEOUT
    data = await _call(vid, cut, start, end)
    while not _done(data) and time.monotonic() < deadline:
        if _status(data) not in BUSY and not data.get("progress"):
            break  # a real failure ("error", "fail"), no point waiting
        await asyncio.sleep(POLL)
        data = await _call(vid, cut, start, end)
    if not data.get("link"):
        raise HTTPException(502, f"YouTube MP3 could not convert this video ({data.get('msg') or _status(data) or 'no link'})")
    data["id"] = vid
    return data


async def fetch(url: str, kind: str, quality: int, max_minutes: int, container: str = "mp3"):
    """Backend for media._run: same return shape as ytstream.fetch -> (info, Path, ext)."""
    from .music import _fetch  # size-capped streaming downloader
    from .ytfallback import oembed

    if kind != "audio":
        raise HTTPException(400, "YouTube MP3 only serves audio")  # chain moves on to the next engine

    data = await info(url)
    seconds = int(float(data.get("duration") or 0))
    if max_minutes and seconds > max_minutes * 60:
        raise HTTPException(413, f"Audio is {seconds // 60} min, longer than the {max_minutes} min limit")

    work = Path(tempfile.mkdtemp(prefix="lb_mp36_"))
    dest = work / "audio.mp3"
    try:
        await asyncio.wait_for(_fetch(data["link"], dest, "mp3"), timeout=240)
    except BaseException:
        shutil.rmtree(work, ignore_errors=True)
        raise

    try:
        meta = await oembed(_canonical(url))
        meta["duration"] = meta.get("duration") or seconds or None
    except Exception:  # noqa: BLE001
        meta = {"title": data.get("title") or "audio", "uploader": None, "duration": seconds or None,
                "thumbnail": None, "webpage_url": _canonical(url), "view_count": None}
    meta.setdefault("filesize", data.get("filesize"))
    return meta, dest, "mp3"


# ------------------------------------------------------------------ routes
@router.get("/status")
async def status():
    """Is YouTube MP3 configured, and what does the first key's quota look like? Never reveals a key."""
    return {"configured": POOL.configured(), "enabled": enabled(), "host": HOST, **POOL.status()}


@router.get("/links")
async def links(url: str = Query(..., description="YouTube URL or 11-char video id"),
                cut: bool = Query(False, description="Ask the service to trim the MP3"),
                start: str = Query("00:00:00", description="Trim start, HH:MM:SS (needs cut=true)"),
                end: str = Query("00:01:00", description="Trim end, HH:MM:SS (needs cut=true)")):
    """Finished MP3 link, nothing stored on this server. Handy for bots that fetch the file themselves."""
    data = await info(url, cut=cut, start=start, end=end)
    return {
        "success": True,
        "id": data.get("id"),
        "title": data.get("title"),
        "duration": round(float(data.get("duration") or 0), 2) or None,
        "filesize": data.get("filesize"),
        "format": "mp3",
        "url": data.get("link"),
        "served_by": "mp36",
    }
