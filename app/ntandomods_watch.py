"""Ntandomods Watch API: movies, TV shows and what is on TV right now. Free upstreams, no key, no owner-only gate.
TV data comes from TVmaze, movie data from Wikipedia (summary, poster, link).

    GET /v1/ntandomods/watch/shows/search?q=&limit=10        search TV shows
    GET /v1/ntandomods/watch/shows/{id}                      one show (with next and previous episode)
    GET /v1/ntandomods/watch/shows/{id}/episodes?season=     episode list
    GET /v1/ntandomods/watch/shows/{id}/cast                 cast
    GET /v1/ntandomods/watch/live/tv?country=US&date=        what airs on TV that day (broadcast and cable)
    GET /v1/ntandomods/watch/live/streaming?date=            what drops on streaming/web channels that day
    GET /v1/ntandomods/watch/live/now?country=US             what is on air right now
    GET /v1/ntandomods/watch/movies/search?q=&limit=8        search films (Wikipedia)
    GET /v1/ntandomods/watch/movies/info?title=              film summary, poster and link
"""
import re
from datetime import datetime, timedelta, timezone
from urllib.parse import quote

import httpx
from fastapi import APIRouter, HTTPException, Query

from .cache import TTLCache
from .http import client

router = APIRouter(prefix="/v1/ntandomods/watch", tags=["ntandomods-watch"])
UA = {"User-Agent": "LadybugAPI/1.1 (https://github.com/xofcntando/ladybug-api; ntandomods watch) python-httpx", "Accept": "application/json"}
_cache = TTLCache(maxsize=500)
TV = "https://api.tvmaze.com"
WIKI = "https://en.wikipedia.org"


async def _get(url: str, params: dict | None = None, ttl: int = 600, ok404: bool = False):
    key = f"w:{url}:{sorted((params or {}).items())}"
    if (hit := _cache.get(key)) is not None:
        return hit
    try:
        r = await client().get(url, params=params, headers=UA, timeout=15)
    except httpx.HTTPError as e:
        raise HTTPException(504, f"Upstream unreachable ({type(e).__name__})")
    if r.status_code == 404:
        if ok404:
            return None
        raise HTTPException(404, "not found")
    if r.status_code == 429:
        raise HTTPException(429, "Upstream rate limit, retry shortly")
    if r.status_code >= 400:
        raise HTTPException(502, f"Upstream error {r.status_code}")
    return _cache.set(key, r.json(), ttl)


def _text(html: str | None) -> str | None:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html or "")).strip() or None


def _show(s: dict) -> dict:
    return {
        "id": s["id"], "name": s["name"], "type": s.get("type"), "language": s.get("language"), "genres": s.get("genres"),
        "status": s.get("status"), "premiered": s.get("premiered"), "ended": s.get("ended"), "runtime_min": s.get("runtime") or s.get("averageRuntime"),
        "rating": (s.get("rating") or {}).get("average"), "network": ((s.get("network") or s.get("webChannel") or {}).get("name")),
        "country": ((s.get("network") or {}).get("country") or {}).get("name"), "schedule": s.get("schedule"),
        "summary": _text(s.get("summary")), "poster": (s.get("image") or {}).get("original"), "url": s.get("url"),
        "official_site": s.get("officialSite"), "imdb": (s.get("externals") or {}).get("imdb"),
    }


def _ep(e: dict) -> dict | None:
    if not e:
        return None
    return {"id": e["id"], "name": e.get("name"), "season": e.get("season"), "number": e.get("number"), "type": e.get("type"),
            "airdate": e.get("airdate"), "airtime": e.get("airtime"), "airstamp": e.get("airstamp"), "runtime_min": e.get("runtime"),
            "rating": (e.get("rating") or {}).get("average"), "summary": _text(e.get("summary")), "image": (e.get("image") or {}).get("original"),
            "url": e.get("url")}


def _sched(e: dict) -> dict:
    s = e.get("show") or e.get("_embedded", {}).get("show") or {}
    return {**_ep(e), "show": {"id": s.get("id"), "name": s.get("name"), "genres": s.get("genres"), "language": s.get("language"),
                              "network": (s.get("network") or s.get("webChannel") or {}).get("name"),
                              "poster": (s.get("image") or {}).get("medium"), "url": s.get("url")}}


def _date(date: str | None) -> str:
    if not date:
        return datetime.now(timezone.utc).date().isoformat()
    try:
        return datetime.strptime(date, "%Y-%m-%d").date().isoformat()
    except ValueError:
        raise HTTPException(400, "date must be YYYY-MM-DD")


# ------------------------------------------------------------------ shows --
@router.get("/shows/search")
async def shows_search(q: str = Query(min_length=1, max_length=100), limit: int = Query(10, ge=1, le=25)) -> dict:
    d = await _get(f"{TV}/search/shows", {"q": q})
    res = [{**_show(x["show"]), "match": round(x["score"], 3)} for x in d[:limit]]
    return {"query": q, "count": len(res), "results": res}


@router.get("/shows/{show_id}/episodes")
async def show_episodes(show_id: int, season: int | None = Query(None, ge=1, le=100)) -> dict:
    d = await _get(f"{TV}/shows/{show_id}/episodes", ttl=1800)
    eps = [_ep(e) for e in d if season is None or e.get("season") == season]
    return {"show_id": show_id, "count": len(eps), "episodes": eps}


@router.get("/shows/{show_id}/cast")
async def show_cast(show_id: int) -> dict:
    d = await _get(f"{TV}/shows/{show_id}/cast", ttl=3600)
    return {"show_id": show_id, "cast": [{"actor": c["person"]["name"], "character": c["character"]["name"],
                                          "photo": (c["person"].get("image") or {}).get("medium")} for c in d]}


@router.get("/shows/{show_id}")
async def show(show_id: int) -> dict:
    d = await _get(f"{TV}/shows/{show_id}?embed[]=nextepisode&embed[]=previousepisode", ttl=900)
    emb = d.get("_embedded") or {}
    return {**_show(d), "next_episode": _ep(emb.get("nextepisode")), "previous_episode": _ep(emb.get("previousepisode"))}


# ------------------------------------------------------------------- live --
@router.get("/live/tv")
async def live_tv(country: str = Query("US", pattern="^[A-Za-z]{2}$"), date: str | None = None, limit: int = Query(50, ge=1, le=200)) -> dict:
    day = _date(date)
    d = await _get(f"{TV}/schedule", {"country": country.upper(), "date": day}, ttl=600)
    res = [_sched(e) for e in d[:limit]]
    return {"country": country.upper(), "date": day, "total": len(d), "count": len(res), "results": res}


@router.get("/live/streaming")
async def live_streaming(date: str | None = None, limit: int = Query(50, ge=1, le=200)) -> dict:
    day = _date(date)
    d = await _get(f"{TV}/schedule/web", {"date": day}, ttl=600)
    res = [_sched(e) for e in d[:limit]]
    return {"date": day, "total": len(d), "count": len(res), "results": res}


@router.get("/live/now")
async def live_now(country: str = Query("US", pattern="^[A-Za-z]{2}$"), limit: int = Query(20, ge=1, le=100)) -> dict:
    now = datetime.now(timezone.utc)
    d = await _get(f"{TV}/schedule", {"country": country.upper(), "date": now.date().isoformat()}, ttl=300)
    on = []
    for e in d:
        try:
            start = datetime.fromisoformat(e["airstamp"])
        except (KeyError, ValueError, TypeError):
            continue
        end = start + timedelta(minutes=e.get("runtime") or 30)
        if start <= now < end:
            on.append({**_sched(e), "started_min_ago": int((now - start).total_seconds() // 60), "ends_in_min": int((end - now).total_seconds() // 60)})
    return {"country": country.upper(), "utc_now": now.isoformat(timespec="seconds"), "count": len(on[:limit]), "results": on[:limit]}


# ----------------------------------------------------------------- movies --
@router.get("/movies/search")
async def movies_search(q: str = Query(min_length=1, max_length=100), limit: int = Query(8, ge=1, le=20)) -> dict:
    d = await _get(f"{WIKI}/w/api.php", {
        "action": "query", "generator": "search", "gsrsearch": f"{q} film", "gsrlimit": limit, "prop": "pageimages|extracts|info",
        "piprop": "thumbnail", "pithumbsize": 500, "exintro": 1, "explaintext": 1, "exsentences": 3, "inprop": "url", "format": "json"}, ttl=3600)
    pages = sorted((d.get("query") or {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
    res = [{"title": p["title"], "summary": p.get("extract"), "poster": (p.get("thumbnail") or {}).get("source"), "url": p.get("fullurl")} for p in pages]
    return {"query": q, "count": len(res), "results": res}


@router.get("/movies/info")
async def movie_info(title: str = Query(min_length=1, max_length=120)) -> dict:
    d = await _get(f"{WIKI}/api/rest_v1/page/summary/{quote(title.replace(' ', '_'), safe='')}", {"redirect": "true"}, ttl=3600, ok404=True)
    if not d or d.get("type") == "disambiguation":
        # fall back to search for the best film match
        s = await movies_search(title, 1)
        if not s["results"]:
            raise HTTPException(404, "no film found for that title")
        return {**s["results"][0], "matched_by": "search"}
    return {"title": d.get("title"), "description": d.get("description"), "summary": d.get("extract"),
            "poster": (d.get("originalimage") or d.get("thumbnail") or {}).get("source"),
            "url": ((d.get("content_urls") or {}).get("desktop") or {}).get("page"), "wikidata": d.get("wikibase_item")}
