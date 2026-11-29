"""IMDb (RapidAPI "IMDb", host `imdb232.p.rapidapi.com`).

About 70 GET routes that wrap IMDb's own GraphQL, so every answer is `{"data": {...}}` in
IMDb's shape. The route list was read off the provider's MCP tool list. Verified live:

    GET /api/autocomplete?q=incep          -> {"d": [{id, l, y, q, rank, s, i:{imageUrl}}]}
    GET /api/title/get-overview?tt=tt...   -> ratings, metascore, plot, certificate, runtime, poster
    GET /api/title/get-<section>?tt=tt...  -> one section of a title page
    GET /api/actors/get-<section>?nm=nm... -> one section of a person page
    GET /api/title/get-chart-rankings?rankingsChartType=TOP_250
    GET /api/title/get-most-popular, /get-coming-soon, /api/news/get-by-category

Known provider gap: `/api/search` answers `PersistedQueryNotFound`, so `/v1/imdb/search` uses
autocomplete, which is what the IMDb site search box uses anyway.

Our routes (`/v1/imdb`): `search`, `title/{tt}` (slim summary), `title/{tt}/{section}` and
`name/{nm}/{section}` (raw section, whitelisted), `charts/top250`, `popular`, `coming-soon`,
`news`. The plan is small (about 500 calls a month), so answers are cached for a day.

Set `IMDB_API_KEY` (comma / space / newline separated keys are rotated). Optional: `IMDB_HOST`,
`IMDB_TIMEOUT` (default 30s), `IMDB_CACHE_MINUTES` (default 1440).
"""
import os
import re
from typing import Any

import httpx
from fastapi import APIRouter, HTTPException, Query

from .cache import TTLCache
from .http import client
from .keypool import KeyPool

HOST = os.getenv("IMDB_HOST", "imdb232.p.rapidapi.com").strip()
BASE = f"https://{HOST}"
POOL = KeyPool.from_env("IMDB_API_KEY", "IMDB_KEYS_FILE")
TIMEOUT = float(os.getenv("IMDB_TIMEOUT", "30"))
CACHE_MINUTES = int(os.getenv("IMDB_CACHE_MINUTES", "1440"))

router = APIRouter(prefix="/v1/imdb", tags=["imdb"])
_cache = TTLCache(maxsize=2048, ttl=CACHE_MINUTES * 60)

# friendly section -> provider path suffix
TITLE_SECTIONS: dict[str, str] = {
    "overview": "get-overview", "base": "get-base", "details": "get-details",
    "extended-details": "get-extended-details", "ratings": "get-ratings",
    "plot": "get-plot", "synopsis": "get-plot-synopsis", "taglines": "get-taglines",
    "genres": "get-genres", "keywords": "get-keywords", "interests": "get-interests",
    "cast": "get-top-cast-crew", "full-cast": "get-full-cast-crew", "principal-credits": "get-principal-credits",
    "reviews": "get-user-reviews", "reviews-summary": "get-user-reviews-summary",
    "critic-reviews": "get-critic-reviews", "trivia": "get-trivia", "goofs": "get-goofs",
    "quotes": "get-quotes", "crazy-credits": "get-crazy-credits", "did-you-know": "get-did-you-know",
    "alternate-versions": "get-alternate-versions", "awards": "get-awards-summary",
    "awards-full": "get-awards-full", "box-office": "get-box-office-summary",
    "images": "get-images", "similar": "get-more-like-this", "parents-guide": "get-parents-guide-summary",
    "parents-guide-full": "get-parents-guide-full", "release-dates": "get-release-dates",
    "akas": "get-akas", "filming-locations": "get-filming-locations", "technical-spec": "get-technical-spec",
    "spoken-languages": "get-spoken-languages", "countries-of-origin": "get-countries-of-origin",
    "seasons": "get-seasons", "episodes": "get-episodes-by-season", "news": "get-related-news",
    "release-expectation": "get-release-expectation", "chart-rankings": "get-chart-rankings",
}
NAME_SECTIONS: dict[str, str] = {
    "bio": "get-bio", "overview": "get-overview", "known-for": "get-known-for", "awards": "get-awards",
    "awards-summary": "get-awards-summary", "trivia": "get-trivia", "quotes": "get-quotes",
    "images": "get-images", "akas": "get-akas", "spouses": "get-spouses", "jobs": "get-jobs",
    "did-you-know": "get-did-you-know", "news": "get-related-news",
}
PASS = ("cursor", "limit", "season", "order", "sortBy", "spoiler")
NEWS_CATEGORIES = {"TOP", "MOVIE", "TV", "CELEBRITY", "INDIE"}
POPULAR_TYPES = {"ALL", "MOVIE", "TV"}
CHARTS = {"TOP_250", "TOP_250_TV", "TOP_250_ENGLISH", "BOTTOM_100", "MOVIEMETER", "TVMETER"}
TT = re.compile(r"tt\d{5,12}")
NM = re.compile(r"nm\d{5,12}")


def enabled() -> bool:
    return POOL.enabled()


def _tt(raw: str) -> str:
    tt = (raw or "").strip().lower()
    if not TT.fullmatch(tt):
        raise HTTPException(400, "title id must look like tt1375666")
    return tt


def _nm(raw: str) -> str:
    nm = (raw or "").strip().lower()
    if not NM.fullmatch(nm):
        raise HTTPException(400, "person id must look like nm0000138")
    return nm


def _graphql_error(data: Any) -> str | None:
    """The provider answers HTTP 200 with {"errors": [...]} or {"error": true, ...} on failure."""
    if not isinstance(data, dict):
        return None
    errs = data.get("errors")
    if isinstance(errs, list) and errs and not data.get("data"):
        return str((errs[0] or {}).get("message") or errs[0])[:200]
    if data.get("error") is True:
        msg = data.get("message")
        if isinstance(msg, dict) and msg.get("errors"):
            msg = msg["errors"][0].get("message")
        return str(msg)[:200]
    return None


async def _get(path: str, params: dict | None = None) -> Any:
    params = {k: v for k, v in (params or {}).items() if v not in (None, "")}
    ck = path + "?" + "&".join(f"{k}={params[k]}" for k in sorted(params))
    hit = _cache.get(ck)
    if hit is not None:
        return hit
    keys = POOL.ordered(3)
    if not keys:
        raise HTTPException(503, "IMDb is not configured (IMDB_API_KEY)")
    last: HTTPException | None = None
    for key in keys:
        hdrs = {"X-RapidAPI-Key": key, "X-RapidAPI-Host": HOST, "Accept": "application/json"}
        try:
            r = await client().get(BASE + path, params=params, headers=hdrs, timeout=TIMEOUT)
        except httpx.TimeoutException:
            raise HTTPException(504, f"IMDb service timed out after {int(TIMEOUT)}s") from None
        except httpx.HTTPError as exc:
            raise HTTPException(502, f"IMDb service unreachable ({type(exc).__name__})") from None
        if r.status_code == 429:
            POOL.mark_cool(key, 900, "quota or rate limit reached")
            last = HTTPException(429, "IMDb quota reached for this key, try again later")
            continue
        if r.status_code in (401, 403):
            POOL.mark_cool(key, 3600, f"key rejected ({r.status_code})")
            last = HTTPException(502, "IMDb service rejected the key (401/403): check IMDB_API_KEY "
                                      "and the RapidAPI subscription")
            continue
        try:
            data = r.json()
        except ValueError:
            raise HTTPException(502, f"IMDb service sent non-JSON: {r.text[:200]}") from None
        if r.status_code >= 400 or _graphql_error(data):
            raise HTTPException(404 if r.status_code == 404 else 502,
                                f"IMDb service error: {_graphql_error(data) or r.text[:200]}")
        _cache.set(ck, data)
        return data
    raise last or HTTPException(503, "IMDb is not configured (IMDB_API_KEY)")


def _passthrough(**given: Any) -> dict:
    return {k: v for k, v in given.items() if k in PASS and v not in (None, "")}


def slim_title(data: dict) -> dict:
    """Flatten get-overview into the fields people actually want."""
    t = (data.get("data") or {}).get("title") or {}
    if not t:
        raise HTTPException(404, "title not found")

    def dig(obj: Any, *path: str) -> Any:
        for p in path:
            obj = obj.get(p) if isinstance(obj, dict) else None
        return obj

    secs = dig(t, "runtime", "seconds")
    return {
        "id": t.get("id"), "title": dig(t, "titleText", "text"),
        "original_title": dig(t, "originalTitleText", "text"),
        "type": dig(t, "titleType", "text"), "is_series": dig(t, "titleType", "isSeries"),
        "year": dig(t, "releaseYear", "year"), "end_year": dig(t, "releaseYear", "endYear"),
        "rating": dig(t, "ratingsSummary", "aggregateRating"), "votes": dig(t, "ratingsSummary", "voteCount"),
        "metascore": dig(t, "metacritic", "metascore", "score"),
        "plot": dig(t, "plot", "plotText", "plainText"),
        "certificate": dig(t, "certificate", "rating"),
        "certificate_reason": dig(t, "certificate", "ratingReason"),
        "runtime_minutes": round(secs / 60) if isinstance(secs, (int, float)) else None,
        "poster": dig(t, "primaryImage", "url"),
        "user_reviews": dig(t, "reviews", "total"),
        "release_date": "-".join(str(x) for x in (dig(t, "releaseDate", "year"), dig(t, "releaseDate", "month"),
                                                   dig(t, "releaseDate", "day")) if x) or None,
        "status": dig(t, "productionStatus", "currentProductionStage", "text"),
        "url": f"https://www.imdb.com/title/{t.get('id')}/",
    }


@router.get("/status")
async def status() -> dict:
    return {"configured": POOL.configured(), "enabled": POOL.enabled(), "host": HOST, **POOL.status()}


@router.get("/search")
async def search(q: str = Query(..., min_length=1, max_length=120)) -> dict:
    """Search titles and people (IMDb's own autocomplete)."""
    data = await _get("/api/autocomplete", {"q": q.strip()})
    out = []
    for item in (data.get("d") if isinstance(data, dict) else None) or []:
        iid = item.get("id", "")
        out.append({"id": iid, "kind": "person" if iid.startswith("nm") else "title" if iid.startswith("tt") else "other",
                    "title": item.get("l"), "year": item.get("y"), "type": item.get("q"),
                    "rank": item.get("rank"), "starring": item.get("s"),
                    "poster": (item.get("i") or {}).get("imageUrl"),
                    "url": f"https://www.imdb.com/{'name' if iid.startswith('nm') else 'title'}/{iid}/"
                    if iid[:2] in ("tt", "nm") else None})
    return {"query": q, "count": len(out), "results": out}


@router.get("/title/{tt}")
async def title(tt: str, raw: bool = Query(False, description="true returns IMDb's full overview document")) -> dict:
    data = await _get("/api/title/get-overview", {"tt": _tt(tt)})
    return data if raw else slim_title(data)


@router.get("/title/{tt}/{section}")
async def title_section(tt: str, section: str, cursor: str | None = None, limit: int | None = Query(None, ge=1, le=100),
                        season: int | None = Query(None, ge=1), order: str | None = None,
                        sortBy: str | None = None, spoiler: str | None = None) -> dict:
    """One section of a title page (cast, reviews, trivia, ...). `GET /v1/imdb/sections` lists them."""
    path = TITLE_SECTIONS.get(section)
    if not path:
        raise HTTPException(404, f"unknown section '{section}'. Options: {', '.join(sorted(TITLE_SECTIONS))}")
    if section == "episodes" and not season:
        raise HTTPException(400, "episodes needs `season`, for example ?season=1")
    return await _get(f"/api/title/{path}", {"tt": _tt(tt), **_passthrough(
        cursor=cursor, limit=limit, season=season, order=order, sortBy=sortBy, spoiler=spoiler)})


@router.get("/name/{nm}")
async def name_bio(nm: str) -> dict:
    return await _get("/api/actors/get-bio", {"nm": _nm(nm)})


@router.get("/name/{nm}/{section}")
async def name_section(nm: str, section: str, cursor: str | None = None,
                       limit: int | None = Query(None, ge=1, le=100)) -> dict:
    path = NAME_SECTIONS.get(section)
    if not path:
        raise HTTPException(404, f"unknown section '{section}'. Options: {', '.join(sorted(NAME_SECTIONS))}")
    return await _get(f"/api/actors/{path}", {"nm": _nm(nm), **_passthrough(cursor=cursor, limit=limit)})


@router.get("/sections")
async def sections() -> dict:
    return {"title": sorted(TITLE_SECTIONS), "name": sorted(NAME_SECTIONS)}


@router.get("/charts/{chart}")
async def chart(chart: str, limit: int = Query(20, ge=1, le=250)) -> dict:
    """chart: top250 (default IMDb Top 250) or one of TOP_250_TV, TOP_250_ENGLISH, BOTTOM_100, MOVIEMETER, TVMETER."""
    kind = "TOP_250" if chart.lower() in ("top250", "top-250") else chart.upper()
    if kind not in CHARTS:
        raise HTTPException(400, f"chart must be top250 or one of {', '.join(sorted(CHARTS))}")
    return await _get("/api/title/get-chart-rankings", {"rankingsChartType": kind, "limit": limit})


@router.get("/popular")
async def popular(type: str = Query("ALL", description="ALL | MOVIE | TV"), limit: int = Query(20, ge=1, le=100)) -> dict:
    kind = type.upper()
    if kind not in POPULAR_TYPES:
        raise HTTPException(400, "type must be ALL, MOVIE or TV")
    return await _get("/api/title/get-most-popular", {"topMeterTitlesType": kind, "limit": limit})


@router.get("/popular-people")
async def popular_people(limit: int = Query(25, ge=1, le=100)) -> dict:
    return await _get("/api/actors/get-most-popular", {"limit": limit})


@router.get("/coming-soon")
async def coming_soon(type: str = Query("MOVIE", description="MOVIE | TV"), limit: int = Query(20, ge=1, le=100),
                      cursor: str | None = None) -> dict:
    kind = type.upper()
    if kind not in ("MOVIE", "TV"):
        raise HTTPException(400, "type must be MOVIE or TV")
    return await _get("/api/title/get-coming-soon", {"comingSoonType": kind, "limit": limit, "cursor": cursor})


@router.get("/news")
async def news(category: str = Query("TOP"), limit: int = Query(25, ge=1, le=100), cursor: str | None = None) -> dict:
    cat = category.upper()
    if cat not in NEWS_CATEGORIES:
        raise HTTPException(400, f"category must be one of {', '.join(sorted(NEWS_CATEGORIES))}")
    return await _get("/api/news/get-by-category", {"category": cat, "limit": limit, "cursor": cursor})
