"""YTDL13 (RapidAPI, host `ytdl13.p.rapidapi.com`) - hosted YouTube download links.

The MCP block people paste into Claude/Cursor (`npx mcp-remote https://mcp.rapidapi.com
--header x-api-host: ytdl13.p.rapidapi.com ...`) is only a wrapper for AI clients. The
service itself is one REST endpoint:

    GET https://ytdl13.p.rapidapi.com/api.php?link=<youtube url>
    headers: X-RapidAPI-Key, X-RapidAPI-Host

The upstream does not publish a response schema, so this module is deliberately tolerant:
it walks whatever JSON comes back, collects every direct media URL together with the hints
next to it (quality, extension, mime type, audio / video flags) and picks from those.
Upstream failures (`{"error": ...}`, connection refused on their side) surface as a clean
502 so the engine chain in `media._run` simply moves on to the next backend.

Used two ways:

* As a backend in the normal engine chain (`media._run`), so `/v1/media/ytmp3`, `/ytmp4`,
  `/download`, `/v1/yt/play` and the KnightBot-compatible routes can use it.
* Directly via `/v1/ytdl13/*` (owner only), which returns the CDN links without storing anything.

Set `YTDL13_API_KEY` (comma / space / newline separated keys are rotated). Optional:
`YTDL13_HOST`, `YTDL13_CACHE_SECONDS` (default 300).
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

HOST = os.getenv("YTDL13_HOST", "ytdl13.p.rapidapi.com").strip()
BASE = f"https://{HOST}/api.php"
POOL = KeyPool.from_env("YTDL13_API_KEY", "YTDL13_KEYS_FILE")
CACHE_SECONDS = int(os.getenv("YTDL13_CACHE_SECONDS", "300"))

router = APIRouter(prefix="/v1/ytdl13", tags=["ytdl13"])

VID_RE = re.compile(r"(?:v=|youtu\.be/|shorts/|embed/|live/)([A-Za-z0-9_-]{11})")
URL_KEYS = ("url", "link", "download", "downloadUrl", "download_url", "src", "href", "file")
AUDIO_EXT = {"mp3", "m4a", "aac", "opus", "ogg", "wav", "weba"}
VIDEO_EXT = {"mp4", "webm", "mkv", "mov", "3gp"}
_cache: dict[str, tuple[float, dict]] = {}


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
        raise HTTPException(503, "YTDL13 is not configured (YTDL13_API_KEY)")
    return {"X-RapidAPI-Key": keys[0], "X-RapidAPI-Host": HOST, "Accept": "application/json"}


# ------------------------------------------------------------------ response parsing
def _ext_of(url: str) -> str:
    path, _, query = url.partition("?")
    m = re.search(r"\.([A-Za-z0-9]{2,4})$", path)
    if m:
        return m.group(1).lower()
    m = re.search(r"mime=(audio|video)%2F([a-z0-9]+)", query)  # googlevideo links carry the mime type
    if m:
        return {"mp4": "m4a" if m.group(1) == "audio" else "mp4"}.get(m.group(2), m.group(2))
    return ""


def _height(text: str) -> int:
    m = re.search(r"(\d{3,4})\s*p", text) or re.search(r"(\d{3,4})x(\d{3,4})", text)
    if not m:
        return 0
    return int(m.group(2) if m.lastindex == 2 else m.group(1))


def _entry(d: dict, url: str) -> dict:
    """Normalise one dict that carries a media URL into {url, kind, ext, quality, height, muxed}."""
    hint = " ".join(str(d.get(k, "")) for k in
                    ("quality", "qualityLabel", "label", "format", "format_note", "resolution", "type",
                     "mimeType", "mime_type", "mime", "ext", "extension", "name", "title")).lower()
    ext = str(d.get("ext") or d.get("extension") or "").lower().lstrip(".") or _ext_of(url)
    has_v = d.get("hasVideo", d.get("videoAvailable", d.get("has_video")))
    has_a = d.get("hasAudio", d.get("audioAvailable", d.get("has_audio")))
    vcodec, acodec = str(d.get("vcodec") or "").lower(), str(d.get("acodec") or "").lower()
    audio_only = ("audio" in hint and "video" not in hint.replace("video/mp4;", "")) or ext in AUDIO_EXT \
        or has_v is False or vcodec == "none" or bool(re.search(r"\b\d{2,3}\s?kbps\b", hint))
    if str(d.get("mimeType") or d.get("mime") or "").lower().startswith("audio/"):
        audio_only = True
    if str(d.get("mimeType") or d.get("mime") or "").lower().startswith("video/") or has_v is True:
        audio_only = audio_only and ext in AUDIO_EXT
    kind = "audio" if audio_only else "video"
    muxed = kind == "video" and has_a is not False and acodec != "none" and d.get("requiresMerge") is not True \
        and "video only" not in hint and "video-only" not in hint
    height = int(d.get("height") or 0) or _height(hint)
    return {"url": url, "kind": kind, "ext": ext, "quality": d.get("quality") or d.get("qualityLabel") or d.get("label"),
            "height": height, "muxed": muxed, "size": d.get("size") or d.get("filesize") or d.get("contentLength")}


def collect(data) -> list[dict]:
    """Every direct media URL in the response, de-duplicated, in the order the provider listed them."""
    out: list[dict] = []
    seen: set[str] = set()

    def add(d: dict, url: str):
        if url.startswith("http") and url not in seen:
            seen.add(url)
            out.append(_entry(d, url))

    def walk(node):
        if isinstance(node, dict):
            for k in URL_KEYS:
                v = node.get(k)
                if isinstance(v, str) and v.startswith("http") and not re.search(r"(youtube\.com/watch|youtu\.be/)", v) \
                        and not re.search(r"\.(jpe?g|png|webp|gif)(\?|$)", v, re.I) and "ytimg.com" not in v:
                    add(node, v)
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                if isinstance(v, str) and v.startswith("http") and "ytimg.com" not in v \
                        and not re.search(r"(youtube\.com/watch|youtu\.be/)", v):
                    add({}, v)
                else:
                    walk(v)
        elif isinstance(node, str) and node.startswith("http") and ("googlevideo.com" in node or "videoplayback" in node):
            add({}, node)

    walk(data)
    return out


def _meta(data) -> dict:
    d = data if isinstance(data, dict) else {}
    for k in ("data", "result", "info", "video"):
        if isinstance(d.get(k), dict):
            d = {**d, **d[k]}
    thumb = d.get("thumbnail") or d.get("thumb") or d.get("image") or d.get("cover")
    if isinstance(thumb, list):
        thumb = (thumb[-1].get("url") if thumb and isinstance(thumb[-1], dict) else (thumb[-1] if thumb else None))
    dur = d.get("duration") or d.get("lengthSeconds") or d.get("length")
    if isinstance(dur, str) and re.fullmatch(r"(\d+:){1,2}\d+", dur):
        secs = 0
        for part in dur.split(":"):
            secs = secs * 60 + int(part)
        dur = secs
    try:
        dur = int(float(dur)) if dur else None
    except (TypeError, ValueError):
        dur = None
    return {"title": d.get("title") or d.get("name"), "channel": d.get("author") or d.get("channel") or d.get("uploader"),
            "duration": dur, "thumbnail": thumb if isinstance(thumb, str) else None}


def pick_audio(entries: list[dict]) -> dict | None:
    audio = [e for e in entries if e["kind"] == "audio"]
    for want in ("mp3", "m4a", "aac", "opus", "webm"):
        for e in audio:
            if e["ext"] == want:
                return e
    return audio[0] if audio else None


def pick_video(entries: list[dict], quality: int = 360) -> dict | None:
    """Prefer a single muxed file at or just below the wanted height (no ffmpeg merge on a small instance)."""
    vids = [e for e in entries if e["kind"] == "video"]
    muxed = [e for e in vids if e["muxed"]] or vids
    if not muxed:
        return None
    ok = [e for e in muxed if e["height"] and e["height"] <= quality]
    if ok:
        return max(ok, key=lambda e: (e["height"], e["ext"] == "mp4"))
    known = [e for e in muxed if e["height"]]
    if known:
        return min(known, key=lambda e: e["height"])
    return muxed[0]


# ------------------------------------------------------------------ upstream call
async def info(url: str) -> dict:
    """Raw provider response for a video id or URL (cached briefly: the call is metered)."""
    vid = video_id(url)
    if not vid:
        raise HTTPException(400, "YTDL13 needs a YouTube video id or URL")
    hit = _cache.get(vid)
    if hit and hit[0] > time.monotonic():
        return hit[1]
    hdrs = _headers()
    try:
        r = await client().get(BASE, params={"link": _canonical(url)}, headers=hdrs, timeout=60)
    except httpx.HTTPError as e:
        raise HTTPException(504, f"YTDL13 unreachable ({type(e).__name__})") from None
    if r.status_code == 429:
        POOL.mark_cool(hdrs["X-RapidAPI-Key"], 600, "quota reached")
        raise HTTPException(429, "YTDL13 quota reached for this key")
    if r.status_code in (401, 403):
        POOL.mark_cool(hdrs["X-RapidAPI-Key"], 3600, f"key rejected ({r.status_code})")
        raise HTTPException(502, "YTDL13 rejected the key (401/403): check YTDL13_API_KEY and the RapidAPI subscription")
    try:
        data = r.json()
    except ValueError:
        raise HTTPException(502, f"YTDL13 returned a non-JSON answer (HTTP {r.status_code})") from None
    if isinstance(data, dict) and data.get("error"):
        # The provider's own origin is sometimes down ("Connection refused"): report it, never crash.
        raise HTTPException(502, f"YTDL13 upstream error: {str(data['error'])[:160]}")
    if r.status_code >= 400:
        raise HTTPException(502, f"YTDL13 HTTP {r.status_code}: {r.text[:200]}")
    if not collect(data):
        raise HTTPException(502, "YTDL13 returned no download links for this video")
    if len(_cache) > 200:
        _cache.clear()
    _cache[vid] = (time.monotonic() + CACHE_SECONDS, data)
    return data


async def fetch(url: str, kind: str, quality: int, max_minutes: int, container: str = "mp3"):
    """Backend for media._run: same return shape as knight.fetch -> (info, Path, ext)."""
    from .music import _fetch  # size-capped streaming downloader
    from .ytfallback import oembed
    from .ytstream import _transcode

    data = await info(url)
    meta0 = _meta(data)
    if max_minutes and meta0["duration"] and meta0["duration"] > max_minutes * 60:
        raise HTTPException(413, f"Video is {meta0['duration'] // 60} min, longer than the {max_minutes} min limit")
    entries = collect(data)

    work = Path(tempfile.mkdtemp(prefix="lb_ytdl13_"))
    try:
        if kind == "audio":
            fmt = pick_audio(entries)
            if not fmt:
                raise HTTPException(502, "YTDL13 returned no audio stream")
            src_ext = fmt["ext"] if fmt["ext"] in AUDIO_EXT else "m4a"
            raw = work / f"audio.{src_ext}"
            await asyncio.wait_for(_fetch(fmt["url"], raw, src_ext), timeout=240)
            if container == "mp3" and src_ext != "mp3":
                mp3 = work / "audio.mp3"
                if await _transcode(raw, mp3, 128):
                    raw.unlink(missing_ok=True)
                    dest, ext = mp3, "mp3"
                else:
                    dest, ext = raw, src_ext  # no ffmpeg: hand back the provider's own file
            else:
                dest, ext = raw, src_ext
        else:
            fmt = pick_video(entries, quality or 360)
            if not fmt:
                raise HTTPException(502, "YTDL13 returned no video stream")
            ext = fmt["ext"] if fmt["ext"] in VIDEO_EXT else "mp4"
            dest = work / f"video.{ext}"
            await asyncio.wait_for(_fetch(fmt["url"], dest, ext), timeout=240)
    except BaseException:
        shutil.rmtree(work, ignore_errors=True)
        raise

    try:
        meta = await oembed(_canonical(url))
        meta["duration"] = meta.get("duration") or meta0["duration"]
    except Exception:  # noqa: BLE001
        meta = {"title": meta0["title"] or "media", "uploader": meta0["channel"], "duration": meta0["duration"],
                "thumbnail": meta0["thumbnail"], "webpage_url": _canonical(url), "view_count": None}
    return meta, dest, ext


# ------------------------------------------------------------------ routes
@router.get("/status")
async def status():
    """Is YTDL13 configured, and what do the key pool and cache look like? Never reveals a key."""
    return {"configured": POOL.configured(), "enabled": enabled(), "host": HOST, "cached": len(_cache), **POOL.status()}


@router.get("/links")
async def links(url: str = Query(..., description="YouTube URL or 11-char video id"),
                quality: int = Query(360, ge=144, le=2160)):
    """Direct download links, nothing stored on this server."""
    data = await info(url)
    entries = collect(data)
    audio, video = pick_audio(entries), pick_video(entries, quality)
    return {"success": True, "id": video_id(url), **_meta(data), "audio": audio, "video": video,
            "all": entries, "served_by": "ytdl13"}


@router.get("/raw")
async def raw(url: str = Query(..., description="YouTube URL or 11-char video id")):
    """The provider's untouched answer, for debugging the parser."""
    return await info(url)
