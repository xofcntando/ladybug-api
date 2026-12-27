"""Text to anything (RapidAPI `text-to-anything.p.rapidapi.com`): QR codes, barcodes, HTML to PDF, OCR.

    GET  /generateQR        content, width, margin, darkColor, lightColor            -> image/png
    GET  /generateBarcode   content, type, height, scale, includeText                -> image/png
    POST /generatePDF       JSON {html, format, landscape, margin...}                -> application/pdf
    POST /generatePDF/preview   same, free but stamped "This is a preview"           -> application/pdf
    POST /ocr               multipart image + language (+ mode text|hocr)            -> text / JSON

Ours: `/v1/tta/qr`, `/v1/tta/barcode`, `/v1/tta/pdf`, `/v1/tta/ocr`, `/v1/tta/status`.
The free RapidAPI plan allows only ~25 calls a month per tool, so results are cached and the PDF route uses the
free *preview* endpoint (watermarked) unless `TTA_PDF_FULL=1`. Key: `TTA_API_KEY` (falls back to `RAPIDAPI_KEY`).
The provider also rate limits bursts (429), which comes back as a 429 here.
"""
import hashlib
import os

from fastapi import APIRouter, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import Response
from pydantic import BaseModel, Field

from .cache import TTLCache
from .config import MAX_FILE_BYTES
from .rapidhub import Hub

HUB = Hub("Text to anything", "TTA", "text-to-anything.p.rapidapi.com", timeout=90)
POOL = HUB.pool
PDF_FULL = os.getenv("TTA_PDF_FULL", "0") == "1"
FORMATS = ("A1", "A2", "A3", "A4", "A5", "A6", "Letter", "Legal", "Tabloid", "Ledger")
BARCODES = ("code128", "code39", "ean13", "ean8", "upca", "upce", "itf14", "qrcode", "datamatrix", "pdf417", "azteccode")
_cache = TTLCache(maxsize=128, ttl=float(os.getenv("TTA_CACHE_MINUTES", "60")) * 60)
MAX_HTML = 500_000

router = APIRouter(prefix="/v1/tta", tags=["text-to-anything"])


class PdfReq(BaseModel):
    html: str = Field(..., min_length=1, max_length=MAX_HTML, description="Full HTML of the page")
    format: str = Field("A4", description="One of " + ", ".join(FORMATS))
    landscape: bool = False
    margin: int | None = Field(None, ge=0, le=500, description="px, all sides")
    filename: str = Field("document.pdf", max_length=80)


def pdf_body(req: PdfReq) -> dict:
    fmt = next((f for f in FORMATS if f.lower() == req.format.strip().lower()), None)
    if not fmt:
        raise HTTPException(400, f"`format` must be one of: {', '.join(FORMATS)}")
    body: dict = {"html": req.html, "format": fmt, "landscape": req.landscape}
    if req.margin is not None:
        body["margin"] = req.margin
    return body


def safe_name(n: str, default: str) -> str:
    n = "".join(c for c in (n or "") if c.isalnum() or c in "._-")[:80]
    return n or default


async def cached_raw(key: str, method: str, path: str, **kw) -> tuple[bytes, str]:
    ck = hashlib.sha256((key + path + repr(sorted((kw.get("params") or kw.get("json") or {}).items()))).encode()).hexdigest()
    hit = _cache.get(ck)
    if hit is not None:
        return hit
    res = await HUB.call(method, path, raw=True, **kw)
    if not isinstance(res, tuple):
        raise HTTPException(502, "Text to anything sent an unexpected answer")
    _cache.set(ck, res)
    return res


@router.get("/status")
async def status():
    return HUB.status(pdf_mode="full" if PDF_FULL else "preview (watermarked)", formats=list(FORMATS), barcode_types=list(BARCODES))


@router.get("/qr")
async def qr(content: str = Query(..., min_length=1, max_length=2000), width: int = Query(300, ge=50, le=2000),
             margin: int = Query(2, ge=0, le=20), darkColor: str | None = Query(None, max_length=12),
             lightColor: str | None = Query(None, max_length=12)) -> Response:
    """QR code as a PNG."""
    params = {"content": content, "width": width, "margin": margin}
    if darkColor:
        params["darkColor"] = darkColor
    if lightColor:
        params["lightColor"] = lightColor
    data, ctype = await cached_raw("qr", "GET", "/generateQR", params=params)
    return Response(data, media_type=ctype, headers={"Cache-Control": "public, max-age=3600"})


@router.get("/barcode")
async def barcode(content: str = Query(..., min_length=1, max_length=200), type: str = Query("code128"),
                  height: int | None = Query(None, ge=5, le=300), scale: int | None = Query(None, ge=1, le=10),
                  includeText: bool = Query(True)) -> Response:
    """Barcode as a PNG. `type` is a bwip-js symbology such as code128, ean13, upca, qrcode, datamatrix."""
    if not type.replace("-", "").isalnum():
        raise HTTPException(400, "`type` looks wrong, try code128 or ean13")
    params: dict = {"content": content, "type": type, "includeText": str(includeText).lower()}
    if height:
        params["height"] = height
    if scale:
        params["scale"] = scale
    data, ctype = await cached_raw("bc", "GET", "/generateBarcode", params=params)
    return Response(data, media_type=ctype, headers={"Cache-Control": "public, max-age=3600"})


@router.post("/pdf")
async def pdf(req: PdfReq) -> Response:
    """HTML to PDF. Free preview endpoint (watermarked) unless TTA_PDF_FULL=1."""
    body = pdf_body(req)
    data, ctype = await cached_raw("pdf" + str(PDF_FULL), "POST", "/generatePDF" if PDF_FULL else "/generatePDF/preview", json=body)
    name = safe_name(req.filename, "document.pdf")
    return Response(data, media_type=ctype, headers={"Content-Disposition": f'attachment; filename="{name}"'})


@router.post("/ocr")
async def ocr(image: UploadFile = File(...), language: str = Form("eng", min_length=3, max_length=12),
              mode: str = Form("text")) -> dict:
    """Read the text in an image or PDF (tesseract language codes: eng, deu, hun, fra, ...)."""
    if mode not in ("text", "hocr"):
        raise HTTPException(400, "`mode` must be text or hocr")
    raw = await image.read(MAX_FILE_BYTES + 1)
    if not raw:
        raise HTTPException(400, "The uploaded file is empty")
    if len(raw) > MAX_FILE_BYTES:
        raise HTTPException(413, f"File is larger than {MAX_FILE_BYTES // (1024 * 1024)} MB")
    data = await HUB.call("POST", "/ocr", data={"language": language, "mode": mode},
                          files={"image": (image.filename or "image.png", raw, image.content_type or "image/png")})
    return data if isinstance(data, dict) else {"text": str(data)}
