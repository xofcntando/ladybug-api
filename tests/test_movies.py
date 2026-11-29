import asyncio
import functools

import pytest
from fastapi import HTTPException

from app import chatgpt42, movies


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


SHOW = {"id": "70", "imdbId": "tt1375666", "tmdbId": "movie/27205", "showType": "movie", "title": "Inception",
        "releaseYear": 2010, "rating": 86, "genres": [{"id": "scifi", "name": "Science Fiction"}],
        "imageSet": {"verticalPoster": {"w240": "https://x/240.jpg", "w480": "https://x/480.jpg"}},
        "streamingOptions": {"us": [
            {"service": {"id": "netflix", "name": "Netflix"}, "type": "subscription", "link": "https://n/1",
             "quality": "uhd", "audios": [{"language": "eng"}], "subtitles": [{"locale": {"language": "eng"}}]},
            {"service": {"id": "apple", "name": "Apple TV"}, "type": "rent", "link": "https://a/1",
             "price": {"formatted": "3.99 USD"}}],
            "gb": []}}


@pytest.fixture(autouse=True)
def fresh(monkeypatch):
    movies._cache.clear() if hasattr(movies._cache, "clear") else None
    movies._short.clear() if hasattr(movies._short, "clear") else None
    monkeypatch.setattr(movies.POOL, "keys", ["k1"])
    monkeypatch.setattr(movies.POOL, "cool", {})
    monkeypatch.setattr(movies.POOL, "dead", set())


def fake_client(seen, payload, status=200):
    class C:
        async def get(self, url, params=None, headers=None, timeout=None):
            seen.append((url, params, headers))
            return FakeResp(payload, status)
    return lambda: C()


def test_country_code_validation():
    assert movies.country_code(" US ") == "us"
    with pytest.raises(HTTPException) as err:
        movies.country_code("usa")
    assert err.value.status_code == 400


def test_slim_show_groups_options_by_type():
    out = movies.slim_show(SHOW, "us")
    assert out["poster"] == "https://x/480.jpg" and out["genres"] == ["Science Fiction"]
    assert out["streaming"]["us"]["subscription"][0]["service"] == "netflix"
    assert out["streaming"]["us"]["rent"][0]["price"] == "3.99 USD"
    assert "gb" not in out["streaming"]


@async_test
async def test_where_returns_services_and_sends_headers(monkeypatch):
    seen = []
    monkeypatch.setattr(movies, "client", fake_client(seen, [SHOW]))
    out = await movies.where(title="inception", country="US", show_type=None, limit=3)
    url, params, headers = seen[0]
    assert url.endswith("/shows/search/title") and params == {"title": "inception", "country": "us"}
    assert headers["X-RapidAPI-Host"] == movies.HOST and headers["X-RapidAPI-Key"] == "k1"
    assert out["results"][0]["available"] is True
    assert list(out["results"][0]["services"]) == ["subscription", "rent"]


@async_test
async def test_results_are_cached(monkeypatch):
    seen = []
    monkeypatch.setattr(movies, "client", fake_client(seen, [SHOW]))
    await movies.search(title="inception", country="us", show_type=None, series_granularity="show",
                        output_language="en", slim=False)
    await movies.search(title="inception", country="us", show_type=None, series_granularity="show",
                        output_language="en", slim=True)
    assert len(seen) == 1


@async_test
async def test_provider_400_message_is_passed_through(monkeypatch):
    monkeypatch.setattr(movies, "client", fake_client([], {"message": 'country "zz" is not supported'}, 400))
    with pytest.raises(HTTPException) as err:
        await movies.show(show_id="tt1375666", country="zz", output_language="en", slim=False)
    assert err.value.status_code == 400 and "zz" in err.value.detail


@async_test
async def test_429_cools_key_and_rotates(monkeypatch):
    monkeypatch.setattr(movies.POOL, "keys", ["k1", "k2"])
    used = []

    class C:
        async def get(self, url, params=None, headers=None, timeout=None):
            used.append(headers["X-RapidAPI-Key"])
            return FakeResp({"message": "quota"}, 429) if headers["X-RapidAPI-Key"] == "k1" else FakeResp([SHOW])
    monkeypatch.setattr(movies, "client", lambda: C())
    monkeypatch.setattr(movies.POOL, "_rr", 0)
    out = await movies.search(title="x", country="us", show_type=None, series_granularity="show",
                              output_language="en", slim=False)
    assert out["count"] == 1 and "k1" in movies.POOL.cool


@async_test
async def test_unconfigured_is_503(monkeypatch):
    monkeypatch.setattr(movies.POOL, "keys", [])
    with pytest.raises(HTTPException) as err:
        await movies.genres()
    assert err.value.status_code == 503


@async_test
async def test_show_id_formats(monkeypatch):
    seen = []
    monkeypatch.setattr(movies, "client", fake_client(seen, SHOW))
    for sid in ("tt1375666", "movie/27205", "tv/1396", "70"):
        await movies.show(show_id=sid, country="us", output_language="en", slim=True)
    assert seen[1][0].endswith("/shows/movie/27205")
    with pytest.raises(HTTPException) as err:
        await movies.show(show_id="../etc/passwd", country="us", output_language="en", slim=False)
    assert err.value.status_code == 400


def test_routes_are_owner_only_and_validate(monkeypatch):
    from fastapi.testclient import TestClient
    from app.main import app
    c = TestClient(app)
    assert c.get("/v1/movies/status").status_code in (401, 403)
    key = {"x-api-key": "lb_test_movies"}
    assert c.get("/v1/movies/discover?order_by=chaos", headers=key).status_code == 400
    assert c.get("/v1/movies/search?title=x&country=usa", headers=key).status_code == 400
    assert c.get("/v1/movies/changes?change_type=nope", headers=key).status_code == 400


# ------------------------------------------------------------- chatgpt42 fixes
def test_unknown_model_is_400_not_silent_fallback():
    with pytest.raises(HTTPException) as err:
        chatgpt42.resolve_model("bogus")
    assert err.value.status_code == 400 and "gpt-4o" in err.value.detail


def test_content_parts_are_flattened():
    msgs = chatgpt42._messages(None, [{"role": "user", "content": [{"type": "text", "text": "Say hi"},
                                                                 {"type": "image_url", "image_url": {}}]}], None)
    assert msgs == [{"role": "user", "content": "Say hi"}]


@async_test
async def test_http_200_error_body_is_surfaced(monkeypatch):
    class C:
        async def post(self, *a, **k):
            return FakeResp({"Error": "Invalid Json"})
    monkeypatch.setattr(chatgpt42, "client", lambda: C())
    monkeypatch.setattr(chatgpt42.POOL, "keys", ["k1"])
    monkeypatch.setattr(chatgpt42.POOL, "cool", {})
    with pytest.raises(HTTPException) as err:
        await chatgpt42.ask(prompt="hi", fallback=False)
    assert "Invalid Json" in err.value.detail


@async_test
async def test_failed_route_falls_back(monkeypatch):
    paths = []

    class C:
        async def post(self, url, **k):
            paths.append(url.rsplit("/", 1)[1])
            return FakeResp({"message": "boom"}, 500) if url.endswith("/gpt5") else FakeResp({"result": "ok"})
    monkeypatch.setattr(chatgpt42, "client", lambda: C())
    monkeypatch.setattr(chatgpt42.POOL, "keys", ["k1"])
    monkeypatch.setattr(chatgpt42.POOL, "cool", {})
    out = await chatgpt42.ask(prompt="hi", model="gpt-5")
    assert out["text"] == "ok" and out["fallback_from"] == "gpt-5" and paths[0] == "gpt5"


@async_test
async def test_monthly_quota_message_and_key_rotation(monkeypatch):
    monkeypatch.setattr(chatgpt42.POOL, "keys", ["k1", "k2"])
    monkeypatch.setattr(chatgpt42.POOL, "cool", {})
    monkeypatch.setattr(chatgpt42.POOL, "_rr", 0)

    class C:
        async def post(self, url, json=None, data=None, files=None, headers=None, timeout=None):
            if headers["X-RapidAPI-Key"] == "k1":
                return FakeResp({"message": "You have exceeded the MONTHLY quota"}, 429)
            return FakeResp({"result": "from k2"})
    monkeypatch.setattr(chatgpt42, "client", lambda: C())
    out = await chatgpt42.ask(prompt="hi", model="gpt-4o")
    assert out["text"] == "from k2"

    monkeypatch.setattr(chatgpt42.POOL, "keys", ["k1"])
    monkeypatch.setattr(chatgpt42.POOL, "cool", {})
    with pytest.raises(HTTPException) as err:
        await chatgpt42.ask(prompt="hi", model="gpt-4o")
    assert err.value.status_code == 429 and "monthly quota" in err.value.detail


def test_rapid_lang_names_become_codes():
    from app import rapid
    assert rapid.normalize_lang("English ") == "en"
    assert rapid.normalize_lang("English+") == "en"
    assert rapid.normalize_lang("EN") == "en"
    assert rapid.normalize_lang("pt-BR") == "pt"
    assert rapid.normalize_lang("Persian") == "fa"
    tool = {"method": "GET", "params": [{"k": "query", "type": "text", "in": "query", "required": True},
                                        {"k": "lang", "type": "text", "in": "query"}]}
    q, _ = rapid.build_request(tool, {"query": " man of steel ", "lang": "English "}, {})
    assert q == {"query": "man of steel", "lang": "en"}
