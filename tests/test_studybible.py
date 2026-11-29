import asyncio
import functools

import pytest
from fastapi import HTTPException

from app import studybible as sb


def async_test(fn):
    @functools.wraps(fn)
    def wrapper(*a, **k):
        return asyncio.run(fn(*a, **k))
    return wrapper


class FakeResp:
    def __init__(self, payload, status_code=200):
        self._payload, self.status_code, self.text = payload, status_code, str(payload)

    def json(self):
        return self._payload


BOOKS = [{"id": 43, "name": "John", "abbrev": "Joh"}, {"id": 46, "name": "1 Corinthians", "abbrev": "1Co"}]
CHAPTER = {"chapter": 3, "verses": [{"verse": 16, "kjv": "For God so loved the world.", "places": []}]}


@pytest.fixture(autouse=True)
def pool(monkeypatch):
    sb._cache.clear()
    monkeypatch.setattr(sb.POOL, "keys", ["k1"])
    monkeypatch.setattr(sb.POOL, "cool", {})
    monkeypatch.setattr(sb.POOL, "dead", set())


def fake(seen, routes):
    class C:
        async def get(self, url, headers=None, timeout=None):
            path = url.split(sb.HOST, 1)[1]
            seen.append(path)
            return FakeResp(routes[path]) if path in routes else FakeResp([], 200)
    return lambda: C()


@async_test
async def test_passage_uses_provider_abbrev_and_labels_kjv(monkeypatch):
    seen = []
    monkeypatch.setattr(sb, "client", fake(seen, {"/books/": BOOKS, "/Joh/3/16/16/KJV/": CHAPTER["verses"]}))
    out = await sb.passage(book="john", chapter=3, verse_start=16, verse_end=None)
    assert out["reference"] == "John 3:16" and out["translation"] == "KJV" and out["text"].startswith("For God")
    assert seen == ["/books/", "/Joh/3/16/16/KJV/"]


@async_test
async def test_book_list_fetched_once_and_chapter_cached(monkeypatch):
    seen = []
    monkeypatch.setattr(sb, "client", fake(seen, {"/books/": BOOKS, "/Joh/3/KJV/": CHAPTER}))
    await sb.passage(book="John", chapter=3, verse_start=None, verse_end=None)
    await sb.passage(book="Joh", chapter=3, verse_start=None, verse_end=None)
    assert seen.count("/books/") == 1 and seen.count("/Joh/3/KJV/") == 1


@async_test
async def test_unknown_book_and_empty_passage_are_404(monkeypatch):
    monkeypatch.setattr(sb, "client", fake([], {"/books/": BOOKS}))
    with pytest.raises(HTTPException) as err:
        await sb.passage(book="Zzz", chapter=1, verse_start=None, verse_end=None)
    assert err.value.status_code == 404
    with pytest.raises(HTTPException) as err:
        await sb.passage(book="John", chapter=99, verse_start=None, verse_end=None)
    assert err.value.status_code == 404


@async_test
async def test_search_flattens_hits(monkeypatch):
    rows = [{"book__name": "Genesis", "book__abbrev": "Gen", "chapter": "14", "verse": "18", "kjv": "And Melchizedek"}]
    seen = []
    monkeypatch.setattr(sb, "client", fake(seen, {"/search-exact/In%20the%20beginning/": rows}))
    out = await sb.search(q="In the beginning", exact=True)
    assert out["results"][0]["reference"] == "Genesis 14:18" and out["results"][0]["chapter"] == 14


@async_test
async def test_strongs_validation_and_quota_message(monkeypatch):
    with pytest.raises(HTTPException) as err:
        await sb.strongs(numbers="G4931,../x")
    assert err.value.status_code == 400
    with pytest.raises(HTTPException):
        await sb.strongs_verses(number="nope")

    class C:
        async def get(self, *a, **k):
            return FakeResp({"message": "quota"}, 429)
    monkeypatch.setattr(sb, "client", lambda: C())
    with pytest.raises(HTTPException) as err:
        await sb.strongs(numbers="G4931")
    assert err.value.status_code == 429 and "50 calls" in err.value.detail and "k1" in sb.POOL.cool
