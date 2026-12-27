"""RoboMatic.AI (RapidAPI `robomatic-ai.p.rapidapi.com`): a rule/knowledge based chatbot platform.

    POST /api  form: in, op, cbot, SessionID, cbid, key, ChatSource, duration   -> {"out": "...", "who": "Chatbot", ...}

`cbid` is the chatbot id and `key` its 30 character chatbot key (not the RapidAPI key). The shared demo bot
(id 1) is the default; set `ROBOMATIC_CBID` / `ROBOMATIC_BOT_KEY` for your own bot (robomatic.ai > Manage
Chatbots). The same `SessionID` continues a conversation. Key: `ROBOMATIC_API_KEY` (falls back to `RAPIDAPI_KEY`).
"""
import os
import re
import uuid

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from .rapidhub import Hub

HUB = Hub("RoboMatic", "ROBOMATIC", "robomatic-ai.p.rapidapi.com")
POOL = HUB.pool
DEMO_KEY = "RHMN5hnQ4wTYZBGCF3dfxzypt68rVP"  # public demo chatbot key from the provider's RapidAPI page, not a secret
DEFAULT_CBID = os.getenv("ROBOMATIC_CBID", "1").strip() or "1"
DEFAULT_BOT_KEY = os.getenv("ROBOMATIC_BOT_KEY", "").strip() or DEMO_KEY
OPS = {"in": "Send input and get the reply", "censorin": "Send input without the bot saving it"}

router = APIRouter(prefix="/v1/robomatic", tags=["robomatic"])


class ChatReq(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000, description="What the user says")
    session_id: str | None = Field(None, max_length=64, description="Reuse it to continue a conversation")
    op: str = Field("in", description="`in` (default) or `censorin` (input is not saved)")
    timezone: str | None = Field(None, max_length=64, description="e.g. Africa/Harare")
    chatbot_id: str | None = Field(None, max_length=12, description="Your RoboMatic chatbot id (default: shared demo bot)")
    bot_key: str | None = Field(None, max_length=64, description="Your chatbot's 30 character key")


def clean_session(s: str | None) -> str:
    s = re.sub(r"[^A-Za-z0-9_-]", "", (s or "").strip())[:64]
    return s or "lb-" + uuid.uuid4().hex[:12]


def build_form(req: ChatReq, session: str) -> dict:
    op = (req.op or "in").strip().lower()
    if op not in OPS:
        raise HTTPException(400, f"`op` must be one of: {', '.join(OPS)}")
    cbid = (req.chatbot_id or DEFAULT_CBID).strip()
    if not cbid.isdigit():
        raise HTTPException(400, "`chatbot_id` must be a number")
    msg = req.message.strip()
    if not msg:
        raise HTTPException(400, "`message` is empty")
    form = {"in": msg, "op": op, "cbot": "1", "SessionID": session, "cbid": cbid,
            "key": (req.bot_key or DEFAULT_BOT_KEY).strip(), "ChatSource": "LadybugAPI", "duration": "1"}
    if req.timezone:
        form["timezone"] = req.timezone.strip()
    return form


async def chat(req: ChatReq) -> dict:
    session = clean_session(req.session_id)
    data = await HUB.call("POST", "/api", data=build_form(req, session))
    if not isinstance(data, dict):
        raise HTTPException(502, "RoboMatic sent an unexpected answer")
    out = data.get("out")
    return {"text": out if isinstance(out, str) else "", "who": data.get("who"), "session_id": session,
            "html": data.get("html") or None, "script": data.get("script") or None,
            "duration": data.get("request_duration") or data.get("duration"), "raw": data}


@router.get("/status")
async def status():
    """Is RoboMatic configured? Never reveals a key."""
    return HUB.status(chatbot_id=DEFAULT_CBID, own_bot=DEFAULT_BOT_KEY != DEMO_KEY, ops=OPS)


@router.post("/chat")
async def chat_post(req: ChatReq) -> dict:
    """Talk to a RoboMatic chatbot. Send the returned `session_id` back to keep the conversation going."""
    return await chat(req)


@router.get("/chat")
async def chat_get(message: str = Query(..., min_length=1, max_length=2000), session_id: str | None = Query(None),
                   timezone: str | None = Query(None), chatbot_id: str | None = Query(None)) -> dict:
    """Same as the POST, for quick links and the console."""
    return await chat(ChatReq(message=message, session_id=session_id, timezone=timezone, chatbot_id=chatbot_id))
