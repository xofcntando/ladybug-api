"""AI Background Remover (RapidAPI, host `ai-background-remover.p.rapidapi.com`).

Every route takes a multipart `image` upload upstream; here you may send either a `file` upload or an
image `url` (fetched server-side, 15 MB cap). Answers are the processed PNG.

    POST /v1/bgremove/remove     model=falcon|aurora|ghost   transparent cut-out
    POST /v1/bgremove/mask       model=...                   black/white mask of the foreground
    POST /v1/bgremove/color      bgcolor=#ffffff             solid colour behind the subject
    POST /v1/bgremove/gradient   top_color, bottom_color     gradient behind the subject
    POST /v1/bgremove/blur       radius=15                   keep subject, blur the background
    POST /v1/bgremove/shadow     shadow_color, offset, blur_radius
    POST /v1/bgremove/generate   prompt=...                  AI-generated new background

Key: `BGREMOVER_API_KEY` (falls back to `RAPIDAPI_KEY`); several keys comma separated are rotated.
"""
import os

import httpx
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import Response

from .http import client
from .keypool import KeyPool, load_keys

HOST = os.getenv("BGREMOVER_HOST", "ai-background-remover.p.rapidapi.com").strip()
POOL = KeyPool(load_keys("BGREMOVER_API_KEY") or load_keys("RAPIDAPI_KEY"))
MAX_BYTES = 15 * 1024 * 1024
router = APIRouter(prefix="/v1/bgremove", tags=["bgremove"])

# our name -> (upstream path, allowed extra form fields)
OPS: dict[str, tuple[str, tuple[str, ...]]] = {
    "remove": ("/image/matte/v1", ("model",)),
    "mask": ("/image/mask/v1", ("model",)),
    "color": ("/image/color/v1", ("bgcolor",)),
    "gradient": ("/image/gradient/v1", ("top_color", "bottom_color")),
    "blur": ("/image/blur/v1", ("radius",)),
    "shadow": ("/image/shadow/v1", ("shadow_color", "offset", "blur_radius")),
    "generate": ("/image/generate/v1", ("prompt",)),
}


async def _load(file: UploadFile | None, url: str | None) -> tuple[str, bytes, str]:
    if file is not None:
        data = await file.read()
        name, ctype = file.filename or "image.png", file.content_type or "image/png"
    elif url and url.startswith(("http://", "https://")):
        try:
            r = await client().get(url, timeout=30, follow_redirects=True)
        except httpx.HTTPError as exc:
            raise HTTPException(400, f"could not download the image: {exc}") from None
        if r.status_code >= 400:
            raise HTTPException(400, f"image URL answered HTTP {r.status_code}")
        data, name, ctype = r.content, "image", r.headers.get("content-type", "image/png").split(";")[0]
    else:
        raise HTTPException(400, "send an image: either a `file` upload or an http(s) `url`")
    if not data:
        raise HTTPException(400, "empty image")
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "image is larger than 15 MB")
    if not ctype.startswith("image/"):
        ctype = "image/png"
    return name, data, ctype


async def process(op: str, name: str, data: bytes, ctype: str, fields: dict[str, str]) -> bytes:
    path, allowed = OPS[op]
    keys = POOL.ordered(3)
    if not keys:
        raise HTTPException(503, "Background remover is not configured (BGREMOVER_API_KEY)")
    form = {k: v for k, v in fields.items() if k in allowed and v not in (None, "")}
    last = HTTPException(502, "Background remover failed")
    for key in keys:
        try:
            r = await client().post(f"https://{HOST}{path}", data=form, files={"image": (name, data, ctype)},
                                    headers={"X-RapidAPI-Key": key, "X-RapidAPI-Host": HOST}, timeout=120)
        except httpx.TimeoutException:
            raise HTTPException(504, "Background remover timed out") from None
        except httpx.HTTPError as exc:
            raise HTTPException(502, f"Background remover unreachable: {exc}") from None
        if r.status_code == 429:
            POOL.mark_cool(key, 60, "rate limited / quota")
            last = HTTPException(429, "Background remover quota or rate limit hit: retry shortly or add another key")
            continue
        if r.status_code in (401, 403):
            POOL.mark_cool(key, 3600, f"key rejected ({r.status_code})")
            last = HTTPException(502, "Background remover rejected the key: check BGREMOVER_API_KEY / subscription")
            continue
        if r.status_code >= 400:
            raise HTTPException(502, f"Background remover HTTP {r.status_code}: {r.text[:200]}")
        if not r.headers.get("content-type", "").startswith("image/"):
            raise HTTPException(502, f"Background remover sent no image: {r.text[:200]}")
        return r.content
    raise last


@router.get("/status")
async def status() -> dict:
    return {"configured": POOL.configured(), "enabled": POOL.enabled(), "host": HOST, "operations": sorted(OPS), **POOL.status()}


@router.post("/{op}")
async def run(op: str, file: UploadFile | None = File(None), url: str | None = Form(None),
              model: str | None = Form(None), bgcolor: str | None = Form(None), top_color: str | None = Form(None),
              bottom_color: str | None = Form(None), radius: str | None = Form(None), shadow_color: str | None = Form(None),
              offset: str | None = Form(None), blur_radius: str | None = Form(None), prompt: str | None = Form(None)):
    if op not in OPS:
        raise HTTPException(404, f"unknown operation '{op}'. Use one of: {', '.join(sorted(OPS))}")
    name, data, ctype = await _load(file, url)
    fields = {"model": model, "bgcolor": bgcolor, "top_color": top_color, "bottom_color": bottom_color, "radius": radius,
              "shadow_color": shadow_color, "offset": offset, "blur_radius": blur_radius, "prompt": prompt}
    png = await process(op, name, data, ctype, fields)
    return Response(png, media_type="image/png", headers={"Content-Disposition": f'inline; filename="{op}.png"'})
