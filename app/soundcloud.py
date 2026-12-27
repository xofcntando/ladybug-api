"""SoundCloud Scraper (RapidAPI `soundcloud-scraper.p.rapidapi.com`): search, users, tracks, playlists, comments.

    GET /v1/soundcloud/{tool}?...   -> the provider's JSON, results cached `SOUNDCLOUD_CACHE_MINUTES` (default 10)

`tool` maps to a provider route (see TOOLS); only the parameters listed for that tool are forwarded.
Key: `SOUNDCLOUD_API_KEY` (falls back to `RAPIDAPI_KEY`). `track_metadata` with `download` and `lyrics` are
billed at a higher tier by the provider, so they are owner-only unless `SOUNDCLOUD_PUBLIC_PREMIUM=1`.
"""
import hashlib
import os

from fastapi import APIRouter, HTTPException, Request

from .cache import TTLCache
from .rapidhub import Hub
from .security import require_internal

HUB = Hub("SoundCloud", "SOUNDCLOUD", "soundcloud-scraper.p.rapidapi.com")
POOL = HUB.pool
_cache = TTLCache(maxsize=512, ttl=float(os.getenv("SOUNDCLOUD_CACHE_MINUTES", "10")) * 60)
PUBLIC_PREMIUM = os.getenv("SOUNDCLOUD_PUBLIC_PREMIUM", "0") == "1"

_PAGE = ("limit", "offset")
_TOKEN = ("limit", "offsetToken")
# tool -> (provider path, required param, allowed params)
TOOLS: dict[str, tuple[str, str | None, tuple[str, ...]]] = {
    "search_tracks": ("/v1/search/tracks", "term", ("term", "addedIn", "duration", "genreOrTag", "goPlus", "license") + _PAGE),
    "search_playlists": ("/v1/search/playlists", "term", ("term", "genreOrTag") + _PAGE),
    "search_albums": ("/v1/search/albums", "term", ("term", "genreOrTag") + _PAGE),
    "search_users": ("/v1/search/users", "term", ("term", "place") + _PAGE),
    "autocomplete": ("/v1/search/autocomplete", "term", ("term",)),
    "home": ("/v1/home/details", None, ()),
    "station": ("/v1/station/details", "stationUrl", ("stationUrl",)),
    "user_profile": ("/v1/user/profile", "user", ("user",)),
    "user_tracks": ("/v1/user/tracks", "user", ("user",) + _TOKEN),
    "user_popular_tracks": ("/v1/user/toptracks", "user", ("user",)),
    "user_albums": ("/v1/user/albums", "user", ("user",) + _PAGE),
    "user_playlists": ("/v1/user/playlists", "user", ("user",) + _PAGE),
    "user_likes": ("/v1/user/likes", "user", ("user",) + _TOKEN),
    "user_reposts": ("/v1/user/reposts", "user", ("user",) + _TOKEN),
    "user_comments": ("/v1/user/comments", "user", ("user",) + _TOKEN),
    "user_followers": ("/v1/user/followers", "user", ("user",) + _TOKEN),
    "user_followings": ("/v1/user/followings", "user", ("user",) + _TOKEN),
    "track_metadata": ("/v1/track/metadata", "track", ("track", "download")),
    "track_comments": ("/v1/track/comments", "track", ("track", "filterReplies") + _PAGE),
    "track_lyrics": ("/v1/track/lyrics", "track", ("track", "candidate", "delay", "format")),
    "playlist_metadata": ("/v1/playlist/metadata", "playlist", ("playlist",)),
    "playlist_tracks": ("/v1/playlist/tracks", "playlist", ("playlist",) + _PAGE),
}
PREMIUM = {"track_lyrics"}

router = APIRouter(prefix="/v1/soundcloud", tags=["soundcloud"])


def build_params(tool: str, query: dict) -> tuple[str, dict]:
    if tool not in TOOLS:
        raise HTTPException(404, f"Unknown tool '{tool}'. Use one of: {', '.join(TOOLS)}")
    path, required, allowed = TOOLS[tool]
    params = {k: str(v) for k, v in query.items() if k in allowed and str(v).strip() != ""}
    if required and required not in params:
        raise HTTPException(400, f"`{required}` is required for {tool}")
    return path, params


@router.get("/status")
async def status():
    return HUB.status(tools=list(TOOLS), premium=sorted(PREMIUM) + ["track_metadata with download"])


@router.get("/{tool}")
async def run(tool: str, request: Request) -> dict:
    """Run a SoundCloud tool. Pass the provider's query parameters straight through (`term`, `user`, `track`, `limit`, ...)."""
    path, params = build_params(tool, dict(request.query_params))
    if (tool in PREMIUM or (tool == "track_metadata" and "download" in params)) and not PUBLIC_PREMIUM \
            and True:
        await require_internal(request, request.headers.get("X-API-Key"), request.query_params.get("apikey"))
    ck = hashlib.sha256((path + repr(sorted(params.items()))).encode()).hexdigest()
    hit = _cache.get(ck)
    if hit is not None:
        return {**hit, "cached": True}
    data = await HUB.call("GET", path, params=params)
    out = data if isinstance(data, dict) else {"result": data}
    _cache.set(ck, out)
    return {**out, "cached": False}
