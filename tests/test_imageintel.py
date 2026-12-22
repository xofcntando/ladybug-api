import asyncio

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from app import imageintel
from app.main import app


def test_build_body_needs_exactly_one_source():
    with pytest.raises(HTTPException) as e:
        imageintel.build_body("blur", None, None)
    assert e.value.status_code == 400
    with pytest.raises(HTTPException):
        imageintel.build_body("blur", "https://x/y.jpg", "AAAA")
    with pytest.raises(HTTPException):
        imageintel.build_body("blur", "ftp://x/y.jpg", None)


def test_build_body_options_only_for_their_tool():
    assert imageintel.build_body("colors", "https://x/y.jpg", None, colors=3) == {"url": "https://x/y.jpg", "colors": 3}
    assert imageintel.build_body("blur", "https://x/y.jpg", None, colors=3) == {"url": "https://x/y.jpg"}
    assert imageintel.build_body("moderate", None, "AAAA", threshold=0.2) == {"base64": "AAAA", "threshold": 0.2}
    assert imageintel.build_body("blur", None, "data:image/png;base64,AAAA") == {"base64": "AAAA"}


class _Resp:
    def __init__(self, status, data):
        self.status_code, self._d, self.text = status, data, str(data)

    def json(self):
        return self._d


def _fake(monkeypatch, resp):
    calls = []

    class C:
        async def post(self, url, json=None, headers=None, timeout=None):
            calls.append((url, json))
            return resp

    monkeypatch.setattr(imageintel, "client", lambda: C())
    monkeypatch.setattr(imageintel.POOL, "keys", ["k1"])
    monkeypatch.setattr(imageintel.POOL, "cool", {})
    imageintel._cache.clear() if hasattr(imageintel._cache, "clear") else None
    return calls


def test_run_returns_provider_data_and_caches(monkeypatch):
    calls = _fake(monkeypatch, _Resp(200, {"score": 89, "factors": {"sharpness": 100}}))
    out = asyncio.run(imageintel.run("quality", {"url": "https://x/cache-test.jpg"}))
    assert out["score"] == 89 and out["tool"] == "quality" and out["cached"] is False
    assert calls[0][0].endswith("/quality")
    again = asyncio.run(imageintel.run("quality", {"url": "https://x/cache-test.jpg"}))
    assert again["cached"] is True and len(calls) == 1


def test_run_maps_provider_errors(monkeypatch):
    _fake(monkeypatch, _Resp(400, {"error": "InputError", "message": "Could not read the image."}))
    with pytest.raises(HTTPException) as e:
        asyncio.run(imageintel.run("blur", {"url": "https://x/bad-1.jpg"}))
    assert e.value.status_code == 400 and "read the image" in e.value.detail
    _fake(monkeypatch, _Resp(429, {}))
    with pytest.raises(HTTPException) as e:
        asyncio.run(imageintel.run("blur", {"url": "https://x/bad-2.jpg"}))
    assert e.value.status_code == 429 and imageintel.POOL.cool.get("k1", 0) > 0
    _fake(monkeypatch, _Resp(403, {}))
    with pytest.raises(HTTPException) as e:
        asyncio.run(imageintel.run("blur", {"url": "https://x/bad-3.jpg"}))
    assert e.value.status_code == 502


def test_unknown_tool_and_unconfigured(monkeypatch):
    with pytest.raises(HTTPException) as e:
        asyncio.run(imageintel.run("nope", {"url": "https://x/y.jpg"}))
    assert e.value.status_code == 404
    monkeypatch.setattr(imageintel.POOL, "keys", [])
    with pytest.raises(HTTPException) as e:
        asyncio.run(imageintel.run("blur", {"url": "https://x/unconf.jpg"}))
    assert e.value.status_code == 503


def test_routes_need_a_key():
    c = TestClient(app, raise_server_exceptions=False)
    assert c.get("/v1/image/intel/status").status_code in (401, 403)
    assert c.post("/v1/image/intel/blur", json={"url": "https://x/y.jpg"}).status_code in (401, 403)
