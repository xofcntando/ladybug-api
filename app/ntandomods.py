"""Ntandomods Quotes API: 1,000 attributed quotes, served from a bundled JSON file (no upstream, no extra key).

    GET /v1/ntandomods/quotes/random?author=&q=&count=1    random quote(s), optionally filtered
    GET /v1/ntandomods/quotes/daily                        same quote for everyone all day (UTC)
    GET /v1/ntandomods/quotes/{id}                         one quote by number (1-1000)
    GET /v1/ntandomods/quotes?q=&author=&page=1&limit=20   search and browse
    GET /v1/ntandomods/authors                             every author with their quote count
    GET /v1/ntandomods/stats                               totals
"""
import json
import random
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, HTTPException, Query

QUOTES: list[dict] = json.loads((Path(__file__).parent / "data" / "ntandomods_quotes.json").read_text(encoding="utf-8"))
BY_ID = {q["id"]: q for q in QUOTES}

router = APIRouter(prefix="/v1/ntandomods", tags=["ntandomods"])


def _filter(q: str | None, author: str | None) -> list[dict]:
    items = QUOTES
    if author:
        a = author.strip().lower()
        items = [x for x in items if a in x["author"].lower()]
    if q:
        s = q.strip().lower()
        items = [x for x in items if s in x["quote"].lower() or s in x["author"].lower()]
    return items


@router.get("/quotes/random")
async def random_quote(author: str | None = None, q: str | None = None, count: int = Query(1, ge=1, le=20)) -> dict:
    items = _filter(q, author)
    if not items:
        raise HTTPException(404, "no quote matches that filter")
    picks = random.sample(items, min(count, len(items)))
    return {"count": len(picks), "quotes": picks}


@router.get("/quotes/daily")
async def daily_quote() -> dict:
    day = datetime.now(timezone.utc).date()
    return {"date": day.isoformat(), **QUOTES[day.toordinal() % len(QUOTES)]}


@router.get("/quotes/{quote_id}")
async def get_quote(quote_id: int) -> dict:
    if quote_id not in BY_ID:
        raise HTTPException(404, f"quote {quote_id} not found (ids run 1-{len(QUOTES)})")
    return BY_ID[quote_id]


@router.get("/quotes")
async def search(q: str | None = None, author: str | None = None, page: int = Query(1, ge=1),
                 limit: int = Query(20, ge=1, le=100)) -> dict:
    items = _filter(q, author)
    start = (page - 1) * limit
    return {"total": len(items), "page": page, "limit": limit, "quotes": items[start:start + limit]}


@router.get("/authors")
async def authors() -> dict:
    c = Counter(x["author"] for x in QUOTES)
    return {"total": len(c), "authors": [{"author": a, "quotes": n} for a, n in sorted(c.items())]}


@router.get("/stats")
async def stats() -> dict:
    return {"name": "Ntandomods Quotes API", "quotes": len(QUOTES), "authors": len({x["author"] for x in QUOTES})}
