import asyncio

import pytest
from fastapi import HTTPException

from app import mp36, shazam

SHAZAM_HIT = {
    "tagid": "EA531F77",
    "matches": [{"id": "479875515", "offset": 47.9, "timeskew": 0.0}],
    "track": {
        "title": "Yellow",
        "subtitle": "Coldplay",
        "url": "https://www.shazam.com/track/215300/yellow",
        "isrc": "GBAYE0000267",
        "genres": {"primary": "Alternative"},
        "images": {"coverart": "https://is1-ssl.mzstatic.com/cover.jpg"},
        "hub": {"actions": [{"name": "apple", "type": "uri", "uri": "https://audio-ssl.itunes.apple.com/preview.m4a"}]},
        "sections": [{"metadata": [{"title": "Album", "text": "Parachutes"},
                                   {"title": "Label", "text": "Parlophone UK"},
                                   {"title": "Released", "text": "2000"}]}],
        "artists": [{"alias": "coldplay"}],
    },
}

SHAZAM_MISS = {"matches": [], "retryms": 12000, "tagid": "E4DC80D3"}


class FakeResp:
    def __init__(self, payload, status_code=200):
        self._payload, self.status_code = payload, status_code
        self.text = str(payload)

    def json(self):
        return self._payload


# ------------------------------------------------------------------ mp36
def test_mp36_video_id_shapes():
    assert mp36.video_id("https://youtu.be/dQw4w9WgXcQ") == "dQw4w9WgXcQ"
    assert mp36.video_id("https://www.youtube.com/shorts/dQw4w9WgXcQ") == "dQw4w9WgXcQ"
    assert mp36.video_id("dQw4w9WgXcQ") == "dQw4w9WgXcQ"
    assert mp36.video_id("nope") is None


def test_mp36_polls_until_the_link_appears(monkeypatch):
    calls = {"n": 0}

    class C:
        async def get(self, url, params=None, headers=None, timeout=None):
            calls["n"] += 1
            assert params["id"] == "dQw4w9WgXcQ"
            if calls["n"] == 1:
                return FakeResp({"status": "processing", "progress": 40, "link": "", "msg": "in process"})
            return FakeResp({"status": "ok", "progress": 100, "title": "A song", "duration": 212.0,
                             "filesize": 3876430, "link": "https://cdn.example/a.mp3?s=1"})

    monkeypatch.setattr(mp36, "client", lambda: C())
    monkeypatch.setattr(mp36.POOL, "keys", ["k1"])
    monkeypatch.setattr(mp36.POOL, "cool", {})
    monkeypatch.setattr(mp36, "POLL", 0)
    data = asyncio.run(mp36.info("dQw4w9WgXcQ"))
    assert calls["n"] == 2
    assert data["link"].endswith("a.mp3?s=1") and data["id"] == "dQw4w9WgXcQ"


def test_mp36_gives_up_when_the_service_reports_a_real_error(monkeypatch):
    class C:
        async def get(self, *a, **k):
            return FakeResp({"status": "error", "msg": "video unavailable", "link": ""})

    monkeypatch.setattr(mp36, "client", lambda: C())
    monkeypatch.setattr(mp36.POOL, "keys", ["k1"])
    with pytest.raises(HTTPException) as e:
        asyncio.run(mp36.info("dQw4w9WgXcQ"))
    assert e.value.status_code == 502 and "video unavailable" in e.value.detail


def test_mp36_quota_429_cools_the_key_down(monkeypatch):
    class C:
        async def get(self, *a, **k):
            return FakeResp({"message": "quota"}, status_code=429)

    monkeypatch.setattr(mp36, "client", lambda: C())
    monkeypatch.setattr(mp36.POOL, "keys", ["k1"])
    monkeypatch.setattr(mp36.POOL, "cool", {})
    with pytest.raises(HTTPException) as e:
        asyncio.run(mp36.info("dQw4w9WgXcQ"))
    assert e.value.status_code == 429
    assert mp36.POOL.cool.get("k1", 0) > 0


def test_mp36_refuses_video_so_the_chain_moves_on(monkeypatch):
    with pytest.raises(HTTPException) as e:
        asyncio.run(mp36.fetch("dQw4w9WgXcQ", "video", 720, 30))
    assert e.value.status_code == 400


# ------------------------------------------------------------------ shazam
def test_shazam_normalizes_a_hit():
    out = shazam.normalize(SHAZAM_HIT)
    assert out["matched"] is True
    assert out["title"] == "Yellow" and out["artist"] == "Coldplay"
    assert out["album"] == "Parachutes" and out["label"] == "Parlophone UK" and out["released"] == "2000"
    assert out["genre"] == "Alternative"
    assert out["cover"].startswith("https://") and out["apple_music"].endswith("preview.m4a")
    assert out["shazam_url"].endswith("/yellow") and out["isrc"] == "GBAYE0000267"
    assert out["matches"] == 1 and out["artists"] == ["coldplay"]


def test_shazam_no_match_is_not_an_error():
    out = shazam.normalize(SHAZAM_MISS)
    assert out["matched"] is False and out["success"] is True
    assert out["retryms"] == 12000 and "message" in out


def test_shazam_url_path_and_retry(monkeypatch):
    seen = {"n": 0}

    class C:
        async def get(self, url, params=None, headers=None, timeout=None):
            seen["n"] += 1
            assert url.endswith("/recognize/url") and params["url"].startswith("https://")
            return FakeResp(SHAZAM_MISS if seen["n"] == 1 else SHAZAM_HIT)

    monkeypatch.setattr(shazam, "client", lambda: C())
    monkeypatch.setattr(shazam.POOL, "keys", ["k1"])
    class FakeAsync:
        @staticmethod
        async def sleep(*_):
            return None

    monkeypatch.setattr(shazam, "asyncio", FakeAsync)
    out = asyncio.run(shazam._recognize_url("https://example.com/clip.mp3", retries=1))
    assert seen["n"] == 2 and out["matched"] is True


def test_shazam_file_upload_uses_the_file_field(monkeypatch):
    class C:
        async def post(self, url, headers=None, files=None, timeout=None):
            assert url.endswith("/recognize/file")
            assert files["file"][0] == "clip.mp3" and files["file"][1] == b"ID3audio"
            return FakeResp(SHAZAM_HIT)

    monkeypatch.setattr(shazam, "client", lambda: C())
    monkeypatch.setattr(shazam.POOL, "keys", ["k1"])
    out = asyncio.run(shazam._recognize_file("clip.mp3", b"ID3audio", "audio/mpeg", retries=0))
    assert out["matched"] is True and out["title"] == "Yellow"


def test_shazam_rejects_an_oversized_upload(monkeypatch):
    monkeypatch.setattr(shazam, "MAX_MB", 0.000001)
    with pytest.raises(HTTPException) as e:
        asyncio.run(shazam._recognize_file("big.mp3", b"x" * 10, "audio/mpeg"))
    assert e.value.status_code == 413


def test_shazam_422_means_unreadable_audio(monkeypatch):
    class C:
        async def get(self, *a, **k):
            return FakeResp({"message": "Could not download audio"}, status_code=422)

    monkeypatch.setattr(shazam, "client", lambda: C())
    monkeypatch.setattr(shazam.POOL, "keys", ["k1"])
    with pytest.raises(HTTPException) as e:
        asyncio.run(shazam._recognize_url("https://example.com/x.mp3", retries=0))
    assert e.value.status_code == 422
