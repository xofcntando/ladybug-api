"""YT-API (RapidAPI, host `yt-api.p.rapidapi.com`) - YouTube metadata, search, channels, playlists,
comments, transcripts, subtitles, shorts, trending, hashtags and hosted download links.

The MCP block people paste into Claude/Cursor (`npx mcp-remote ... x-api-host: yt-api.p.rapidapi.com`)
is only a wrapper for AI clients. The service itself is plain REST:

    GET https://yt-api.p.rapidapi.com/<endpoint>?...
    headers: X-RapidAPI-Key, X-RapidAPI-Host

Used three ways:

* `/v1/ytrapid/*` (customer key): thin, cached pass-through for the data endpoints. Each route validates the
  required parameter, forwards only the parameters the provider documents, and accepts a full YouTube link
  wherever a video id is expected (and `@handle` wherever a channel id is expected).
* `/v1/ytrapid/links` (owner only): `/dl` answers with the full player response (`formats`,
  `adaptiveFormats`, same shape as YTStream), so it is returned as direct CDN links, nothing stored.
* Optionally as a backend in the engine chain (`media._run`, right after YTStream) when
  `YTRAPID_DOWNLOADS=1`. Off by default: the CDN links `/dl` returns carry an `ip=` parameter, i.e. they are
  bound to the network that asked (RapidAPI's), so downloading them from this server answers 403 unless
  the server egresses through the same address. Verified 2026-12-17: every link 403s from a different IP.
  Use `/links` when the *client* can fetch the file itself.

Set `YTRAPID_API_KEY` (the same RapidAPI key works for every host you are subscribed to; comma / space /
newline separated keys are rotated, a 429 key cools down for 10 min). Optional: `YTRAPID_HOST`,
`YTRAPID_CACHE_SECONDS` (default 600; every call is metered, so reads are cached), `YTRAPID_DOWNLOADS` (0/1).
"""
import asyncio
import os
import re
import shutil
import tempfile
from pathlib import Path
from urllib.parse import unquote

import httpx
from fastapi import APIRouter, HTTPException, Request

from .cache import TTLCache
from .http import client
from .keypool import KeyPool
from .ytstream import _transcode, pick_audio, pick_video

HOST = os.getenv("YTRAPID_HOST", "yt-api.p.rapidapi.com").strip()
BASE = f"https://{HOST}"
POOL = KeyPool.from_env("YTRAPID_API_KEY", "YTRAPID_KEYS_FILE")
CACHE_SECONDS = int(os.getenv("YTRAPID_CACHE_SECONDS", "600"))
_cache = TTLCache(maxsize=500, ttl=CACHE_SECONDS)

router = APIRouter(prefix="/v1/ytrapid", tags=["ytrapid"])
internal_router = APIRouter(prefix="/v1/ytrapid", tags=["ytrapid"])

VID_RE = re.compile(r"(?:v=|youtu\.be/|shorts/|embed/|live/)([A-Za-z0-9_-]{11})")
PL_RE = re.compile(r"[?&]list=([A-Za-z0-9_-]{10,60})")
COMMON = ["geo", "lang", "fields"]
CH = ("id", "forUsername", "token")

# route -> upstream path, documented params, required params (one of each group is enough),
# and which ids to normalise: "video" (link -> 11-char id), "playlist" (link -> list id), "channel" (@handle -> forUsername)
ENDPOINTS: dict[str, dict] = {
    "search": {"up": "/search", "params": ["query", "token", "type", "duration", "features", "upload_date", "sort_by", "local"],
               "need": [("query", "token")], "doc": "Search videos, channels and playlists. Page with the `continuation` token."},
    "suggest": {"up": "/suggest_queries", "params": ["query"], "need": [("query",)], "doc": "Search auto-complete."},
    "video": {"up": "/video/info", "params": ["id", "extend"], "need": [("id",)], "norm": {"id": "video"},
              "doc": "Title, description, views, likes, duration, keywords, channel, thumbnails."},
    "shorts": {"up": "/shorts/info", "params": ["id", "extend", "params"], "need": [("id",)], "norm": {"id": "video"},
               "doc": "Metadata for one YouTube Short."},
    "shorts/sequence": {"up": "/shorts/sequence", "params": ["id", "params"], "need": [("id", "params")], "norm": {"id": "video"},
                        "doc": "The next Shorts in the feed after a given Short."},
    "related": {"up": "/related", "params": ["id", "token"], "need": [("id", "token")], "norm": {"id": "video"},
                "doc": "Related videos or playlists."},
    "comments": {"up": "/comments", "params": ["id", "sort_by", "token"], "need": [("id", "token")], "norm": {"id": "video"},
                 "doc": "Comments with likes and reply counts (sort_by=top|newest)."},
    "transcript": {"up": "/get_transcript", "params": ["id", "lang", "params"], "need": [("id",)], "norm": {"id": "video"},
                   "doc": "Timed transcript segments (startMs, endMs, text).", "no_common": True},
    "subtitles": {"up": "/subtitles", "params": ["id", "lang", "format"], "need": [("id",)], "norm": {"id": "video"},
                  "doc": "Caption tracks and their download links.", "no_common": True},
    "subtitle": {"up": "/subtitle", "params": ["url", "format", "targetLang"], "need": [("url",)], "no_common": True,
                 "doc": "Convert / translate a caption track URL from /subtitles (format, targetLang)."},
    "playlist": {"up": "/playlist", "params": ["id", "token"], "need": [("id", "token")], "norm": {"id": "playlist"},
                 "doc": "Playlist details and videos."},
    "mix": {"up": "/mix", "params": ["id", "playlistId"], "need": [("id", "playlistId")], "norm": {"id": "video"},
            "doc": "YouTube Mix (auto playlist) for a video."},
    "trending": {"up": "/trending", "params": ["type"], "need": [], "doc": "Trending videos (type=now|music|games|movies)."},
    "hype": {"up": "/hype", "params": ["token"], "need": [], "doc": "Hyped videos."},
    "charts": {"up": "/charts", "params": ["type", "period", "endDate", "artistkgMid"], "need": [], "doc": "YouTube Music charts."},
    "hashtag": {"up": "/hashtag", "params": ["tag", "token", "type", "params"], "need": [("tag", "token")], "doc": "Videos for a hashtag."},
    "resolve": {"up": "/resolve", "params": ["url"], "need": [("url",)], "no_common": True,
                "doc": "Resolve a YouTube URL or @handle to its channel / video / playlist id."},
    "channel": {"up": "/channel/about", "params": ["id", "forUsername"], "need": [("id", "forUsername")], "norm": {"id": "channel"},
                "doc": "Channel details: title, description, subscribers, links, country."},
    "channel/home": {"up": "/channel/home", "params": ["id", "forUsername", "token", "params"], "need": [CH],
                     "norm": {"id": "channel"}, "doc": "Channel home tab."},
    "channel/videos": {"up": "/channel/videos", "params": ["id", "forUsername", "token", "sort_by", "local"],
                       "need": [CH], "norm": {"id": "channel"}, "doc": "Channel videos (sort_by=newest|popular|oldest)."},
    "channel/shorts": {"up": "/channel/shorts", "params": ["id", "forUsername", "token", "sort_by", "local"],
                       "need": [CH], "norm": {"id": "channel"}, "doc": "Channel Shorts."},
    "channel/livestreams": {"up": "/channel/liveStreams", "params": ["id", "forUsername", "token", "sort_by", "local"],
                            "need": [CH], "norm": {"id": "channel"}, "doc": "Channel live streams."},
    "channel/playlists": {"up": "/channel/playlists", "params": ["id", "forUsername", "token", "sort_by"],
                          "need": [CH], "norm": {"id": "channel"}, "doc": "Channel playlists."},
    "channel/community": {"up": "/channel/community", "params": ["id", "token"], "need": [("id", "token")], "norm": {"id": "channel"},
                          "doc": "Community posts of a channel."},
    "channel/channels": {"up": "/channel/channels", "params": ["id", "forUsername", "token"], "need": [CH],
                         "norm": {"id": "channel"}, "doc": "Featured channels of a channel."},
    "channel/store": {"up": "/channel/store", "params": ["id", "forUsername", "token"], "need": [CH],
                      "norm": {"id": "channel"}, "doc": "Merch store of a channel."},
    "channel/search": {"up": "/channel/search", "params": ["id", "forUsername", "query", "token"], "need": [("query", "token")],
                       "norm": {"id": "channel"}, "doc": "Search inside one channel."},
    "post": {"up": "/post/info", "params": ["id", "channelId"], "need": [("id",)], "doc": "One community post."},
    "post/comments": {"up": "/post/comments", "params": ["id", "channelId", "sort_by", "token"], "need": [("id", "token")],
                      "doc": "Comments on a community post."},
}


def enabled() -> bool:
    return POOL.enabled()


def downloads_enabled() -> bool:
    """Server-side download backend, opt-in because the provider's CDN links are IP-bound (see module docs)."""
    return enabled() and os.getenv("YTRAPID_DOWNLOADS", "0").strip().lower() in ("1", "true", "yes", "on")


def video_id(url_or_id: str | None) -> str | None:
    s = (url_or_id or "").strip()
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", s):
        return s
    m = VID_RE.search(s)
    return m[1] if m else None


def playlist_id(url_or_id: str | None) -> str | None:
    s = (url_or_id or "").strip()
    m = PL_RE.search(s)
    return m[1] if m else (s or None)


def _headers() -> dict:
    keys = POOL.ordered(1)
    if not keys:
        raise HTTPException(503, "YT-API is not configured (YTRAPID_API_KEY)")
    return {"X-RapidAPI-Key": keys[0], "X-RapidAPI-Host": HOST, "Accept": "application/json"}


async def call(path: str, params: dict | None = None, *, cache: bool = True, timeout: float = 60):
    """One metered upstream GET. Cached, key-rotating, and every failure becomes a clean HTTPException."""
    params = {k: v for k, v in (params or {}).items() if v not in (None, "")}
    ck = (path, tuple(sorted(params.items())))
    if cache:
        hit = _cache.get(ck)
        if hit is not None:
            return hit
    hdrs = _headers()
    try:
        r = await client().get(BASE + path, params=params, headers=hdrs, timeout=timeout)
    except httpx.HTTPError as e:
        raise HTTPException(504, f"YT-API unreachable ({type(e).__name__})") from None
    if r.status_code == 429:
        POOL.mark_cool(hdrs["X-RapidAPI-Key"], 600, "quota reached")
        raise HTTPException(429, "YT-API quota reached for this key")
    if r.status_code in (401, 403):
        POOL.mark_cool(hdrs["X-RapidAPI-Key"], 3600, f"key rejected ({r.status_code})")
        raise HTTPException(502, "YT-API rejected the key (401/403): check YTRAPID_API_KEY and the RapidAPI subscription")
    try:
        data = r.json()
    except ValueError:
        raise HTTPException(502, f"YT-API returned a non-JSON answer (HTTP {r.status_code})") from None
    failed = isinstance(data, dict) and (data.get("error") or str(data.get("status", "")).upper() == "FAIL")
    if r.status_code >= 400 or failed:
        msg = (data.get("error") or data.get("message") or data.get("reason")) if isinstance(data, dict) else None
        raise HTTPException(404 if r.status_code == 404 else 502, f"YT-API: {str(msg or r.text)[:200]}")
    if cache:
        _cache.set(ck, data)
    return data


# ------------------------------------------------------------------ routes (generated from ENDPOINTS)
def _normalise(spec: dict, q: dict) -> dict:
    for name, kind in (spec.get("norm") or {}).items():
        v = q.get(name)
        if not v:
            continue
        if kind == "video":
            q[name] = video_id(v) or v
        elif kind == "playlist":
            q[name] = playlist_id(v)
        elif kind == "channel":
            m = re.search(r"youtube\.com/(?:channel/)?(UC[A-Za-z0-9_-]{22})", v)
            if m:
                q[name] = m[1]
            elif v.startswith("@") or "youtube.com/@" in v:
                q.pop(name)
                q["forUsername"] = re.sub(r".*youtube\.com/", "", v).split("/")[0]
    return q


def _make(route: str, spec: dict):
    allowed = set(spec["params"]) | (set() if spec.get("no_common") else set(COMMON))

    async def handler(request: Request):
        q = {k: v for k, v in request.query_params.items() if k in allowed and v != ""}
        q = _normalise(spec, q)
        for group in spec["need"]:
            if not any(q.get(k) for k in group):
                raise HTTPException(400, "Missing parameter: " + " or ".join(group))
        return await call(spec["up"], q)

    handler.__name__ = "ytrapid_" + re.sub(r"\W", "_", route)
    required = {g[0] for g in spec["need"] if len(g) == 1}
    ordered = spec["params"] + [p for p in COMMON if p in allowed]
    params = [{"name": p, "in": "query", "required": p in required, "schema": {"type": "string"}} for p in ordered]
    router.add_api_route("/" + route, handler, methods=["GET"], summary=route.replace("/", " ").title(),
                         description=spec["doc"], openapi_extra={"parameters": params})


for _route, _spec in ENDPOINTS.items():
    _make(_route, _spec)


@router.get("/status")
async def status():
    """Key pool health and the route list. Never reveals a key; spends no quota."""
    return {"configured": POOL.configured(), "enabled": enabled(), "host": HOST, "cached": len(_cache),
            "routes": sorted("/v1/ytrapid/" + r for r in ENDPOINTS), **POOL.status()}


# ------------------------------------------------------------------ download links (owner only)
async def info(url: str) -> dict:
    """Raw `/dl` player response for a video id or URL (same shape as YTStream)."""
    vid = video_id(url)
    if not vid:
        raise HTTPException(400, "YT-API needs a YouTube video id or URL")
    data = await call("/dl", {"id": vid}, timeout=45)
    if not isinstance(data, dict) or str(data.get("status", "")).upper() != "OK":
        raise HTTPException(502, f"YT-API could not read this video ({data.get('status') if isinstance(data, dict) else 'bad answer'})")
    return data


@internal_router.get("/links")
async def links(url: str):
    """Direct download links, nothing stored on this server."""
    data = await info(url)
    audio, video = pick_audio(data), pick_video(data, 360)
    thumbs = data.get("thumbnail") or []
    m = re.search(r"[?&]ip=([^&]+)", (audio or video or {}).get("url", ""))
    ip = unquote(m[1]) if m else None
    return {
        "success": True, "id": data.get("id"), "title": data.get("title"), "channel": data.get("channelTitle"),
        "duration": int(float(data.get("lengthSeconds") or 0)) or None,
        "thumbnail": thumbs[-1].get("url") if thumbs else None,
        "audio": {"itag": audio.get("itag"), "mime": audio.get("mimeType"), "url": audio.get("url")} if audio else None,
        "video": {"itag": video.get("itag"), "quality": video.get("qualityLabel"),
                  "mime": video.get("mimeType"), "url": video.get("url")} if video else None,
        "expires_in_seconds": data.get("expiresInSeconds"), "served_by": "ytrapid",
        "bound_to_ip": ip,
        "note": "YouTube CDN links from this provider are bound to the IP that requested them (ip= in the URL), "
                "so they may answer 403 from another network.",
    }


async def fetch(url: str, kind: str, quality: int, max_minutes: int, container: str = "mp3"):
    """Backend for media._run: same return shape as knight.fetch -> (info, Path, ext)."""
    from .music import _fetch  # size-capped streaming downloader
    from .ytfallback import oembed

    data = await info(url)
    seconds = int(float(data.get("lengthSeconds") or 0))
    if max_minutes and seconds > max_minutes * 60:
        raise HTTPException(413, f"Video is {seconds // 60} min, longer than the {max_minutes} min limit")
    work = Path(tempfile.mkdtemp(prefix="lb_ytr_"))
    try:
        if kind == "audio":
            fmt = pick_audio(data)
            if not fmt:
                raise HTTPException(502, "YT-API returned no audio stream")
            raw = work / "audio.m4a"
            await asyncio.wait_for(_fetch(fmt["url"], raw, "m4a"), timeout=240)
            if container == "mp3":
                mp3 = work / "audio.mp3"
                if await _transcode(raw, mp3, 128):
                    raw.unlink(missing_ok=True)
                    dest, ext = mp3, "mp3"
                else:
                    dest, ext = raw, "m4a"  # no ffmpeg: hand back YouTube's own file
            else:
                dest, ext = raw, "m4a"
        else:
            fmt = pick_video(data, quality or 360)
            if not fmt:
                raise HTTPException(502, "YT-API returned no video stream")
            dest = work / "video.mp4"
            await asyncio.wait_for(_fetch(fmt["url"], dest, "mp4"), timeout=240)
            ext = "mp4"
    except BaseException:
        shutil.rmtree(work, ignore_errors=True)
        raise
    try:
        meta = await oembed(f"https://www.youtube.com/watch?v={video_id(url)}")
        meta["duration"] = meta.get("duration") or seconds or None
    except Exception:  # noqa: BLE001
        thumbs = data.get("thumbnail") or []
        meta = {"title": data.get("title") or "media", "uploader": data.get("channelTitle"), "duration": seconds or None,
                "thumbnail": thumbs[-1].get("url") if thumbs else None,
                "webpage_url": f"https://www.youtube.com/watch?v={video_id(url)}", "view_count": None}
    return meta, dest, ext
