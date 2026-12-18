import asyncio
import json
import subprocess

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from app import rapid, shazam
from app.main import app

H = {"X-API-Key": "testkey"}


class Up:
    def __init__(self, payload=None, status=200, ctype="application/json", content=None):
        self.status_code = status
        self.content = content if content is not None else json.dumps(payload).encode()
        self.headers = {"content-type": ctype, "x-ratelimit-requests-remaining": "7"}
        self.text = self.content.decode("utf-8", "ignore")

    def json(self):
        return json.loads(self.content)


class FakeClient:
    def __init__(self, resp):
        self.resp, self.calls = resp, []

    async def request(self, method, url, params=None, json=None, headers=None, timeout=None):
        self.calls.append({"method": method, "url": url, "params": params, "json": json, "headers": headers})
        return self.resp


@pytest.fixture
def fake(monkeypatch):
    def make(resp):
        c = FakeClient(resp)
        monkeypatch.setattr(rapid, "client", lambda: c)
        rapid._cache.clear()
        for pid in rapid.CATALOG:
            monkeypatch.setitem(rapid.POOLS, pid, rapid.KeyPool(["k_" + pid]))
        return c
    return make


def test_catalog_has_all_providers_and_no_keys():
    assert set(rapid.CATALOG) == {"openai", "flux", "gsearch", "spotifydl", "spotify", "social", "tiktok", "igdl",
                                "websearch", "simplegpt", "swiftai", "copilot", "openaitts", "chatgpt26", "adultgpt", "nsfw", "phototoanime", "ytcloud", "funfacts"}
    raw = rapid.CATALOG_PATH.read_text()
    assert "32032eaf" not in raw and "x-api-key" not in raw.lower()
    for p in rapid.CATALOG.values():
        ids = [t["id"] for t in p["tools"]]
        assert len(ids) == len(set(ids))
        assert all(t["path"].startswith("/") and t["method"] in ("GET", "POST") for t in p["tools"])


def test_build_request_splits_query_and_body_and_coerces():
    _, chat = rapid._tool("openai", "chatgpt-gpt-35-powerful-and-accurate")
    q, b = rapid.build_request(chat, {}, {"messages": '[{"role":"user","content":"hi"}]', "web_access": "false"})
    assert q == {} and b["messages"][0]["content"] == "hi" and b["web_access"] is False
    _, sp = rapid._tool("spotify", "search")
    q, b = rapid.build_request(sp, {"term": "Jazz", "limit": "5"}, {})
    assert q == {"term": "Jazz", "limit": 5} and b is None


def test_missing_required_and_bad_json_are_400():
    _, sp = rapid._tool("spotify", "search")
    with pytest.raises(HTTPException) as e:
        rapid.build_request(sp, {}, {})
    assert e.value.status_code == 400 and "term" in e.value.detail
    _, chat = rapid._tool("openai", "chatgpt-gpt-35-powerful-and-accurate")
    with pytest.raises(HTTPException) as e:
        rapid.build_request(chat, {}, {"messages": "{nope"})
    assert e.value.status_code == 400


def test_get_route_calls_catalog_host_and_caches(fake):
    c = fake(Up({"results": [1]}))
    with TestClient(app) as tc:
        r = tc.get("/v1/rapid/gsearch/search?query=nike&limit=2", headers=H)
        assert r.status_code == 200 and r.json() == {"results": [1]}
        assert tc.get("/v1/rapid/gsearch/search?query=nike&limit=2", headers=H).headers.get("x-cache") == "hit"
    assert len(c.calls) == 1
    call = c.calls[0]
    assert call["url"] == "https://google-search74.p.rapidapi.com/" and call["params"] == {"query": "nike", "limit": 2}
    assert call["headers"]["X-RapidAPI-Host"] == "google-search74.p.rapidapi.com"


def test_post_route_sends_json_body(fake):
    c = fake(Up({"result": "Hi!", "status": True}))
    with TestClient(app) as tc:
        r = tc.post("/v1/rapid/openai/chatgpt-gpt-35-powerful-and-accurate", headers=H,
                    json={"messages": [{"role": "user", "content": "hi"}]})
    assert r.status_code == 200 and r.json()["result"] == "Hi!"
    assert c.calls[0]["method"] == "POST" and c.calls[0]["json"]["messages"][0]["content"] == "hi"


def test_binary_passthrough_and_empty_is_502(fake):
    fake(Up(ctype="image/png", content=b"\x89PNG\r\n\x1a\nxxxx"))
    with TestClient(app) as tc:
        r = tc.post("/v1/rapid/flux/text-to-image-generator-flux-free-api", headers=H, json={"prompt": "a ladybug"})
        assert r.status_code == 200 and r.headers["content-type"] == "image/png"
    fake(Up(ctype="image/png", content=b""))
    with TestClient(app) as tc:
        r = tc.post("/v1/rapid/flux/text-to-image-generator-flux-free-api", headers=H, json={"prompt": "a ladybug"})
        assert r.status_code == 502


def test_upstream_errors_map_cleanly(fake):
    fake(Up({"message": "You are not subscribed to this API."}, status=403))
    with TestClient(app) as tc:
        r = tc.get("/v1/rapid/gsearch/search?query=x", headers=H)
    assert r.status_code == 502 and "not subscribed" in r.json()["detail"]
    fake(Up({"message": "limit"}, status=429))
    with TestClient(app) as tc:
        assert tc.get("/v1/rapid/gsearch/search?query=y", headers=H).status_code == 429


def test_unknown_and_customer_key_blocked(fake):
    fake(Up({}))
    with TestClient(app) as tc:
        assert tc.get("/v1/rapid/nope/x", headers=H).status_code == 404
        assert tc.get("/v1/rapid/gsearch/nope", headers=H).status_code == 404
        assert tc.get("/v1/rapid", headers=H).json()["providers"]
        assert tc.get("/v1/rapid/spotify/status", headers=H).status_code == 200
        assert tc.get("/v1/rapid/gsearch/search?query=x", headers={"X-API-Key": "lb_free_customer"}).status_code in (401, 403)


def test_unconfigured_provider_is_503(monkeypatch):
    monkeypatch.setitem(rapid.POOLS, "gsearch", rapid.KeyPool([]))
    with TestClient(app) as tc:
        r = tc.get("/v1/rapid/gsearch/search?query=zzz", headers=H)
    assert r.status_code == 503 and "RAPIDAPI_KEY" in r.json()["detail"]


def _make_video(tmp_path):
    out = tmp_path / "v.mp4"
    cmd = [shazam._ffmpeg(), "-y", "-v", "error", "-f", "lavfi", "-i", "sine=frequency=440:duration=4",
           "-f", "lavfi", "-i", "color=c=red:s=64x64:d=4", "-shortest", "-c:v", "mpeg4", "-c:a", "aac", str(out)]
    subprocess.run(cmd, check=True, capture_output=True, timeout=60)
    return out


def test_is_video_by_type_and_extension():
    assert shazam.is_video("a.MP4", None) and shazam.is_video("x", "video/webm")
    assert not shazam.is_video("a.mp3", "audio/mpeg")


def test_extract_clip_pulls_mp3_audio_out_of_a_video(tmp_path):
    clip = shazam._extract_clip(_make_video(tmp_path).read_bytes(), "v.mp4")
    assert len(clip) > 2000


def test_extract_clip_rejects_junk():
    with pytest.raises(HTTPException) as e:
        shazam._extract_clip(b"not media at all" * 50, "x.mp4")
    assert e.value.status_code == 422


def test_recognize_media_sends_the_clip_to_shazam(tmp_path, monkeypatch):
    seen = {}

    async def fake_file(name, content, ctype, retries=1):
        seen.update(name=name, size=len(content), ctype=ctype)
        return {"track": {"title": "Yellow"}}
    monkeypatch.setattr(shazam, "_recognize_file", fake_file)
    out = asyncio.run(shazam._recognize_media("v.mp4", _make_video(tmp_path).read_bytes(), "video/mp4", 0))
    assert seen["name"] == "clip.mp3" and seen["ctype"] == "audio/mpeg" and seen["size"] > 2000
    assert out["source"]["type"] == "video" and out["track"]["title"] == "Yellow"


def test_new_rapidapi_providers_are_in_the_catalog():
    for pid, host in [("websearch", "real-time-web-search.p.rapidapi.com"), ("simplegpt", "simple-gpt1.p.rapidapi.com"),
                      ("swiftai", "swift-ai.p.rapidapi.com"), ("copilot", "copilot5.p.rapidapi.com"),
                      ("openaitts", "open-ai-text-to-speech1.p.rapidapi.com"),
                      ("chatgpt26", "chat-gpt26.p.rapidapi.com")]:
        assert rapid.CATALOG[pid]["host"] == host and rapid.CATALOG[pid]["tools"]
        assert pid in rapid.POOLS


def test_header_params_travel_as_headers_not_body():
    _, gen = rapid._tool("swiftai", "generate-content")
    body = {"contents": '[{"parts":[{"text":"hi"}],"role":"user"}]', "model": "gemini-4-argon"}
    q, b = rapid.build_request(gen, {}, body)
    assert "model" not in b and b["contents"][0]["role"] == "user"
    assert rapid.header_params(gen, {}, body) == {"variation": "gemini-4-argon"}
    _, ws = rapid._tool("websearch", "search-light")
    assert rapid.header_params(ws, {"q": "x"}, {}) == {}
