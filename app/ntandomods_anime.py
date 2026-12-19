"""Ntandomods Anime APIs: Anime GIFs and Zim Anime (Zimbabwe time, CAT = UTC+2). SFW only, no extra key.
Built on the existing anime module (AniList for data, nekos.best / waifu.pics for GIFs).

Anime GIFs
    GET /v1/ntandomods/gifs?action=hug&count=1&raw=false   reaction GIF(s), count up to 10
    GET /v1/ntandomods/gifs/random                         a GIF of a random action
    GET /v1/ntandomods/gifs/actions                        every action, grouped (affection, mood, action)
    GET /v1/ntandomods/gifs/search?q=sl                    find actions by name
    GET /v1/ntandomods/gifs/pair?action=hug&from=A&to=B    caption ("A hugs B") plus the GIF

Zim Anime
    GET /v1/ntandomods/zim/airing?days=7&limit=20          upcoming episodes with Harare air times
    GET /v1/ntandomods/zim/today                           episodes airing today in Harare
    GET /v1/ntandomods/zim/daily                           the anime of the day (same for everyone, resets 00:00 Harare)
    GET /v1/ntandomods/zim/moods                           mood list
    GET /v1/ntandomods/zim/picks?mood=hype                 hand picked anime for a mood
    GET /v1/ntandomods/zim/card?mood=chill                 anime pick + quote + GIF in one response
"""
import asyncio
import json
import random
import time
from datetime import datetime, timedelta, timezone

import httpx
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import Response

from . import anime
from .anime import MEDIA, REACTIONS, WAIFUPICS_REACT, _first, _maybe_raw, _media, anilist
from .http import client
from .ntandomods import QUOTES

router = APIRouter(prefix="/v1/ntandomods", tags=["ntandomods-anime"])

HARARE = timezone(timedelta(hours=2), "CAT")  # Zimbabwe has no daylight saving, so a fixed offset is exact

# ------------------------------------------------------------------ GIFs --
GIF_GROUPS = {
    "affection": ["blush", "cuddle", "feed", "handhold", "handshake", "highfive", "hug", "kiss", "pat", "peck", "tickle", "wave", "wink"],
    "mood": ["bored", "cry", "happy", "laugh", "lurk", "nod", "nope", "pout", "shrug", "sleep", "smile", "smug", "stare", "think", "thumbsup", "yawn", "nom"],
    "action": ["baka", "bite", "facepalm", "kick", "poke", "punch", "shoot", "slap", "yeet", "dance"],
}
# present participle style captions for /gifs/pair
CAPTION = {
    "hug": "hugs", "pat": "pats", "kiss": "kisses", "slap": "slaps", "bite": "bites", "cuddle": "cuddles", "poke": "pokes",
    "punch": "punches", "kick": "kicks", "tickle": "tickles", "feed": "feeds", "wave": "waves at", "wink": "winks at",
    "highfive": "high-fives", "handhold": "holds hands with", "handshake": "shakes hands with", "peck": "pecks",
    "shoot": "shoots", "yeet": "yeets", "baka": "calls baka to", "stare": "stares at", "nod": "nods at", "smile": "smiles at",
    "laugh": "laughs with", "dance": "dances with", "blush": "blushes at", "facepalm": "facepalms at", "nom": "noms",
    "lurk": "lurks near", "pout": "pouts at", "smug": "smirks at", "think": "thinks about", "thumbsup": "gives a thumbs up to",
    "nope": "says nope to", "cry": "cries with", "bored": "is bored with", "sleep": "sleeps near", "yawn": "yawns at", "shrug": "shrugs at",
    "happy": "is happy with",
}
_ACTIONS = sorted({a for g in GIF_GROUPS.values() for a in g})
assert set(_ACTIONS) <= set(REACTIONS), set(_ACTIONS) - set(REACTIONS)


def _check(action: str) -> str:
    action = action.strip().lower()
    if action not in _ACTIONS:
        raise HTTPException(400, "Unknown action. Use one of: " + ", ".join(_ACTIONS))
    return action


async def _nekos_many(action: str, n: int) -> list[dict]:
    r = await client().get(f"https://nekos.best/api/v2/{action}", params={"amount": n}, headers=anime.UA, timeout=10)
    if r.status_code != 200:
        raise HTTPException(502, f"nekos.best {r.status_code}")
    return [{"url": x["url"], "anime": x.get("anime_name"), "provider": "nekos.best"} for x in r.json()["results"]]


async def _gifs(action: str, n: int) -> list[dict]:
    try:
        return await _nekos_many(action, n)
    except (HTTPException, httpx.HTTPError, KeyError, ValueError):
        pass
    if action not in WAIFUPICS_REACT:
        raise HTTPException(502, "GIF providers are unavailable right now, try again shortly")
    # fallback gives one GIF per call; ask a few times and de-duplicate
    got: dict[str, dict] = {}
    for _ in range(n * 2):
        if len(got) >= n:
            break
        try:
            x = await _first((anime._waifupics, action))
            got[x["url"]] = {"url": x["url"], "anime": None, "provider": x["provider"]}
        except HTTPException:
            break
    if not got:
        raise HTTPException(502, "GIF providers are unavailable right now, try again shortly")
    return list(got.values())


@router.get("/gifs/actions")
async def gif_actions() -> dict:
    return {"total": len(_ACTIONS), "groups": GIF_GROUPS}


@router.get("/gifs/search")
async def gif_search(q: str = Query(min_length=1, max_length=20)) -> dict:
    s = q.strip().lower()
    hits = [a for a in _ACTIONS if s in a]
    return {"query": q, "count": len(hits), "actions": hits}


@router.get("/gifs/random")
async def gif_random(group: str | None = Query(None, pattern="^(affection|mood|action)$"), raw: bool = False):
    pool = GIF_GROUPS[group] if group else _ACTIONS
    action = random.choice(pool)
    g = (await _gifs(action, 1))[0]
    return await _maybe_raw({"action": action, **g}, raw)


@router.get("/gifs/pair")
async def gif_pair(action: str = "hug", from_: str = Query("Someone", alias="from", max_length=40),
                   to: str = Query("everyone", max_length=40)) -> dict:
    action = _check(action)
    g = (await _gifs(action, 1))[0]
    return {"action": action, "text": f"{from_.strip()} {CAPTION.get(action, action + 's')} {to.strip()}", **g}


@router.get("/gifs")
async def gifs(action: str = Query("hug", max_length=12), count: int = Query(1, ge=1, le=10), raw: bool = False):
    """Reaction GIFs. raw=true returns the first GIF file itself."""
    action = _check(action)
    items = await _gifs(action, 1 if raw else count)
    if raw:
        return await _maybe_raw({"action": action, **items[0]}, True)
    return {"action": action, "count": len(items), "gifs": items}


# -------------------------------------------------------------- Zim Anime --
MOODS: dict[str, dict] = {
    "hype": {"about": "Fights, power-ups and big moments", "titles": ["Naruto Shippuden", "Dragon Ball Z", "Jujutsu Kaisen", "Demon Slayer: Kimetsu no Yaiba", "My Hero Academia", "Bleach", "One Punch Man", "Attack on Titan"]},
    "chill": {"about": "Easy, cosy, low-stress watching", "titles": ["Mushishi", "Hyouka", "Barakamon", "Yuru Camp", "Non Non Biyori", "Spice and Wolf", "Flying Witch", "Aria the Animation"]},
    "funny": {"about": "Comedy that lands", "titles": ["Gintama", "Kaguya-sama: Love is War", "Konosuba", "Saiki Kusuo no Psi-nan", "Grand Blue", "Nichijou", "Daily Lives of High School Boys", "Spy x Family"]},
    "emotional": {"about": "Bring tissues", "titles": ["Your Lie in April", "Clannad After Story", "Anohana: The Flower We Saw That Day", "Violet Evergarden", "Your Name.", "A Silent Voice", "Fruits Basket", "Frieren: Beyond Journey's End"]},
    "romance": {"about": "Love stories", "titles": ["Toradora!", "Horimiya", "Your Name.", "Kaguya-sama: Love is War", "Fruits Basket", "Ao Haru Ride", "Lovely Complex", "My Love Story!!"]},
    "dark": {"about": "Mind games and heavy stories", "titles": ["Death Note", "Monster", "Code Geass: Lelouch of the Rebellion", "Parasyte: The Maxim", "Psycho-Pass", "Tokyo Ghoul", "Berserk", "Chainsaw Man"]},
    "classic": {"about": "The ones everyone should have seen", "titles": ["Fullmetal Alchemist: Brotherhood", "Cowboy Bebop", "Hunter x Hunter (2011)", "One Piece", "Steins;Gate", "Neon Genesis Evangelion", "Naruto", "Death Note"]},
    "starter": {"about": "Best first anime for newcomers", "titles": ["Death Note", "Fullmetal Alchemist: Brotherhood", "Demon Slayer: Kimetsu no Yaiba", "Spy x Family", "My Hero Academia", "Haikyuu!!", "One Punch Man", "Your Name."]},
    "sports": {"about": "Competition and teamwork", "titles": ["Haikyuu!!", "Kuroko's Basketball", "Slam Dunk", "Hajime no Ippo", "Blue Lock", "Yowamushi Pedal", "Free!", "Ahiru no Sora"]},
}


async def _resolve(titles: list[str]) -> list[dict]:
    """One AniList request for the whole list: an aliased Media(search:) per title."""
    parts = [f"a{i}: Media(search:{json.dumps(t)},type:ANIME,isAdult:false,sort:SEARCH_MATCH){{{MEDIA}}}" for i, t in enumerate(titles)]
    d = await anilist("query{" + " ".join(parts) + "}", {}, ttl=86400)
    out = []
    for i in range(len(titles)):
        m = d.get(f"a{i}")
        if m:
            out.append(_media(m))
    return out


def _mood(mood: str) -> str:
    mood = mood.strip().lower()
    if mood not in MOODS:
        raise HTTPException(400, "Unknown mood. Use one of: " + ", ".join(MOODS))
    return mood


@router.get("/zim/moods")
async def zim_moods() -> dict:
    return {"moods": [{"mood": k, "about": v["about"], "titles": len(v["titles"])} for k, v in MOODS.items()]}


@router.get("/zim/picks")
async def zim_picks(mood: str = "hype", limit: int = Query(8, ge=1, le=8), shuffle: bool = False) -> dict:
    mood = _mood(mood)
    titles = list(MOODS[mood]["titles"])
    if shuffle:
        random.shuffle(titles)
    res = await _resolve(titles[:limit])
    return {"mood": mood, "about": MOODS[mood]["about"], "count": len(res), "results": res}


def _local(ts: int) -> dict:
    dt = datetime.fromtimestamp(ts, HARARE)
    return {"harare_time": dt.strftime("%a %d %b %Y, %H:%M CAT"), "harare_iso": dt.isoformat(), "utc_iso": datetime.fromtimestamp(ts, timezone.utc).isoformat()}


async def _schedule(start: int, end: int, limit: int) -> list[dict]:
    now = int(time.time())
    d = await anilist("query($a:Int,$b:Int,$n:Int){Page(perPage:$n){airingSchedules(airingAt_greater:$a,airingAt_lesser:$b,sort:TIME){episode airingAt media{id title{romaji english} coverImage{large} siteUrl isAdult averageScore}}}}",
                      {"a": start, "b": end, "n": min(limit * 2, 50)}, ttl=300)
    out = []
    for s in d["Page"]["airingSchedules"]:
        m = s["media"]
        if m.get("isAdult"):
            continue
        out.append({"anime_id": m["id"], "title": m["title"].get("english") or m["title"].get("romaji"), "episode": s["episode"],
                    **_local(s["airingAt"]), "aired": s["airingAt"] <= now, "in_seconds": s["airingAt"] - now,
                    "score": m.get("averageScore"), "cover": m["coverImage"]["large"], "url": m["siteUrl"]})
        if len(out) >= limit:
            break
    return out


@router.get("/zim/airing")
async def zim_airing(days: int = Query(7, ge=1, le=14), limit: int = Query(20, ge=1, le=50)) -> dict:
    now = int(time.time())
    res = await _schedule(now, now + days * 86400, limit)
    return {"timezone": "Africa/Harare (CAT, UTC+2)", "count": len(res), "results": res}


@router.get("/zim/today")
async def zim_today(limit: int = Query(25, ge=1, le=50)) -> dict:
    now = datetime.now(HARARE)
    start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    res = await _schedule(int(start.timestamp()) - 1, int((start + timedelta(days=1)).timestamp()), limit)
    return {"date": start.date().isoformat(), "timezone": "Africa/Harare (CAT, UTC+2)", "count": len(res), "results": res}


async def _daily_pick(day) -> dict:
    page = day.toordinal() % 500 + 1  # top 500 by popularity, rotating once a day
    d = await anilist(f"query($p:Int,$x:[String]){{Page(page:$p,perPage:1){{media(type:ANIME,sort:POPULARITY_DESC,isAdult:false,genre_not_in:$x){{{MEDIA}}}}}}}",
                      {"p": page, "x": ["Ecchi"]}, ttl=86400)
    media = d["Page"]["media"]
    if not media:
        raise HTTPException(502, "AniList returned nothing for today's pick")
    return _media(media[0])


@router.get("/zim/daily")
async def zim_daily() -> dict:
    day = datetime.now(HARARE).date()
    return {"date": day.isoformat(), "timezone": "Africa/Harare (CAT, UTC+2)", **await _daily_pick(day)}


@router.get("/zim/card")
async def zim_card(mood: str = "chill") -> dict:
    """An anime pick for the mood, a quote from the Ntandomods collection and a matching reaction GIF."""
    mood = _mood(mood)
    gif_action = {"hype": "punch", "chill": "sleep", "funny": "laugh", "emotional": "cry", "romance": "hug", "dark": "stare",
                  "classic": "thumbsup", "starter": "wave", "sports": "highfive"}[mood]
    title = random.choice(MOODS[mood]["titles"])
    picked, gifs_ = await asyncio.gather(_resolve([title]), _gifs(gif_action, 1), return_exceptions=True)
    return {
        "mood": mood,
        "anime": picked[0] if isinstance(picked, list) and picked else None,
        "quote": random.choice(QUOTES),
        "gif": gifs_[0] if isinstance(gifs_, list) else None,
    }
