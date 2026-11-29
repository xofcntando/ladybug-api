import asyncio
import functools

import pytest
from fastapi import HTTPException

from app import deepseek, imdb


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


OVERVIEW = {"data": {"title": {
    "id": "tt1375666", "titleText": {"text": "Inception"}, "titleType": {"text": "Movie", "isSeries": False},
    "releaseYear": {"year": 2010, "endYear": None}, "ratingsSummary": {"aggregateRating": 8.8, "voteCount": 10},
    "metacritic": {"metascore": {"score": 74}}, "plot": {"plotText": {"plainText": "Dreams."}},
    "runtime": {"seconds": 8880}, "certificate": {"rating": "PG-13"},
    "releaseDate": {"year": 2010, "month": 7, "day": 16}}}}


@pytest.fixture(autouse=True)
def pools(monkeypatch):
    imdb._cache.clear()
    for mod in (imdb, deepseek):
        monkeypatch.setattr(mod.POOL, "keys", ["k1"])
        monkeypatch.setattr(mod.POOL, "cool", {})
        monkeypatch.setattr(mod.POOL, "dead", set())


def test_ids_are_validated():
    assert imdb._tt(" TT1375666 ") == "tt1375666"
    for bad in ("1375666", "tt12", "../x"):
        with pytest.raises(HTTPException):
            imdb._tt(bad)
    with pytest.raises(HTTPException):
        imdb._nm("tt1375666")


def test_slim_title():
    out = imdb.slim_title(OVERVIEW)
    assert out["title"] == "Inception" and out["rating"] == 8.8 and out["runtime_minutes"] == 148
    assert out["metascore"] == 74 and out["release_date"] == "2010-7-16"
    with pytest.raises(HTTPException) as err:
        imdb.slim_title({"data": {"title": None}})
    assert err.value.status_code == 404


@async_test
async def test_graphql_error_in_http_200_is_surfaced(monkeypatch):
    class C:
        async def get(self, *a, **k):
            return FakeResp({"errors": [{"message": "PersistedQueryNotFound"}]})
    monkeypatch.setattr(imdb, "client", lambda: C())
    with pytest.raises(HTTPException) as err:
        await imdb._get("/api/search", {"q": "x"})
    assert err.value.status_code == 502 and "PersistedQueryNotFound" in err.value.detail


@async_test
async def test_search_uses_autocomplete_and_caches(monkeypatch):
    seen = []

    class C:
        async def get(self, url, params=None, headers=None, timeout=None):
            seen.append((url, params, headers))
            return FakeResp({"d": [{"id": "tt1375666", "l": "Inception", "y": 2010, "q": "feature",
                                    "i": {"imageUrl": "https://x/p.jpg"}}, {"id": "nm0000138", "l": "Leonardo"}]})
    monkeypatch.setattr(imdb, "client", lambda: C())
    out = await imdb.search(q="incep")
    await imdb.search(q="incep")
    assert len(seen) == 1 and seen[0][0].endswith("/api/autocomplete")
    assert seen[0][2]["X-RapidAPI-Host"] == imdb.HOST
    assert [r["kind"] for r in out["results"]] == ["title", "person"]


@async_test
async def test_section_whitelist_and_episodes_need_season():
    with pytest.raises(HTTPException) as err:
        await imdb.title_section(tt="tt1375666", section="../../admin")
    assert err.value.status_code == 404
    with pytest.raises(HTTPException) as err:
        await imdb.title_section(tt="tt1375666", section="episodes", cursor=None, limit=None, season=None,
                                 order=None, sortBy=None, spoiler=None)
    assert err.value.status_code == 400


@async_test
async def test_deepseek_posts_openai_body(monkeypatch):
    seen = {}

    class C:
        async def post(self, url, json=None, headers=None, timeout=None):
            seen.update(url=url, json=json, headers=headers)
            return FakeResp({"model": "deepseek-v3.2", "choices": [{"message": {"content": "Hi!"}}],
                             "usage": {"total_tokens": 9}})
    monkeypatch.setattr(deepseek, "client", lambda: C())
    out = await deepseek.ask(prompt="hi", system="terse")
    assert seen["json"]["messages"][0] == {"role": "system", "content": "terse"}
    assert seen["headers"]["X-RapidAPI-Host"] == deepseek.HOST and out["text"] == "Hi!"


@async_test
async def test_deepseek_quota_is_429_and_unconfigured_503(monkeypatch):
    class C:
        async def post(self, *a, **k):
            return FakeResp({"message": "quota"}, 429)
    monkeypatch.setattr(deepseek, "client", lambda: C())
    with pytest.raises(HTTPException) as err:
        await deepseek.ask(prompt="hi")
    assert err.value.status_code == 429 and "k1" in deepseek.POOL.cool
    monkeypatch.setattr(deepseek.POOL, "keys", [])
    with pytest.raises(HTTPException) as err:
        await deepseek.ask(prompt="hi")
    assert err.value.status_code == 503
    with pytest.raises(HTTPException):
        deepseek._messages(None, None, None)
