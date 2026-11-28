"""YTStream (RapidAPI) - hosted YouTube extractor used as a download backend.

The JSON block people paste into Claude/Cursor (`npx mcp-remote ... x-api-host: ytstream-...`)
is only an MCP wrapper for AI clients. The service itself is plain REST:

    GET https://<host>/dl?id=<videoId>
    headers: X-RapidAPI-Key, X-RapidAPI-Host

It answers with the full YouTube player response: `formats` (progressive, video+audio) and
`adaptiveFormats` (audio-only and video-only), each carrying a ready googlevideo URL.

Used two ways:

* As a backend in the normal engine chain (`media._run`), so `/v1/media/ytmp3`, `/ytmp4`,
  `/download`, `/v1/yt/play` and the KnightBot-compatible routes all benefit.
* Directly via `/v1/ytstream/*`, which returns the CDN links without storing anything.

Set `YTSTREAM_API_KEY` (comma / space / newline separated keys are rotated). Optional:
`YTSTREAM_HOST`, `YTSTREAM_DAILY_LIMIT`.
"""
import asyncio
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import httpx
from fastapi import APIRouter, HTTPException, Query

from .http import client
from .keypool import KeyPool

HOST = os.getenv("YTSTREAM_HOST", "ytstream-download-youtube-videos.p.rapidapi.com").strip()
BASE = f"https://{HOST}/dl"
POOL = KeyPool.from_env("YTSTREAM_API_KEY", "YTSTREAM_KEYS_FILE")
DAILY_LIMIT = int(os.getenv("YTSTREAM_DAILY_LIMIT", "0"))  # 0 = no local cap, RapidAPI enforces its own

router = APIRouter(prefix="/v1/ytstream", tags=["ytstream"])

VID_RE = re.compile(r"(?:v=|youtu\.be/|shorts/|embed/|live/)([A-Za-z0-9_-]{11})")
# Best first: 140 = AAC 128k (m4a, no transcode), 251 = Opus 160k, 250/249 = lower Opus.
AUDIO_ITAGS = [140, 251, 250, 249]
PROGRESSIVE = [18, 22, 17]  # muxed mp4 (360p, 720p, 144p): one file, no ffmpeg merge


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


def _formats(data: dict) -> list[dict]:
    out: list[dict] = []
    for key in ("formats", "adaptiveFormats"):
        out += [f for f in (data.get(key) or []) if isinstance(f, dict) and str(f.get("url", "")).startswith("http")]
    return out


def _is_audio(f: dict) -> bool:
    """Audio-only stream. A muxed MP4 also reports video/mp4, so it must not count here."""
    return str(f.get("mimeType", "")).startswith("audio/")


def _has_audio(f: dict) -> bool:
    """True for audio-only *and* muxed streams: YouTube tags muxed ones with audioQuality."""
    return _is_audio(f) or bool(f.get("audioQuality")) or int(f.get("itag") or 0) in PROGRESSIVE


def _is_video(f: dict) -> bool:
    return str(f.get("mimeType", "")).startswith("video/")


def pick_audio(data: dict) -> dict | None:
    fmts = _formats(data)
    for itag in AUDIO_ITAGS:
        for f in fmts:
            if int(f.get("itag") or 0) == itag and _is_audio(f):
                return f
    for f in fmts:
        if _is_audio(f):
            return f
    return None


def pick_video(data: dict, quality: int = 360) -> dict | None:
    """Prefer a single muxed MP4 (no ffmpeg merge on a small instance), else the closest video-only stream."""
    fmts = _formats(data)
    muxed = [f for f in fmts if _is_video(f) and _has_audio(f)]
    if muxed:
        def height(f):
            return int(f.get("height") or 0) or int(re.sub(r"\D", "", str(f.get("qualityLabel") or "0")) or 0)
        at_most = [f for f in muxed if height(f) and height(f) <= quality]
        return max(at_most, key=height) if at_most else min(muxed, key=lambda f: height(f) or 9999)
    video_only = [f for f in fmts if _is_video(f)]
    if not video_only:
        return None
    return min(video_only, key=lambda f: int(f.get("height") or 9999))


def _headers() -> dict:
    keys = POOL.ordered(1)
    if not keys:
        raise HTTPException(503, "YTStream is not configured (YTSTREAM_API_KEY)")
    return {"X-RapidAPI-Key": keys[0], "X-RapidAPI-Host": HOST, "Accept": "application/json"}


async def info(url: str) -> dict:
    """Raw `/dl` response for a video id or URL."""
    vid = video_id(url)
    if not vid:
        raise HTTPException(400, "YTStream needs a YouTube video id or URL")
    hdrs = _headers()
    try:
        r = await client().get(BASE, params={"id": vid}, headers=hdrs, timeout=45)
    except httpx.HTTPError as e:
        raise HTTPException(504, f"YTStream unreachable ({type(e).__name__})") from None
    if r.status_code == 429:
        POOL.mark_cool(hdrs["X-RapidAPI-Key"], 600, "quota reached")
        raise HTTPException(429, "YTStream quota reached for this key")
    if r.status_code in (401, 403):
        POOL.mark_cool(hdrs["X-RapidAPI-Key"], 3600, f"key rejected ({r.status_code})")
        raise HTTPException(502, "YTStream rejected the key (401/403): check YTSTREAM_API_KEY and the RapidAPI subscription")
    if r.status_code >= 400:
        raise HTTPException(502, f"YTStream HTTP {r.status_code}: {r.text[:200]}")
    data = r.json()
    if data.get("status") != "OK":
        raise HTTPException(502, f"YTStream could not read this video ({data.get('status')})")
    return data


async def _transcode(src: Path, dest: Path, kbps: int) -> bool:
    """AAC -> MP3 with the bundled ffmpeg. Returns False when ffmpeg is unavailable."""
    try:
        import imageio_ffmpeg
        exe = imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:  # noqa: BLE001
        return False

    def go():
        return subprocess.run([exe, "-y", "-loglevel", "error", "-threads", "1", "-i", str(src),
                               "-vn", "-ac", "2", "-b:a", f"{kbps}k", str(dest)],
                              capture_output=True, timeout=180)

    try:
        res = await asyncio.to_thread(go)
    except Exception:  # noqa: BLE001
        return False
    return res.returncode == 0 and dest.exists() and dest.stat().st_size > 0


async def fetch(url: str, kind: str, quality: int, max_minutes: int, container: str = "mp3"):
    """Backend for media._run: same return shape as knight.fetch -> (info, Path, ext)."""
    from .music import _fetch  # size-capped streaming downloader
    from .ytfallback import oembed

    data = await info(url)
    seconds = int(float(data.get("lengthSeconds") or 0))
    if max_minutes and seconds > max_minutes * 60:
        raise HTTPException(413, f"Video is {seconds // 60} min, longer than the {max_minutes} min limit")

    if kind == "audio":
        fmt = pick_audio(data)
        if not fmt:
            raise HTTPException(502, "YTStream returned no audio stream")
        work = Path(tempfile.mkdtemp(prefix="lb_yts_"))
        raw = work / "audio.m4a"
        try:
            await asyncio.wait_for(_fetch(fmt["url"], raw, "m4a"), timeout=240)
        except BaseException:
            shutil.rmtree(work, ignore_errors=True)
            raise
        if container == "mp3":
            mp3 = work / "audio.mp3"
            if await _transcode(raw, mp3, 128):
                raw.unlink(missing_ok=True)
                dest, ext = mp3, "mp3"
            else:
                dest, ext = raw, "m4a"  # no ffmpeg: hand back YouTube's own AAC
        else:
            dest, ext = raw, "m4a"
    else:
        fmt = pick_video(data, quality or 360)
        if not fmt:
            raise HTTPException(502, "YTStream returned no video stream")
        work = Path(tempfile.mkdtemp(prefix="lb_yts_"))
        dest = work / "video.mp4"
        try:
            await asyncio.wait_for(_fetch(fmt["url"], dest, "mp4"), timeout=240)
        except BaseException:
            shutil.rmtree(work, ignore_errors=True)
            raise
        ext = "mp4"

    try:
        meta = await oembed(_canonical(url))
        meta["duration"] = meta.get("duration") or seconds or None
    except Exception:  # noqa: BLE001
        thumbs = data.get("thumbnail") or []
        meta = {"title": data.get("title") or "media", "uploader": data.get("channelTitle"),
                "duration": seconds or None, "thumbnail": thumbs[0].get("url") if thumbs else None,
                "webpage_url": _canonical(url), "view_count": None}
    return meta, dest, ext


# ------------------------------------------------------------------ routes
@router.get("/status")
async def status():
    """Is YTStream configured, and what does the first key's quota look like? Never reveals a key."""
    return {"configured": POOL.configured(), "enabled": enabled(), "host": HOST, **POOL.status()}


@router.get("/links")
async def links(url: str = Query(..., description="YouTube URL or 11-char video id")):
    """Direct download links, nothing stored on this server. Handy for bots that fetch the file themselves."""
    data = await info(url)
    audio = pick_audio(data)
    video = pick_video(data, 360)
    thumbs = data.get("thumbnail") or []
    return {
        "success": True,
        "id": data.get("id"),
        "title": data.get("title"),
        "channel": data.get("channelTitle"),
        "duration": int(float(data.get("lengthSeconds") or 0)) or None,
        "thumbnail": thumbs[0].get("url") if thumbs else None,
        "audio": {"itag": audio.get("itag"), "mime": audio.get("mimeType"), "url": audio.get("url")} if audio else None,
        "video": {"itag": video.get("itag"), "quality": video.get("qualityLabel"),
                  "mime": video.get("mimeType"), "url": video.get("url")} if video else None,
        "expires_in_seconds": data.get("expiresInSeconds"),
        "served_by": "ytstream",
    }
