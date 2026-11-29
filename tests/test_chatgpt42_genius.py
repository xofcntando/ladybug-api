import asyncio
import functools

import pytest
from fastapi import HTTPException

from app import chatgpt42, genius


def async_test(fn):
    """No pytest-asyncio in this project: run the coroutine ourselves."""
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        return asyncio.run(fn(*args, **kwargs))
    return wrapper


class FakeResp:
    def __init__(self, payload, status_code=200):
        self._payload, self.status_code = payload, status_code
        self.text = str(payload)

    def json(self):
        return self._payload


# ------------------------------------------------------------------ chatgpt42
def test_text_of_reads_both_shapes():
    openai = {"choices": [{"message": {"role": "assistant", "content": "Hello there friend."}}]}
    assert chatgpt42.text_of(openai) == "Hello there friend."
    assert chatgpt42.text_of({"result": "Hi there!", "status": True}) == "Hi there!"
    assert chatgpt42.text_of({"data": {"content": "nested"}}) == "nested"
    assert chatgpt42.text_of([{"text": "first"}]) == "first"
    assert chatgpt42.text_of({"nothing": 1}) == ""


def test_model_routing_maps_to_the_right_path():
    assert chatgpt42.MODELS["gpt-4o"] == "/gpt4o"
    assert chatgpt42.MODELS["gpt-4o-mini"] == "/chat"
    assert chatgpt42.MODELS["deepseek-r1"] == "/deepseekai"
    assert chatgpt42.MODELS["llama-3.3-70b"] == "/conversationllama3"


def test_messages_requires_prompt_or_messages():
    with pytest.raises(HTTPException) as err:
        chatgpt42._messages(None, None, None)
    assert err.value.status_code == 400
    with pytest.raises(HTTPException) as err:
        chatgpt42._messages(None, [{"role": "user", "content": ""}], None)
    assert err.value.status_code == 400
    assert chatgpt42._messages("hi", None, "be terse")[0]["role"] == "system"


@async_test
async def test_ask_posts_text_style_and_extracts_result(monkeypatch):
    seen = {}

    class C:
        async def post(self, url, json=None, data=None, files=None, headers=None, timeout=None):
            seen["url"], seen["json"], seen["headers"] = url, json, headers
            return FakeResp({"result": "Hi there!", "status": True})

    monkeypatch.setattr(chatgpt42, "client", lambda: C())
    monkeypatch.setattr(chatgpt42.POOL, "keys", ["k1"])
    monkeypatch.setattr(chatgpt42.POOL, "cool", {})
    out = await chatgpt42.ask(prompt="say hi", model="gpt-4o", system="be brief")
    assert seen["url"].endswith("/gpt4o")
    assert seen["json"]["messages"][-1] == {"role": "user", "content": "say hi"}
    assert seen["json"]["messages"][0]["role"] == "system"
    assert seen["headers"]["X-RapidAPI-Host"] == chatgpt42.HOST
    assert out["text"] == "Hi there!" and out["provider_path"] == "/gpt4o"


@async_test
async def test_ask_messages_style_hits_openai_route(monkeypatch):
    seen = {}

    class C:
        async def post(self, url, json=None, data=None, files=None, headers=None, timeout=None):
            seen["url"], seen["json"] = url, json
            return FakeResp({"choices": [{"message": {"content": "ok"}}]})

    monkeypatch.setattr(chatgpt42, "client", lambda: C())
    monkeypatch.setattr(chatgpt42.POOL, "keys", ["k1"])
    monkeypatch.setattr(chatgpt42.POOL, "cool", {})
    out = await chatgpt42.ask(messages=[{"role": "user", "content": "hey"}], model="gpt-4o-mini")
    assert seen["url"].endswith("/chat")
    assert seen["json"]["model"] == "gpt-4o-mini"
    assert out["text"] == "ok"


@async_test
async def test_429_cools_the_key(monkeypatch):
    class C:
        async def post(self, *a, **k):
            return FakeResp({"message": "quota"}, 429)

    monkeypatch.setattr(chatgpt42, "client", lambda: C())
    monkeypatch.setattr(chatgpt42.POOL, "keys", ["k1"])
    monkeypatch.setattr(chatgpt42.POOL, "cool", {})
    with pytest.raises(HTTPException) as err:
        await chatgpt42.ask(prompt="hi")
    assert err.value.status_code == 429
    assert "k1" in chatgpt42.POOL.cool


@async_test
async def test_unconfigured_pool_is_503(monkeypatch):
    monkeypatch.setattr(chatgpt42.POOL, "keys", [])
    with pytest.raises(HTTPException) as err:
        await chatgpt42.ask(prompt="hi")
    assert err.value.status_code == 503


def test_image_out_finds_url_and_base64():
    assert chatgpt42._image_out({"url": "https://x/y.png"})["url"] == "https://x/y.png"
    assert chatgpt42._image_out({"images": [{"url": "https://x/z.png"}]})["url"] == "https://x/z.png"
    assert chatgpt42._image_out({"b64_json": "A" * 300})["base64"] == "A" * 300
    with pytest.raises(HTTPException):
        chatgpt42._image_out({"nope": 1})


# ------------------------------------------------------------------ genius
SONG = {
    "id": 77782, "title": "Yellow", "title_with_featured": "Yellow", "artist_names": "Coldplay",
    "primary_artist": {"id": 1177, "name": "Coldplay"}, "album": {"id": 1234, "name": "Parachutes"},
    "release_date_components": {"year": 2000, "month": 6, "day": 26},
    "path": "/Coldplay-yellow-lyrics", "song_art_image_url": "https://images.genius.com/a.png",
    "lyrics_state": "complete", "stats": {"pageviews": 12345}, "instrumental": False,
}

LYRICS = {"lyrics": {"_type": "lyrics", "lyrics": {"body": {"plain": "[Verse 1]\nLook at the stars",
                                                           "html": "<p>Look at the stars</p>"}},
                     "song": SONG}}


def test_song_of_trims_and_builds_url():
    out = genius.song_of(SONG)
    assert out["title"] == "Yellow" and out["artist"] == "Coldplay"
    assert out["album"] == "Parachutes" and out["release_date"] == "2000-06-26"
    assert out["url"] == "https://genius.com/Coldplay-yellow-lyrics"
    assert out["pageviews"] == 12345
    assert genius.song_of({}) == {}


def test_lyrics_of_flattens_the_double_nesting():
    out = genius.lyrics_of(LYRICS)
    assert out["plain"].startswith("[Verse 1]")
    assert out["html"] == "<p>Look at the stars</p>"
    assert genius.lyrics_of({"lyrics": "raw text"})["plain"] == "raw text"
    assert genius.lyrics_of({})["plain"] is None


@async_test
async def test_search_filters_to_songs(monkeypatch):
    payload = {"hits": [{"type": "song", "result": SONG},
                        {"type": "artist", "result": {"id": 1177, "name": "Coldplay"}}]}

    class C:
        async def get(self, url, params=None, headers=None, timeout=None):
            assert url.endswith("/search/")
            assert params["q"] == "coldplay yellow"
            return FakeResp(payload)

    monkeypatch.setattr(genius, "client", lambda: C())
    monkeypatch.setattr(genius.POOL, "keys", ["k1"])
    monkeypatch.setattr(genius.POOL, "cool", {})
    genius._cache.clear()
    out = await genius.search(q="coldplay yellow", per_page=2, page=1, songs_only=True)
    assert out["count"] == 1 and out["results"][0]["song"]["id"] == 77782


@async_test
async def test_lyrics_by_id_and_cache_hit(monkeypatch):
    calls = {"n": 0}

    class C:
        async def get(self, url, params=None, headers=None, timeout=None):
            calls["n"] += 1
            return FakeResp(LYRICS)

    monkeypatch.setattr(genius, "client", lambda: C())
    monkeypatch.setattr(genius.POOL, "keys", ["k1"])
    monkeypatch.setattr(genius.POOL, "cool", {})
    genius._cache.clear()
    first = await genius.lyrics(id=77782, q=None, text_format="plain")
    second = await genius.lyrics(id=77782, q=None, text_format="plain")
    assert first["plain"].startswith("[Verse 1]")
    assert first["title"] == "Yellow" and first["resolved_from"] == "id"
    assert calls["n"] == 1  # second call served from cache
    assert second["plain"] == first["plain"]


@async_test
async def test_lyrics_by_query_searches_first(monkeypatch):
    class C:
        async def get(self, url, params=None, headers=None, timeout=None):
            if url.endswith("/search/"):
                return FakeResp({"hits": [{"type": "song", "result": SONG}]})
            return FakeResp(LYRICS)

    monkeypatch.setattr(genius, "client", lambda: C())
    monkeypatch.setattr(genius.POOL, "keys", ["k1"])
    monkeypatch.setattr(genius.POOL, "cool", {})
    genius._cache.clear()
    out = await genius.lyrics(id=None, q="coldplay yellow", text_format="both")
    assert out["resolved_from"] == "search" and out["id"] == 77782
    assert out["html"] == "<p>Look at the stars</p>"


@async_test
async def test_lyrics_needs_id_or_q():
    with pytest.raises(HTTPException) as err:
        await genius.lyrics(id=None, q=None, text_format="plain")
    assert err.value.status_code == 400


@async_test
async def test_404_is_passed_through(monkeypatch):
    class C:
        async def get(self, *a, **k):
            return FakeResp({"message": "not found"}, 404)

    monkeypatch.setattr(genius, "client", lambda: C())
    monkeypatch.setattr(genius.POOL, "keys", ["k1"])
    monkeypatch.setattr(genius.POOL, "cool", {})
    genius._cache.clear()
    with pytest.raises(HTTPException) as err:
        await genius.song(id=1)
    assert err.value.status_code == 404


@async_test
async def test_chart_flattens_chart_items(monkeypatch):
    class C:
        async def get(self, url, params=None, headers=None, timeout=None):
            assert url.endswith("/chart/songs/")
            return FakeResp({"chart_items": [{"item": SONG}]})

    monkeypatch.setattr(genius, "client", lambda: C())
    monkeypatch.setattr(genius.POOL, "keys", ["k1"])
    monkeypatch.setattr(genius.POOL, "cool", {})
    genius._cache.clear()
    out = await genius.chart(time_period="day", chart_genre="all", per_page=5, page=1)
    assert out["count"] == 1 and out["songs"][0]["title"] == "Yellow"


@async_test
async def test_genius_unconfigured_is_503(monkeypatch):
    monkeypatch.setattr(genius.POOL, "keys", [])
    with pytest.raises(HTTPException) as err:
        await genius.song(id=1)
    assert err.value.status_code == 503
