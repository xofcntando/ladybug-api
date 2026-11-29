"""Complete Study Bible (RapidAPI, host `complete-study-bible.p.rapidapi.com`).

KJV text plus Strong's numbers, place articles and daily passages. All GET, path-style routes,
read off the provider's MCP tool list and verified live:

    /books/                                           -> [{id, name, abbrev, testament, chapter_count}]
    /{book}/{chapter}/{translation}/                  -> {chapter, book, verses: [{verse, kjv, places}]}
    /{book}/{chapter}/{from}/{to}/{translation}/      -> [{verse, kjv, places}]
    /search/{words}/   /search-exact/{phrase}/        -> [{book__name, book__abbrev, chapter, verse, kjv}]
    /search-strongs/{G4931}/{include-lxx}/            -> verses that use that Strong's number
    /strongs-detail/{G4931,G5000}/                    -> lexicon entries (Strong, Mounce, Thayer ...)
    /place/{id}/   /search-place/{id}/                -> place article / verses that mention it
    /daily-passage/                                   -> today's passage
    headers: X-RapidAPI-Key, X-RapidAPI-Host

Two provider quirks worth knowing: the `translation` segment is required but ignored (every
value answers with the KJV text, under a `kjv` key), and an unknown book answers `[]`, not an
error. We turn the first into an honest `translation: "KJV"` field and the second into a 404.

The BASIC plan is only 50 calls, so everything is cached for a week (the daily passage until
midnight UTC) and the book list is fetched once.

Set `STUDYBIBLE_API_KEY` (comma / space / newline separated keys are rotated). Optional:
`STUDYBIBLE_HOST`, `STUDYBIBLE_TIMEOUT` (default 30s), `STUDYBIBLE_CACHE_MINUTES` (default 10080).
"""
import os
import re
import time
from typing import Any
from urllib.parse import quote

import httpx
from fastapi import APIRouter, HTTPException, Query

from .bible import book_name
from .cache import TTLCache
from .http import client
from .keypool import KeyPool

HOST = os.getenv("STUDYBIBLE_HOST", "complete-study-bible.p.rapidapi.com").strip()
BASE = f"https://{HOST}"
POOL = KeyPool.from_env("STUDYBIBLE_API_KEY", "STUDYBIBLE_KEYS_FILE")
TIMEOUT = float(os.getenv("STUDYBIBLE_TIMEOUT", "30"))
CACHE_MINUTES = int(os.getenv("STUDYBIBLE_CACHE_MINUTES", "10080"))

router = APIRouter(prefix="/v1/studybible", tags=["studybible"])
_cache = TTLCache(maxsize=2048, ttl=CACHE_MINUTES * 60)
STRONGS = re.compile(r"[GH]\d{1,4}", re.I)


def enabled() -> bool:
    return POOL.enabled()


async def _get(path: str, ttl: float | None = None) -> Any:
    hit = _cache.get(path)
    if hit is not None:
        return hit
    keys = POOL.ordered(3)
    if not keys:
        raise HTTPException(503, "Study Bible is not configured (STUDYBIBLE_API_KEY)")
    last: HTTPException | None = None
    for key in keys:
        hdrs = {"X-RapidAPI-Key": key, "X-RapidAPI-Host": HOST, "Accept": "application/json"}
        try:
            r = await client().get(BASE + path, headers=hdrs, timeout=TIMEOUT)
        except httpx.TimeoutException:
            raise HTTPException(504, f"Study Bible timed out after {int(TIMEOUT)}s") from None
        except httpx.HTTPError as exc:
            raise HTTPException(502, f"Study Bible unreachable ({type(exc).__name__})") from None
        if r.status_code == 429:
            POOL.mark_cool(key, 1800, "quota or rate limit reached")
            last = HTTPException(429, "Study Bible quota is used up (the free plan is 50 calls): "
                                      "upgrade the RapidAPI plan or add another key to STUDYBIBLE_API_KEY")
            continue
        if r.status_code in (401, 403):
            POOL.mark_cool(key, 3600, f"key rejected ({r.status_code})")
            last = HTTPException(502, "Study Bible rejected the key (401/403): check STUDYBIBLE_API_KEY "
                                      "and the RapidAPI subscription")
            continue
        if r.status_code == 404:
            raise HTTPException(404, "not found")
        try:
            data = r.json()
        except ValueError:
            raise HTTPException(502, f"Study Bible sent non-JSON: {r.text[:200]}") from None
        if r.status_code >= 400:
            raise HTTPException(502, f"Study Bible HTTP {r.status_code}: {str(data)[:200]}")
        _cache.set(path, data, ttl)
        return data
    raise last or HTTPException(503, "Study Bible is not configured (STUDYBIBLE_API_KEY)")


def _seg(value: Any) -> str:
    return quote(str(value).strip(), safe="")


async def abbrev_for(book: str) -> tuple[str, str]:
    """'1 cor' / 'John' -> ('1 Corinthians', provider abbreviation). Uses the cached book list."""
    full = book_name(book)
    for b in await _get("/books/"):
        if str(b.get("name", "")).lower() == full.lower() or str(b.get("abbrev", "")).lower() == full.lower():
            return b["name"], b["abbrev"]
    raise HTTPException(404, f"unknown book '{book}'. See GET /v1/studybible/books")


def _verses(doc: Any) -> list[dict]:
    rows = doc.get("verses") if isinstance(doc, dict) else doc
    out = []
    for v in rows or []:
        if isinstance(v, dict) and (v.get("kjv") or v.get("text")):
            out.append({"verse": v.get("verse"), "text": (v.get("kjv") or v.get("text")).strip(),
                        "places": v.get("places") or []})
    return out


def _hits(rows: Any) -> list[dict]:
    return [{"book": r.get("book__name"), "abbrev": r.get("book__abbrev"), "chapter": int(r["chapter"]) if str(r.get("chapter", "")).isdigit() else r.get("chapter"),
             "verse": int(r["verse"]) if str(r.get("verse", "")).isdigit() else r.get("verse"),
             "reference": f"{r.get('book__name')} {r.get('chapter')}:{r.get('verse')}", "text": (r.get("kjv") or "").strip()}
            for r in rows or [] if isinstance(r, dict)]


@router.get("/status")
async def status() -> dict:
    return {"configured": POOL.configured(), "enabled": POOL.enabled(), "host": HOST, **POOL.status()}


@router.get("/books")
async def books() -> dict:
    data = await _get("/books/")
    return {"count": len(data), "books": data}


@router.get("/passage")
async def passage(book: str = Query(..., min_length=1), chapter: int = Query(..., ge=1, le=150),
                  verse_start: int | None = Query(None, ge=1, le=176), verse_end: int | None = Query(None, ge=1, le=176)) -> dict:
    """A chapter, or a verse range inside it. Book can be a name or abbreviation ("John", "1 cor", "Ps")."""
    name, abbr = await abbrev_for(book)
    if verse_start and verse_end and verse_end < verse_start:
        raise HTTPException(400, "verse_end must not be before verse_start")
    if verse_start:
        doc = await _get(f"/{_seg(abbr)}/{chapter}/{verse_start}/{verse_end or verse_start}/KJV/")
    else:
        doc = await _get(f"/{_seg(abbr)}/{chapter}/KJV/")
    verses = _verses(doc)
    if not verses:
        raise HTTPException(404, f"no verses found for {name} {chapter}")
    ref = f"{name} {chapter}" + (f":{verse_start}" + (f"-{verse_end}" if verse_end and verse_end != verse_start else "") if verse_start else "")
    return {"reference": ref, "book": name, "chapter": chapter, "translation": "KJV", "count": len(verses),
            "text": " ".join(v["text"] for v in verses), "verses": verses}


@router.get("/search")
async def search(q: str = Query(..., min_length=2, max_length=100), exact: bool = Query(False, description="true = the exact phrase")) -> dict:
    data = await _get(("/search-exact/" if exact else "/search/") + _seg(q) + "/")
    hits = _hits(data)
    return {"query": q, "exact": exact, "translation": "KJV", "count": len(hits), "results": hits}


@router.get("/strongs")
async def strongs(numbers: str = Query(..., description="comma list, e.g. G4931,G5000 or H430")) -> dict:
    nums = [n.strip().upper() for n in numbers.split(",") if n.strip()]
    if not nums or len(nums) > 10 or not all(STRONGS.fullmatch(n) for n in nums):
        raise HTTPException(400, "numbers must be 1-10 Strong's numbers like G4931 or H430")
    data = await _get(f"/strongs-detail/{','.join(nums)}/")
    return {"count": len(data), "entries": data}


@router.get("/strongs/{number}/verses")
async def strongs_verses(number: str, include_lxx: bool = Query(True)) -> dict:
    n = number.strip().upper()
    if not STRONGS.fullmatch(n):
        raise HTTPException(400, "number must look like G4931 or H430")
    hits = _hits(await _get(f"/search-strongs/{n}/{'true' if include_lxx else 'false'}/"))
    return {"number": n, "include_lxx": include_lxx, "count": len(hits), "results": hits}


@router.get("/place/{place_id}")
async def place(place_id: int, verses: bool = Query(False, description="true = the verses that mention it")) -> dict:
    if place_id < 1:
        raise HTTPException(400, "place_id must be a positive number")
    if verses:
        hits = _hits(await _get(f"/search-place/{place_id}/"))
        return {"place_id": place_id, "count": len(hits), "results": hits}
    data = await _get(f"/place/{place_id}/")
    if not data:
        raise HTTPException(404, "place not found")
    return {"place_id": place_id, "places": data}


@router.get("/daily")
async def daily() -> dict:
    """Today's passage. Cached until the next UTC midnight."""
    ttl = 86400 - (time.time() % 86400)
    data = await _get("/daily-passage/", ttl=ttl)
    items = data if isinstance(data, list) else [data]
    out = [{"id": d.get("id"), "note": d.get("note") or "", "verses": _verses(d),
            "text": " ".join(v["text"] for v in _verses(d))} for d in items if isinstance(d, dict)]
    return {"translation": "KJV", "passages": out}
