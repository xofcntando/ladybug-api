"""Ntandomods DStv API: the DStv free-to-air channel directory plus free, publicly available live streams.

DStv has no public API and its pay channels are not streamed here. This gives you (1) the free-to-air channels you get
on DStv with their DStv channel numbers (bundled, check dstv.com for changes) and (2) open live streams from the
community iptv-org database (https://github.com/iptv-org/iptv, refreshed every 6 hours, streams can go offline).

    GET /v1/dstv/zbc                                  ZBC TV and ZBC News (Zimbabwe), with ZBC's own player link
    GET /v1/dstv/channels?q=&category=&country=       DStv free channel directory (number, name, category, stream if found)
    GET /v1/dstv/channels/{number}                    one DStv channel by its DStv number (e.g. 191)
    GET /v1/dstv/free?country=ZA&category=&q=&limit=  free live channels with streams for a country (default South Africa)
    GET /v1/dstv/stream?channel=SABC1.za              stream URL(s) for a channel id
    GET /v1/dstv/categories?country=ZA                categories with counts
    GET /v1/dstv/playlist.m3u?country=ZA&category=    M3U playlist for VLC, Kodi, IPTV apps
"""
import asyncio
import re
import time

import httpx
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import PlainTextResponse

from .http import client

router = APIRouter(prefix="/v1/dstv", tags=["dstv"])
UA = {"User-Agent": "LadybugAPI/1.1 (https://github.com/xofcntando/ladybug-api; dstv) python-httpx"}
BASE = "https://iptv-org.github.io/api"
TTL = 6 * 3600

# DStv free-to-air line-up, channel numbers as published on dstv.com/en-za/explore/dstv-channels (verify before relying on them).
DSTV_FREE = [
    {"number": 191, "name": "SABC 1", "category": "general", "match": ["SABC 1", "SABC1"]},
    {"number": 192, "name": "SABC 2", "category": "general", "match": ["SABC 2", "SABC2"]},
    {"number": 193, "name": "SABC 3", "category": "general", "match": ["SABC 3", "SABC3"]},
    {"number": 194, "name": "eTV", "category": "general", "match": ["eTV", "e.tv"]},
    {"number": 195, "name": "eExtra", "category": "entertainment", "match": ["eExtra", "eExtra Africa"]},
    {"number": 251, "name": "Soweto TV", "category": "local", "match": ["Soweto TV"]},
    {"number": 260, "name": "Mpuma Kapa TV", "category": "local", "match": ["Mpuma Kapa TV"]},
    {"number": 261, "name": "1KZN TV", "category": "local", "match": ["1KZN TV"]},
    {"number": 262, "name": "Tshwane TV", "category": "local", "match": ["Tshwane TV"]},
    {"number": 263, "name": "Cape Town TV", "category": "local", "match": ["Cape Town TV"]},
    {"number": 265, "name": "GauTV", "category": "local", "match": ["GauTV"]},
    {"number": 404, "name": "SABC News", "category": "news", "match": ["SABC News"]},
    {"number": 405, "name": "Newzroom Afrika", "category": "news", "match": ["Newzroom Afrika"]},
    # Zimbabwe (ZBC). 291 is the number currently reported for ZBC TV, older sources say 280: verify on dstv.com.
    {"number": 291, "name": "ZBC TV", "category": "general", "country": "ZW", "match": ["ZBC TV"], "number_verified": False,
     "watch_url": "https://zbc.ottplatform.com/?channel=9", "website": "https://www.zbc.co.zw/"},
    {"number": None, "name": "ZBC News", "category": "news", "country": "ZW", "match": ["ZBC News"], "number_verified": False,
     "watch_url": "https://zbc.ottplatform.com/", "website": "https://www.zbc.co.zw/"},
]

_state: dict = {"at": 0.0, "channels": {}, "by_country": {}}
_lock = asyncio.Lock()


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


async def _fetch(path: str):
    try:
        r = await client().get(f"{BASE}/{path}", headers=UA, timeout=60)
    except httpx.HTTPError as e:
        raise HTTPException(504, f"Channel database unreachable ({type(e).__name__})")
    if r.status_code != 200:
        raise HTTPException(502, f"Channel database error {r.status_code}")
    return r.json()


async def _load() -> dict:
    """Join channels + streams, keep only channels that have at least one stream (and are SFW)."""
    if _state["channels"] and time.time() - _state["at"] < TTL:
        return _state
    async with _lock:
        if _state["channels"] and time.time() - _state["at"] < TTL:
            return _state
        try:
            chans, streams = await asyncio.gather(_fetch("channels.json"), _fetch("streams.json"))
        except HTTPException:
            if _state["channels"]:  # serve stale data rather than fail
                return _state
            raise
        by_id = {c["id"]: c for c in chans if not c.get("is_nsfw") and not c.get("closed")}
        del chans
        out: dict[str, dict] = {}
        for s in streams:
            c = by_id.get(s.get("channel"))
            if not c or not s.get("url"):
                continue
            e = out.setdefault(c["id"], {
                "id": c["id"], "name": c["name"], "alt_names": c.get("alt_names") or [], "country": c.get("country"),
                "categories": c.get("categories") or [], "network": c.get("network"), "owners": c.get("owners") or [],
                "website": c.get("website"), "streams": []})
            e["streams"].append({"url": s["url"], "quality": s.get("quality"), "labels": s.get("labels") or [],
                                 "referrer": s.get("referrer"), "user_agent": s.get("user_agent")})
        del streams
        by_country: dict[str, list] = {}
        for e in out.values():
            by_country.setdefault(e["country"], []).append(e)
        for lst in by_country.values():
            lst.sort(key=lambda x: x["name"].lower())
        _state.update(at=time.time(), channels=out, by_country=by_country)
        return _state


def _public(e: dict, with_streams: bool = True) -> dict:
    d = {k: e[k] for k in ("id", "name", "country", "categories", "network", "owners", "website")}
    d["stream_count"] = len(e["streams"])
    if with_streams:
        d["streams"] = e["streams"]
    return d


def _country(c: str) -> str:
    return c.strip().upper()


def _filter(lst: list[dict], category: str | None, q: str | None) -> list[dict]:
    if category:
        cat = category.strip().lower()
        lst = [e for e in lst if cat in e["categories"]]
    if q:
        s = _norm(q)
        lst = [e for e in lst if s in _norm(e["name"]) or any(s in _norm(a) for a in e["alt_names"])]
    return lst


def _find_dstv(st: dict, entry: dict) -> dict | None:
    pool = st["by_country"].get(entry.get("country", "ZA"), [])
    wanted = {_norm(m) for m in entry["match"]}
    for e in pool:
        if _norm(e["name"]) in wanted or any(_norm(a) in wanted for a in e["alt_names"]):
            return e
    return None


def _dstv_row(st: dict, d: dict, with_streams: bool) -> dict:
    e = _find_dstv(st, d)
    row = {"number": d["number"], "name": d["name"], "country": d.get("country", "ZA"), "category": d["category"],
           "free_to_air": True, "package": "free-to-air", "number_verified": d.get("number_verified", True),
           "stream_available": bool(e)}
    for k in ("watch_url", "website"):
        if d.get(k):
            row[k] = d[k]
    if e:
        row["channel_id"] = e["id"]
        row["website"] = row.get("website") or e["website"]
        row["streams"] = e["streams"] if with_streams else len(e["streams"])
    return row


@router.get("/zbc")
async def zbc() -> dict:
    """ZBC (Zimbabwe Broadcasting Corporation) channels. watch_url is ZBC's own player; streams only appear when an open one exists."""
    st = await _load()
    rows = [_dstv_row(st, d, True) for d in DSTV_FREE if d.get("country") == "ZW"]
    return {"total": len(rows), "channels": rows}


@router.get("/channels")
async def channels(q: str | None = Query(None, max_length=50), category: str | None = Query(None, max_length=20),
                   country: str | None = Query(None, pattern="^[A-Za-z]{2}$"), streams: bool = False) -> dict:
    st = await _load()
    rows = [d for d in DSTV_FREE if (not category or d["category"] == category.lower())
            and (not country or d.get("country", "ZA") == country.upper())
            and (not q or _norm(q) in _norm(d["name"]))]
    return {"total": len(rows), "note": "DStv free-to-air line-up. Numbers as listed on dstv.com, verify there.",
            "channels": [_dstv_row(st, d, streams) for d in rows]}


@router.get("/channels/{number}")
async def channel(number: int) -> dict:
    d = next((x for x in DSTV_FREE if x["number"] == number), None)
    if not d:
        raise HTTPException(404, "not a DStv free-to-air channel number. See /v1/dstv/channels")
    return _dstv_row(await _load(), d, True)


@router.get("/free")
async def free(country: str = Query("ZA", pattern="^[A-Za-z]{2}$"), category: str | None = Query(None, max_length=20),
               q: str | None = Query(None, max_length=50), limit: int = Query(50, ge=1, le=200),
               page: int = Query(1, ge=1), streams: bool = True) -> dict:
    st = await _load()
    items = _filter(st["by_country"].get(_country(country), []), category, q)
    start = (page - 1) * limit
    return {"country": _country(country), "total": len(items), "page": page, "limit": limit,
            "channels": [_public(e, streams) for e in items[start:start + limit]]}


@router.get("/stream")
async def stream(channel: str = Query(min_length=2, max_length=80)) -> dict:
    e = (await _load())["channels"].get(channel)
    if not e:
        raise HTTPException(404, "no stream for that channel id. Find ids with /v1/dstv/free")
    return _public(e)


@router.get("/categories")
async def categories(country: str = Query("ZA", pattern="^[A-Za-z]{2}$")) -> dict:
    items = (await _load())["by_country"].get(_country(country), [])
    counts: dict[str, int] = {}
    for e in items:
        for c in e["categories"] or ["uncategorized"]:
            counts[c] = counts.get(c, 0) + 1
    return {"country": _country(country), "channels": len(items), "categories": dict(sorted(counts.items(), key=lambda x: -x[1]))}


@router.get("/playlist.m3u")
async def playlist(country: str = Query("ZA", pattern="^[A-Za-z]{2}$"), category: str | None = Query(None, max_length=20)):
    items = _filter((await _load())["by_country"].get(_country(country), []), category, None)
    lines = ["#EXTM3U"]
    for e in items:
        s = e["streams"][0]
        grp = (e["categories"] or ["General"])[0].title()
        name = e["name"].replace(",", " ")
        lines.append(f'#EXTINF:-1 tvg-id="{e["id"]}" group-title="{grp}",{name}')
        if s.get("referrer"):
            lines.append(f'#EXTVLCOPT:http-referrer={s["referrer"]}')
        if s.get("user_agent"):
            lines.append(f'#EXTVLCOPT:http-user-agent={s["user_agent"]}')
        lines.append(s["url"])
    return PlainTextResponse("\n".join(lines) + "\n", media_type="audio/x-mpegurl",
                             headers={"Content-Disposition": f'inline; filename="dstv-free-{_country(country).lower()}.m3u"'})
