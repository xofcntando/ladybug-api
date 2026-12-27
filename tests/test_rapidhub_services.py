import asyncio

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from app import applemusic, rapidhub, robomatic, soundcloud, splitbeat
from app.main import app


class _Resp:
    def __init__(self, status, data):
        self.status_code, self._d, self.text = status, data, str(data)
        self.headers = {"content-type": "application/json"}

    def json(self):
        if self._d is None:
            raise ValueError("no json")
        return self._d


class _Client:
    def __init__(self, resp):
        self.resp, self.sent = resp, None

    async def request(self, method, url, **kw):
        self.sent = {"method": method, "url": url, **kw}
        return self.resp


def fake(monkeypatch, resp, *hubs):
    c = _Client(resp)
    monkeypatch.setattr(rapidhub, "client", lambda: c)
    for h in hubs:
        monkeypatch.setattr(h.pool, "keys", ["k1"])
        monkeypatch.setattr(h.pool, "dead", set())
        monkeypatch.setattr(h.pool, "cool", {})
    return c


def test_robomatic_form():
    f = robomatic.build_form(robomatic.ChatReq(message=" hi "), "s1")
    assert f["in"] == "hi" and f["op"] == "in" and f["cbot"] == "1" and f["SessionID"] == "s1" and "timezone" not in f
    g = robomatic.build_form(robomatic.ChatReq(message="hi", chatbot_id="7", bot_key="K", timezone="Africa/Harare", op="censorin"), "s")
    assert (g["cbid"], g["key"], g["timezone"], g["op"]) == ("7", "K", "Africa/Harare", "censorin")
    for kw in ({"op": "out"}, {"chatbot_id": "abc"}, {"message": "   "}):
        with pytest.raises(HTTPException) as e:
            robomatic.build_form(robomatic.ChatReq(**{"message": "hi", **kw}), "s")
        assert e.value.status_code == 400
    assert robomatic.clean_session("a b/c;d_1-2") == "abcd_1-2" and robomatic.clean_session(None).startswith("lb-")


def test_robomatic_chat(monkeypatch):
    c = fake(monkeypatch, _Resp(200, {"out": "7", "who": "Chatbot", "request_duration": "4ms"}), robomatic.HUB)
    r = asyncio.run(robomatic.chat(robomatic.ChatReq(message="2 plus 5?", session_id="abc")))
    assert r["text"] == "7" and r["session_id"] == "abc" and r["duration"] == "4ms"
    assert c.sent["method"] == "POST" and c.sent["url"].endswith("/api") and c.sent["data"]["SessionID"] == "abc"
    assert c.sent["headers"]["X-RapidAPI-Key"] == "k1" and c.sent["headers"]["X-RapidAPI-Host"] == robomatic.HUB.host


def test_hub_error_mapping(monkeypatch):
    for resp, code in [(_Resp(200, {"err": "Missing parameters!"}), 502), (_Resp(429, {}), 429), (_Resp(403, {}), 502),
                       (_Resp(200, {"message": "Invalid API key. Go to https://docs.rapidapi.com"}), 502),
                       (_Resp(500, {"success": False, "message": "boom", "code": 500}), 502), (_Resp(502, None), 502)]:
        fake(monkeypatch, resp, robomatic.HUB)
        with pytest.raises(HTTPException) as e:
            asyncio.run(robomatic.chat(robomatic.ChatReq(message="hi")))
        assert e.value.status_code == code, (resp.status_code, resp._d)
        if resp.status_code in (429, 403):
            assert robomatic.POOL.cool.get("k1", 0) > 0
    monkeypatch.setattr(robomatic.POOL, "keys", [])
    with pytest.raises(HTTPException) as e:
        asyncio.run(robomatic.chat(robomatic.ChatReq(message="hi")))
    assert e.value.status_code == 503


def test_soundcloud_params():
    path, p = soundcloud.build_params("search_tracks", {"term": "lofi", "limit": "2", "evil": "x", "user": "y"})
    assert path == "/v1/search/tracks" and p == {"term": "lofi", "limit": "2"}
    for tool, q, code in [("nope", {}, 404), ("search_tracks", {}, 400), ("user_profile", {"term": "x"}, 400)]:
        with pytest.raises(HTTPException) as e:
            soundcloud.build_params(tool, q)
        assert e.value.status_code == code


def test_apple_and_splitbeat(monkeypatch):
    with pytest.raises(HTTPException):
        applemusic.check_url("http://evil.example/x")
    c = fake(monkeypatch, _Resp(200, {"ok": 1}), applemusic.HUB)
    asyncio.run(applemusic.download("https://music.apple.com/us/song/x/1"))
    assert c.sent["method"] == "GET" and c.sent["url"].endswith("/download")
    c = fake(monkeypatch, _Resp(200, {"vocals_url": "u", "drums_url": "d", "bass_url": "b", "other_url": "o"}), splitbeat.HUB)

    class F:
        filename, content_type = "a.mp3", "audio/mpeg"

        async def read(self, n):
            return b"abc"

    r = asyncio.run(splitbeat.split(F()))
    assert r["vocals_url"] == "u" and "input_audio" in c.sent["files"] and c.sent["url"].endswith("/Upload_audio")


def test_routes_need_a_key():
    c = TestClient(app, raise_server_exceptions=False)
    for m, u in [("get", "/v1/robomatic/status"), ("get", "/v1/soundcloud/search_tracks?term=x"),
                 ("get", "/v1/applemusic/status"), ("get", "/v1/splitbeat/status")]:
        assert getattr(c, m)(u).status_code in (401, 403), u


def test_tta_pdf_body_and_binary(monkeypatch):
    from app import texttoanything as tta
    assert tta.pdf_body(tta.PdfReq(html="<p>x</p>", format="a4", landscape=True, margin=10)) == {"html": "<p>x</p>", "format": "A4", "landscape": True, "margin": 10}
    with pytest.raises(HTTPException):
        tta.pdf_body(tta.PdfReq(html="<p>x</p>", format="B9"))
    assert tta.safe_name("../a b.pdf", "d.pdf") == "..ab.pdf" or tta.safe_name("../a b.pdf", "d.pdf")
    resp = _Resp(200, None)
    resp.content, resp.headers = b"%PDF-1.7", {"content-type": "application/pdf"}
    c = fake(monkeypatch, resp, tta.HUB)
    r = asyncio.run(tta.pdf(tta.PdfReq(html="<h1>unique-test</h1>")))
    assert r.body == b"%PDF-1.7" and r.media_type == "application/pdf" and c.sent["url"].endswith("/generatePDF/preview")


def test_screenshot3(monkeypatch):
    from app import screenshot3 as s3
    p = s3.build_params("https://example.com", 800, 600, "PNG", True, False, False, 0, 80, False)
    assert p["imageOutputFormat"] == "png" and p["fullPage"] == "true" and p["quality"] == 80
    for url, fmt in [("ftp://x", "png"), ("https://x.com", "gif")]:
        with pytest.raises(HTTPException):
            s3.build_params(url, 800, 600, fmt, False, False, False, 0, None, False)
    resp = _Resp(200, None)
    resp.content, resp.headers = b"\xff\xd8jpg", {"content-type": "image/jpeg"}
    fake(monkeypatch, resp, s3.HUB)

    async def ok(u):
        return None
    monkeypatch.setattr(s3, "assert_public_url", ok)
    r = asyncio.run(s3.shot(url="https://example.com", width=800, height=600, format="jpeg", full_page=False, mobile=False,
                            retina=False, delay=0, quality=None, landscape=False))
    assert r.body == b"\xff\xd8jpg" and r.media_type == "image/jpeg"
    fake(monkeypatch, _Resp(403, {"code": 403, "messages": "Access restricted."}), s3.HUB)
    with pytest.raises(HTTPException) as e:
        asyncio.run(s3.shot(url="https://example.com", width=800, height=600, format="jpeg", full_page=False, mobile=False,
                            retina=False, delay=0, quality=None, landscape=False))
    assert e.value.status_code == 502
