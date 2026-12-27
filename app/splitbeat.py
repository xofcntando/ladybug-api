"""SplitBeat Vocal Remover & Music Splitter (RapidAPI `splitbeat-vocal-remover-music-splitter.p.rapidapi.com`).

    POST /v1/splitbeat/split   multipart `file` (mp3 / wav / ...)  ->  {"vocals_url", "drums_url", "bass_url", "other_url"}

Key: `SPLITBEAT_API_KEY` (falls back to `RAPIDAPI_KEY`). Upload cap `MAX_FILE_MB` (25). The provider hosts the
stems on plain http; they are returned as-is. Splitting takes a while, so `SPLITBEAT_TIMEOUT` defaults to 300s.
"""
from fastapi import APIRouter, File, HTTPException, UploadFile

from .config import MAX_FILE_BYTES
from .rapidhub import Hub

HUB = Hub("SplitBeat", "SPLITBEAT", "splitbeat-vocal-remover-music-splitter.p.rapidapi.com", timeout=300)
POOL = HUB.pool
STEMS = ("vocals_url", "drums_url", "bass_url", "other_url")

router = APIRouter(prefix="/v1/splitbeat", tags=["splitbeat"])


@router.get("/status")
async def status():
    return HUB.status(stems=list(STEMS), max_upload_mb=MAX_FILE_BYTES // (1024 * 1024))


@router.post("/split")
async def split(file: UploadFile = File(...)) -> dict:
    """Split a song into vocals, drums, bass and other."""
    raw = await file.read(MAX_FILE_BYTES + 1)
    if not raw:
        raise HTTPException(400, "The uploaded file is empty")
    if len(raw) > MAX_FILE_BYTES:
        raise HTTPException(413, f"Audio is larger than {MAX_FILE_BYTES // (1024 * 1024)} MB")
    data = await HUB.call("POST", "/Upload_audio",
                          files={"input_audio": (file.filename or "audio.mp3", raw, file.content_type or "audio/mpeg")})
    if not isinstance(data, dict) or not any(k in data for k in STEMS):
        raise HTTPException(502, "SplitBeat sent an unexpected answer")
    return data
