import asyncio

import httpx
import pytest
from fastapi import HTTPException

from app import music

DATA = bytes(range(256)) * 20000  # 5.12 MB


def _client(handler):
    return httpx.AsyncClient(transport=httpx.MockTransport(handler), follow_redirects=False)


def _patch(monkeypatch, handler):
    c = _client(handler)
    monkeypatch.setattr(music, "client", lambda: c)

    async def ok(url):
        return None

    monkeypatch.setattr(music, "assert_public_url", ok)
    monkeypatch.setattr(music, "GV_CHUNK", 1_000_000)


def _serve(request: httpx.Request):
    if request.url.host == "redirector.googlevideo.com":
        return httpx.Response(302, headers={"location": str(request.url.copy_with(host="rr3.googlevideo.com"))})
    a, b = request.url.params["range"].split("-")
    a, b = int(a), min(int(b), len(DATA) - 1)
    if a >= len(DATA):
        return httpx.Response(416)
    return httpx.Response(200, content=DATA[a:b + 1], headers={"content-type": "audio/mp4"})


def test_is_googlevideo():
    assert music._is_googlevideo("https://rr3---sn-x.googlevideo.com/videoplayback?a=1")
    assert music._is_googlevideo("https://redirector.googlevideo.com/videoplayback")
    assert not music._is_googlevideo("https://evilgooglevideo.com/x")
    assert not music._is_googlevideo("https://example.com/googlevideo.com")


def test_chunks_are_stitched_with_clen(monkeypatch, tmp_path):
    _patch(monkeypatch, _serve)
    dest = tmp_path / "a.m4a"
    asyncio.run(music._fetch_chunked(f"https://redirector.googlevideo.com/videoplayback?id=1&clen={len(DATA)}", dest, "m4a"))
    assert dest.read_bytes() == DATA


def test_chunks_without_clen_stop_on_short_chunk(monkeypatch, tmp_path):
    _patch(monkeypatch, _serve)
    dest = tmp_path / "b.m4a"
    asyncio.run(music._fetch_chunked("https://rr3.googlevideo.com/videoplayback?id=1", dest, "m4a"))
    assert dest.read_bytes() == DATA


def test_exact_multiple_ends_on_416(monkeypatch, tmp_path):
    global DATA
    old = DATA
    DATA = bytes(2_000_000)
    try:
        _patch(monkeypatch, _serve)
        dest = tmp_path / "c.m4a"
        asyncio.run(music._fetch_chunked("https://rr3.googlevideo.com/videoplayback?id=1", dest, "m4a"))
        assert dest.stat().st_size == 2_000_000
    finally:
        DATA = old


def test_size_cap_and_html_rejected(monkeypatch, tmp_path):
    _patch(monkeypatch, _serve)
    monkeypatch.setattr(music.config, "MEDIA_MAX_MB", 1)
    with pytest.raises(HTTPException) as e:
        asyncio.run(music._fetch_chunked(f"https://rr3.googlevideo.com/x?clen={len(DATA)}", tmp_path / "d", "m4a"))
    assert e.value.status_code == 413
    _patch(monkeypatch, lambda r: httpx.Response(200, content=b"<html>", headers={"content-type": "text/html"}))
    with pytest.raises(HTTPException) as e:
        asyncio.run(music._fetch_chunked("https://rr3.googlevideo.com/x", tmp_path / "e", "m4a"))
    assert e.value.status_code == 502
