import asyncio

import pytest
from fastapi import HTTPException

from app import config, ladybug_ai, ytstream

PLAYER = {
    "status": "OK",
    "id": "dQw4w9WgXcQ",
    "title": "A video",
    "channelTitle": "A channel",
    "lengthSeconds": "213",
    "thumbnail": [{"url": "https://i.ytimg.com/vi/dQw4w9WgXcQ/hqdefault.jpg"}],
    "formats": [{"itag": 18, "mimeType": 'video/mp4; codecs="avc1, mp4a"', "qualityLabel": "360p",
                 "audioQuality": "AUDIO_QUALITY_LOW", "height": 360, "url": "https://r1.googlevideo.com/a"}],
    "adaptiveFormats": [
        {"itag": 140, "mimeType": "audio/mp4", "url": "https://r1.googlevideo.com/b"},
        {"itag": 251, "mimeType": "audio/webm", "url": "https://r1.googlevideo.com/c"},
        {"itag": 137, "mimeType": "video/mp4", "height": 1080, "url": "https://r1.googlevideo.com/d"},
    ],
}


def test_video_id_from_every_url_shape():
    assert ytstream.video_id("https://youtu.be/dQw4w9WgXcQ") == "dQw4w9WgXcQ"
    assert ytstream.video_id("https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=5") == "dQw4w9WgXcQ"
    assert ytstream.video_id("https://www.youtube.com/shorts/dQw4w9WgXcQ") == "dQw4w9WgXcQ"
    assert ytstream.video_id("dQw4w9WgXcQ") == "dQw4w9WgXcQ"
    assert ytstream.video_id("not a video") is None


def test_audio_prefers_aac_140():
    assert ytstream.pick_audio(PLAYER)["itag"] == 140


def test_video_prefers_muxed_mp4_so_no_ffmpeg_merge():
    # A muxed MP4 is video/mp4 but carries audioQuality: it must win over a 1080p video-only stream.
    assert ytstream.pick_video(PLAYER, 720)["itag"] == 18


def test_video_falls_back_to_video_only_when_nothing_is_muxed():
    data = {**PLAYER, "formats": []}
    assert ytstream.pick_video(data, 720)["itag"] == 137


def test_quota_429_cools_the_key_down(monkeypatch):
    class R:
        status_code, text = 429, "quota"

    class C:
        async def get(self, *a, **k):
            return R()

    monkeypatch.setattr(ytstream, "client", lambda: C())
    monkeypatch.setattr(ytstream.POOL, "keys", ["k1"])
    monkeypatch.setattr(ytstream.POOL, "cool", {})
    with pytest.raises(HTTPException) as e:
        asyncio.run(ytstream.info("dQw4w9WgXcQ"))
    assert e.value.status_code == 429
    assert ytstream.POOL.cool.get("k1", 0) > 0


def test_ladybug_model_aliases_resolve():
    monkeypatch_key = config.OPENROUTER_MODEL
    assert ladybug_ai._resolve("ladybug-1") == (monkeypatch_key, "ladybug-1")
    assert ladybug_ai._resolve("ladybug-1-mini")[0] == config.OPENROUTER_MINI_MODEL
    # a full OpenRouter id passes straight through, so new models need no release
    assert ladybug_ai._resolve("meta-llama/llama-3.3-70b-instruct:free")[0] == "meta-llama/llama-3.3-70b-instruct:free"


def test_ladybug_model_rejects_unknown_name():
    with pytest.raises(HTTPException) as e:
        ladybug_ai._resolve("gpt-9")
    assert e.value.status_code == 404


def test_persona_is_injected_once():
    msgs = ladybug_ai._with_persona([{"role": "user", "content": "hi"}])
    assert msgs[0]["role"] == "system" and "Ladybug" in msgs[0]["content"]
    custom = ladybug_ai._with_persona([{"role": "system", "content": "be terse"},
                                       {"role": "user", "content": "hi"}])
    assert len([m for m in custom if m["role"] == "system"]) == 1
    assert custom[0]["content"] == "be terse"


def test_openrouter_headers_carry_attribution(monkeypatch):
    monkeypatch.setattr(config, "OPENROUTER_API_KEY", "sk-or-test")
    h = ladybug_ai.ai.openrouter_headers()
    assert h["Authorization"] == "Bearer sk-or-test"
    assert h["HTTP-Referer"] and h["X-Title"]
