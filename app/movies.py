"""Movie & TV API: where to stream anything (RapidAPI "Streaming Availability", v4).

Host `streaming-availability.p.rapidapi.com`, headers `X-RapidAPI-Key` / `X-RapidAPI-Host`.
Provider routes used (all GET, all verified against the live service):

    /shows/search/title?title=&country=      -> [show]
    /shows/{imdb id | movie/<tmdb> | tv/<tmdb> | provider id}?country=   -> show
    /shows/search/filters?country=&catalogs=&genres=&order_by=...        -> {shows, hasMore, nextCursor}
    /shows/top?country=&service=&show_type=  -> [show]
    /changes?change_type=&country=&service=&type=   -> {changes, shows, hasMore, nextCursor}
    /genres, /countries, /countries/{cc}

Our routes live under `/v1/movies`. On top of straight pass-through there is `/where`, which
answers the question people actually ask ("where can I watch Inception?") with a slim list of
services grouped by how you get it (subscription / rent / buy / free / addon).

The free plan is small (about 1000 calls a month), so everything is cached for a long time:
catalogue facts for a day, "what's new / top" lists for an hour.

Set `MOVIES_API_KEY` (comma / space / newline separated keys are rotated). Optional:
`MOVIES_HOST`, `MOVIES_TIMEOUT` (default 30s), `MOVIES_CACHE_MINUTES` (default 1440).
"""
import os
import re
from typing import Any

import httpx
from fastapi import APIRouter, HTTPException, Query

from .cache import TTLCache
from .http import client
from .keypool import KeyPool

HOST = os.getenv("MOVIES_HOST", "streaming-availability.p.rapidapi.com").strip()
BASE = f"https://{HOST}"
POOL = KeyPool.from_env("MOVIES_API_KEY", "MOVIES_KEYS_FILE")
TIMEOUT = float(os.getenv("MOVIES_TIMEOUT", "30"))
CACHE_MINUTES = int(os.getenv("MOVIES_CACHE_MINUTES", "1440"))
SHORT_CACHE_SECONDS = 3600

router = APIRouter(prefix="/v1/movies", tags=["movies"])
_cache = TTLCache(maxsize=2048, ttl=CACHE_MINUTES * 60)
_short = TTLCache(maxsize=512, ttl=SHORT_CACHE_SECONDS)

SHOW_TYPES = {"movie", "series"}
ORDER_BY = {"original_title", "release_date", "rating", "popularity_alltime", "popularity_1year",
            "popularity_1month", "popularity_1week"}
CHANGE_TYPES = {"new", "removed", "updated", "upcoming", "expiring"}
STREAM_TYPES = ("subscription", "free", "rent", "buy", "addon")


def enabled() -> bool:
    return POOL.enabled()


def country_code(raw: str) -> str:
    cc = (raw or "").strip().lower()
    if not re.fullmatch(r"[a-z]{2}", cc):
        raise HTTPException(400, "country must be a 2-letter code such as us, gb or hu")
    return cc


def _clean(params: dict) -> dict:
    """Drop empty values; booleans become the lowercase strings the provider expects."""
    out = {}
    for k, v in params.items():
        if v is None or v == "":
            continue
        out[k] = str(v).lower() if isinstance(v, bool) else v
    return out


async def _get(path: str, params: dict | None = None, short: bool = False) -> Any:
    params = _clean(params or {})
    cache = _short if short else _cache
    ck = path + "?" + "&".join(f"{k}={params[k]}" for k in sorted(params))
    hit = cache.get(ck)
    if hit is not None:
        return hit

    keys = POOL.ordered(3)
    if not keys:
        raise HTTPException(503, "Movies is not configured (MOVIES_API_KEY)")

    last: HTTPException | None = None
    for key in keys:  # rotate to the next key when one is out of quota or rejected
        hdrs = {"X-RapidAPI-Key": key, "X-RapidAPI-Host": HOST, "Accept": "application/json"}
        try:
            r = await client().get(BASE + path, params=params, headers=hdrs, timeout=TIMEOUT)
        except httpx.TimeoutException:
            raise HTTPException(504, f"Movies service timed out after {int(TIMEOUT)}s") from None
        except httpx.HTTPError as exc:
            raise HTTPException(502, f"Movies service unreachable ({type(exc).__name__})") from None

        if r.status_code == 429:
            POOL.mark_cool(key, 600, "quota or rate limit reached")
            last = HTTPException(429, "Movies quota reached for this key, try again later")
            continue
        if r.status_code in (401, 403):
            POOL.mark_cool(key, 3600, f"key rejected ({r.status_code})")
            last = HTTPException(502, "Movies service rejected the key (401/403): check MOVIES_API_KEY "
                                      "and the RapidAPI subscription")
            continue

        try:
            body = r.json()
        except ValueError:
            raise HTTPException(502, f"Movies service sent non-JSON: {r.text[:200]}") from None
        if r.status_code >= 400:
            msg = (body.get("message") if isinstance(body, dict) else None) or r.text[:200]
            # the provider's own 400/404 messages are precise ("country \"zz\" is not supported")
            raise HTTPException(r.status_code if r.status_code in (400, 404) else 502,
                                str(msg).strip())
        cache.set(ck, body)
        return body
    raise last or HTTPException(503, "Movies is not configured (MOVIES_API_KEY)")


def slim_show(show: dict, country: str | None = None) -> dict:
    """Trim a provider show to the fields people use, with streaming options grouped by type."""
    options = show.get("streamingOptions") or {}
    if country:
        options = {country: options.get(country, [])} if isinstance(options, dict) else {}
    grouped: dict[str, dict[str, list]] = {}
    for cc, items in (options or {}).items():
        by_type: dict[str, list] = {}
        for o in items or []:
            svc = (o.get("service") or {}) if isinstance(o, dict) else {}
            entry = {"service": svc.get("id"), "name": svc.get("name"), "link": o.get("link"),
                     "quality": o.get("quality"), "audios": [a.get("language") for a in o.get("audios", [])
                                                             if isinstance(a, dict)],
                     "subtitles": sorted({(s.get("locale") or {}).get("language")
                                          for s in o.get("subtitles", []) if isinstance(s, dict)} - {None})}
            if o.get("price"):
                entry["price"] = o["price"].get("formatted")
            if o.get("expiresSoon") is not None:
                entry["expires_soon"] = o["expiresSoon"]
            if o.get("expiresOn"):
                entry["expires_on"] = o["expiresOn"]
            by_type.setdefault(o.get("type", "other"), []).append(entry)
        grouped[cc] = by_type
    poster = ((show.get("imageSet") or {}).get("verticalPoster") or {})
    return {
        "id": show.get("id"), "imdb_id": show.get("imdbId"), "tmdb_id": show.get("tmdbId"),
        "type": show.get("showType"), "title": show.get("title"),
        "original_title": show.get("originalTitle"), "overview": show.get("overview"),
        "year": show.get("releaseYear") or show.get("firstAirYear"),
        "last_air_year": show.get("lastAirYear"), "rating": show.get("rating"),
        "runtime": show.get("runtime"), "seasons": show.get("seasonCount"),
        "episodes": show.get("episodeCount"),
        "genres": [g.get("name") for g in show.get("genres", []) if isinstance(g, dict)],
        "directors": show.get("directors"), "creators": show.get("creators"), "cast": show.get("cast"),
        "poster": poster.get("w480") or poster.get("w360") or poster.get("w240"),
        "streaming": grouped,
    }


@router.get("/status")
async def status() -> dict:
    return {"configured": POOL.configured(), "enabled": POOL.enabled(), "host": HOST, **POOL.status()}


@router.get("/search")
async def search(title: str = Query(..., min_length=1), country: str = Query("us"),
                 show_type: str | None = Query(None, description="movie | series"),
                 series_granularity: str = Query("show", description="show | season | episode"),
                 output_language: str = Query("en"), slim: bool = Query(False)) -> dict:
    """Find shows by title. `slim=true` trims each result to the useful fields."""
    cc = country_code(country)
    if show_type and show_type not in SHOW_TYPES:
        raise HTTPException(400, "show_type must be movie or series")
    data = await _get("/shows/search/title", {"title": title.strip(), "country": cc, "show_type": show_type,
                                              "series_granularity": series_granularity,
                                              "output_language": output_language})
    shows = data if isinstance(data, list) else []
    return {"query": title, "country": cc, "count": len(shows),
            "results": [slim_show(s, cc) for s in shows] if slim else shows}


@router.get("/where")
async def where(title: str = Query(..., min_length=1), country: str = Query("us"),
                show_type: str | None = Query(None), limit: int = Query(3, ge=1, le=10)) -> dict:
    """Where can I watch it? Best title matches, each with services grouped by how you get it."""
    cc = country_code(country)
    if show_type and show_type not in SHOW_TYPES:
        raise HTTPException(400, "show_type must be movie or series")
    data = await _get("/shows/search/title", {"title": title.strip(), "country": cc, "show_type": show_type})
    shows = (data if isinstance(data, list) else [])[:limit]
    results = []
    for s in shows:
        item = slim_show(s, cc)
        by_type = item.pop("streaming", {}).get(cc, {})
        item["available"] = bool(by_type)
        item["services"] = {t: by_type[t] for t in STREAM_TYPES if t in by_type}
        results.append(item)
    return {"query": title, "country": cc, "count": len(results), "results": results}


@router.get("/discover")
async def discover(country: str = Query("us"),
                   catalogs: str | None = Query(None, description="comma list, e.g. netflix,prime.subscription"),
                   show_type: str | None = Query(None, description="movie | series"),
                   genres: str | None = Query(None, description="comma list of genre ids, see /genres"),
                   genres_relation: str = Query("and", description="and | or"),
                   keyword: str | None = None, order_by: str = Query("popularity_1year"),
                   order_direction: str = Query("desc"), rating_min: int | None = Query(None, ge=0, le=100),
                   rating_max: int | None = Query(None, ge=0, le=100), year_min: int | None = None,
                   year_max: int | None = None, show_original_language: str | None = None,
                   series_granularity: str = Query("show"), output_language: str = Query("en"),
                   cursor: str | None = None) -> dict:
    """Filter the whole catalogue (genre, service, rating, year, ...). Pass `nextCursor` back as `cursor`."""
    cc = country_code(country)
    if show_type and show_type not in SHOW_TYPES:
        raise HTTPException(400, "show_type must be movie or series")
    if order_by not in ORDER_BY:
        raise HTTPException(400, f"order_by must be one of {', '.join(sorted(ORDER_BY))}")
    if order_direction not in ("asc", "desc"):
        raise HTTPException(400, "order_direction must be asc or desc")
    return await _get("/shows/search/filters", {
        "country": cc, "catalogs": catalogs, "show_type": show_type, "genres": genres,
        "genres_relation": genres_relation, "keyword": keyword, "order_by": order_by,
        "order_direction": order_direction, "rating_min": rating_min, "rating_max": rating_max,
        "year_min": year_min, "year_max": year_max, "show_original_language": show_original_language,
        "series_granularity": series_granularity, "output_language": output_language, "cursor": cursor,
    }, short=True)


@router.get("/top")
async def top(country: str = Query("us"), service: str = Query("netflix", description="e.g. netflix, prime, disney"),
              show_type: str | None = Query(None, description="movie | series"),
              genre: str | None = None, output_language: str = Query("en")) -> dict:
    """Top 10 right now on one service in one country."""
    cc = country_code(country)
    if show_type and show_type not in SHOW_TYPES:
        raise HTTPException(400, "show_type must be movie or series")
    data = await _get("/shows/top", {"country": cc, "service": service.strip().lower(), "show_type": show_type,
                                     "genre": genre, "output_language": output_language}, short=True)
    shows = data if isinstance(data, list) else []
    return {"country": cc, "service": service, "count": len(shows), "results": shows}


@router.get("/changes")
async def changes(country: str = Query("us"), service: str = Query("netflix"),
                  change_type: str = Query("new", description="new | removed | updated | upcoming | expiring"),
                  show_type: str | None = Query(None, alias="type", description="movie | series"),
                  cursor: str | None = None, order_direction: str = Query("desc"),
                  output_language: str = Query("en")) -> dict:
    """What was just added to / is leaving a service."""
    cc = country_code(country)
    if change_type not in CHANGE_TYPES:
        raise HTTPException(400, f"change_type must be one of {', '.join(sorted(CHANGE_TYPES))}")
    if show_type and show_type not in SHOW_TYPES:
        raise HTTPException(400, "type must be movie or series")
    return await _get("/changes", {"country": cc, "service": service.strip().lower(),
                                   "change_type": change_type, "type": show_type, "cursor": cursor,
                                   "order_direction": order_direction, "output_language": output_language},
                      short=True)


@router.get("/genres")
async def genres() -> dict:
    data = await _get("/genres")
    return {"count": len(data), "genres": data}


@router.get("/countries")
async def countries(slim: bool = Query(True, description="false returns the full service catalogue per country")) -> dict:
    data = await _get("/countries")
    if not isinstance(data, dict):
        raise HTTPException(502, "Movies service returned an unexpected countries document")
    if not slim:
        return {"count": len(data), "countries": data}
    return {"count": len(data), "countries": [
        {"code": cc, "name": c.get("name"), "services": [s.get("id") for s in c.get("services", [])]}
        for cc, c in sorted(data.items())]}


@router.get("/countries/{code}")
async def country(code: str) -> dict:
    return await _get(f"/countries/{country_code(code)}")


@router.get("/show/{show_id:path}")
async def show(show_id: str, country: str | None = Query(None), output_language: str = Query("en"),
               slim: bool = Query(False)) -> dict:
    """One show by IMDb id (tt1375666), TMDB id (movie/27205, tv/1396) or provider id.

    Pass `country` to include that country's streaming options; without it you get the metadata only.
    """
    sid = show_id.strip().strip("/")
    if not sid or not re.fullmatch(r"(tt\d+|(movie|tv)/\d+|\d+)", sid):
        raise HTTPException(400, "id must look like tt1375666, movie/27205, tv/1396 or a provider id")
    cc = country_code(country) if country else None
    data = await _get(f"/shows/{sid}", {"country": cc, "output_language": output_language})
    return slim_show(data, cc) if slim and isinstance(data, dict) else data
