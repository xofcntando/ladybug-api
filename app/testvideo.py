"""API test endpoint: a valid call returns a 4 second Ladybug video, so you can see (and hear) that your key works.

    GET /v1/test/video                 the mp4 itself (video/mp4, plays in a browser, supports seeking)
    GET /v1/test/video?format=json     JSON receipt with the video path, size and duration
    GET /v1/test                       same JSON receipt (the video link is inside)
"""
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, Query
from fastapi.responses import FileResponse

router = APIRouter(prefix="/v1/test", tags=["test"])
CLIP = Path(__file__).parent / "data" / "test_clip.mp4"


def _receipt() -> dict:
    return {"ok": True, "message": "Test passed, your API key works.", "tested_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "video": {"path": "/v1/test/video", "type": "video/mp4", "duration_sec": 4, "size_bytes": CLIP.stat().st_size}}


@router.get("/video")
async def test_video(format: str = Query("mp4", pattern="^(mp4|json)$"), download: bool = False):
    if format == "json":
        return _receipt()
    return FileResponse(CLIP, media_type="video/mp4", filename="ladybug-test.mp4" if download else None,
                        headers={"Cache-Control": "no-store", "X-Test": "passed"})


@router.get("")
async def test() -> dict:
    return _receipt()
