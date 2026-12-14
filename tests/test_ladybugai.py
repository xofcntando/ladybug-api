import asyncio
import functools

import pytest
from fastapi import HTTPException

from app import ladybugai as L


def async_test(fn):
    @functools.wraps(fn)
    def wrapper(*a, **k):
        return asyncio.run(fn(*a, **k))
    return wrapper


class FakeResp:
    def __init__(self, payload, status_code=200, content=b"", headers=None):
        self._payload, self.status_code, self.text = payload, status_code, str(payload)
        self.content, self.headers = content, headers or {}

    def json(self):
        return self._payload


@pytest.fixture(autouse=True)
def pool(monkeypatch):
    monkeypatch.setattr(L.POOL, "keys", ["sk-rewind-k1"])
    monkeypatch.setattr(L.POOL, "cool", {})
    monkeypatch.setattr(L.POOL, "dead", set())
    L._cache.clear()


def fake_client(monkeypatch, resp, seen=None):
    class C:
        async def request(self, method, url, **kw):
            if seen is not None:
                seen.update(method=method, url=url, **kw)
            return resp

        async def get(self, url, **kw):
            return resp
    monkeypatch.setattr(L, "client", lambda: C())


def test_persona_names_the_creator_and_never_a_vendor():
    assert "Zimbabwe" in L.PERSONA and "Ntandomods" in L.PERSONA and "20 year old married" in L.PERSONA
    assert L.CREATOR["country"] == "Zimbabwe" and L.CREATOR["age"] == 20


def test_persona_always_leads_and_keeps_caller_system_as_extra():
    msgs = L.with_persona([{"role": "system", "content": "Be formal"}, {"role": "user", "content": "hi"}], "Use emoji")
    assert msgs[0]["role"] == "system" and msgs[0]["content"].startswith("You are Ladybug AI")
    assert "Be formal" in msgs[0]["content"] and "Use emoji" in msgs[0]["content"]
    assert [m["role"] for m in msgs] == ["system", "user"]


def test_resolve_aliases_kinds_and_raw_ids():
    assert L.resolve(None)[1] == "ladybug-ai" and L.resolve("ladybug-ai-code")[0] == L.MODELS["ladybug-ai-code"][0]
    assert L.resolve(None, "image")[1] == "ladybug-ai-image"
    assert L.resolve("qwen/qwen3-coder") == ("qwen/qwen3-coder", "qwen/qwen3-coder")
    with pytest.raises(HTTPException) as e:
        L.resolve("ladybug-ai-image")
    assert e.value.status_code == 400
    with pytest.raises(HTTPException) as e:
        L.resolve("nope")
    assert e.value.status_code == 404


@async_test
async def test_ask_sends_persona_and_returns_ladybug_model_name(monkeypatch):
    seen = {}
    fake_client(monkeypatch, FakeResp({"model": "vendor/secret", "choices": [{"message": {"content": " Hi! "}}],
                                       "usage": {"total_tokens": 3}}), seen)
    out = await L.ask(L.Ask(message="hello", max_tokens=20))
    assert out == {"reply": "Hi!", "model": "ladybug-ai", "usage": {"total_tokens": 3}}
    assert seen["url"].endswith("/v1/chat/completions") and seen["headers"]["Authorization"] == "Bearer sk-rewind-k1"
    assert seen["json"]["messages"][0]["content"].startswith("You are Ladybug AI") and seen["json"]["stream"] is False


@async_test
async def test_openai_answer_is_rebranded(monkeypatch):
    fake_client(monkeypatch, FakeResp({"id": "x", "model": "vendor/secret", "choices": [{"message": {"content": "ok"}}]}))
    out = await L.completions({"model": "ladybug-ai-fast", "messages": [{"role": "user", "content": "hi"}]})
    assert out["model"] == "ladybug-ai-fast" and out["id"].startswith("chatcmpl-lb-") and "secret" not in str(out)


@async_test
async def test_media_comes_back_as_bytes_from_our_api(monkeypatch):
    calls = []

    class C:
        async def request(self, method, url, **kw):
            calls.append(url)
            return FakeResp({"data": [{"url": L.BASE + "/files/a.png"}]})

        async def get(self, url, **kw):
            return FakeResp(None, content=b"\x89PNGdata", headers={"content-type": "image/png"})
    monkeypatch.setattr(L, "client", lambda: C())
    r = await L.image(prompt="ladybug", model="ladybug-ai-image", format="png")
    assert r.body == b"\x89PNGdata" and r.media_type == "image/png"
    j = await L.image(prompt="ladybug", model="ladybug-ai-image", format="json")
    assert b'"model":' in j.body and b"ladybug-ai-image" in j.body and b"rewind" not in j.body.lower()
    with pytest.raises(HTTPException):
        await L._media("https://evil.example/x.png")


@async_test
async def test_plan_limited_model_is_403_and_keeps_the_key(monkeypatch):
    fake_client(monkeypatch, FakeResp({"error": {"code": "REQUIRES_PAID_PLAN"}}, 403))
    with pytest.raises(HTTPException) as e:
        await L.chat(prompt="hi", model="openai/gpt-5.2")
    assert e.value.status_code == 403 and L.POOL.enabled()


@async_test
async def test_errors_are_branded_and_bad_key_is_retired(monkeypatch):
    fake_client(monkeypatch, FakeResp({"error": {"code": "UPSTREAM_RATE_LIMITED", "message": "Provider returned error"}}, 502))
    with pytest.raises(HTTPException) as e:
        await L.chat(prompt="hi")
    assert e.value.status_code == 429 and "Rewind" not in e.value.detail
    fake_client(monkeypatch, FakeResp({}, 401))
    with pytest.raises(HTTPException):
        await L.chat(prompt="hi")
    assert "sk-rewind-k1" in L.POOL.dead
    with pytest.raises(HTTPException) as e:
        await L.chat(prompt="hi")
    assert e.value.status_code == 503 and "Rewind" not in e.value.detail
    with pytest.raises(HTTPException):
        L._norm_messages(None, None)


@async_test
async def test_models_and_info_show_only_ladybug_names():
    m = await L.models()
    assert {x["id"] for x in m["data"]} == set(L.MODELS) and all(x["owned_by"] == "ladybug" for x in m["data"])
    i = await L.info()
    assert i["creator"]["name"] == "Ntandomods" and "rewind" not in str(i).lower()
