<p align="center"><img src="static/brand/logo.svg" alt="Ladybug" height="64"></p>

# Ladybug API

FastAPI service with file, download and AI endpoints. Auth: `X-API-Key` header on all `/v1` routes. Interactive docs at `/docs`.

## Web console
Open the service root (`/`) for a point-and-click UI for every tool. Paste your API key at the top; it is stored only in your browser.

## Endpoints
All under `/v1` need `X-API-Key`. Full interactive list at `/docs`.

| Group | Endpoints |
|---|---|
| Files | `POST /files`, `GET /files`, `GET /files/{id}`, `GET /files/{id}/download`, `DELETE /files/{id}` |
| Download | `POST /download/fetch`, `GET /download/proxy?url=`, `POST /export/csv` |
| Scrape | `POST /scrape/page`, `/scrape/extract`, `/scrape/product`, `/scrape/ai-extract`, `GET /scrape/sitemap` |
| Image | `POST /image/resize`, `/convert`, `/grayscale`, `/blur`, `/circle`, `/pixelate`, `/upscale`, `/meme`, `/ascii`, `/colors`; `GET /qr?data=` |
| Image intelligence | `GET /image/intel/status`; `POST /image/intel/{tool}` with `{"url"\|"base64", "colors", "threshold"}`, `POST /image/intel/{tool}/upload` (multipart `file`), `GET /image/intel/{tool}?url=` where `tool` is `analyze`, `quality`, `blur`, `exposure`, `saturation`, `colors` or `moderate`. Backed by RapidAPI `image-intelligence.p.rapidapi.com`; needs `IMAGEINTEL_API_KEY` (falls back to `RAPIDAPI_KEY`). Results cached `IMAGEINTEL_CACHE_MINUTES` (30). |
| SEO | `POST /seo/audit`, `POST /seo/links-check` |
| Utils | `GET /utils/email-validate`, `/utils/dns`, `/utils/uuid`, `/utils/currency`; `POST /utils/slug`, `/utils/hash` |
| Dev | `POST /dev/base64/encode`, `/dev/base64/decode`, `/dev/url/encode`, `/dev/url/decode`, `/dev/html/escape`, `/dev/html/unescape`, `/dev/json/format`, `/dev/json/validate`, `/dev/case`, `/dev/text-stats`, `/dev/diff`, `/dev/regex`, `/dev/timestamp/convert`; `GET /dev/lorem`, `/dev/password`, `/dev/random`, `/dev/timestamp`, `/dev/color`, `/dev/number-base`, `/dev/jwt/decode` |
| Web check | `GET /web/status`, `/web/headers`, `/web/robots`, `/web/ssl` |
| Jobs | `GET /jobs/sources`, `/jobs/search?q=&source=all|remotive|arbeitnow|remoteok|jobicy|themuse|himalayas&location=&remote=&job_type=&category=&level=&min_salary=&days=&limit=&page=&description=`, `/jobs/categories?source=`, `/jobs/insights?q=` (openings, top skills, top companies, salary stats), `/jobs/hn-hiring?q=` (Hacker News "Who is hiring?"). Key-less public boards, merged, de-duplicated, newest first; a failing board is listed under `errors` instead of breaking the search. Keep the `url` (link back to the board). |
| Info | `GET /info/weather?city=|lat=&lon=&units=&days=`, `/info/geocode?q=`, `/info/holidays?country=&year=&upcoming=`, `/info/crypto?ids=&vs=`, `/info/wiki?q=`, `/info/books?q=`, `/info/hn?kind=top|new|best|ask|show|job`, `/info/ip?ip=`, `/info/dictionary?word=&related=` (definitions, phonetics, audio, examples, synonyms, antonyms, rhymes), `/info/trivia?amount=&category=&difficulty=&type=` (quiz questions with shuffled answers), `/info/song?q=|title=&artist=&limit=` (artist, album, cover, 30s preview, release date, genre, store links; Deezer + iTunes), `/info/time?city=|lat=&lon=|tz=` (local time, UTC offset, DST, sunrise/sunset) |
| Supadata | `GET /supadata/status`, `/supadata/video?url=|id=`, `/supadata/channel?id=`, `/supadata/channel/videos?id=&limit=&type=all|video|short|live`, `/supadata/playlist?id=`, `/supadata/playlist/videos?id=`, `/supadata/search?query=&type=&upload_date=&duration=&sort_by=&limit=&next_page_token=`, `/supadata/transcript?url=&lang=&text=&mode=auto|native|generate` (YouTube, TikTok, Instagram, X, Facebook, file URLs; long media returns a job, poll `/supadata/transcript/job/{id}`), `/supadata/translate?lang=&url=|id=`, `/supadata/metadata?url=`; `POST /supadata/batch/transcripts`, `/supadata/batch/videos` (`videoIds` / `playlistId` / `channelId`), `GET /supadata/batch/{jobId}`. Needs `SUPADATA_API_KEY`. |
| YouTube Scraper API | `GET /ysa/status`, `/ysa/video?url=|id=`, `/ysa/shorts?url=|id=`, `/ysa/search?query=`, `/ysa/channel?channel=|page_token=`, `/ysa/playlist?url=|id=`, `/ysa/comments?url=|id=&sort=top|newest&page_token=`, `/ysa/transcript?url=|id=&format=both|segments|text&units=seconds|ms`, `/ysa/email?channel=`. Primary data provider for `/yt/search`, `/yt/transcript`, `/yt/channel`, `/yt/playlist`, `/media/info` and (when no `YOUTUBE_API_KEY` is set) `/youtube/*`, tried before Supadata. Metadata only, no media files; 5 credits per call, results cached `YTSCRAPER_CACHE_SECONDS` (900). Needs `YTSCRAPER_API_KEY` (several keys: comma separated). |
| YT-API (RapidAPI) | `GET /ytrapid/search?query=` (filters: `type`, `duration`, `upload_date`, `sort_by`; page with `token`), `/ytrapid/suggest`, `/ytrapid/video?id=|link`, `/ytrapid/shorts`, `/ytrapid/shorts/sequence`, `/ytrapid/related`, `/ytrapid/comments?sort_by=top|newest`, `/ytrapid/transcript?id=&lang=`, `/ytrapid/subtitles`, `/ytrapid/subtitle?url=&format=&targetLang=`, `/ytrapid/playlist`, `/ytrapid/mix`, `/ytrapid/trending`, `/ytrapid/hype`, `/ytrapid/charts`, `/ytrapid/hashtag?tag=`, `/ytrapid/resolve?url=`, `/ytrapid/channel?id=|@handle|link` plus `/ytrapid/channel/home|videos|shorts|livestreams|playlists|community|channels|store|search`, `/ytrapid/post`, `/ytrapid/post/comments`, `/ytrapid/status`. Video params take a full YouTube link, channel params take `@handle`. Results cached `YTRAPID_CACHE_SECONDS` (600). Needs `YTRAPID_API_KEY`. |
| Vid Kraken | `GET /vidkraken/status`, `/vidkraken/info?url=`, `/vidkraken/link?url=&format=audio-mp3|audio|audio-aac|360|480|720|1080&start=&end=&language=&wait=true` (returns Vid Kraken's CDN link, nothing stored here), `/vidkraken/job/{id}`; `POST /vidkraken/channel` (account add-on). Needs `VIDKRAKEN_API_KEY`. |
| Media | `GET /media/ytmp3?url=&kbps=128`, `/media/ytmp4?url=&quality=360`, `/media/download?url=&type=audio|video`, `/media/info?url=` |
| Music | `GET /music/sources`, `/music/search?q=&source=all|archive|ccmixter|openverse|audius&limit=&commercial_only=`, `/music/trending`, `/music/info?id=`, `/music/download?id=&stream=true` |
| More (all self-hosted) | `GET /lyrics?query=`, `/screenshot?url=`, `/image/removebg?url=`, `/cards/rank|quote|wanted|jail|ytcard`, `/fake/tweet|ytcomment`, `/fun/joke|meme|roast|insult|compliment|flirt`, `/yt/search?query=`, `/yt/play?query=&type=audio|video&quality=360&kbps=128&index=&tries=`, `/yt/video?url=|id=`, `/yt/formats?url=|id=`. Everything here is served by Ladybug itself; no third-party quota. |
| Business | All computed locally, no third-party quota. `GET /business/vat?amount=&rate=|country=&mode=add|remove`, `/business/vat-rates`, `/business/pricing?cost=&margin=|markup=|price=`, `/business/discount?price=&percent=20,10`, `/business/break-even`, `/business/roi`, `/business/loan?principal=&annual_rate=&months=&schedule=true`, `/business/compound`, `/business/saas-metrics` (MRR/ARR, churn, LTV, CAC, payback), `/business/reorder` (reorder point + EOQ), `/business/volumetric` (courier chargeable weight), `/business/gtin?code=` (EAN/UPC check digit, `generate=true` to compute it), `/business/iban`, `/business/vat-id` (EU/UK format), `/business/card` (Luhn + brand), `/business/utm`, `/business/business-days`; `POST /business/invoice` (line totals, per-rate tax, discount, due date; `format=html` gives a printable page). |
| Anime | `GET /anime/search?q=`, `/info?q=` or `?id=`, `/top?by=score|popularity|trending`, `/random`, `/season`, `/airing`, `/character?q=`, `/quote`, `/image?category=waifu|neko|husbando|kitsune`, `/react?action=hug|pat|kiss|...`, `/actions`, `/trace?url=` (screenshot -> anime). `raw=true` on image/react returns the file itself. SFW only. Plus: `/anime/recommend?q=|id=` (people who liked X also liked), `/anime/characters?q=|id=&language=JAPANESE` (cast + voice actors), `/anime/relations?q=|id=` (sequels, prequels, source manga, spin-offs), `/anime/schedule?q=|id=` (upcoming episode air dates), `/anime/studio?q=`, `/anime/staff?q=` (directors, mangaka, voice actors), `/anime/birthdays` (characters born today), `/anime/genres`, `/anime/tags?category=`, `/anime/discover?genre=Romance,Comedy&tag=&year=&format=&status=&min_score=&sort=&page=` (filtered catalogue), `/anime/compare?a=&b=`. |
| Cards | `GET/POST /welcome` and `/goodbye` return a 1024x450 "Ladybug Crafting" card. Options: `username`, `avatar` (URL), `group`, `count`, `message`, `background` (URL), `theme` (ladybug, dark, light, sakura, ocean, forest), `format` (png, jpeg, webp), `brand` (true/false), `store`. Example: `/v1/welcome?username=Sam&avatar=URL&group=My%20Group&count=128&apikey=KEY` |
| AI | `POST /ai/chat`, `/summarize`, `/translate`, `/product-description`, `/classify`, `/seo-meta`, `/customer-reply`, `/rewrite` |
| RoboMatic chatbot | `GET /v1/robomatic/status`; `POST /v1/robomatic/chat` with `{"message", "session_id", "timezone", "chatbot_id", "bot_key", "op"}` (or `GET /v1/robomatic/chat?message=`) returns `text`, `session_id` (send it back to continue), `who`, `duration`, `raw`. Backed by RapidAPI `robomatic-ai.p.rapidapi.com`; `ROBOMATIC_API_KEY` (falls back to `RAPIDAPI_KEY`). Uses the shared demo bot unless `ROBOMATIC_CBID` / `ROBOMATIC_BOT_KEY` are set. |
| SoundCloud | `GET /v1/soundcloud/status`; `GET /v1/soundcloud/{tool}?...` where `tool` is `search_tracks`, `search_playlists`, `search_albums`, `search_users`, `autocomplete`, `home`, `station`, `user_profile`, `user_tracks`, `user_popular_tracks`, `user_albums`, `user_playlists`, `user_likes`, `user_reposts`, `user_comments`, `user_followers`, `user_followings`, `track_metadata`, `track_comments`, `track_lyrics`, `playlist_metadata`, `playlist_tracks`. Query params go straight to the provider (`term`, `user`, `track`, `playlist`, `limit`, `offset`/`offsetToken`, ...). Cached 10 min. `track_lyrics` and `track_metadata` with `download` are owner-only unless `SOUNDCLOUD_PUBLIC_PREMIUM=1`. `SOUNDCLOUD_API_KEY`. |
| Stem splitter | `POST /v1/splitbeat/split` (multipart `file`) returns `vocals_url`, `drums_url`, `bass_url`, `other_url`; `GET /v1/splitbeat/status`. RapidAPI SplitBeat, `SPLITBEAT_API_KEY`. |
| Text to anything | `GET /v1/tta/qr?content=&width=&margin=&darkColor=&lightColor=` (PNG), `GET /v1/tta/barcode?content=&type=code128&includeText=true` (PNG), `POST /v1/tta/pdf` with `{"html", "format", "landscape", "margin"}` (PDF; free plan stamps a preview watermark unless `TTA_PDF_FULL=1`), `POST /v1/tta/ocr` (multipart `image`, `language`, `mode`), `GET /v1/tta/status`. RapidAPI `text-to-anything.p.rapidapi.com`; `TTA_API_KEY` (falls back to `RAPIDAPI_KEY`). The free plan allows about 25 calls a month per tool, so results are cached for an hour. |
| Screenshot (hosted) | `GET /v1/screenshot/pro?url=&width=&height=&format=jpeg|png|webp&full_page=&mobile=&retina=&delay=&quality=` returns the image; `GET /v1/screenshot/pro/status`. Backed by RapidAPI `website-screenshot3.p.rapidapi.com` (`SHOT3_API_KEY`, falls back to `RAPIDAPI_KEY`); our own Chromium route `GET /v1/screenshot` stays the default. The provider returns 403 when its credit balance is empty. |
| Ladybug model | `POST /v1/chat/completions` (OpenAI-compatible, `stream` supported), `GET /v1/models`, `GET /v1/models/{id}`, `POST /v1/ai/ladybug`, `GET /v1/ai/ladybug/info` |
| Internal (owner only) | `GET /v1/ytstream/links`, `/v1/mp36/links`, `/v1/ytdl13/links`, `/v1/ytdl6/links`, `/v1/ytrapid/links`, `/v1/shazam/recognize`, `/v1/bible/verse|chapter|books|random` and their `status` twins. Not in the console, and a customer key gets `403`: these are the RapidAPI services we resell, used internally by the download chain. |
| Apple Music (owner only) | `GET /v1/applemusic/download?url=`, `POST /v1/applemusic/batch` with `{"urls": [...]}` (max 10), `GET /v1/applemusic/status`. RapidAPI `apple-music-track-downloader-api`, `APPLEMUSIC_API_KEY`. |
| AI detector (owner only) | `POST /v1/aidetect/text` with `{"text": "..."}` returns `ai_percent`, `human_percent`, a `verdict` and the per-sentence list. `GET /v1/aidetect/status`. Wraps `ai-content-detector-ai-gpt.p.rapidapi.com`; set `AIDETECTOR_API_KEY`. |
| RapidAPI gateway (owner only) | `GET/POST /v1/rapid/<provider>/<tool>` for providers `openai`, `flux`, `gsearch`, `spotifydl`, `spotify`, `social`, `tiktok`, `igdl`, `websearch` (Real-Time Web Search), `simplegpt`, `swiftai`, `copilot`, `openaitts` (see `GET /v1/rapid` for the live tool count, listed at `GET /v1/rapid`). Parameters come from the query string (GET) or a JSON body (POST). Set `RAPIDAPI_KEY` once, or one variable per provider. Catalog: `static/rapid_catalog.json`, rebuilt with `scripts/build_rapid_catalog.py`. |
| Shazam audio or video | `GET /v1/shazam/recognize?url=` and `POST /v1/shazam/recognize` accept audio or video (mp4, mov, webm...). Video sound is cut to a 20 s clip with ffmpeg. Optional `start` (seconds). |
| Account | `GET /account/usage` — daily quota used / remaining for the calling key (never counted) |

`GET /health` needs no key. Instead of the header you can pass `?apikey=KEY` (handy for bots, but keys in URLs show up in logs).

### Our own model: `ladybug-1`

`ladybug-1` is a versioned product in front of OpenRouter, not a model we trained. The persona, the
model behind it, the token limits and the error messages live in `app/ladybug_ai.py`, so a client
never has to change when the brain changes. Set one key:

```
OPENROUTER_API_KEY=sk-or-v1-...
OPENROUTER_MODEL=openai/gpt-4o-mini        # or any OpenRouter id, including ":free" models
```

It speaks the OpenAI protocol, so the official SDK, LangChain, n8n, Cursor or plain curl all work:

```python
from openai import OpenAI
c = OpenAI(base_url="https://ladybug-api-3omo.onrender.com/v1", api_key="YOUR_LADYBUG_KEY")
print(c.chat.completions.create(model="ladybug-1",
      messages=[{"role": "user", "content": "Summarise this in one line: ..."}]).choices[0].message.content)
```

Three aliases are published: `ladybug-1` (best quality), `ladybug-1-mini` (cheaper, faster) and
`ladybug-1-vision` (reads images). Any full OpenRouter id is also accepted, so a new model needs no
release. Without `OPENROUTER_API_KEY` the same endpoint keeps working through the normal provider
chain (Groq, Gemini, OpenAI, Anthropic, then keyless Pollinations) and reports `live: false`.

### YTStream (RapidAPI) as a download backend

RapidAPI hands out an MCP block for AI clients (`npx mcp-remote ... x-api-host: ytstream-...`).
That wrapper is not something the bot can call: the service itself is plain REST at
`https://<host>/dl?id=<videoId>` with `X-RapidAPI-Key` and `X-RapidAPI-Host`. `app/ytstream.py`
calls it directly and registers `ytstream` in the engine chain, after our own yt-dlp, Cobalt and
Vid Kraken, and before the per-request VDA key and the shared KnightBot key. So `/v1/media/ytmp3`,
`/ytmp4`, `/download`, `/v1/yt/play` and the KnightBot-compatible routes all gain a fallback that
works from a bot-checked datacenter IP.

```
YTSTREAM_API_KEY=...      # comma separated keys are rotated; a 429 key cools down for 10 min
YTSTREAM_HOST=ytstream-download-youtube-videos.p.rapidapi.com
```

**Internal only.** `ytstream` (and `mp36`, `shazam`) are our own supply, sold on RapidAPI, so the
`/v1/ytstream/*`, `/v1/mp36/*` and `/v1/shazam/*` routes are not listed in the console and only
answer the server's own keys (`API_KEYS`, `INTERNAL_KEYS`, `lb_admin_unlimited_*`, `lb_test_*`).
A key bought through pricing gets `403` there while it keeps working on every public route. The
chain itself is unaffected: `/v1/media/ytmp3`, `/download` and the bot routes still use these
services silently.

`GET /v1/ytstream/links?url=...` returns the CDN links without storing anything, which is what a
bot wants when it fetches the file itself. Audio prefers itag 140 (AAC, no transcode) and is
re-encoded to MP3 only when you ask for `mp3`; video prefers a muxed MP4 so no ffmpeg merge is
needed on a small instance.

### YouTube MP3 (RapidAPI): finished MP3s without ffmpeg

`app/mp36.py` talks to `https://youtube-mp36.p.rapidapi.com/dl?id=<videoId>` and registers
`mp36` in the engine chain right after `ytstream`, so the audio routes get one more fallback
that returns a ready 128 kbps MP3. The service does the encoding itself, which means no ffmpeg
pass and no m4a fallback: whatever it hands back is already an MP3.

```
MP36_API_KEY=...          # comma separated keys are rotated; a 429 key cools down for 10 min
MP36_HOST=youtube-mp36.p.rapidapi.com
MP36_TIMEOUT=120          # how long to wait for a conversion (it polls every 3 s)
```

`GET /v1/mp36/links?url=...` returns `{title, duration, filesize, url}` and stores nothing.

### YT-API (RapidAPI)
`app/ytrapid.py` wraps `https://yt-api.p.rapidapi.com` (the `mcp-remote ... x-api-host: yt-api.p.rapidapi.com` block exposes
the same service to AI clients). Every data route under `/v1/ytrapid/*` is generated from one table (`ENDPOINTS`), validates the
required parameter, forwards only the parameters the provider documents, caches the answer (each call is metered) and turns
provider failures into a clean 4xx/5xx. A full YouTube link works wherever a video id is expected, `@handle` or a channel link
wherever a channel id is expected. The console lists them under the **YT-API** group.

```
YTRAPID_API_KEY=...       # the same RapidAPI key works for every host you are subscribed to; comma separated keys are rotated
YTRAPID_HOST=yt-api.p.rapidapi.com
YTRAPID_CACHE_SECONDS=600
YTRAPID_DOWNLOADS=0       # 1 = also use /dl as a server-side download fallback (see below)
```

`GET /v1/ytrapid/links?url=` (owner only) returns the CDN links from the provider's `/dl`. Those links carry an `ip=` parameter and
are bound to the network that requested them, so a download from this server answers **403** (checked 2026-12-17). That is why
the download fallback is opt-in; keep it off unless the server egresses through an address the links accept.

### YTDL13 (RapidAPI)
`app/ytdl13.py` talks to `https://ytdl13.p.rapidapi.com/api.php?link=<youtube url>` (the same service the
`mcp-remote ... x-api-host: ytdl13.p.rapidapi.com` block exposes to AI clients) and registers `ytdl13` in the
engine chain right after `mp36`, so `/v1/media/ytmp3`, `/ytmp4`, `/download` and `/v1/yt/play` get one more fallback.
The provider publishes no response schema, so the parser walks whatever JSON comes back, collects every direct
media URL with its hints (quality, extension, mime, audio / video flags) and picks from those. Upstream errors
become a clean 502 and the chain moves on. Answers are cached for `YTDL13_CACHE_SECONDS` because every call is metered.

```
YTDL13_API_KEY=...        # comma separated keys are rotated; a 429 key cools down for 10 min
YTDL13_HOST=ytdl13.p.rapidapi.com
YTDL13_CACHE_SECONDS=300
```

Owner-only routes: `GET /v1/ytdl13/status`, `/v1/ytdl13/links?url=&quality=360` (best audio + video link and every link found, nothing stored) and `/v1/ytdl13/raw?url=` (the untouched provider answer, for debugging).
Add `cut=true&start=00:00:30&end=00:00:45` to have the service trim the file before you download
it, which is also the cheapest way to use it (RapidAPI bills per minute of MP3).

### YTDL6 (RapidAPI Youtube Downloader)
`app/ytdl6.py` talks to `https://youtube-downloader6.p.rapidapi.com/video_info.php?url=<youtube url>` (the service the
`mcp-remote ... x-api-host: youtube-downloader6.p.rapidapi.com` block exposes to AI clients through its `GET_links` tool)
and registers `ytdl6` as the last paid backend in the engine chain, right after `ytdl13`. It reuses the tolerant parser,
so any link shape works, and a withdrawn endpoint or provider outage becomes a clean 502 and the chain moves on.

```
YTDL6_API_KEY=...        # comma separated keys are rotated; put it in the host's env, never in git
YTDL6_HOST=youtube-downloader6.p.rapidapi.com
YTDL6_PATH=/video_info.php
YTDL6_CACHE_SECONDS=300
```

Owner-only routes: `GET /v1/ytdl6/status`, `/v1/ytdl6/links?url=&quality=360` and `/v1/ytdl6/raw?url=`.

### Shazam: what song is this?

`app/shazam.py` wraps `shazam-song-recognition-api.p.rapidapi.com`. The documented paths are
`GET /recognize/url?url=<audio link>` and `POST /recognize/file` (multipart field `file`); the
`/songs/v2/detect` style paths that float around in blog posts return 404 on this provider.

```
SHAZAM_API_KEY=...
SHAZAM_HOST=shazam-song-recognition-api.p.rapidapi.com
SHAZAM_MAX_MB=12
```

```
curl -X POST https://ladybug-api-3omo.onrender.com/v1/shazam/recognize \
  -H "X-API-Key: KEY" -F "file=@clip.mp3"

curl "https://ladybug-api-3omo.onrender.com/v1/shazam/recognize?url=https://example.com/clip.m4a&apikey=KEY"
```

The answer is flattened to what an app shows: `matched`, `title`, `artist`, `album`, `label`,
`released`, `genre`, `cover`, `shazam_url`, `apple_music`, `isrc`, plus `matches` and `tagid`.
No match is not an error: the provider answers `matches: []` with a `retryms` hint (usually
because the clip opens with silence), so the endpoint waits that long and asks once more before
returning `matched: false`. Ten to fifteen seconds of audio with the music already playing works
best.

### NIV Bible

`app/bible.py` wraps `niv-bible.p.rapidapi.com`. The listing has no OpenAPI spec, so the only
route is the one the provider's MCP tool list exposes: `GET /row?Book=John&Chapter=3&Verse=16`,
which answers with a column-keyed document (`{"Book": {"24460": "John"}, "Text": {...}}`) that
`_row()` flattens to `{book, chapter, verse, text}`.

```
BIBLE_API_KEY=...
BIBLE_HOST=niv-bible.p.rapidapi.com
BIBLE_CACHE_MINUTES=1440
```

`GET /v1/bible/verse?book=jn&chapter=3&verse=16` takes a name, an abbreviation (`jn`, `ps`,
`1cor`) or a number 1-66. `GET /v1/bible/chapter?book=psalm&chapter=117&from=&to=` builds a
chapter verse by verse (there is no chapter route upstream), pacing itself under the BASIC
plan's per-second cap and caching each verse for a day. `GET /v1/bible/books` lists the 66 books
with chapter counts, and `GET /v1/bible/random` returns a verse for a daily quote.

### ChatGPT-42: many models, one RapidAPI subscription

`app/chatgpt42.py` wraps `chatgpt-42.p.rapidapi.com`, whose routes were read off the provider's
MCP tool list. One key reaches GPT-4o, GPT-5, GPT-4, DeepSeek R1, Llama 3.3 70B, the MATA-G
chat bots, DALL·E-style images, TTS and Whisper:

```
CHATGPT42_API_KEY=...
CHATGPT42_HOST=chatgpt-42.p.rapidapi.com
CHATGPT42_MODEL=gpt-4o
CHATGPT42_TIMEOUT=120
```

`POST /v1/chatgpt42/chat?prompt=...&model=gpt-4o` (form fields, optional `system`,
`temperature`, `max_tokens`, `web_access`) returns `{model, provider_path, text, raw}`.
`POST /v1/chatgpt42/completions` takes an OpenAI body and answers with an OpenAI
`chat.completion`, so any OpenAI SDK can point at it by changing only the base URL.
`GET /v1/chatgpt42/models` lists the aliases, `POST /image?prompt=&width=&height=&fast=` returns
`{url}` or `{base64}`, `POST /speech?text=&voice=&speed=` returns `{audio, is_url}`, and
`POST /transcribe` (multipart `file`) runs Whisper v3. The routes disagree about their JSON shape
(`/chat` speaks OpenAI, the older ones answer `{"result": "..."}`), so `text_of()` walks every
shape and callers always get a plain `text`.

### Genius: lyrics, search, artists, albums, charts

`app/genius.py` wraps `genius-song-lyrics1.p.rapidapi.com` — Genius' public JSON API, every route
a trailing-slash GET.

```
GENIUS_API_KEY=...
GENIUS_HOST=genius-song-lyrics1.p.rapidapi.com
GENIUS_CACHE_MINUTES=720
```

`GET /v1/genius/lyrics?id=3228&text_format=plain|html|both` returns `{title, artist, url, plain,
html}`; pass `q=artist title` instead of `id` and the endpoint searches first, reporting
`resolved_from: "search"`. `GET /v1/genius/search?q=&per_page=&page=` returns trimmed songs,
`/song?id=`, `/artist?id=&songs=true`, `/album?id=`, `/chart?time_period=day|week|month|all_time`
and `/recommendations?id=` cover the rest. Lyrics and searches are cached (they never change and
the plan is metered per request), and `lyrics_of()` flattens the provider's doubly nested
`{"lyrics": {"lyrics": {"body": {...}}}}` document.

### Stock video/images and official YouTube metadata
`GET /v1/stock/search?q=ocean&kind=video|image`, `/v1/stock/info?id=`, `/v1/stock/download?id=video:12345&quality=medium` use the official Pixabay API (`PIXABAY_API_KEY`, free). Free for commercial use, results cached 24 h as Pixabay requires.
`GET /v1/youtube/search|video|channel|channel/videos|playlist|comments|quota` answer from the official YouTube Data API v3 (`YOUTUBE_API_KEY`, or several in `YOUTUBE_API_KEYS`). Metadata only, cached `YT_API_CACHE_MINUTES` (60), search costs 100 of the 10,000 daily units, everything else 1.
**No key?** `search` and `video` still work: they come from the keyless route (yt-dlp -> YouTube results page -> oEmbed) and say so with `"source": "keyless"` plus a `note`, in the same response shape. `channel`, `channel/videos`, `playlist` and `comments` have no keyless equivalent, so they return `503` with a pointer to `/v1/yt/*` instead of a dead end, and `quota` reports `keys: 0` rather than failing.

### Downloads hub: images, batches, site icons, and YouTube batches
Image and YouTube files all come back as stored files (`file.download_url`), never as raw streams inside JSON:
- `POST /v1/image/fetch` `{url, format, max_width, quality}` — fetch any public image, re-encode it (png/jpeg/webp, always re-encoded so an SVG/HTML body can never come back executable), downscale to `max_width`, return the stored file plus original and final dimensions.
- `POST /v1/image/batch` `{urls[<=10], format, max_width}` — one `.zip` of up to ten images. If the archive would exceed the size cap, the images are still stored and returned individually with an `archive_error` instead of losing the work.
- `GET /v1/image/favicon?domain=&size=` — a site's icon, normalised to a square PNG (tries `/favicon.ico`, apple-touch-icon, DuckDuckGo, Google `s2`).
- `GET /v1/image/search?q=&source=all|pexels|pixabay|nasa|commons|archive` — one image search across every free source; each hit carries a ready `save.url` that downloads the file.
- `GET /v1/yt/download?url=|id=&type=&quality=&audio_format=&subtitles=true` — explicit download; with `subtitles=true` the captions come back as a separate `.srt` stored file next to the audio (and the audio still returns if the captions are missing).
- `POST /v1/yt/batch` `{urls[<=5], type, quality, audio_format, zip}` — sequential (the media slot is size 1), one `.zip`, per-item `failed[]`, and the same archive fallback.
- `GET /v1/yt/playlist/download?url=|id=&max=3` — first N videos of a playlist as one `.zip`.

### YouTube extras: captions, chapters, thumbnails, suggestions, related, comments, channels, playlists
All keyless (no Google API key), all under `/v1/yt`:
- `GET /v1/yt/transcript?url=|id=&format=text|srt|vtt|json&lang=&auto=` — captions from uploaded tracks first, then YouTube's auto-captions. Parses `json3` and WEBVTT; rolling auto-caption windows are collapsed into sentences for `text`.
- `GET /v1/yt/chapters?url=|id=` — chapter titles with `&t=` jump links.
- `GET /v1/yt/thumbnail?id=&size=default|medium|high|standard|hq720|maxres[&download=true]` — every size, built locally (no upstream call); `download=true` redirects straight to the image.
- `GET /v1/yt/suggest?q=&hl=` — YouTube autocomplete, cached 10 min, never fails the caller.
- `GET /v1/yt/related?url=|id=&limit=` — YouTube's own recommendations via the InnerTube `next` API (cached 15 min). The watch page no longer embeds them, so `lockupViewModel` entries are parsed, with the legacy `videoRenderer` shape still supported.
- `GET /v1/yt/comments?url=|id=&max=` — top comments in ~1 s from two InnerTube calls. (yt-dlp can fetch comments too, but needs 30–90 s of paginated round trips; that path is gone.)
- `GET /v1/yt/channel?handle=@name|id=&tab=videos|shorts|streams&max=` — latest uploads, flat listing (one request, no per-video extraction).
- `GET /v1/yt/playlist?url=|id=&max=` — playlist contents, flat listing.

The console exposes all eight (YouTube group is 18 tools), with a transcript viewer that exports SRT/VTT/TXT/JSON, a thumbnail grid, chapters with jump links, and suggestion chips that jump straight into search.

### Free media: NASA, Wikimedia Commons, Internet Archive video, Pexels
`GET /v1/free/sources`, `/v1/free/search?q=moon&source=all|nasa|commons|archive|pexels&kind=video|image|audio&commercial_only=true`, `/v1/free/download?id=nasa:PIA12235&quality=small` (or `stream=true`). NASA, Commons and Archive need no key; Pexels turns on when `PEXELS_API_KEY` is set (free). Every result carries `license`, `commercial_use` and an `attribution` line. Downloads are capped at `MEDIA_MAX_MB` (default 50); big videos return 413, retry with `quality=small|tiny` or raise the cap.

### Music metadata: Deezer + iTunes (no key)
`GET /v1/music-info/search?q=&type=track|artist|album&source=all|deezer|itunes`, `/track?id=`, `/artist?id=`, `/artist/top`, `/artist/albums`, `/artist/similar` (Deezer), `/album?id=` (with track list), `/charts?limit=&genre=`. Ids look like `deezer:123` / `itunes:123`. Metadata, cover art, 30 s previews and links only, no downloads. Cached `MUSICINFO_CACHE_MINUTES` (60).

### Console (`/ui`)
The web console covers every group, including the newest ones: **Free media** (`/v1/free` + Pixabay stock), **YouTube** (`/v1/yt/*` and `/v1/youtube/*`, plus a *Download engines* panel that shows what is available and the exact order the API will try) and **Music info** (Deezer + iTunes with 30-second previews). Result cards deep-link into each other (a search hit opens its track, artist or video), and every licensed-media card shows its attribution line with copy-ready download buttons.

### Quota: 3000 requests per day per key
Each API key gets **3000 requests per rolling 24 hours** — that is our own limit, not a third-party one. Set `DAILY_REQUEST_LIMIT` to change it (`0` = unlimited) or `RATE_LIMIT_ENABLED=0` to turn it off. Every counted response carries `X-RateLimit-Limit`, `X-RateLimit-Remaining` and `X-RateLimit-Reset`; once a key is over, `/v1` returns `429` with `Retry-After`. `GET /v1/account/usage` always answers (it is never counted) and shows `limit`, `used`, `remaining` and `reset_in` for the calling key. Counters are in memory, so a restart or redeploy begins a fresh window.

### Running without a VDA key
VDA is optional and never required. With no `VDA_API_KEY`, YouTube goes through our own yt-dlp only, and that path now tries eight player-client attempts, the last two **without** the cookie jar (a flagged account cookie can make YouTube refuse clients that work anonymously). Age-gate detection only stops the retries for real age-restricted videos, not for the datacenter "confirm you're not a bot" check. Every `/v1/media/*` download response says which engine served it (`served_by`), `/v1/media/status` shows `backend_last_error` per engine, and `GET /v1/media/diagnose?download=audio` runs a real yt-dlp-only download and returns the exact error of each client.
`/v1/media/status` also reports `backend_order` (with no VDA/Cobalt/KnightBot configured it is exactly `["ytdlp"]`, so nothing paid is ever attempted) and an `engines` block with `ready` per engine for the console. A captcha/429 page is reported as an IP-reputation block before cookies are judged, because rotating clients or rewriting cookies cannot fix an IP problem.

### Media downloads
Downloads are **small by default** so they finish quickly: MP3 at `AUDIO_KBPS` (128) and MP4 at `VIDEO_QUALITY_DEFAULT` (360p). Pass `kbps=64..320` for a smaller or better MP3, `quality=144..1080` for a taller video. Video prefers the lighter modern codecs (av01/vp9), which cuts ~25% off the file at the same height. Downloads by name (`/v1/yt/play`, `/api/ytmp3?query=`) skip live/upcoming results and automatically fall through to the next search hit if one is blocked or removed, so one bad result no longer wastes a whole retry cycle.
Supports YouTube, TikTok, Instagram, Facebook, X, SoundCloud, Vimeo, Reddit and a few more (allowlist in `app/media.py`, so the endpoint cannot be pointed at internal addresses).
Returns JSON with a `file.download_url`; add `stream=true` to get the file itself. Files auto-delete after `MEDIA_TTL_MINUTES` (10). The disk also clears itself: a sweep every 2 minutes removes expired and abandoned files, downloads are deleted oldest-first once they pass `MAX_STORAGE_MB` (150) or free disk drops under `MIN_FREE_MB` (100), and everything is wiped at startup. `POST /v1/admin/cleanup` (add `?all=true`) frees space on demand. Files you upload yourself are never auto-deleted.
Audio can skip the transcode entirely: `audio_format=m4a` (on `/v1/media/ytmp3`, `/v1/media/download` and `/v1/yt/play`) returns YouTube's own AAC stream untouched — no ffmpeg step, roughly half the wall time on a small CPU and the same audio. `audio_format=mp3` (the default) stays the widest-compatibility choice. The response says which one you got in `audio_format`.

MP3 is 128 kbps by default (`kbps=` to change) — that default matters: at `AUDIO_KBPS=320` the same 6-minute track is 14 MB instead of 5.6 MB, and both the download and the encode get slower; MP4 is H.264+AAC at 360p by default (`quality=` to change). Limits: `MEDIA_MAX_MINUTES` (12), `MEDIA_MAX_MB` (50) and `VIDEO_MAX_MB` (20, hard cap for MP4 videos; the best quality that fits is picked).
YouTube downloads run on **our own yt-dlp first** (with a locally generated PO token, optional cookies/proxy), then an own Cobalt instance, then a paid VDA key. The [KnightBot API](https://knightbotapi.stream) is only the **last resort**, because its default key is shared by every user of that service (3000 requests/day in total). `YT_BACKEND` defaults to `ytdlp`, which removes KnightBot entirely. If YouTube blocks cloud IPs, set `YT_COOKIES`. Keep `yt-dlp` fresh by redeploying (it installs the latest release at build time).
`GET /v1/media/status` checks that cookies / proxy / KnightBot are set up correctly (never shows the values) and reports the live KnightBot quota usage (`minute` / `hour` / `day` vs. the configured limits) plus the current `backend_order`. `YT_COOKIES` accepts a pasted Netscape `cookies.txt` or its base64.
#### Staying unblocked (how the YouTube path works)
- **Auto-updating yt-dlp:** at every start the newest yt-dlp nightly (and its JS solver) is installed into `/tmp/ytdlp-latest` and used instead of the build-time copy, because YouTube breaks old versions every few weeks. `YTDLP_AUTOUPDATE=0` disables it, `YTDLP_CHANNEL=stable` uses stable releases. `/v1/media/status` shows the running version.
- **Backend order:** self-hosted first — yt-dlp, then Cobalt (if `COBALT_API_URL`), then Vid Kraken (if `VIDKRAKEN_API_KEY`), then VDA (if `VDA_API_KEY`), then KnightBot. KnightBot is last because its shared key allows only 3000 requests/day for everyone; the service keeps its own per-minute / hourly / daily counters (`KNIGHT_MINUTE_LIMIT`, `KNIGHT_HOURLY_LIMIT`, `KNIGHT_DAILY_LIMIT`) so it never drains that quota while a self-hosted path can work. A backend that just failed is moved to the back for 5 minutes. Private/removed/unsupported videos stop immediately with a clear error.
- **Client rotation:** on a bot check, 403/429, stale page or empty format list, yt-dlp retries with other player clients (`web_embedded`, `tv_simply`, `visionos`, `web_safari`/`mweb`, `android_vr`, ...) with a growing pause, rotating proxies if `YT_PROXY` has several (comma separated).
- **Search never depends on one service:** yt-dlp -> YouTube results page (no third-party API). `/v1/yt/search`, `/v1/yt/play`, `/v1/yt/video`, `/v1/yt/formats` and the `/api/...` routes all use it.
- **`/v1/media/info` always answers:** if yt-dlp is blocked it returns title, channel and thumbnail from YouTube oEmbed (`"partial": true`).
- **Hosted fallback that works from Render:** set `VDA_API_KEY` (one key, or up to 1,000,000 separated by commas: they are used round-robin and a key that is out of balance or invalid is skipped automatically; /v1/media/status shows how many are usable; [video-download-api.com](https://video-download-api.com/api/docs), about $0.0002 per MP3/MP4, test credit for new accounts). It has its own proxy pool, so it is not bot-checked.
- **Extra knobs:** `YT_PO_TOKEN` (manual PO token), `YT_POT_PROVIDER_URL` (a bgutil PO-token server), `COBALT_API_URL` / `COBALT_API_KEY` (your own [Cobalt](https://github.com/imputnet/cobalt) instance).
- **Rotating egress IPs (the actual cure for a ban):** the block follows the IP, so the downloader benches an IP that produced a 429/captcha and moves to the next one instead of retrying the same address. Two sources, both optional:
  - `YT_PROXY` — one or more proxies, comma/space separated: `http://user:pass@host:8000,socks5://host:1080`.
  - `YT_PROXY_URL` — a provider endpoint that hands out a fresh list (plain text one per line, a JSON array, or `{"proxies": [...]}`). It is refreshed every `YT_PROXY_REFRESH_MINUTES` (10) and is how rotating residential providers work. A broken provider never breaks downloads; the error is reported instead.
  - A proxy that answers 429 is benched for `YT_PROXY_COOLDOWN` seconds (300); every attempt in a chain uses a different IP. Credentials are never returned by any endpoint.
  - `GET /v1/media/proxy-test` probes each IP against YouTube and reports usable / 429-blocked / dead with latency, and `/v1/media/status` shows the pool (`proxy_pool`) plus per-IP benches. The console has it under **YouTube → Egress IPs**.
  - Honest caveat: free public proxy lists are slow, short-lived and often malicious (they see your traffic). A paid residential/mobile endpoint behind `YT_PROXY_URL` is the only version of this that works reliably.
- **When it is the IP and not the cookies:** if YouTube answers with `429` / the "unusual traffic" captcha page, cookies are irrelevant — the same page comes back with a fresh jar. `/v1/media/probe` names the verdict and the egress IP. That case needs `YT_PROXY` (residential or mobile) or a paid fallback; the downloader automatically parks once (`YT_429_BACKOFF`, default 6 s) and repeats the client chain, because these blocks come in short bursts (`YT_429_RETRY=0` turns that off). `/v1/media/diagnose` now always returns its per-client findings, even when every attempt fails (`timed_out: true` when it ran out of time), instead of a bare 5xx.
- **Cookies:** export them from a *private/incognito* window (open youtube.com/robots.txt, export, close the window) so YouTube does not rotate them; use a throwaway account. The real fix on Render is `YT_COOKIES` or a residential `YT_PROXY`, since Render's IP ranges are often bot-checked.

Only download content you own or have permission to use; downloading from these sites can breach their terms.


### Supadata and Vid Kraken (YouTube, 2026 upgrade)
Two hosted APIs sit behind the same `/v1/yt/*`, `/v1/media/*` and KnightBot-compatible routes, so existing clients get them for free. Both are optional; with no key set nothing changes and nothing paid is called.

| Service | Env var | What it does for Ladybug | Billing |
|---|---|---|---|
| [Supadata](https://docs.supadata.ai) | `SUPADATA_API_KEY` | Data only (no media files): video metadata, transcripts (YouTube captions, or AI speech-to-text for other platforms), search with filters, channel / playlist listings, batches. | credits per request |
| [Vid Kraken](https://vidkraken.com/docs) | `VIDKRAKEN_API_KEY` | Hosted YouTube downloader (MP4 360-1080p, audio, 320 kbps MP3, trimming, dubbed tracks) that handles bot checks, proxies and cookies itself. | delivered bandwidth (20 MB minimum per download); failures are free |

Both accept several keys, separated by commas / spaces / newlines (or `SUPADATA_KEYS_FILE` / `VIDKRAKEN_KEYS_FILE`, one per line). Keys are used round-robin; a key the service rejects is dropped until restart, and one that is rate limited or out of allowance is skipped for a while (`SUPADATA_RATE_COOLDOWN`, `SUPADATA_QUOTA_COOLDOWN`, `VIDKRAKEN_LIMIT_COOLDOWN`) and then tried again. `/v1/supadata/status` and `/v1/vidkraken/status` show pool health and the plan balances, never a key.

**Where they are used automatically**
- **Downloads** (`/v1/media/ytmp3`, `/ytmp4`, `/download`, `/v1/yt/play`, the KnightBot-compatible routes): backend order is now yt-dlp, Cobalt (if set), **Vid Kraken**, VDA, KnightBot. Vid Kraken runs only after our own yt-dlp fails or is on back-off, so a healthy host never spends bandwidth. The file lands in the normal cache, so size caps and TTL still apply.
- **Transcripts** (`/v1/yt/transcript`): yt-dlp captions first, **Supadata** if that fails (blocked IP, no track). `auto=false` is respected. The response carries `"source": "supadata"` when it was used.
- **Video details** (`/v1/yt/video`, `/v1/media/info`): when yt-dlp is bot-checked, Supadata supplies title, description, duration, channel, views, likes and tags instead of oEmbed's three fields (still flagged `partial`, with no format list). If both are unavailable, Vid Kraken's info endpoint fills in the duration.
- **Search** (`/v1/yt/search`, `ytsearch`): yt-dlp, the YouTube results page, then Supadata.
- **Channels and playlists** (`/v1/yt/channel`, `/v1/yt/playlist`): yt-dlp first; Supadata returns channel details and video IDs when it fails (flagged `partial`, no titles).

`/v1/media/status` lists both under `engines`, `backend_order`, `vidkraken` and `supadata`. The web console has new YouTube tools for each.

    GET /v1/supadata/search?query=lofi&sort_by=date&limit=5
    GET /v1/supadata/transcript?url=https://www.tiktok.com/@x/video/1&mode=generate
    GET /v1/vidkraken/link?url=https://youtu.be/dQw4w9WgXcQ&format=audio-mp3

### Free music downloads (no YouTube, no video sites)
`/v1/music/*` searches and downloads only openly licensed music from official public APIs, no scraping:
[Internet Archive](https://archive.org), [ccMixter](https://ccmixter.org), [Openverse](https://openverse.org) (Jamendo, Freesound, Wikimedia) and [Audius](https://audius.co) (only tracks whose artist picked a Creative Commons licence). Jamendo direct is enabled when you set `JAMENDO_CLIENT_ID` (free key from developer.jamendo.com).
Every result has `license`, `commercial_use` (false = NonCommercial or all rights reserved, null = unknown, check the page) and a ready `attribution` line. Keep that attribution when you reuse a track.

    GET /v1/music/search?q=ambient%20piano&commercial_only=true
    GET /v1/music/download?id=ccmixter:22364            -> JSON with file.download_url
    GET /v1/music/download?id=archive:ID&stream=true     -> the audio file itself

IDs look like `source:id`. Downloads are cached for `MEDIA_TTL_MINUTES` and capped at `MEDIA_MAX_MB`. Openverse can take 20-40 s on a first uncached query, so in `source=all` it may be reported under `errors` while the others still return.

### KnightBot-compatible YouTube endpoints (our own backup)
Ladybug answers the same routes and JSON shape as KnightBot, so a bot can use this service as its backup by changing only the base URL and key:
`/api/download/ytaudio?url=&format=128kbps`, `/api/download/ytmp4?url=&format=480p`, `/api/download/ytsearch?query=`, `/api/download?type=mp3|mp4&url=`, `/api/ytmp3?query=|url=`, `/api/ytmp4?query=|url=`.
Auth is your Ladybug key (`?apikey=` or `X-API-Key`). The returned `download` link is absolute and needs no key; it expires with the file (`MEDIA_TTL_MINUTES`). Search and downloads are self-hosted (yt-dlp, then optional Cobalt/VDA; `YT_BACKEND=ytdlp` is the default), so if YouTube blocks your host, set `YT_COOKIES` or `YT_PROXY`. Set `PUBLIC_URL` if the links show the wrong host.

### Ladybug's own tools (no KnightBot needed)
These run ourselves, so they keep working even if every third-party service is down:
`GET /v1/lyrics?query=` (any word order, or `title=&artist=`, `synced=true`; the song is identified first, then LRCLIB exact match and ranked search, lyrics.ovh backup; bad user-submitted titles/artists are cleaned up), `/v1/fun/joke`, `/v1/fun/meme`, `/v1/fun/roast`, `/v1/fun/insult`, `/v1/fun/compliment`, `/v1/fun/flirt` (add `name=`), PNG cards `/v1/cards/rank`, `/quote`, `/wanted`, `/jail`, `/ytcard` (all take `pic=` for a profile photo URL), the YouTube comment mock-up `/v1/fake/ytcomment`, and the YouTube helpers `/v1/yt/search`, `/v1/yt/play` (small by default: 128 kbps MP3, 360p MP4 — pass `kbps=` or `quality=` for more), `/v1/yt/video` (full metadata: channel, stats, chapters, thumbnails, every format) and `/v1/yt/formats` (just the audio/video formats and the best pick of each). Lines and cards are generated locally; lyrics, jokes and memes come from free keyless public APIs, so they need internet but no API key. YouTube search uses yt-dlp, then YouTube's results page; downloads use the self-hosted backend order above.

### Screenshot, background removal and tweet mock-ups (self-hosted)
`GET /v1/screenshot?url=` renders any public page with our own headless Chromium (Playwright) and returns a PNG. Options: `width=`, `height=`, `full_page=true`, `theme=dark`, `delay=`, `format=jpeg`, `quality=`. Sub-requests to private addresses are blocked, so it cannot be used to probe your internal network.

`GET /v1/image/removebg?url=` returns a transparent PNG cut out locally with a border flood-fill and a feathered matte. No model download, no API key, no per-image cost. It is excellent on flat or near-flat backgrounds (product shots, logos, scans, screenshots) and it will not magically segment hair or fur — for those, use a dedicated matting service.

`GET /v1/fake/tweet?name=&text=` draws an X/Twitter-style post as a PNG. Options: `username=`, `pic=`, `verified=true`, `likes=`, `retweets=`, `replies=`, `time=`, `theme=light|dim|dark`. For fun and design mock-ups only, not for passing off as real posts.

**Nothing in this service calls KnightBot any more.** The whole `knight_api` module is gone; `app/knight.py` survives only as an optional last-resort download backend that is disabled by default (`YT_BACKEND=ytdlp`). Not included on purpose: Spotify track ripping and NSFW tools.

### MongoDB (optional persistence)
Set `MONGODB_URI` (any MongoDB, e.g. a free Atlas cluster; allow Render's IPs, `0.0.0.0/0`) and optionally `MONGODB_DB` (default `ladybug_api`). Without it nothing changes; with it:
- **Quota survives redeploys.** Counts are saved every ~10 s in 1-minute buckets (API keys are stored as a hash) and restored at startup. The request path stays in memory and never waits on the database.
- **Rotate YouTube cookies without a redeploy.** Set `ADMIN_API_KEY` (different from `API_KEYS`), then `PUT /v1/admin/cookies` with `{"text": "<cookies.txt>"}` (Netscape, JSON export or base64). They go live immediately, survive restarts and win over the `YT_COOKIES` env var; `DELETE /v1/admin/cookies` goes back to the env var. `GET /v1/admin/storage` shows the connection state and where the cookies come from. Cookie values are never returned. Admin endpoints are off until `ADMIN_API_KEY` is set.
- **Lyrics cache.** Found lyrics are kept for 7 days (TTL index), so repeat lookups skip the upstream services.

If MongoDB is unreachable the API keeps working from memory and `/ready` reports `mongodb: false`.

### Developer & web utilities (pure Python, no external service)
`/v1/dev/*` are small, instant helpers built on the standard library, so they work offline and never rate-limit:
Base64/URL/HTML encode and decode, JSON format/validate, case conversion (camel, snake, kebab, constant, ...), text
statistics, line diff, regex tester, timestamp and epoch conversion, colour conversion (HEX/RGB/HSL with contrast
ratios), number-base conversion, JWT decoding (header/payload only, signature is not verified), plus generators for
lorem ipsum, passwords, random values, UUIDs and colours.

`/v1/web/*` are site diagnostics that use the same SSRF guard as the rest of the service: HTTP status with the full
redirect chain and timing, all response headers with a security-header score, a parsed robots.txt (sitemaps and rule
counts), and live TLS certificate details (issuer, validity, days left, SANs, TLS version and cipher).

    GET /v1/dev/color?hex=%23ff8800
    POST /v1/dev/case?style=camel      {"text": "hello big world"}
    GET /v1/web/ssl?host=github.com

## What works without any keys
Everything except text AI works out of the box. AI endpoints fall back automatically: text -> Pollinations (keyless, but only 1 request / 45 s per IP), images -> Pollinations Flux, speech -> Microsoft Edge neural voices (any voice name, e.g. `hu-HU-NoemiNeural`), moderation -> the text model.
Gemini walks a model list (`gemini-3.8-flash`, `3.1-flash-lite`, `flash-latest`, `3.5-flash`, `2.5-flash`), skipping models Google retired for new keys and backing off 5 minutes from busy ones; `GOOGLE_AI_API_KEY` works as an alias for `GEMINI_API_KEY`. For fast AI add a free `GROQ_API_KEY` (fastest) or `GEMINI_API_KEY`. If several keys are set they are tried in order (Groq, Gemini, OpenAI, Anthropic) and a failing provider falls through to the next. `AI_PROVIDER` forces the first choice.

## Performance and reliability
- **Speed:** shared HTTP pool with connect retries, async DNS (cached), bounded LRU caches (`app/cache.py`) instead of "clear everything when full", identical concurrent requests share one upstream call (page fetches, video info), gzip for JSON/text, O(1) per-request rate limiting, CPU work in threads, lxml parsing, and a self-ping so the free Render instance does not fall asleep (`SELF_PING=0` to disable).
- **Bounded resources:** downloads wait at most `MEDIA_QUEUE_WAIT` s (default 30) for a slot, then get `503` + `Retry-After` instead of hanging until the proxy times out. Chromium pages (`BROWSER_CONCURRENCY`, default 2) and image rendering (`CPU_CONCURRENCY`, default 2) are capped so a burst cannot OOM a 512 MB instance. Background removal runs on a downscaled mask, so a 12 MP photo takes about a second instead of minutes.
- **Safety:** `/v1/dev/regex` has a hard 2 s timeout (stdlib `re` can freeze the whole server on patterns like `(a|aa)+$`); `/v1/image/removebg` re-checks every redirect hop against private addresses; file writes are atomic; transient DNS failures are no longer cached as "no MX record".
- **Observability:** every response has `X-Request-ID` and `X-Process-Time` (ms); requests slower than `SLOW_REQUEST_SECONDS` (default 8) are logged; unhandled errors return JSON with the request id. `/health` is the cheap liveness probe, `/ready` checks storage and disk.
- **Tests:** `pip install -r requirements-dev.txt && pytest tests`. CI runs them on every push.

## Deploy on Render
1. Push this folder to a GitHub repo.
2. Render dashboard: New > Blueprint > pick the repo (it reads `render.yaml`).
3. Set one AI key: `GEMINI_API_KEY` or `GROQ_API_KEY` (both have free tiers), or `ANTHROPIC_API_KEY` / `OPENAI_API_KEY`. Image and speech endpoints need `OPENAI_API_KEY`. `API_KEYS` is auto-generated (Environment tab); comma-separate to add more.
4. Free plan disk is ephemeral: stored files vanish on redeploy/restart. For permanent storage, use a paid plan and add to the service:
   `disk: {name: files, mountPath: /var/data, sizeGB: 1}` and set `STORAGE_DIR=/var/data`.

## Local run
    pip install -r requirements.txt
    API_KEYS=test uvicorn app.main:app --reload

## Example
    curl -H "X-API-Key: KEY" -H "Content-Type: application/json" \
      -d '{"text":"Hello","target_language":"Hungarian"}' https://YOUR-SERVICE.onrender.com/v1/ai/translate

## Movies & TV API (`/v1/movies`)

Powered by RapidAPI "Streaming Availability". Set `MOVIES_API_KEY` (Render: Environment tab). Owner-only by default; set `MOVIES_PUBLIC=1` to allow every API key.

| Route | What it does |
| --- | --- |
| `GET /v1/movies/where?title=inception&country=us` | Where to watch: services grouped as subscription / rent / buy / free / addon |
| `GET /v1/movies/search?title=...&country=us&slim=true` | Title search |
| `GET /v1/movies/show/{tt1375666 \| movie/27205 \| tv/1396}?country=us` | One show (IMDb or TMDB id) |
| `GET /v1/movies/discover?country=us&genres=comedy&catalogs=netflix&order_by=rating` | Filter the whole catalogue, paged with `cursor` |
| `GET /v1/movies/top?country=us&service=netflix&show_type=movie` | Top 10 on a service |
| `GET /v1/movies/changes?country=us&service=netflix&change_type=new` | Newly added / leaving soon |
| `GET /v1/movies/genres`, `/countries`, `/countries/{cc}` | Reference data |

Results are cached (a day for catalogue data, an hour for top/new lists) because the free RapidAPI plan is about 1000 calls a month.

## ChatGPT-42 (`/v1/chatgpt42`) notes

Set `CHATGPT42_API_KEY`. Unknown model names now return 400 (they used to silently run gpt-4o); a failing route falls back to the next working one (`fallback=false` disables it); several comma-separated keys are rotated; a spent monthly RapidAPI quota is reported as such instead of a generic error.

## IMDb API (`/v1/imdb`)

Set `IMDB_API_KEY`. Owner-only. `GET /search?q=`, `GET /title/{tt}` (slim summary, `raw=true` for IMDb's full document), `GET /title/{tt}/{section}` (cast, full-cast, reviews, trivia, quotes, awards, box-office, similar, parents-guide, episodes?season=1 ... see `GET /sections`), `GET /name/{nm}` and `/name/{nm}/{section}`, `GET /charts/top250`, `/popular`, `/popular-people`, `/coming-soon`, `/news`. Answers are cached for a day (the plan is about 500 calls a month). The provider's own `/api/search` is broken (`PersistedQueryNotFound`), so search uses IMDb autocomplete.

## Ladybug AI (`/v1/ladybug-ai`)

Ladybug AI was created in Zimbabwe by Ntandomods, a 20 year old married young man. It is OpenAI-compatible, so any OpenAI client works with `base_url = <this API>/v1/ladybug-ai`, an owner API key and `model = "ladybug-ai"`. Owner-only, because every call spends the server's token balance. Set `REWIND_API_KEY` (or `LADYBUG_AI_API_KEY`) on the server.

| Route | What it does |
|---|---|
| `GET /info`, `GET /models` | Identity, creator, models and tools (Ladybug names only) |
| `POST /chat/completions` | OpenAI body in and out, `stream: true` supported |
| `POST /ask` | `{message, history?, system?, model?}` returns `{reply, model, usage}` |
| `POST /translate`, `/summarize`, `/code` | Ready-made tasks (`{text, to}`, `{text, style}`, `{task, language?, code?}`) |
| `POST /image` | Form `prompt` returns a PNG (`?format=json` for base64) |
| `POST /speech` | Form `text`, `voice` returns an MP3 (`?format=json` for base64) |
| `GET /catalog`, `GET /status` | Owner tools: the full upstream model list and the key state |

Models: `ladybug-ai` (default), `ladybug-ai-fast`, `ladybug-ai-pro`, `ladybug-ai-vision`, `ladybug-ai-code`, `ladybug-ai-image`, `ladybug-ai-voice`. Swap what is behind an alias with `LADYBUG_AI_MODEL_MAIN`, `_FAST`, `_PRO`, `_VISION`, `_CODE`, `_IMAGE` or `_VOICE`. Answers always say Ladybug AI, and generated files are served from this API, not from the upstream host.

## DeepSeek V3 (`/v1/deepseek`)

Set `DEEPSEEK_API_KEY`. Owner-only. `POST /chat` (form: prompt, system, temperature, max_tokens) and `POST /completions` (OpenAI body). The RapidAPI plan is only 1,000 tokens, so treat it as a backup model.

## Shazam (`/v1/shazam`)

Already built; only needs `SHAZAM_API_KEY` set on Render (now listed in `render.yaml`).

## Social downloader `lang`

`lang` accepts a code or a language name ("English", "en-US", "Persian"); it is normalised to the two-letter code the provider requires.

## Download All in One (`/v1/rapid/igdl/*`)

Gateway provider (owner-only), key `IGDL_API_KEY` (falls back to `RAPIDAPI_KEY`). Tools: `instagram-info` and `instagram-fetch` (post/reel/story download link), `instagram-user`, `youtube-info`, `youtube-search`, `youtube-download` (POST `url` + `format`, e.g. `mp3`). List them with `GET /v1/rapid`.

## Complete Study Bible (`/v1/studybible`)

Set `STUDYBIBLE_API_KEY`. Owner-only. `GET /passage?book=John&chapter=3&verse_start=16&verse_end=17`, `/search?q=...&exact=true`, `/strongs?numbers=G4931`, `/strongs/{G4931}/verses`, `/place/{id}`, `/daily`, `/books`. The provider ignores the translation segment and always answers with the KJV, so results say `translation: "KJV"`. The free plan is only 50 calls, so everything is cached for a week.

## Split deployment: Vercel (frontend) + Render (API)

The console, pricing page and brand assets in `static/` can be served from Vercel while the API keeps running on Render (it needs yt-dlp, ffmpeg and Playwright, which Vercel cannot run).

- `vercel.json` publishes `static/` as the site root and rewrites `/ui/*`, `/pricing` and `/pricing-admin` to the static files.
- Every other path (`/v1/*`, `/docs`, `/openapi.json`, `/health`, ...) is proxied to the Render service, so the browser only ever talks to one origin (no CORS or cookie problems, and the pricing admin login keeps working).
- Proxied requests time out after 120 s on Vercel. File downloads use the absolute `download_url` returned by the API (`RENDER_EXTERNAL_URL` / `PUBLIC_URL`), so large files go straight from Render and skip the proxy.
- If the Render service URL changes, update the destination in `vercel.json`.
- Render still serves the same UI at its own URL, so it works as a fallback.

## Split deployment: Cloudflare Pages (frontend) + Render (API)

Same idea as the Vercel setup, on Cloudflare's free plan. Live at https://ladybug-api.pages.dev.

1. Cloudflare dashboard: Workers & Pages > Create > Pages > connect this GitHub repo.
2. Build settings: **Build command** `bash scripts/build_pages.sh`, **Build output directory** `dist`.
3. Optional env var `API_ORIGIN` (Settings > Variables and Secrets): the Render base URL to proxy to. Defaults to `https://ladybug-api-3omo.onrender.com`, so set it if your Render service URL differs.

How it works:

- `scripts/build_pages.sh` copies `static/` into `dist/` (and again under `dist/ui/`, which the console links to) and adds `cloudflare/_routes.json` and `cloudflare/_redirects`.
- `cloudflare/_routes.json` lists the static paths (`/`, `/app.js`, `/style.css`, `/pricing`, `/pricing-admin`, `/ui/*`, `/brand/*`, ...). Those are served straight from Pages and never invoke the function. If you add a new static file, add its path to `exclude` too, otherwise it is proxied to Render and 404s.
- `functions/[[path]].js` is a Pages Function that proxies every other path (`/v1/*`, `/docs`, `/openapi.json`, `/health`, ...) to Render. It forwards the client IP as `X-Forwarded-For` and streams the response back, so large downloads are not buffered.
- The browser only talks to one origin, so there are no CORS or cookie problems and the pricing admin login keeps working.

Limits and gotchas:

- Each proxied request counts as one Pages Function invocation. The free plan allows 100,000 per day for the whole project, which is shared by all API keys. Static pages do not count.
- Per-key rate limiting on Render relies on `X-Forwarded-For`, so keep that header forwarded in the function.
- `HEAD /health` returns 405 (the route is GET only). Point uptime monitors at a GET check.
- Render still serves the same UI at its own URL, so it works as a fallback.

## Added RapidAPI providers (owner only)

- `GET/POST /v1/rapid/chatgpt26/<tool>` Chat GPT 26: `supported-models`, `chat`, `responses`, `chat-completion`. Env `CHATGPT26_API_KEY`.
- `GET/POST /v1/rapid/adultgpt/<tool>` Adult GPT (18+ companion chat). Env `ADULTGPT_API_KEY`. Never expose to the public.
- `GET/POST /v1/rapid/nsfw/<tool>` NSFW Detector (`detect-multi-class-from-url`, `detect-nudity-from-url`): image moderation by URL. Env `NSFW_API_KEY`.
- `GET/POST /v1/rapid/phototoanime/<tool>` PhotoToAnime (`cartoonize`, `cartoonize-pro`, `ghibli`): send `image_url`. Env `PHOTOTOANIME_API_KEY`.
- `GET /v1/rapid/ytcloud/<tool>` Cloud API Hub YouTube Downloader (`googlevideocom-download-links`, `video-audiostreams-muxer`, `video-metainfo` and single-field info tools; param `id` = video id). Env `YTCLOUD_API_KEY`.
- `GET /v1/rapid/funfacts/fun-fact` Fun Facts. Env `FUNFACTS_API_KEY`.
- **Ntandomods Quotes API** (`app/ntandomods.py`, any valid API key): `GET /v1/ntandomods/quotes/random|daily|{id}`, `GET /v1/ntandomods/quotes?q=&author=&page=&limit=`, `/authors`, `/stats`. 1,000 quotes bundled in `app/data/ntandomods_quotes.json`, no upstream.
- **Ntandomods Anime** (`app/ntandomods_anime.py`, any valid API key, SFW, no extra key): GIFs `GET /v1/ntandomods/gifs?action=hug&count=1&raw=`, `/gifs/random?group=`, `/gifs/actions`, `/gifs/search?q=`, `/gifs/pair?action=&from=&to=`. Zim Anime (Harare time, CAT): `/v1/ntandomods/zim/airing?days=&limit=`, `/zim/today`, `/zim/daily`, `/zim/moods`, `/zim/picks?mood=hype|chill|funny|emotional|romance|dark|classic|starter|sports`, `/zim/card?mood=` (anime + quote + GIF).
- **Ntandomods Watch** (`app/ntandomods_watch.py`, any valid API key, no extra key; TVmaze + Wikipedia): `GET /v1/ntandomods/watch/shows/search?q=`, `/shows/{id}`, `/shows/{id}/episodes?season=`, `/shows/{id}/cast`, `/live/tv?country=US&date=`, `/live/streaming?date=`, `/live/now?country=`, `/movies/search?q=`, `/movies/info?title=`.
- **DStv API** (`app/dstv.py`, any valid API key, no extra key): `GET /v1/dstv/channels?q=&category=&country=&streams=` (DStv free-to-air line-up: SABC 1-3, eTV, eExtra, local channels, SABC News, Newzroom Afrika, ZBC TV), `/channels/{number}`, `/zbc` (ZBC TV and ZBC News with ZBC's own player link), `/free?country=ZA&category=&q=&limit=&page=` (free live streams from the iptv-org database, any 2-letter country, refreshed every 6h), `/stream?channel=<id>`, `/categories?country=`, `/playlist.m3u?country=&category=` (for VLC, Kodi, IPTV apps). DStv pay channels are not streamed. ZBC has no open stream in the database, so `watch_url` points to ZBC's own player.
- **API test video** (`app/testvideo.py`, any valid API key): `GET /v1/test/video` returns a 4 second mp4 (`video/mp4`, seekable, 60 KB) when your call passes; `?format=json` or `GET /v1/test` returns a JSON receipt; `&download=true` forces a file download. A bad key still gets the normal 401. LadybugOS has an **API Test** app and a `test` terminal command that play it.
- **LadybugOS upgrades**: installable as an app (web manifest), unlock screen that checks your key, **API Status** app (pings every new endpoint with latency), deep links such as `/os#tv`, `/os#status`, `/os#api-test`, and a LadybugOS link in the console header.
- **LadybugOS** (`/os`, `static/os.html|css|js`): a desktop-style UI for the console. Draggable windows, taskbar with Harare clock, Start menu search (Ctrl+Space), desktop folders, and a terminal (`help`, `quote`, `gif hug`, `zim`, `show <name>`, `dstv`, `zbc`, `free ZW`, `get /v1/...`). Every app window is a live console tool, so new tools show up automatically.
  - LadybugOS v2 apps (`static/os-apps.js`): Quotes, GIF Studio, Anime Today (Harare), TV Guide (DStv free channels + in-browser HLS player, free live channels by country, what is on air now), Movies and Shows search, Notes (saved in the browser), Calculator, wallpapers (incl. a Zimbabwe flag one), a desktop widget (Harare clock + quote of the day), right-click desktop menu, window snapping (drag to the left/right edge or top), Alt+W closes the focused window.
- `POST /v1/bgremove/<remove|mask|color|gradient|blur|shadow|generate>` AI Background Remover (`app/bgremove.py`): send a `file` upload or an image `url`, get a PNG. Env `BGREMOVER_API_KEY`.

All three fall back to `RAPIDAPI_KEY` when their own variable is empty.
