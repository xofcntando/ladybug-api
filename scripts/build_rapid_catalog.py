"""Build static/rapid_catalog.json from the providers' MCP `tools/list` dumps.

    python scripts/build_rapid_catalog.py /path/to/dir-with-tools_<host>.json

The catalog drives the generic RapidAPI routes (app/rapid.py) and the console tools
(static/app.js loads it at start-up). It never contains a key.
"""
import json
import re
import sys
from pathlib import Path

PROVIDERS = [
    ("openai", "open-ai21.p.rapidapi.com", "OpenAI", "OPENAI21_API_KEY", "ChatGPT, Claude, Llama, summaries, Q&A, images, speech and background removal"),
    ("flux", "ai-text-to-image-generator-flux-free-api.p.rapidapi.com", "Flux images", "FLUX_API_KEY", "Text to image (Flux, Ghibli and quick styles)"),
    ("gsearch", "google-search74.p.rapidapi.com", "Google Search", "GSEARCH_API_KEY", "Google results as JSON with related keywords"),
    ("spotifydl", "spotify-downloader9.p.rapidapi.com", "Spotify Downloader", "SPOTIFYDL_API_KEY", "Search, metadata and song/album downloads"),
    ("spotify", "spotify-scraper.p.rapidapi.com", "Spotify Scraper", "SPOTIFY_API_KEY", "Artists, albums, playlists, podcasts, charts and lyrics"),
    ("social", "social-media-video-downloader.p.rapidapi.com", "Social downloader", "SOCIALDL_API_KEY", "YouTube, TikTok, Instagram, Facebook, Pinterest and X posts and download links"),
    ("tiktok", "tiktok-video-no-watermark2.p.rapidapi.com", "TikTok", "TIKTOK_API_KEY", "No-watermark video, users, music, challenges, feeds and ads"),
    ("websearch", "real-time-web-search.p.rapidapi.com", "Real-Time Web Search", "WEBSEARCH_API_KEY", "Google search, AI Mode, People Also Ask and bulk light search as JSON"),
    ("simplegpt", "simple-gpt1.p.rapidapi.com", "Simple GPT", "SIMPLEGPT_API_KEY", "OpenAI-style chat, embeddings, moderation and speech"),
    ("swiftai", "swift-ai.p.rapidapi.com", "Swift AI", "SWIFTAI_API_KEY", "GPT, Claude and Gemini through chat, responses, messages and generateContent"),
    ("copilot", "copilot5.p.rapidapi.com", "Copilot", "COPILOT_API_KEY", "Microsoft Copilot chat with web access and continuing conversations"),
    ("chatgpt26", "chat-gpt26.p.rapidapi.com", "Chat GPT 26", "CHATGPT26_API_KEY", "OpenAI-style chat, responses and model list (GPT-6 family)"),
    ("adultgpt", "adult-gpt.p.rapidapi.com", "Adult GPT (18+)", "ADULTGPT_API_KEY", "Adults-only companion chat. Owner-only, 18+ audiences only"),
    ("nsfw", "nsfw-detector5.p.rapidapi.com", "NSFW Detector", "NSFW_API_KEY", "Check an image URL for nudity, explicit or harmful content (moderation)"),
    ("phototoanime", "phototoanime1.p.rapidapi.com", "Photo to Anime", "PHOTOTOANIME_API_KEY", "Turn a portrait into anime, cartoon or Studio Ghibli style"),
    ("ytcloud", "cloud-api-hub-youtube-downloader.p.rapidapi.com", "YouTube Downloader (Cloud API Hub)", "YTCLOUD_API_KEY", "YouTube download links, muxed audio/video, and video metadata"),
    ("funfacts", "fun-facts1.p.rapidapi.com", "Fun Facts", "FUNFACTS_API_KEY", "Random fun facts"),
    ("openaitts", "open-ai-text-to-speech1.p.rapidapi.com", "OpenAI Text to Speech", "OPENAITTS_API_KEY", "Text to speech with OpenAI voices"),
]
# The MCP listing names some inputs `x-<name>`. Upstream they are plain body fields, except Swift AI's
# model, which the service reads from a `variation` request header (verified against the live API).
HEADER_PARAMS = {("swiftai", "x-model"): "variation"}
SKIP = {("openai", "GET_IMG_URL")}  # needs a file upload the generic route does not do


def pretty(name: str) -> str:
    n = re.sub(r"_?Price[\d\-_]*", "", name)
    n = re.sub(r"\s+", " ", re.sub(r"[_\-]+", " ", n)).strip()
    return n[:1].upper() + n[1:] if n else name


def build(src: Path) -> dict:
    out = {}
    for pid, host, group, env, blurb in PROVIDERS:
        f = src / f"tools_{host}.json"
        if not f.exists():  # only rebuild providers whose dump is present; the rest are merged in below
            continue
        tools = json.loads(f.read_text())["result"]["tools"]
        items, seen = [], set()
        for t in tools:
            if (pid, t["name"]) in SKIP:
                continue
            pr = t["inputSchema"].get("properties", {})
            req = set(t["inputSchema"].get("required") or [])
            params = []
            for k, v in pr.items():
                if k.startswith("_") or v.get("in") == "header" or k.lower() == "content-type":
                    continue
                hname = HEADER_PARAMS.get((pid, k))
                if k.startswith("x-"):
                    k = k[2:]
                typ = v.get("type") or "string"
                kind = "json" if typ in ("array", "object") else {"number": "number", "boolean": "boolean"}.get(typ, "text")
                p = {"k": k, "type": kind, "in": "query" if v.get("in") == "query" else "body", "required": k in req or "x-" + k in req}
                if hname:
                    p["in"], p["header"] = "header", hname
                d, ex = v.get("default"), v.get("example")
                if isinstance(d, (str, int, float, bool)) and d != "":
                    p["default"] = d
                if ex is not None and ex != "":
                    p["example"] = json.dumps(ex) if isinstance(ex, (list, dict)) else str(ex)
                params.append(p)
            tid = re.sub(r"[^a-z0-9]+", "-", re.sub(r"_?Price[\d\-_]*", "", t["name"]).lower()).strip("-")
            while tid in seen:
                tid += "-2"
            seen.add(tid)
            items.append({"id": tid, "name": pretty(t["name"]), "desc": (t.get("description") or "").strip()[:200],
                          "method": (pr.get("_method", {}).get("default") or "GET").upper(),
                          "path": pr["_endpoint"]["default"], "params": params})
        out[pid] = {"host": host, "group": group, "env": env, "blurb": blurb, "tools": items}
    return out


if __name__ == "__main__":
    src = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp")
    cat = build(src)
    dest = Path(__file__).resolve().parent.parent / "static" / "rapid_catalog.json"
    old = json.loads(dest.read_text()) if dest.exists() else {}
    cat = {**old, **cat}
    dest.write_text(json.dumps(cat, indent=1, ensure_ascii=False) + "\n")
    print({k: len(v["tools"]) for k, v in cat.items()}, "->", dest)
