import asyncio
import functools

import pytest
from fastapi import HTTPException

from app import rewind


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


@pytest.fixture(autouse=True)
def pool(monkeypatch):
    monkeypatch.setattr(rewind.POOL, "keys", ["sk-rewind-k1"])
    monkeypatch.setattr(rewind.POOL, "cool", {})
    monkeypatch.setattr(rewind.POOL, "dead", set())
    rewind._cache.clear()


def fake_client(monkeypatch, resp, seen=None):
    class C:
        async def request(self, method, url, **kw):
            if seen is not None:
                seen.update(method=method, url=url, **kw)
            return resp
    monkeypatch.setattr(rewind, "client", lambda: C())


@async_test
async def test_chat_posts_openai_body_with_bearer(monkeypatch):
    seen = {}
    fake_client(monkeypatch, FakeResp({"model": "m", "choices": [{"message": {"content": " Hi! "}}], "usage": {"total_tokens": 3}}), seen)
    out = await rewind.chat_route(prompt="hello", system="terse", model="qwen/qwen3-coder", temperature=None, max_tokens=20)
    assert out["text"] == "Hi!" and seen["url"].endswith("/v1/chat/completions")
    assert seen["headers"]["Authorization"] == "Bearer sk-rewind-k1"
    assert seen["json"]["messages"][0] == {"role": "system", "content": "terse"} and seen["json"]["max_tokens"] == 20


@async_test
async def test_image_and_tts_shapes(monkeypatch):
    fake_client(monkeypatch, FakeResp({"data": [{"url": "https://api.rewind.ai/files/a.png"}]}))
    assert (await rewind.image(prompt="ladybug", model=rewind.IMAGE_MODEL))["url"].endswith("a.png")
    fake_client(monkeypatch, FakeResp({"audio_url": "https://api.rewind.ai/files/a.mp3", "format": "mp3", "voice": "af_heart"}))
    assert (await rewind.tts(text="hello", voice="af_heart", model=rewind.TTS_MODEL))["format"] == "mp3"


@async_test
async def test_models_filter_and_cache(monkeypatch):
    rows = [{"id": "a/free", "name": "A", "type": "chat", "accessTier": "ANONYMOUS"},
            {"id": "b/paid", "name": "B", "type": "chat", "accessTier": "PAID"},
            {"id": "c/img", "name": "C", "type": "image", "accessTier": "PAID"}]
    fake_client(monkeypatch, FakeResp({"models": rows}))
    assert [m["id"] for m in (await rewind.models(type="chat", q=None, free=True, limit=50))["models"]] == ["a/free"]
    assert (await rewind.models(type="image", q=None, free=False, limit=50))["count"] == 1


@async_test
async def test_errors_are_mapped(monkeypatch):
    fake_client(monkeypatch, FakeResp({"error": {"code": "UPSTREAM_RATE_LIMITED", "message": "Provider returned error"}}, 502))
    with pytest.raises(HTTPException) as e:
        await rewind.chat(prompt="hi")
    assert e.value.status_code == 429
    fake_client(monkeypatch, FakeResp({}, 401))
    with pytest.raises(HTTPException) as e:
        await rewind.chat(prompt="hi")
    assert e.value.status_code == 502 and "sk-rewind-k1" in rewind.POOL.dead
    with pytest.raises(HTTPException) as e:
        await rewind.chat(prompt="hi")
    assert e.value.status_code == 503
    with pytest.raises(HTTPException):
        rewind._messages(None, None, None)
