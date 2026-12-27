"""Website Screenshot (RapidAPI `website-screenshot3.p.rapidapi.com`): the hosted alternative to our own Chromium.

    GET /api/v1?url=&width=&height=&fullPage=&mobile=&delay=&imageOutputFormat=&quality=&retina=...  -> image bytes

Ours: `GET /v1/screenshot/pro?url=...` (same options, validated) and `GET /v1/screenshot/pro/status`.
Use it for full-page, mobile or retina captures, or when our own browser is busy (`GET /v1/screenshot`).
The provider answers 403 when its credit balance is empty; that shows up here as a 502 with a clear message.
Key: `SHOT3_API_KEY` (falls back to `RAPIDAPI_KEY`). Optional `SHOT3_TIMEOUT` (default 90s).
"""
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import Response

from .rapidhub import Hub
from .security import assert_public_url

HUB = Hub("Website Screenshot", "SHOT3", "website-screenshot3.p.rapidapi.com", timeout=90)
POOL = HUB.pool
FORMATS = ("jpeg", "png", "webp")

router = APIRouter(prefix="/v1/screenshot/pro", tags=["screenshot"])


def build_params(url: str, width: int, height: int, fmt: str, full_page: bool, mobile: bool, retina: bool,
                 delay: int, quality: int | None, landscape: bool) -> dict:
    url = (url or "").strip()
    if not url.lower().startswith(("http://", "https://")):
        raise HTTPException(400, "`url` must start with http:// or https://")
    fmt = fmt.lower().strip()
    if fmt not in FORMATS:
        raise HTTPException(400, f"`format` must be one of: {', '.join(FORMATS)}")
    p = {"url": url, "width": width, "height": height, "imageOutputFormat": fmt, "fullPage": str(full_page).lower(),
         "mobile": str(mobile).lower(), "retina": str(retina).lower(), "delay": delay, "landscape": str(landscape).lower(),
         "errorsOutputFormat": "json"}
    if quality:
        p["quality"] = quality
    return p


@router.get("/status")
async def status():
    return HUB.status(formats=list(FORMATS))


@router.get("")
async def shot(url: str = Query(..., description="Public web page to capture"), width: int = Query(1280, ge=200, le=3840),
               height: int = Query(800, ge=200, le=3840), format: str = Query("jpeg"), full_page: bool = Query(False),
               mobile: bool = Query(False), retina: bool = Query(False), delay: int = Query(0, ge=0, le=10000),
               quality: int | None = Query(None, ge=1, le=100), landscape: bool = Query(False)) -> Response:
    """Screenshot of any public page as an image."""
    params = build_params(url, width, height, format, full_page, mobile, retina, delay, quality, landscape)
    await assert_public_url(params["url"])
    res = await HUB.call("GET", "/api/v1", params=params, raw=True)
    if not isinstance(res, tuple):
        raise HTTPException(502, "Website Screenshot sent an unexpected answer")
    data, ctype = res
    if not ctype.startswith("image/"):
        raise HTTPException(502, f"Website Screenshot sent {ctype or 'something unexpected'}, not an image")
    return Response(data, media_type=ctype, headers={"Cache-Control": "public, max-age=600"})
