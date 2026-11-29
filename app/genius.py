"""Genius song lyrics (RapidAPI, host `genius-song-lyrics1.p.rapidapi.com`).

Genius' own public JSON API, resold through RapidAPI. Every route is a GET with a trailing
slash (the paths come from the provider's MCP tool list):

    GET /search/?q=<query>&per_page=5&page=1
    GET /song/details/?id=<song id>
    GET /song/lyrics/?id=<song id>&text_format=plain|html|both
    GET /song/recommendations/?id=<song id>
    GET /artist/details/?id=<artist id>
    GET /artist/songs/?id=<artist id>&sort=title|popularity&per_page=20&page=1
    GET /album/details/?id=<album id>
    GET /chart/songs/?time_period=day|week|month|all_time&chart_genre=all&per_page=20&page=1
    headers: X-RapidAPI-Key, X-RapidAPI-Host

The lyrics document nests twice — `{"lyrics": {"lyrics": {"body": {"plain": "...", "html": "..."}}}}` —
so `lyrics_of()` flattens it. Everything is cached for `GENIUS_CACHE_MINUTES` (default 720)
because lyrics never change and the BASIC plan is metered per request.

Set `GENIUS_API_KEY` (comma / space / newline separated keys are rotated). Optional:
`GENIUS_HOST`, `GENIUS_CACHE_MINUTES`, `GENIUS_TIMEOUT`.
"""
import os
from typing import Any

import httpx
from fastapi import APIRouter, HTTPException, Query

from .cache import TTLCache
from .http import client
from .keypool import KeyPool

HOST = os.getenv("GENIUS_HOST", "genius-song-lyrics1.p.rapidapi.com").strip()
BASE = f"https://{HOST}"
POOL = KeyPool.from_env("GENIUS_API_KEY", "GENIUS_KEYS_FILE")
CACHE_MINUTES = int(os.getenv("GENIUS_CACHE_MINUTES", "720"))
TIMEOUT = float(os.getenv("GENIUS_TIMEOUT", "30"))

router = APIRouter(prefix="/v1/genius", tags=["genius"])
_cache = TTLCache(maxsize=2048, ttl=CACHE_MINUTES * 60)


def enabled() -> bool:
    return POOL.enabled()


def _headers() -> dict:
    keys = POOL.ordered(1)
    if not keys:
        raise HTTPException(503, "Genius is not configured (GENIUS_API_KEY)")
    return {"X-RapidAPI-Key": keys[0], "X-RapidAPI-Host": HOST}


def _check(r: httpx.Response, hdrs: dict) -> Any:
    key = hdrs["X-RapidAPI-Key"]
    if r.status_code == 429:
        POOL.mark_cool(key, 600, "quota reached")
        raise HTTPException(429, "Genius quota reached for this key")
    if r.status_code in (401, 403):
        POOL.mark_cool(key, 3600, f"key rejected ({r.status_code})")
        raise HTTPException(502, "Genius rejected the key (401/403): check GENIUS_API_KEY "
                                 "and the RapidAPI subscription")
    if r.status_code == 404:
        raise HTTPException(404, "Genius has nothing for that id")
    if r.status_code >= 400:
        detail = ""
        try:
            body = r.json()
            detail = str(body.get("message") or body.get("error") or body)[:200]
        except ValueError:
            detail = r.text[:200]
        raise HTTPException(502, f"Genius HTTP {r.status_code}: {detail}")
    try:
        return r.json()
    except ValueError:
        raise HTTPException(502, f"Genius sent non-JSON: {r.text[:200]}") from None


async def _get(path: str, params: dict, cache: bool = True) -> Any:
    clean = {k: v for k, v in params.items() if v not in (None, "")}
    ck = path + "?" + "&".join(f"{k}={clean[k]}" for k in sorted(clean))
    if cache:
        hit = _cache.get(ck)
        if hit is not None:
            return hit
    hdrs = _headers()
    try:
        r = await client().get(BASE + path, params=clean, headers=hdrs, timeout=TIMEOUT)
    except httpx.TimeoutException:
        raise HTTPException(504, f"Genius timed out after {int(TIMEOUT)}s") from None
    except httpx.HTTPError as exc:
        raise HTTPException(502, f"Genius unreachable: {exc}") from None
    data = _check(r, hdrs)
    if cache:
        _cache.set(ck, data)
    return data


def _date(result: dict) -> str | None:
    comps = result.get("release_date_components") or {}
    if comps.get("year"):
        return "-".join(f"{comps[k]:02d}" if k != "year" else str(comps[k])
                        for k in ("year", "month", "day") if comps.get(k))
    return result.get("release_date_for_display")


def song_of(result: dict) -> dict:
    """Trim a Genius song document down to what a lyrics screen actually renders."""
    if not isinstance(result, dict) or not result:
        return {}
    artist = result.get("primary_artist") or {}
    album = result.get("album") or {}
    stats = result.get("stats") or {}
    return {
        "id": result.get("id"),
        "title": result.get("title") or result.get("title_with_featured"),
        "title_with_featured": result.get("title_with_featured"),
        "artist": result.get("artist_names") or artist.get("name"),
        "artist_id": artist.get("id"),
        "album": album.get("name"),
        "album_id": album.get("id"),
        "release_date": _date(result),
        "url": result.get("url") or (f"https://genius.com{result['path']}" if result.get("path") else None),
        "image": result.get("song_art_image_url") or result.get("header_image_url"),
        "thumbnail": result.get("song_art_image_thumbnail_url") or result.get("header_image_thumbnail_url"),
        "instrumental": result.get("instrumental"),
        "language": result.get("language"),
        "lyrics_state": result.get("lyrics_state"),
        "pageviews": stats.get("pageviews"),
        "hot": result.get("hot"),
    }


def lyrics_of(data: Any) -> dict:
    """Flatten `{"lyrics": {"lyrics": {"body": {...}}}}` into `{plain, html}`."""
    node = data
    for _ in range(4):
        if isinstance(node, dict) and isinstance(node.get("lyrics"), (dict, str)):
            node = node["lyrics"]
        else:
            break
    body = node.get("body") if isinstance(node, dict) else None
    if isinstance(body, str):
        return {"plain": body, "html": None}
    if isinstance(body, dict):
        return {"plain": body.get("plain"), "html": body.get("html")}
    if isinstance(node, str):
        return {"plain": node, "html": None}
    return {"plain": None, "html": None}


@router.get("/status")
async def status() -> dict:
    return {"configured": POOL.configured(), "enabled": POOL.enabled(), "host": HOST,
            "cache_minutes": CACHE_MINUTES, **POOL.status()}


@router.get("/search")
async def search(q: str = Query(..., min_length=1), per_page: int = Query(5, ge=1, le=20),
                 page: int = Query(1, ge=1), songs_only: bool = Query(True)) -> dict:
    data = await _get("/search/", {"q": q, "per_page": per_page, "page": page})
    hits = (data.get("hits") or []) if isinstance(data, dict) else []
    out = []
    for hit in hits:
        if not isinstance(hit, dict):
            continue
        kind = hit.get("type") or hit.get("index")
        if songs_only and kind != "song":
            continue
        out.append({"type": kind, "song": song_of(hit.get("result") or {})})
    return {"query": q, "page": page, "count": len(out), "results": out}


@router.get("/song")
async def song(id: int = Query(..., ge=1)) -> dict:
    data = await _get("/song/details/", {"id": id})
    doc = data.get("song") if isinstance(data, dict) else None
    if not doc:
        raise HTTPException(404, "Genius has nothing for that id")
    return {"song": song_of(doc), "raw": doc}


@router.get("/lyrics")
async def lyrics(id: int | None = Query(None, ge=1), q: str | None = Query(None),
                 text_format: str = Query("plain", pattern="^(plain|html|both)$")) -> dict:
    """Lyrics by song id, or by search term (`q`) when you do not know the id yet."""
    resolved_from = "id"
    if not id:
        if not q:
            raise HTTPException(400, "send `id` (song id) or `q` (search term)")
        found = await search(q=q, per_page=1, page=1, songs_only=True)
        if not found["results"]:
            raise HTTPException(404, f"no song matched {q!r}")
        id = found["results"][0]["song"]["id"]
        resolved_from = "search"
    data = await _get("/song/lyrics/", {"id": id, "text_format": text_format})
    body = lyrics_of(data)
    if not body["plain"] and not body["html"]:
        raise HTTPException(404, "Genius has no lyrics text for that song")
    doc = data.get("lyrics") if isinstance(data, dict) else {}
    doc = doc if isinstance(doc, dict) else {}
    # the lyrics document carries only `song_id`/`path`, so the title comes from song details
    meta = song_of(doc.get("song") or {})
    if not meta.get("title"):
        try:
            details = await _get("/song/details/", {"id": doc.get("song_id") or id})
            meta = song_of((details.get("song") if isinstance(details, dict) else None) or {})
        except HTTPException:
            meta = {}
    return {"id": id, "resolved_from": resolved_from, "text_format": text_format,
            "title": meta.get("title"), "artist": meta.get("artist"),
            "album": meta.get("album"), "release_date": meta.get("release_date"),
            "image": meta.get("image"), "url": meta.get("url") or
            (f"https://genius.com{doc['path']}" if doc.get("path") else None), **body}


@router.get("/recommendations")
async def recommendations(id: int = Query(..., ge=1), per_page: int = Query(5, ge=1, le=20)) -> dict:
    data = await _get("/song/recommendations/", {"id": id, "per_page": per_page})
    recs = data.get("recommendations") if isinstance(data, dict) else None
    songs = []
    for rec in recs or []:
        if isinstance(rec, dict):
            songs.append(song_of(rec.get("song") or rec))
    return {"id": id, "count": len(songs), "songs": songs}


@router.get("/artist")
async def artist(id: int = Query(..., ge=1), songs: bool = Query(True),
                 per_page: int = Query(10, ge=1, le=20), page: int = Query(1, ge=1)) -> dict:
    data = await _get("/artist/details/", {"id": id})
    doc = data.get("artist") if isinstance(data, dict) else None
    if not doc:
        raise HTTPException(404, "Genius has nothing for that id")
    out = {"id": doc.get("id"), "name": doc.get("name"), "url": doc.get("url"),
           "image": doc.get("image_url"), "header_image": doc.get("header_image_url"),
           "followers": doc.get("followers_count"), "iq": doc.get("iq"),
           "alternate_names": doc.get("alternate_names") or [],
           "description": (doc.get("description") or {}).get("plain")}
    if songs:
        listing = await _get("/artist/songs/", {"id": id, "per_page": per_page, "page": page,
                                                "sort": "popularity"})
        items = listing.get("songs") if isinstance(listing, dict) else None
        out["songs"] = [song_of(s) for s in (items or []) if isinstance(s, dict)]
    return out


@router.get("/album")
async def album(id: int = Query(..., ge=1)) -> dict:
    data = await _get("/album/details/", {"id": id})
    doc = data.get("album") if isinstance(data, dict) else None
    if not doc:
        raise HTTPException(404, "Genius has nothing for that id")
    tracks = doc.get("song_performances") or doc.get("tracks") or []
    songs = []
    for track in tracks:
        if isinstance(track, dict):
            songs.append(song_of(track.get("song") or track))
    names = doc.get("artist_names") or []
    return {"id": doc.get("id"), "name": doc.get("name") or doc.get("full_title"),
            "artist": doc.get("artist") or (names[0] if names else None),
            "url": doc.get("url"), "image": doc.get("cover_art_url") or doc.get("cover_art_thumbnail_url"),
            "release_date": _date(doc), "tracks": songs}


@router.get("/chart")
async def chart(time_period: str = Query("day", pattern="^(day|week|month|all_time)$"),
                chart_genre: str = Query("all"), per_page: int = Query(20, ge=1, le=50),
                page: int = Query(1, ge=1)) -> dict:
    data = await _get("/chart/songs/", {"time_period": time_period, "chart_genre": chart_genre,
                                        "per_page": per_page, "page": page})
    items = (data.get("chart_items") or data.get("songs") or []) if isinstance(data, dict) else []
    songs = []
    for item in items:
        if isinstance(item, dict):
            songs.append(song_of(item.get("item") or item.get("song") or item))
    return {"time_period": time_period, "chart_genre": chart_genre, "page": page,
            "count": len(songs), "songs": songs}
