"""NIV Bible (RapidAPI, host `niv-bible.p.rapidapi.com`).

One REST endpoint, discovered through the provider's MCP tool list (the listing has no
OpenAPI spec, so every guessed path 404s):

    GET https://<host>/row?Book=John&Chapter=3&Verse=16
    headers: X-RapidAPI-Key, X-RapidAPI-Host

It answers with a column-oriented document keyed by an internal row id:

    {"Book": {"24460": "John"}, "Chapter": {"24460": 3},
     "Text": {"24460": "For God so loved the world..."}, "Verse": {"24460": 16}}

which `_row()` flattens to `{book, chapter, verse, text}`. A chapter is fetched verse by
verse (the provider has no chapter route) with a small, polite concurrency and a long
cache, because the BASIC plan has a per-second cap.

Set `BIBLE_API_KEY` (comma / space / newline separated keys are rotated). Optional:
`BIBLE_HOST`, `BIBLE_CACHE_MINUTES` (default 1440).
"""
import asyncio
import os
import re

import httpx
from fastapi import APIRouter, HTTPException, Query

from .cache import TTLCache
from .http import client
from .keypool import KeyPool

HOST = os.getenv("BIBLE_HOST", "niv-bible.p.rapidapi.com").strip()
BASE = f"https://{HOST}/row"
POOL = KeyPool.from_env("BIBLE_API_KEY", "BIBLE_KEYS_FILE")
CACHE_MINUTES = int(os.getenv("BIBLE_CACHE_MINUTES", "1440"))
MAX_VERSES = 200  # a chapter never has more than 176

router = APIRouter(prefix="/v1/bible", tags=["bible"])
_cache = TTLCache(maxsize=4096, ttl=CACHE_MINUTES * 60)

# 66 books, with the names the provider expects and their verse counts (used to know when a
# chapter has ended, since asking past the last verse returns nothing).
BOOKS = [
    ("Genesis", 50), ("Exodus", 40), ("Leviticus", 27), ("Numbers", 36), ("Deuteronomy", 34),
    ("Joshua", 24), ("Judges", 21), ("Ruth", 4), ("1 Samuel", 31), ("2 Samuel", 24),
    ("1 Kings", 22), ("2 Kings", 25), ("1 Chronicles", 29), ("2 Chronicles", 36), ("Ezra", 10),
    ("Nehemiah", 13), ("Esther", 10), ("Job", 42), ("Psalms", 150), ("Proverbs", 31),
    ("Ecclesiastes", 12), ("Song of Solomon", 8), ("Isaiah", 66), ("Jeremiah", 52),
    ("Lamentations", 5), ("Ezekiel", 48), ("Daniel", 12), ("Hosea", 14), ("Joel", 3),
    ("Amos", 9), ("Obadiah", 1), ("Jonah", 4), ("Micah", 7), ("Nahum", 3), ("Habakkuk", 3),
    ("Zephaniah", 3), ("Haggai", 2), ("Zechariah", 14), ("Malachi", 4),
    ("Matthew", 28), ("Mark", 16), ("Luke", 24), ("John", 21), ("Acts", 28), ("Romans", 16),
    ("1 Corinthians", 16), ("2 Corinthians", 13), ("Galatians", 6), ("Ephesians", 6),
    ("Philippians", 4), ("Colossians", 4), ("1 Thessalonians", 5), ("2 Thessalonians", 3),
    ("1 Timothy", 6), ("2 Timothy", 4), ("Titus", 3), ("Philemon", 1), ("Hebrews", 13),
    ("James", 5), ("1 Peter", 5), ("2 Peter", 3), ("1 John", 5), ("2 John", 1),
    ("3 John", 1), ("Jude", 1), ("Revelation", 22),
]
_ALIASES = {
    "psalm": "Psalms", "psa": "Psalms", "ps": "Psalms", "song of songs": "Song of Solomon",
    "sos": "Song of Solomon", "canticles": "Song of Solomon", "revelations": "Revelation",
    "rev": "Revelation", "gen": "Genesis", "ex": "Exodus", "exod": "Exodus", "deut": "Deuteronomy",
    "dt": "Deuteronomy", "josh": "Joshua", "judg": "Judges", "1sam": "1 Samuel", "2sam": "2 Samuel",
    "1kgs": "1 Kings", "2kgs": "2 Kings", "1chr": "1 Chronicles", "2chr": "2 Chronicles",
    "prov": "Proverbs", "eccl": "Ecclesiastes", "isa": "Isaiah", "jer": "Jeremiah",
    "lam": "Lamentations", "ezek": "Ezekiel", "dan": "Daniel", "hos": "Hosea", "obad": "Obadiah",
    "mic": "Micah", "nah": "Nahum", "hab": "Habakkuk", "zeph": "Zephaniah", "hag": "Haggai",
    "zech": "Zechariah", "mal": "Malachi", "matt": "Matthew", "mt": "Matthew", "mk": "Mark",
    "lk": "Luke", "jn": "John", "rom": "Romans", "gal": "Galatians", "eph": "Ephesians",
    "phil": "Philippians", "philip": "Philippians", "col": "Colossians", "heb": "Hebrews",
    "jas": "James", "1pet": "1 Peter", "2pet": "2 Peter", "1jn": "1 John", "2jn": "2 John",
    "3jn": "3 John", "re": "Revelation",
    "1cor": "1 Corinthians", "2cor": "2 Corinthians", "1thess": "1 Thessalonians",
    "2thess": "2 Thessalonians", "1tim": "1 Timothy", "2tim": "2 Timothy",
    "1sam": "1 Samuel", "2sam": "2 Samuel", "1kgs": "1 Kings", "2kgs": "2 Kings",
    "1chr": "1 Chronicles", "2chr": "2 Chronicles", "1pet": "1 Peter", "2pet": "2 Peter",
    "1jn": "1 John", "2jn": "2 John", "3jn": "3 John", "songofsongs": "Song of Solomon",
}
_CHAPTERS = dict(BOOKS)
_BY_LOWER = {b.lower(): b for b, _ in BOOKS}


def enabled() -> bool:
    return POOL.enabled()


def book_name(raw: str) -> str:
    """'1 cor', 'psalm', 'JOHN' -> the provider's spelling. Unknown names pass through as typed."""
    text = re.sub(r"\s+", " ", (raw or "").strip())
    if not text:
        raise HTTPException(400, "Which book? For example John, Psalms or 1 Corinthians")
    low = text.lower().replace(".", "")
    if low in _BY_LOWER:
        return _BY_LOWER[low]
    if low in _ALIASES:
        return _ALIASES[low]
    compact = low.replace(" ", "")
    if compact in _ALIASES:
        return _ALIASES[compact]
    if low.isdigit():  # 1..66 in canonical order
        n = int(low)
        if 1 <= n <= 66:
            return BOOKS[n - 1][0]
    return text


def _headers() -> dict:
    keys = POOL.ordered(1)
    if not keys:
        raise HTTPException(503, "Bible is not configured (BIBLE_API_KEY)")
    return {"X-RapidAPI-Key": keys[0], "X-RapidAPI-Host": HOST, "Accept": "application/json"}


def _row(data: dict) -> dict | None:
    """Flatten the provider's column-keyed document. Returns None for an empty row."""
    text_col = data.get("Text") or {}
    if not isinstance(text_col, dict) or not text_col:
        return None
    rid, raw = next(iter(text_col.items()))
    text = str(raw or "").strip().replace("\\", "").strip('"').strip()
    if not text:
        return None

    def pick(col, cast=None):
        val = (data.get(col) or {}).get(rid)
        try:
            return cast(val) if cast and val is not None else val
        except (TypeError, ValueError):
            return val

    return {"book": pick("Book"), "chapter": pick("Chapter", int),
            "verse": pick("Verse", int), "text": re.sub(r"\s+", " ", text)}


async def _verse(book: str, chapter: int, verse: int) -> dict | None:
    ck = f"{book}|{chapter}|{verse}"
    hit = _cache.get(ck)
    if hit is not None:
        return hit or None
    hdrs = _headers()
    try:
        r = await client().get(BASE, params={"Book": book, "Chapter": chapter, "Verse": verse},
                               headers=hdrs, timeout=30)
    except httpx.HTTPError as e:
        raise HTTPException(504, f"Bible service unreachable ({type(e).__name__})") from None
    if r.status_code == 429:
        # The BASIC plan has a per-second cap, so a burst is normal: wait it out, and only
        # park the key when it keeps refusing after several polite retries.
        for _ in range(3):
            await asyncio.sleep(1.5)
            try:
                r = await client().get(BASE, params={"Book": book, "Chapter": chapter, "Verse": verse},
                                       headers=hdrs, timeout=30)
            except httpx.HTTPError as e:
                raise HTTPException(504, f"Bible service unreachable ({type(e).__name__})") from None
            if r.status_code != 429:
                break
        if r.status_code == 429:
            POOL.mark_cool(hdrs["X-RapidAPI-Key"], 120, "rate limited")
            raise HTTPException(429, "Bible rate limit reached, try again in a moment")
    if r.status_code in (401, 403):
        POOL.mark_cool(hdrs["X-RapidAPI-Key"], 3600, f"key rejected ({r.status_code})")
        raise HTTPException(502, "Bible service rejected the key (401/403): check BIBLE_API_KEY")
    if r.status_code >= 400:
        raise HTTPException(502, f"Bible service HTTP {r.status_code}: {r.text[:200]}")
    try:
        row = _row(r.json())
    except ValueError:
        raise HTTPException(502, f"Bible service sent non-JSON: {r.text[:200]}") from None
    _cache.set(ck, row or {})  # cache misses too: an empty verse is a real answer
    return row


def _reference(book: str, chapter: int, verse: int | None = None) -> str:
    return f"{book} {chapter}" + (f":{verse}" if verse else "")


# ------------------------------------------------------------------ routes
@router.get("/status")
async def status():
    """Is the Bible configured, and what does the first key's quota look like? Never reveals a key."""
    return {"configured": POOL.configured(), "enabled": enabled(), "host": HOST,
            "version": "NIV", "books": len(BOOKS), "cache_minutes": CACHE_MINUTES, **POOL.status()}


@router.get("/books")
async def books():
    """The 66 books in canonical order, with chapter counts."""
    return {"success": True, "version": "NIV", "count": len(BOOKS),
            "books": [{"number": i + 1, "name": name, "chapters": ch} for i, (name, ch) in enumerate(BOOKS)]}


@router.get("/verse")
async def verse(book: str = Query(..., description="Book name, abbreviation or number (John, jn, 43)"),
                chapter: int = Query(..., ge=1, le=150),
                verse: int = Query(..., ge=1, le=176)):
    """One verse."""
    name = book_name(book)
    row = await _verse(name, chapter, verse)
    if not row:
        raise HTTPException(404, f"{_reference(name, chapter, verse)} not found in the NIV")
    return {"success": True, "version": "NIV", "reference": _reference(name, chapter, verse), **row}


@router.get("/chapter")
async def chapter(book: str = Query(..., description="Book name, abbreviation or number"),
                  chapter: int = Query(..., ge=1, le=150),
                  from_verse: int = Query(1, ge=1, le=176, alias="from"),
                  to_verse: int | None = Query(None, ge=1, le=176, alias="to")):
    """A whole chapter, or a verse range. Verses are fetched politely and cached for a day."""
    name = book_name(book)
    if chapter > _CHAPTERS.get(name, 150):
        raise HTTPException(404, f"{name} has no chapter {chapter}")
    last = min(to_verse or MAX_VERSES, MAX_VERSES)
    rows: list[dict] = []
    for v in range(from_verse, last + 1):
        if v > from_verse:
            await asyncio.sleep(0.4)  # stay under the provider's per-second cap
        row = await _verse(name, chapter, v)
        if not row:
            if rows:
                break  # past the end of the chapter
            continue
        rows.append(row)
    if not rows:
        raise HTTPException(404, f"{_reference(name, chapter)} not found in the NIV")
    ref = _reference(name, chapter)
    if from_verse != 1 or to_verse:
        ref += f":{rows[0]['verse']}-{rows[-1]['verse']}"
    return {"success": True, "version": "NIV", "reference": ref, "book": name, "chapter": chapter,
            "verses": len(rows), "text": " ".join(r["text"] for r in rows), "items": rows}


@router.get("/random")
async def random_verse():
    """A random verse, handy for a daily quote."""
    import random
    name, chapters = random.choice(BOOKS)
    ch = random.randint(1, chapters)
    rows = []
    for _ in range(6):  # a few tries in case the draw lands past the last verse
        row = await _verse(name, ch, random.randint(1, 25))
        if row:
            rows.append(row)
            break
    if not rows:
        raise HTTPException(502, "Could not draw a verse, try again")
    row = rows[0]
    return {"success": True, "version": "NIV", "reference": _reference(name, ch, row["verse"]), **row}
