"""Apple Music Track Downloader (RapidAPI `apple-music-track-downloader-api.p.rapidapi.com`). Owner-only supply.

    GET  /v1/applemusic/download?url=<apple music track url>
    POST /v1/applemusic/batch   {"urls": [... up to 10]}

Key: `APPLEMUSIC_API_KEY` (falls back to `RAPIDAPI_KEY`). The provider answers
`{"success": false, "message": ..., "code": 500}` when it cannot process a link; that comes back as a 502/400.
"""
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from .rapidhub import Hub

HUB = Hub("Apple Music downloader", "APPLEMUSIC", "apple-music-track-downloader-api.p.rapidapi.com", timeout=120)
POOL = HUB.pool
MAX_BATCH = 10

router = APIRouter(prefix="/v1/applemusic", tags=["applemusic"])


class BatchReq(BaseModel):
    urls: list[str] = Field(..., min_length=1, max_length=MAX_BATCH)


def check_url(u: str) -> str:
    u = (u or "").strip()
    if not u.lower().startswith(("https://music.apple.com/", "https://embed.music.apple.com/")):
        raise HTTPException(400, "Send an https://music.apple.com/... track link")
    return u


@router.get("/status")
async def status():
    return HUB.status(max_batch=MAX_BATCH)


@router.get("/download")
async def download(url: str = Query(..., description="Apple Music track link")) -> dict:
    return await HUB.call("GET", "/download", params={"url": check_url(url)})


@router.post("/batch")
async def batch(req: BatchReq) -> dict:
    return await HUB.call("POST", "/batch", json={"urls": [check_url(u) for u in req.urls]})
