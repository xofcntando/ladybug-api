"""Image Intelligence (RapidAPI, host `image-intelligence.p.rapidapi.com`).

Seven POST endpoints, discovered through the provider's MCP tool list and verified live:

    POST https://<host>/<tool>   {"url": "..."} or {"base64": "..."}   (+ "colors" / "threshold")
    headers: X-RapidAPI-Key, X-RapidAPI-Host

Tools: colors, exposure, moderate, analyze, quality, blur, saturation.
Pure computation on the provider's side except `moderate` (an on-device NSFW model, best effort,
not a compliance tool). The provider fetches `url` itself, so hosts that block hotlinking
(Wikimedia, for one) fail with "Could not read the image"; send the file instead.

Set `IMAGEINTEL_API_KEY` (comma / space / newline separated keys are rotated; falls back to
`RAPIDAPI_KEY`). Optional: `IMAGEINTEL_HOST`, `IMAGEINTEL_CACHE_MINUTES` (default 30),
`IMAGEINTEL_TIMEOUT`, `IMAGEINTEL_MAX_MB` (upload cap, default 8).
"""
import base64
import hashlib
import os

import httpx
from fastapi import APIRouter, File, Form, HTTPException, Query, UploadFile
from pydantic import BaseModel, Field

from .cache import TTLCache
from .http import client
from .keypool import KeyPool, load_keys

HOST = os.getenv("IMAGEINTEL_HOST", "image-intelligence.p.rapidapi.com").strip()
POOL = KeyPool(load_keys("IMAGEINTEL_API_KEY", "IMAGEINTEL_KEYS_FILE") or load_keys("RAPIDAPI_KEY", "RAPIDAPI_KEYS_FILE"))
CACHE_MINUTES = int(os.getenv("IMAGEINTEL_CACHE_MINUTES", "30"))
TIMEOUT = float(os.getenv("IMAGEINTEL_TIMEOUT", "60"))
MAX_BYTES = int(float(os.getenv("IMAGEINTEL_MAX_MB", "8")) * 1024 * 1024)

TOOLS = {
    "colors": "Top dominant colors (hex, rgb, share). `colors` = 1-12.",
    "exposure": "Mean luminance, clipped shadows/highlights, under/over/balanced label, brightness and contrast.",
    "moderate": "NSFW check with category scores and a safe/nsfw verdict. `threshold` = 0-1 (default 0.5).",
    "analyze": "Everything at once: size/format, sharpness, brightness, exposure, saturation, contrast, colors, quality.",
    "quality": "0-100 composite quality score with sharpness / exposure / contrast sub-scores.",
    "blur": "Laplacian variance, 0-100 sharpness score and an isBlurry flag.",
    "saturation": "Mean HSV saturation (0-100) with a label from grayscale to oversaturated.",
}

router = APIRouter(prefix="/v1/image/intel", tags=["image-intel"])
_cache = TTLCache(maxsize=512, ttl=CACHE_MINUTES * 60)


class IntelReq(BaseModel):
    url: str | None = Field(None, description="Direct http(s) link to the image")
    base64: str | None = Field(None, description="Image bytes as base64 (a data: URL prefix is accepted)")
    colors: int | None = Field(None, ge=1, le=12, description="colors: how many to return")
    threshold: float | None = Field(None, ge=0, le=1, description="moderate: NSFW cutoff")


def enabled() -> bool:
    return POOL.enabled()


def _headers() -> dict:
    keys = POOL.ordered(1)
    if not keys:
        raise HTTPException(503, "Image Intelligence is not configured (IMAGEINTEL_API_KEY)")
    return {"X-RapidAPI-Key": keys[0], "X-RapidAPI-Host": HOST,
            "Content-Type": "application/json", "Accept": "application/json"}


def build_body(tool: str, url: str | None, b64: str | None, colors: int | None = None,
               threshold: float | None = None) -> dict:
    """The JSON the provider wants: exactly one image source plus the options this tool understands."""
    url = (url or "").strip() or None
    b64 = (b64 or "").strip() or None
    if bool(url) == bool(b64):
        raise HTTPException(400, "Send exactly one of `url` or `base64` (or upload a file)")
    if url and not url.lower().startswith(("http://", "https://")):
        raise HTTPException(400, "`url` must start with http:// or https://")
    body: dict = {"url": url} if url else {"base64": b64.split(",", 1)[1] if b64.startswith("data:") and "," in b64 else b64}
    if tool == "colors" and colors:
        body["colors"] = int(colors)
    if tool == "moderate" and threshold is not None:
        body["threshold"] = float(threshold)
    return body


async def run(tool: str, body: dict) -> dict:
    if tool not in TOOLS:
        raise HTTPException(404, f"Unknown tool '{tool}'. Use one of: {', '.join(TOOLS)}")
    ck = hashlib.sha256((tool + repr(sorted(body.items()))).encode()).hexdigest()
    hit = _cache.get(ck)
    if hit is not None:
        return {**hit, "cached": True}
    hdrs = _headers()
    try:
        r = await client().post(f"https://{HOST}/{tool}", json=body, headers=hdrs, timeout=TIMEOUT)
    except httpx.HTTPError as e:
        raise HTTPException(504, f"Image Intelligence unreachable ({type(e).__name__})") from None
    if r.status_code == 429:
        POOL.mark_cool(hdrs["X-RapidAPI-Key"], 120, "rate limited")
        raise HTTPException(429, "Image Intelligence rate limit reached, try again in a moment")
    if r.status_code in (401, 403):
        POOL.mark_cool(hdrs["X-RapidAPI-Key"], 3600, f"key rejected ({r.status_code})")
        raise HTTPException(502, "Image Intelligence rejected the key (401/403): check IMAGEINTEL_API_KEY")
    try:
        data = r.json()
    except ValueError:
        raise HTTPException(502, f"Image Intelligence sent non-JSON (HTTP {r.status_code})") from None
    if r.status_code == 400 or (isinstance(data, dict) and data.get("error") == "InputError"):
        raise HTTPException(400, (data.get("message") if isinstance(data, dict) else None) or "Could not read the image")
    if r.status_code >= 400 or not isinstance(data, dict) or data.get("error"):
        msg = data.get("message") if isinstance(data, dict) else r.text
        raise HTTPException(502, f"Image Intelligence HTTP {r.status_code}: {str(msg)[:200]}")
    out = {"tool": tool, **data}
    _cache.set(ck, out)
    return {**out, "cached": False}


async def _read(file: UploadFile) -> str:
    raw = await file.read(MAX_BYTES + 1)
    if not raw:
        raise HTTPException(400, "The uploaded file is empty")
    if len(raw) > MAX_BYTES:
        raise HTTPException(413, f"Image is larger than {MAX_BYTES // (1024 * 1024)} MB")
    return base64.b64encode(raw).decode()


# ------------------------------------------------------------------ routes
@router.get("/status")
async def status():
    """Is Image Intelligence configured, and what does the key pool look like? Never reveals a key."""
    return {"configured": POOL.configured(), "enabled": enabled(), "host": HOST, "tools": TOOLS,
            "max_upload_mb": MAX_BYTES // (1024 * 1024), "cache_minutes": CACHE_MINUTES, **POOL.status()}


@router.post("/{tool}/upload")
async def upload(tool: str, file: UploadFile = File(...), colors: int | None = Form(None, ge=1, le=12),
                 threshold: float | None = Form(None, ge=0, le=1)) -> dict:
    """Analyse an uploaded image (png, jpeg, webp, gif, avif, tiff)."""
    return await run(tool, build_body(tool, None, await _read(file), colors, threshold))


@router.post("/{tool}")
async def analyse(tool: str, req: IntelReq) -> dict:
    """Analyse an image sent as `url` or `base64`."""
    return await run(tool, build_body(tool, req.url, req.base64, req.colors, req.threshold))


@router.get("/{tool}")
async def analyse_get(tool: str, url: str = Query(..., description="Direct http(s) link to the image"),
                      colors: int | None = Query(None, ge=1, le=12), threshold: float | None = Query(None, ge=0, le=1)) -> dict:
    """Same as the POST, for quick links and the console."""
    return await run(tool, build_body(tool, url, None, colors, threshold))
