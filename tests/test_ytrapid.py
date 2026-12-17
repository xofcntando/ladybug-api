import asyncio

import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from app import ytrapid

PLAYER = {"status": "OK", "id": "arj7oStGLkU", "title": "Talk", "lengthSeconds": "844", "channelTitle": "TED",
          "thumbnail": [{"url": "https://i.ytimg.com/vi/x/hq.jpg"}], "expiresInSeconds": "21540",
          "formats": [{"itag": 18, "url": "https://rr/18", "mimeType": 'video/mp4; codecs="avc1, mp4a"', "qualityLabel": "360p",
                       "height": 360, "audioQuality": "AUDIO_QUALITY_LOW"}],
          "adaptiveFormats": [{"itag": 140, "url": "https://rr/140", "mimeType": 'audio/mp4; codecs="mp4a.40.2"'}]}


class FakeResp:
    def __init__(self, payload, status_code=200):
        self._p, self.status_code, self.text = payload, status_code, str(payload)

    def json(self):
        return self._p


class FakeClient:
    def __init__(self, resp):
        self.resp, self.calls = resp, []

    async def get(self, url, params=None, headers=None, timeout=None):
        self.calls.append((url, dict(params or {})))
        return self.resp


@pytest.fixture
def setup(monkeypatch):
    monkeypatch.setattr(ytrapid.POOL, "keys", ["k1"])
    monkeypatch.setattr(ytrapid.POOL, "cool", {})
    ytrapid._cache._d.clear()

    def use(resp):
        fc = FakeClient(resp)
        monkeypatch.setattr(ytrapid, "client", lambda: fc)
        return fc
    return use


def _app():
    app = FastAPI()
    app.include_router(ytrapid.router)
    return TestClient(app)


def test_id_helpers():
    assert ytrapid.video_id("https://youtu.be/dQw4w9WgXcQ") == "dQw4w9WgXcQ"
    assert ytrapid.video_id("https://www.youtube.com/shorts/dQw4w9WgXcQ") == "dQw4w9WgXcQ"
    assert ytrapid.playlist_id("https://www.youtube.com/playlist?list=PLMC9KNkIncKseYxDN2niH6glGRWKsLtde") == "PLMC9KNkIncKseYxDN2niH6glGRWKsLtde"


def test_video_route_normalises_link_and_forwards_only_known_params(setup):
    fc = setup(FakeResp({"id": "dQw4w9WgXcQ"}))
    r = _app().get("/v1/ytrapid/video", params={"id": "https://youtu.be/dQw4w9WgXcQ?t=4", "lang": "en", "junk": "x"})
    assert r.status_code == 200
    assert fc.calls == [("https://yt-api.p.rapidapi.com/video/info", {"id": "dQw4w9WgXcQ", "lang": "en"})]


def test_channel_handle_becomes_forUsername(setup):
    fc = setup(FakeResp({"title": "TED"}))
    assert _app().get("/v1/ytrapid/channel", params={"id": "@TED"}).status_code == 200
    assert fc.calls[0][1] == {"forUsername": "@TED"}
    fc2 = setup(FakeResp({"title": "TED"}))
    _app().get("/v1/ytrapid/channel", params={"id": "https://www.youtube.com/channel/UCAuUUnT6oDeKwE6v1NGQxug"})
    assert fc2.calls[0][1] == {"id": "UCAuUUnT6oDeKwE6v1NGQxug"}


def test_missing_required_param_is_400(setup):
    setup(FakeResp({}))
    r = _app().get("/v1/ytrapid/search")
    assert r.status_code == 400 and "query" in r.json()["detail"]


def test_search_paging_token_alone_is_enough(setup):
    fc = setup(FakeResp({"data": []}))
    assert _app().get("/v1/ytrapid/search", params={"token": "abc"}).status_code == 200
    assert fc.calls[0][1] == {"token": "abc"}


def test_second_identical_call_is_cached(setup):
    fc = setup(FakeResp({"data": [1]}))
    c = _app()
    c.get("/v1/ytrapid/trending", params={"geo": "US"})
    c.get("/v1/ytrapid/trending", params={"geo": "US"})
    assert len(fc.calls) == 1


def test_429_cools_key(setup):
    setup(FakeResp({}, 429))
    r = _app().get("/v1/ytrapid/trending")
    assert r.status_code == 429 and ytrapid.POOL.cool.get("k1", 0) > 0


def test_provider_error_becomes_502(setup):
    setup(FakeResp({"error": "Video unavailable"}, 200))
    assert _app().get("/v1/ytrapid/video", params={"id": "dQw4w9WgXcQ"}).status_code == 502


def test_dl_info_requires_status_ok(setup):
    setup(FakeResp({"status": "fail", "reason": "x"}))
    with pytest.raises(HTTPException) as e:
        asyncio.run(ytrapid.info("dQw4w9WgXcQ"))
    assert e.value.status_code == 502


def test_links_pick_audio_and_video(setup):
    setup(FakeResp(PLAYER))
    from fastapi import FastAPI as F
    a = F()
    a.include_router(ytrapid.internal_router)
    j = TestClient(a).get("/v1/ytrapid/links", params={"url": "arj7oStGLkU"}).json()
    assert j["audio"]["itag"] == 140 and j["video"]["itag"] == 18 and j["duration"] == 844


def test_openapi_lists_all_routes():
    paths = _app().get("/openapi.json").json()["paths"]
    assert "/v1/ytrapid/search" in paths and "/v1/ytrapid/channel/videos" in paths
    names = [p["name"] for p in paths["/v1/ytrapid/search"]["get"]["parameters"]]
    assert "query" in names and "upload_date" in names
