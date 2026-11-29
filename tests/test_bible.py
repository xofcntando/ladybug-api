import asyncio

import pytest
from fastapi import HTTPException

from app import bible

ROW = {"Book": {"24460": "John"}, "Chapter": {"24460": 3}, "Verse": {"24460": 16},
       "Text": {"24460": "\\For God so loved the world that he gave his one and only Son\\\""}}


class FakeResp:
    def __init__(self, payload, status_code=200):
        self._payload, self.status_code = payload, status_code
        self.text = str(payload)

    def json(self):
        return self._payload


def test_row_flattens_the_column_keyed_document():
    row = bible._row(ROW)
    assert row["book"] == "John" and row["chapter"] == 3 and row["verse"] == 16
    assert row["text"].startswith("For God so loved") and "\\" not in row["text"]


def test_empty_row_is_none():
    assert bible._row({"Text": {}}) is None
    assert bible._row({"Text": {"1": "   "}}) is None


def test_book_names_aliases_and_numbers():
    assert bible.book_name("jn") == "John"
    assert bible.book_name("psalm") == "Psalms"
    assert bible.book_name("1 cor") == "1 Corinthians"
    assert bible.book_name("JOHN") == "John"
    assert bible.book_name("43") == "John"
    assert bible.book_name("Obadiah") == "Obadiah"


def test_unknown_book_passes_through_and_blank_is_rejected():
    assert bible.book_name("Gospel of Thomas") == "Gospel of Thomas"
    with pytest.raises(HTTPException) as e:
        bible.book_name("  ")
    assert e.value.status_code == 400


def test_verse_route_shape(monkeypatch):
    class C:
        async def get(self, url, params=None, headers=None, timeout=None):
            assert params == {"Book": "John", "Chapter": 3, "Verse": 16}
            return FakeResp(ROW)

    monkeypatch.setattr(bible, "client", lambda: C())
    monkeypatch.setattr(bible.POOL, "keys", ["k1"])
    bible._cache.clear()
    out = asyncio.run(bible.verse("jn", 3, 16))
    assert out["reference"] == "John 3:16" and out["version"] == "NIV"
    assert out["text"].startswith("For God so loved")


def test_verse_is_cached(monkeypatch):
    calls = {"n": 0}

    class C:
        async def get(self, *a, **k):
            calls["n"] += 1
            return FakeResp(ROW)

    monkeypatch.setattr(bible, "client", lambda: C())
    monkeypatch.setattr(bible.POOL, "keys", ["k1"])
    bible._cache.clear()
    asyncio.run(bible.verse("John", 3, 16))
    asyncio.run(bible.verse("John", 3, 16))
    assert calls["n"] == 1


def test_rate_limit_is_waited_out_not_parked(monkeypatch):
    calls = {"n": 0}

    class C:
        async def get(self, *a, **k):
            calls["n"] += 1
            return FakeResp({"message": "rate"}, status_code=429) if calls["n"] == 1 else FakeResp(ROW)

    class FakeAsync:
        @staticmethod
        async def sleep(*_):
            return None

    monkeypatch.setattr(bible, "client", lambda: C())
    monkeypatch.setattr(bible, "asyncio", FakeAsync)
    monkeypatch.setattr(bible.POOL, "keys", ["k1"])
    monkeypatch.setattr(bible.POOL, "cool", {})
    bible._cache.clear()
    out = asyncio.run(bible.verse("John", 3, 16))
    assert calls["n"] == 2 and out["verse"] == 16
    assert not bible.POOL.cool  # one 429 is a burst, not a dead key


def test_chapter_stops_at_the_end(monkeypatch):
    def row(v):
        return {"Book": {"1": "Psalms"}, "Chapter": {"1": 117}, "Verse": {"1": v},
                "Text": {"1": f"verse {v}"}}

    class C:
        async def get(self, url, params=None, headers=None, timeout=None):
            return FakeResp(row(params["Verse"]) if params["Verse"] <= 2 else {"Text": {}})

    class FakeAsync:
        @staticmethod
        async def sleep(*_):
            return None

    monkeypatch.setattr(bible, "client", lambda: C())
    monkeypatch.setattr(bible, "asyncio", FakeAsync)
    monkeypatch.setattr(bible.POOL, "keys", ["k1"])
    bible._cache.clear()
    out = asyncio.run(bible.chapter("Psalms", 117, 1, None))
    assert out["verses"] == 2 and out["reference"] == "Psalms 117"
    assert out["text"] == "verse 1 verse 2"


def test_chapter_beyond_the_book_is_404():
    with pytest.raises(HTTPException) as e:
        asyncio.run(bible.chapter("Obadiah", 2, 1, None))
    assert e.value.status_code == 404


def test_books_lists_66():
    out = asyncio.run(bible.books())
    assert out["count"] == 66 and out["books"][0]["name"] == "Genesis"
    assert out["books"][-1]["name"] == "Revelation" and out["books"][-1]["chapters"] == 22
