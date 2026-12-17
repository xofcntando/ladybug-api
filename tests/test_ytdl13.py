import asyncio

import pytest
from fastapi import HTTPException

from app import ytdl13


class FakeResp:
    def __init__(self, payload, status_code=200):
        self._p, self.status_code, self.text = payload, status_code, str(payload)

    def json(self):
        return self._p


def _client(resp):
    class C:
        async def get(self, *a, **k):
            return resp
    return lambda: C()


FLAT = {"title": "Song", "duration": "3:32", "thumbnail": "https://i.ytimg.com/vi/x/hq.jpg", "formats": [
    {"url": "https://cdn/v360.mp4", "quality": "360p", "ext": "mp4", "hasAudio": True},
    {"url": "https://cdn/v720.mp4", "quality": "720p", "ext": "mp4", "hasAudio": True},
    {"url": "https://cdn/v1080.mp4", "quality": "1080p", "ext": "mp4", "hasAudio": False},
    {"url": "https://cdn/a.m4a", "quality": "128kbps", "ext": "m4a"},
    {"url": "https://cdn/a.mp3", "quality": "128kbps", "ext": "mp3"}]}


def test_video_id_shapes():
    assert ytdl13.video_id("https://youtu.be/dQw4w9WgXcQ") == "dQw4w9WgXcQ"
    assert ytdl13.video_id("https://www.youtube.com/shorts/dQw4w9WgXcQ") == "dQw4w9WgXcQ"
    assert ytdl13.video_id("nope") is None


def test_collect_skips_thumbnails_and_page_links():
    data = {**FLAT, "link": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"}
    urls = [e["url"] for e in ytdl13.collect(data)]
    assert "https://cdn/a.mp3" in urls and not any("ytimg" in u or "watch" in u for u in urls)


def test_pick_audio_prefers_mp3():
    assert ytdl13.pick_audio(ytdl13.collect(FLAT))["ext"] == "mp3"


def test_pick_video_prefers_muxed_at_or_below_height():
    e = ytdl13.collect(FLAT)
    assert ytdl13.pick_video(e, 720)["url"].endswith("v720.mp4")
    assert ytdl13.pick_video(e, 480)["url"].endswith("v360.mp4")
    assert ytdl13.pick_video(e, 1080)["url"].endswith("v720.mp4")  # 1080p is video-only


def test_nested_googlevideo_shape():
    data = {"data": {"medias": [{"url": "https://rr1.googlevideo.com/videoplayback?mime=audio%2Fmp4&x=1", "quality": "128kbps"}]}}
    e = ytdl13.collect(data)
    assert e[0]["kind"] == "audio" and e[0]["ext"] == "m4a"


def test_meta_parses_duration():
    assert ytdl13._meta(FLAT)["duration"] == 212


def test_upstream_error_becomes_502(monkeypatch):
    monkeypatch.setattr(ytdl13, "client", _client(FakeResp({"error": "cURL Error: Connection refused"}, 500)))
    monkeypatch.setattr(ytdl13.POOL, "keys", ["k1"])
    monkeypatch.setattr(ytdl13.POOL, "cool", {})
    ytdl13._cache.clear()
    with pytest.raises(HTTPException) as e:
        asyncio.run(ytdl13.info("dQw4w9WgXcQ"))
    assert e.value.status_code == 502


def test_429_cools_key(monkeypatch):
    monkeypatch.setattr(ytdl13, "client", _client(FakeResp({}, 429)))
    monkeypatch.setattr(ytdl13.POOL, "keys", ["k1"])
    monkeypatch.setattr(ytdl13.POOL, "cool", {})
    ytdl13._cache.clear()
    with pytest.raises(HTTPException) as e:
        asyncio.run(ytdl13.info("dQw4w9WgXcQ"))
    assert e.value.status_code == 429 and ytdl13.POOL.cool.get("k1", 0) > 0
