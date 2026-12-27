import asyncio
import csv
import io
import json
import os
import re
from contextlib import asynccontextmanager
from typing import Any, Literal

from fastapi import Depends, FastAPI, File, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from pydantic import BaseModel, Field

from . import ai, config, db, http, ratelimit
from .fetch import fetch_bytes
from .storage import cleanup, meta_path, save
from .image import router as image_router
from .seo import router as seo_router
from .utils import router as utils_router
from .media import router as media_router
from .ai_media import router as ai_media_router
from .ladybug_ai import router as ladybug_ai_router
from .ytstream import router as ytstream_router
from .mp36 import router as mp36_router
from .ytdl13 import router as ytdl13_router
from .ytdl6 import router as ytdl6_router
from .imageintel import router as imageintel_router
from .robomatic import router as robomatic_router
from .soundcloud import router as soundcloud_router
from .applemusic import router as applemusic_router
from .splitbeat import router as splitbeat_router
from .texttoanything import router as tta_router
from .screenshot3 import router as shot3_router
from .ytrapid import router as ytrapid_router, internal_router as ytrapid_internal_router
from .shazam import router as shazam_router
from .bible import router as bible_router
from .aidetector import router as aidetect_router
from .rapid import router as rapid_router
from .chatgpt42 import router as chatgpt42_router
from .bgremove import router as bgremove_router
from .ntandomods import router as ntandomods_router
from .ntandomods_anime import router as ntandomods_anime_router
from .ntandomods_watch import router as ntandomods_watch_router
from .dstv import router as dstv_router
from .testvideo import router as testvideo_router
from .genius import router as genius_router
from .movies import router as movies_router
from .imdb import router as imdb_router
from .studybible import router as studybible_router
from .deepseek import router as deepseek_router
from .ladybugai import router as ladybugai_router
from .anime import router as anime_router
from .anime_plus import router as anime_plus_router
from .business import router as business_router
from .music import router as music_router
from .stock import router as stock_router
from .musicinfo import router as musicinfo_router
from .freemedia import router as freemedia_router
from .ytapi import router as ytapi_router
from .own import router as own_router
from .youtube import router as youtube_router
from .ytplus import router as ytplus_router
from .dlplus import router as dlplus_router
from .supadata import router as supadata_router
from .ysa import router as ysa_router
from .vidkraken import router as vidkraken_router
from .knight_compat import router as compat_router, public as compat_public
from .cards import router as cards_router
from .scrape import router as scrape_router
from .devtools import router as dev_router
from .webcheck import router as web_router
from .jobs import router as jobs_router
from .info import router as info_router
from .security import require_internal, require_key
from .admin import router as admin_router
from .pricing import router as pricing_router
from .observability import ObservabilityMiddleware, log
from .ratelimit import RateLimitMiddleware, router as account_router

@asynccontextmanager
async def lifespan(_: FastAPI):
    from .potserver import ensure_provider
    ensure_provider()
    tasks = [asyncio.create_task(_janitor())]
    await db.start()  # optional MongoDB (MONGODB_URI); never raises, falls back to memory
    if db.db() is not None:
        restored = await ratelimit.restore()
        log.info("restored %d requests of quota usage from mongodb", restored)
        tasks += [asyncio.create_task(ratelimit.flush_loop()), asyncio.create_task(db.refresh_loop())]
    ping = os.getenv("RENDER_EXTERNAL_URL")
    if ping and config.SELF_PING:
        tasks.append(asyncio.create_task(_keep_awake(ping.rstrip("/") + "/health")))
    yield
    for t in tasks:
        t.cancel()
    await ratelimit.flush()  # save the last few seconds of counts
    await db.stop()
    await http.close()


async def _janitor():
    """Keep the disk clear: wipe leftover downloads at start, then sweep every 2 minutes."""
    try:
        await asyncio.to_thread(cleanup, True)
    except Exception:  # noqa: BLE001
        pass
    while True:
        try:
            await asyncio.to_thread(cleanup)
        except Exception:  # noqa: BLE001
            pass
        await asyncio.sleep(120)


async def _keep_awake(url: str):
    """Render's free plan sleeps after 15 min without traffic, and the next request then waits ~50 s for a cold start.
    Pinging our own public URL every 10 min keeps the instance warm."""
    await asyncio.sleep(60)
    while True:
        try:
            await http.client().get(url, timeout=15)
        except Exception:  # noqa: BLE001
            pass
        await asyncio.sleep(600)


app = FastAPI(title="Ladybug API", version="1.2.0", lifespan=lifespan,
              description="Download, file and AI APIs. Send X-API-Key on every /v1 request.")
# Order matters: the LAST one added is the outermost. Request flow: Observability -> CORS -> GZip -> RateLimit -> app.
app.add_middleware(RateLimitMiddleware)  # per-API-key daily quota (DAILY_REQUEST_LIMIT, default 3000)
app.add_middleware(GZipMiddleware, minimum_size=1024)  # JSON/text shrink 5-10x; images/video/audio are excluded by default
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"],
                   expose_headers=["Content-Disposition", "X-RateLimit-Limit", "X-RateLimit-Remaining",
                                   "X-RateLimit-Reset", "Retry-After", "X-Request-ID", "X-Process-Time"])
app.add_middleware(ObservabilityMiddleware)


@app.exception_handler(Exception)
async def unhandled(request: Request, exc: Exception):
    """Never leak a stack trace or a bare text/plain 500: always JSON, always with an id to find it in the logs."""
    rid = request.scope.get("request_id", "-")
    log.error("unhandled %s %s [%s]: %r", request.method, request.url.path, rid, exc, exc_info=exc)
    return JSONResponse({"detail": "Internal server error", "request_id": rid}, status_code=500,
                        headers={"X-Request-ID": rid})


auth = [Depends(require_key)]
internal = [Depends(require_internal)]  # owner-only: the RapidAPI services we resell
app.include_router(scrape_router, dependencies=auth)
app.include_router(image_router, dependencies=auth)
app.include_router(imageintel_router, dependencies=auth)  # Image Intelligence (RapidAPI): colors, quality, blur, exposure, NSFW check
app.include_router(robomatic_router, dependencies=auth)  # RoboMatic.AI (RapidAPI): chatbot, /v1/robomatic/chat
app.include_router(soundcloud_router, dependencies=auth)  # SoundCloud Scraper (RapidAPI): search, users, tracks, playlists
app.include_router(applemusic_router, dependencies=internal)  # Apple Music Track Downloader (RapidAPI): internal supply
app.include_router(splitbeat_router, dependencies=auth)  # SplitBeat (RapidAPI): vocal remover / stem splitter
app.include_router(tta_router, dependencies=auth)  # Text to anything (RapidAPI): QR, barcode, HTML to PDF, OCR
app.include_router(shot3_router, dependencies=auth)  # Website Screenshot (RapidAPI): /v1/screenshot/pro
app.include_router(seo_router, dependencies=auth)
app.include_router(utils_router, dependencies=auth)
app.include_router(media_router, dependencies=auth)
app.include_router(ai_media_router, dependencies=auth)
app.include_router(ladybug_ai_router, dependencies=auth)  # our own model: /v1/chat/completions, /v1/models
app.include_router(ytstream_router, dependencies=internal)  # YTStream (RapidAPI): internal supply
app.include_router(mp36_router, dependencies=internal)  # YouTube MP3 (RapidAPI): internal supply
app.include_router(ytdl13_router, dependencies=internal)  # YTDL13 (RapidAPI): internal supply
app.include_router(ytdl6_router, dependencies=internal)  # YTDL6 (RapidAPI Youtube Downloader): internal supply
app.include_router(ytrapid_router, dependencies=auth)  # YT-API (RapidAPI): search, videos, channels, playlists, comments, transcripts, trending
app.include_router(ytrapid_internal_router, dependencies=internal)  # YT-API download links: internal supply
app.include_router(shazam_router, dependencies=internal)  # Shazam (RapidAPI): internal supply
app.include_router(bible_router, dependencies=internal)  # NIV Bible (RapidAPI): internal supply
app.include_router(aidetect_router, dependencies=internal)  # AI Content Detector (RapidAPI): owner-only
app.include_router(rapid_router, dependencies=internal)  # OpenAI, Flux, Google, Spotify x2, social + TikTok downloaders (RapidAPI): owner-only
app.include_router(chatgpt42_router, dependencies=internal)  # ChatGPT-42 (RapidAPI): internal supply
app.include_router(ntandomods_router, dependencies=auth)  # Ntandomods Quotes API: 1,000 bundled quotes
app.include_router(ntandomods_anime_router, dependencies=auth)  # Ntandomods Anime GIFs + Zim Anime (Harare time)
app.include_router(ntandomods_watch_router, dependencies=auth)  # Ntandomods Watch: movies, TV shows, what is on now (TVmaze + Wikipedia, no key)
app.include_router(testvideo_router, dependencies=auth)  # GET /v1/test/video: short video when a call passes
app.include_router(dstv_router, dependencies=auth)  # DStv free-to-air directory + free live streams (iptv-org), incl. ZBC
app.include_router(bgremove_router, dependencies=internal)  # AI Background Remover (RapidAPI): owner-only
app.include_router(genius_router, dependencies=internal)  # Genius lyrics (RapidAPI): internal supply
# Movies / TV streaming availability (RapidAPI). Owner-only like the other resold services; set MOVIES_PUBLIC=1 to open it to every API key.
app.include_router(movies_router, dependencies=auth if os.getenv("MOVIES_PUBLIC", "").strip().lower() in ("1", "true", "yes") else internal)
app.include_router(studybible_router, dependencies=internal)  # Complete Study Bible (RapidAPI): owner-only
app.include_router(imdb_router, dependencies=internal)  # IMDb (RapidAPI): owner-only
app.include_router(deepseek_router, dependencies=internal)  # DeepSeek V3 (RapidAPI): owner-only
app.include_router(ladybugai_router, dependencies=internal)  # Ladybug AI (multi-model, built in Zimbabwe by Ntandomods): owner-only
app.include_router(anime_router, dependencies=auth)
app.include_router(anime_plus_router, dependencies=auth)  # recommend, characters, relations, studio, staff, discover...
app.include_router(business_router, dependencies=auth)  # invoices, VAT, pricing, finance and validation tools
app.include_router(music_router, dependencies=auth)
app.include_router(freemedia_router, dependencies=auth)  # NASA, Wikimedia Commons, Internet Archive video, Pexels
app.include_router(musicinfo_router, dependencies=auth)  # Deezer + iTunes metadata
app.include_router(stock_router, dependencies=auth)  # Pixabay stock video/image search + download
app.include_router(ytapi_router, dependencies=auth)  # official YouTube Data API v3 (metadata, cached)
app.include_router(own_router, dependencies=auth)  # self-hosted: lyrics, cards, fun, screenshot, removebg, tweet
app.include_router(youtube_router, dependencies=auth)  # self-hosted YouTube: search / play / video / formats
app.include_router(ytplus_router, dependencies=auth)  # transcripts, chapters, thumbnails, suggestions, related, comments, channel, playlist
app.include_router(ysa_router, dependencies=auth)  # YouTube Scraper API: metadata, search, channels, playlists, comments, transcripts
app.include_router(supadata_router, dependencies=auth)  # Supadata: YouTube metadata, transcripts, search, channels, batches
app.include_router(vidkraken_router, dependencies=auth)  # Vid Kraken: hosted YouTube download links
app.include_router(dlplus_router, dependencies=auth)  # image fetch/batch/favicon/search + yt download/batch/playlist zip
app.include_router(compat_router)
app.include_router(compat_public)
app.include_router(cards_router, dependencies=auth)
app.include_router(dev_router, dependencies=auth)
app.include_router(web_router, dependencies=auth)
app.include_router(jobs_router, dependencies=auth)  # job boards: search, insights, HN hiring
app.include_router(info_router, dependencies=auth)  # weather, geocode, holidays, crypto, wiki, books, hn, ip
app.include_router(admin_router)  # ADMIN_API_KEY only: cookie rotation, MongoDB status
app.include_router(pricing_router)  # public plans + login-protected editor (own session, no API key)
app.include_router(account_router, dependencies=auth)  # /v1/account/usage


STATIC = Path(__file__).resolve().parent.parent / "static"
app.mount("/ui", StaticFiles(directory=STATIC, html=True), name="ui")


@app.get("/pricing", include_in_schema=False)
async def pricing_page():
    return FileResponse(STATIC / "pricing.html")


@app.get("/pricing-admin", include_in_schema=False)
async def pricing_admin_page():
    return FileResponse(STATIC / "pricing-admin.html", headers={"Cache-Control": "no-store"})


@app.get("/", include_in_schema=False)
async def root():
    return FileResponse(STATIC / "index.html")


@app.get("/simple", include_in_schema=False)
async def simple_page():
    """Ladybug Simple (beta): a small, one-card-per-task front end."""
    return FileResponse(STATIC / "simple.html")


@app.get("/os", include_in_schema=False)
async def os_page():
    return FileResponse(STATIC / "os.html")


@app.get("/health")
async def health():
    """Liveness: must stay instant and dependency-free (it is what the platform restarts us on)."""
    return {"status": "ok"}


@app.get("/ready", include_in_schema=False)
async def ready():
    """Readiness: can we actually write files, and is the disk not nearly full? 503 tells a monitor *why*."""
    import shutil
    try:
        free_mb = shutil.disk_usage(config.STORAGE_DIR).free // 1048576
        probe = config.STORAGE_DIR / ".ready"
        probe.write_text("ok")
        probe.unlink(missing_ok=True)
    except OSError as e:
        return JSONResponse({"status": "unavailable", "storage": f"not writable ({type(e).__name__})"}, status_code=503)
    if free_mb < 20:
        return JSONResponse({"status": "unavailable", "storage": f"only {free_mb} MB free"}, status_code=503)
    return {"status": "ok", "free_mb": free_mb, "browser": _browser_up(), "mongodb": db.status()["connected"] if db.ENABLED else "off"}


def _browser_up() -> bool:
    from . import selfhost
    return selfhost._browser is not None and selfhost._browser.is_connected()


# ---------------------------------------------------------------- files ----
_meta_path = meta_path
_save = save


@app.post("/v1/files", dependencies=auth, tags=["files"])
async def upload_file(file: UploadFile = File(...)):
    """Upload a file; returns its id and download path."""
    data = await file.read(config.MAX_FILE_BYTES + 1)
    return await asyncio.to_thread(_save, data, file.filename or "file", file.content_type or "application/octet-stream")


@app.get("/v1/files", dependencies=auth, tags=["files"])
def list_files():
    items = [json.loads(p.read_text()) for p in config.STORAGE_DIR.glob("*.json")]
    return {"count": len(items), "files": items}


@app.get("/v1/files/{fid}", dependencies=auth, tags=["files"])
def file_info(fid: str):
    mp, _ = _meta_path(fid)
    if not mp.exists():
        raise HTTPException(404, "Not found")
    return json.loads(mp.read_text())


@app.post("/v1/admin/cleanup", dependencies=auth, tags=["files"])
async def admin_cleanup(all: bool = False):
    """Free disk now. Removes expired downloads and abandoned temp files; all=true deletes every downloaded (media/music) file.
    Files you uploaded yourself are kept."""
    return await asyncio.to_thread(cleanup, all)


@app.get("/v1/files/{fid}/download", tags=["files"])
def download_file(fid: str):
    """Public by design: the 128-bit random id is an unguessable capability token, so download links
    handed to a bot or browser work without shipping the API key. Listing/deleting still need auth."""
    mp, bp = _meta_path(fid)
    if not mp.exists() or not bp.exists():
        raise HTTPException(404, "Not found")
    m = json.loads(mp.read_text())
    return FileResponse(bp, media_type=m["content_type"], filename=m["filename"])


@app.delete("/v1/files/{fid}", dependencies=auth, tags=["files"])
def delete_file(fid: str):
    mp, bp = _meta_path(fid)
    if not mp.exists():
        raise HTTPException(404, "Not found")
    mp.unlink()
    bp.unlink(missing_ok=True)
    return {"deleted": fid}


# ------------------------------------------------------------- download ----
class FetchReq(BaseModel):
    url: str
    filename: str | None = None


async def _fetch(url: str) -> tuple[bytes, str, str]:
    data, ctype, name, _ = await fetch_bytes(url)
    return data, ctype, name


@app.post("/v1/download/fetch", dependencies=auth, tags=["download"])
async def fetch_and_store(req: FetchReq):
    """Download a remote URL server-side and store it. Returns file id + download path."""
    data, ctype, name = await _fetch(req.url)
    return await asyncio.to_thread(_save, data, req.filename or name, ctype)


@app.get("/v1/download/proxy", dependencies=auth, tags=["download"])
async def proxy_download(url: str):
    """Download a remote URL and stream it straight back (nothing stored)."""
    data, ctype, name = await _fetch(url)
    return Response(data, media_type=ctype, headers={"Content-Disposition": f'attachment; filename="{name}"'})


class CsvReq(BaseModel):
    rows: list[dict[str, Any]]
    filename: str = "export.csv"


@app.post("/v1/export/csv", dependencies=auth, tags=["download"])
def export_csv(req: CsvReq):
    """Turn JSON rows into a downloadable CSV."""
    if not req.rows:
        raise HTTPException(400, "rows is empty")
    cols = list(dict.fromkeys(k for r in req.rows for k in r))
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols)
    w.writeheader()
    w.writerows(req.rows)
    return Response(buf.getvalue(), media_type="text/csv",
                    headers={"Content-Disposition": f'attachment; filename="{req.filename}"'})


# ------------------------------------------------------------------- ai ----
class ChatReq(BaseModel):
    prompt: str = Field(min_length=1, max_length=20000)
    system: str = ""
    max_tokens: int = Field(1024, ge=1, le=4096)
    temperature: float = Field(0.4, ge=0, le=1)


class TextReq(BaseModel):
    text: str = Field(min_length=1, max_length=30000)


class TranslateReq(TextReq):
    target_language: str


class DescribeReq(BaseModel):
    product_name: str
    details: str = ""
    tone: str = "friendly and persuasive"
    language: str = "English"
    length: Literal["short", "medium", "long"] = "medium"


class ClassifyReq(TextReq):
    labels: list[str] = Field(min_length=2)


@app.post("/v1/ai/chat", dependencies=auth, tags=["ai"])
async def ai_chat(r: ChatReq):
    return await ai.complete(r.prompt, r.system, r.max_tokens, r.temperature)


@app.post("/v1/ai/summarize", dependencies=auth, tags=["ai"])
async def ai_summarize(r: TextReq):
    return await ai.complete(r.text, "Summarize the text in a few clear sentences. Output only the summary.")


@app.post("/v1/ai/translate", dependencies=auth, tags=["ai"])
async def ai_translate(r: TranslateReq):
    return await ai.complete(r.text, f"Translate the user's text into {r.target_language}. Output only the translation.", 2048, 0.2)


@app.post("/v1/ai/product-description", dependencies=auth, tags=["ai"])
async def ai_describe(r: DescribeReq):
    p = f"Product: {r.product_name}\nDetails: {r.details}"
    s = (f"Write a {r.length} e-commerce product description in {r.language}, tone: {r.tone}. "
         "No em dashes. Output only the description.")
    return await ai.complete(p, s, 1024, 0.7)


@app.post("/v1/ai/classify", dependencies=auth, tags=["ai"])
async def ai_classify(r: ClassifyReq):
    s = f"Classify the text into exactly one of: {', '.join(r.labels)}. Output only the label."
    out = await ai.complete(r.text, s, 60, 0)
    label = out["text"].strip()
    out["label"] = label if label in r.labels else next((l for l in r.labels if l.lower() in label.lower()), None)
    return out


class SeoMetaReq(BaseModel):
    content: str = Field(min_length=1, max_length=20000, description="Page text or product info")
    language: str = "English"


class ReplyReq(BaseModel):
    message: str = Field(min_length=1, max_length=10000, description="Customer message")
    context: str = Field("", description="Order info, policies, facts the reply may use")
    tone: str = "warm and professional"
    language: str = "same language as the customer message"


class RewriteReq(TextReq):
    instruction: str = "Improve clarity and make it more persuasive"


@app.post("/v1/ai/seo-meta", dependencies=auth, tags=["ai"])
async def ai_seo_meta(r: SeoMetaReq):
    """Meta title (<=60 chars) and description (<=155 chars) plus 5 keywords, as JSON."""
    out = await ai.complete(r.content, f"Write SEO metadata in {r.language}. Return raw JSON only: "
                            '{"title": "<=60 chars", "description": "<=155 chars", "keywords": ["5 items"]}', 400, 0.4)
    m = re.search(r"\{.*\}", out["text"], re.S)
    try:
        out["seo"] = json.loads(m.group(0))
    except Exception:
        out["seo"] = None
    return out


@app.post("/v1/ai/customer-reply", dependencies=auth, tags=["ai"])
async def ai_reply(r: ReplyReq):
    """Draft a reply to a customer message. Draft only, nothing is sent."""
    p = f"Customer message:\n{r.message}\n\nFacts you may use:\n{r.context or 'none'}"
    s = (f"You write customer support replies. Tone: {r.tone}. Language: {r.language}. "
         "Only use the facts given; if something is unknown, say you will check. Output only the reply.")
    return await ai.complete(p, s, 800, 0.4)


@app.post("/v1/ai/rewrite", dependencies=auth, tags=["ai"])
async def ai_rewrite(r: RewriteReq):
    return await ai.complete(r.text, f"Rewrite the user's text. Instruction: {r.instruction}. Output only the rewritten text.", 2048, 0.5)
