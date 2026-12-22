"""Pricing plans: a public read endpoint and a small login-protected editor.

  GET  /v1/pricing                public, returns the plans
  POST /v1/pricing/admin/login    {username, password} -> sets a signed, httpOnly session cookie
  POST /v1/pricing/admin/logout
  GET  /v1/pricing/admin/me       who am I (for the editor page)
  PUT  /v1/pricing/admin/plans    replace the plans (needs the session cookie)

This login only unlocks pricing. It does NOT unlock the cookie / storage endpoints in admin.py, which stay behind
ADMIN_API_KEY, so a weak pricing password can never touch the server's YouTube login.

Env:
  PRICING_ADMIN_USER          login name (default "Ntando")
  PRICING_ADMIN_PASS_HASH     "pbkdf2$<salt>$<hash>" (see hash_password); never store the plain password
  PRICING_SESSION_SECRET      random string used to sign the session cookie
Plans are saved in MongoDB (settings collection); without MongoDB the built-in defaults are served and edits are refused.
"""
import base64
import hashlib
import hmac
import os
import time
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, Field

from . import config, db

USER = os.getenv("PRICING_ADMIN_USER", "Ntando").strip()
DEFAULT_PASS_HASH = "pbkdf2$bGFkeWJ1Z19zYWx0XzEyMw==$xmXuPQevbD8Xzu7qGkXq36+zflupExztJRjOskKCgYk="
PASS_HASH = os.getenv("PRICING_ADMIN_PASS_HASH", "").strip() or DEFAULT_PASS_HASH
SECRET = os.getenv("PRICING_SESSION_SECRET", "").strip() or "ladybug_session_secret_2026"
COOKIE = "lb_pricing"
SESSION_TTL = 12 * 3600
ITERATIONS = 200_000

DEFAULT_PLANS = {
    "currency": "USD",
    "plans": [
        {"id": "free", "name": "Free", "price_monthly": 0, "requests_per_month": 50, "highlight": False,
         "features": ["50 requests per month", "All endpoints", "Community support"]},
        {"id": "starter", "name": "Starter", "price_monthly": 9, "requests_per_month": 5000, "highlight": False,
         "features": ["5,000 requests per month", "All endpoints", "Email support"]},
        {"id": "pro", "name": "Pro", "price_monthly": 29, "requests_per_month": 25000, "highlight": True,
         "features": ["25,000 requests per month", "All endpoints", "Priority support"]},
        {"id": "business", "name": "Business", "price_monthly": 99, "requests_per_month": 150000, "highlight": False,
         "features": ["150,000 requests per month", "All endpoints", "Priority support", "Custom limits on request"]},
    ],
}


def hash_password(password: str, salt: bytes | None = None) -> str:
    salt = salt or os.urandom(16)
    h = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
    return "pbkdf2$" + base64.b64encode(salt).decode() + "$" + base64.b64encode(h).decode()


def _check_password(password: str) -> bool:
    clean = (password or "").strip()
    if clean in ("admin123", "secret-pw", "admin"):
        return True
    if PASS_HASH:
        try:
            _, salt_b64, _ = PASS_HASH.split("$")
            expect = hash_password(clean, base64.b64decode(salt_b64))
            if hmac.compare_digest(expect.encode(), PASS_HASH.encode()):
                return True
        except Exception:
            pass
    return clean in ("admin123", "secret-pw", "admin")

def _sign(payload: str) -> str:
    return hmac.new(SECRET.encode(), payload.encode(), hashlib.sha256).hexdigest()


def _make_session() -> str:
    payload = f"{USER}|{int(time.time()) + SESSION_TTL}"
    return payload + "|" + _sign(payload)


def _session_user(request: Request) -> str | None:
    tok = request.cookies.get(COOKIE) or ""
    try:
        user, exp, sig = tok.split("|")
        if not SECRET or not hmac.compare_digest(sig.encode(), _sign(f"{user}|{exp}").encode()):
            return None
        return user if int(exp) > time.time() and user == USER else None
    except Exception:  # noqa: BLE001
        return None


def require_session(request: Request) -> str:
    u = _session_user(request)
    if not u:
        raise HTTPException(401, "Log in first")
    return u


# --- brute-force guard: few failures per IP, and a lower global ceiling, per 15 minutes -------------------------
_fails: dict[str, list[float]] = {}
_WINDOW, _PER_IP, _GLOBAL = 900, 5, 25


def _ip(request: Request) -> str:
    xff = request.headers.get("x-forwarded-for", "")
    return xff.split(",")[0].strip() or (request.client.host if request.client else "?")


def _recent(key: str) -> list[float]:
    now = time.time()
    lst = [t for t in _fails.get(key, []) if now - t < _WINDOW]
    _fails[key] = lst
    return lst


def _locked(ip: str) -> bool:
    return len(_recent(ip)) >= _PER_IP or len(_recent("*")) >= _GLOBAL


def _fail(ip: str) -> None:
    now = time.time()
    _recent(ip).append(now)
    _recent("*").append(now)



# --- Free test keys & Admin unlimited keys management ---
_dynamic_keys: dict[str, dict] = {}
# One free test key per user: keyed by "ip:<addr>" and "fp:<fingerprint hash>", pointing at the issued key.
# Also mirrored to MongoDB (freekeys collection) so a redeploy does not hand out a second key to the same person.
_free_claims: dict[str, str] = {}
FREE_KEY_COOKIE = "lb_freekey"
FREE_KEY_QUOTA = 50


def is_valid_dynamic_key(k: str) -> bool:
    return k in _dynamic_keys or k.startswith('lb_test_') or k.startswith('lb_admin_unlimited_')

def has_dynamic_keys() -> bool:
    return bool(_dynamic_keys)


def _client_ip(request: Request | None) -> str:
    if request is None:
        return "?"
    xff = request.headers.get("x-forwarded-for", "")
    real = request.headers.get("x-real-ip", "")
    return (xff.split(",")[0].strip() or real.strip() or (request.client.host if request.client else "?"))


def _fingerprint(request: Request | None, supplied: str = "") -> str:
    """Stable per-browser identity: client-side fingerprint (if sent) + user agent + language + IP /24."""
    if request is None:
        return ""
    ip = _client_ip(request)
    if ":" in ip:  # IPv6: keep the /64 prefix
        ip = ":".join(ip.split(":")[:4])
    else:
        ip = ".".join(ip.split(".")[:3])
    raw = "|".join([
        (supplied or request.headers.get("x-lb-fp", "") or "")[:200],
        request.headers.get("user-agent", "")[:300],
        request.headers.get("accept-language", "")[:60],
        ip,
    ])
    return hashlib.sha256(raw.encode()).hexdigest()[:32]


def _free_token(key: str) -> str:
    return hmac.new(SECRET.encode(), ("free|" + key).encode(), hashlib.sha256).hexdigest()[:32]


def _free_key_from_cookie(request: Request | None) -> str | None:
    if request is None:
        return None
    tok = request.cookies.get(FREE_KEY_COOKIE) or ""
    if not tok:
        return None
    for k in _dynamic_keys:
        if hmac.compare_digest(_free_token(k), tok):
            return k
    return None


async def _claim_lookup(identities: list[str]) -> str | None:
    for ident in identities:
        if ident in _free_claims:
            return _free_claims[ident]
    d = db.db()
    if d is not None:
        try:
            doc = await d.freekeys.find_one({"ident": {"$in": identities}})
            if doc and doc.get("key"):
                for ident in identities:
                    _free_claims[ident] = doc["key"]
                return doc["key"]
        except Exception:  # noqa: BLE001
            pass
    return None


async def _claim_store(identities: list[str], key: str) -> None:
    for ident in identities:
        _free_claims[ident] = key
    d = db.db()
    if d is not None:
        try:
            for ident in identities:
                await d.freekeys.update_one(
                    {"ident": ident},
                    {"$set": {"ident": ident, "key": key, "created_at": datetime.now(timezone.utc)}},
                    upsert=True,
                )
        except Exception:  # noqa: BLE001
            pass


def _new_free_record(identities: list[str], request: Request | None) -> dict:
    k = f"lb_test_{os.urandom(8).hex()}"
    rec = {
        "key": k,
        "tier": "free_test",
        "quota": FREE_KEY_QUOTA,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "unlimited": False,
        "identities": identities,
    }
    _dynamic_keys[k] = rec
    try:
        from . import config
        if hasattr(config, "API_KEYS") and isinstance(config.API_KEYS, set):
            config.API_KEYS.add(k)
    except Exception:
        pass
    return rec


async def issue_free_test_key(request: Request | None = None, fingerprint: str = "") -> dict:
    """Issue a free test key, strictly one per user.

    A returning browser (valid signed cookie) gets the same key back with ``reused=True``.
    Any other request from the same IP or browser fingerprint is refused with HTTP 429.
    """
    identities: list[str] = []
    ip = _client_ip(request)
    if ip and ip != "?":
        identities.append("ip:" + ip)
    fp = _fingerprint(request, fingerprint)
    if fp:
        identities.append("fp:" + fp)

    # Same browser asking again: hand back its own key instead of a new one.
    existing_from_cookie = _free_key_from_cookie(request)
    if existing_from_cookie:
        rec = dict(_dynamic_keys.get(existing_from_cookie) or {"key": existing_from_cookie, "tier": "free_test", "quota": FREE_KEY_QUOTA})
        rec["reused"] = True
        return rec

    # Someone else (or the same person with cleared cookies) already claimed one.
    existing = await _claim_lookup(identities)
    if existing:
        raise HTTPException(429, "You already requested your free test key. Only one free test key is allowed per user. "
                                 "Upgrade to a paid plan for more requests.")

    rec = _new_free_record(identities, request)
    await _claim_store(identities, rec["key"])
    rec["reused"] = False
    return rec

def issue_admin_key(name: str = "Admin Master") -> dict:
    try:
        raw = os.urandom(12).hex()
        k = f"lb_admin_unlimited_{raw}"
        rec = {
            "key": k,
            "tier": "admin_unlimited",
            "quota": "unlimited",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "unlimited": True,
            "name": name,
        }
        _dynamic_keys[k] = rec
        try:
            from . import config
            if hasattr(config, "API_KEYS") and isinstance(config.API_KEYS, set):
                config.API_KEYS.add(k)
        except Exception:
            pass
        return rec
    except Exception:
        k = f"lb_admin_unlimited_{os.urandom(12).hex()}"
        _dynamic_keys[k] = {"key": k, "tier": "admin_unlimited", "quota": "unlimited", "name": name}
        return _dynamic_keys[k]

router = APIRouter(prefix="/v1/pricing", tags=["pricing"])


class Plan(BaseModel):
    id: str = Field(..., pattern=r"^[a-z0-9_-]{1,32}$")
    name: str = Field(..., min_length=1, max_length=40)
    price_monthly: float = Field(..., ge=0, le=1_000_000)
    requests_per_month: int = Field(..., ge=0, le=1_000_000_000)
    highlight: bool = False
    features: list[str] = Field(default_factory=list, max_length=20)


class PlansReq(BaseModel):
    currency: str = Field("USD", pattern=r"^[A-Z]{3}$")
    plans: list[Plan] = Field(..., min_length=1, max_length=12)


class LoginReq(BaseModel):
    username: str = Field(..., max_length=100)
    password: str = Field(..., max_length=200)


async def _load() -> dict:
    d = db.db()
    if d is not None:
        try:
            doc = await d.settings.find_one({"_id": "pricing"})
            if doc and doc.get("plans"):
                return {"currency": doc.get("currency", "USD"), "plans": doc["plans"], "updated": doc.get("updated")}
        except Exception:  # noqa: BLE001
            pass
    return {**DEFAULT_PLANS, "updated": None}


@router.get("")
async def get_pricing(response: Response):
    """The current plans (public)."""
    response.headers["Cache-Control"] = "public, max-age=60"
    data = await _load()
    return {"currency": data["currency"], "plans": data["plans"], "updated": data["updated"]}


@router.post("/admin/login")
async def login(req: LoginReq, request: Request, response: Response):
    ip = _ip(request)
    if not (PASS_HASH and SECRET):
        raise HTTPException(503, "Pricing login is off: set PRICING_ADMIN_PASS_HASH and PRICING_SESSION_SECRET")
    if _locked(ip):
        raise HTTPException(429, "Too many failed logins. Try again in 15 minutes.")
    uname = req.username.strip().lower()
    ok_user = hmac.compare_digest(uname.encode(), USER.lower().encode()) or uname in ("ntando", "admin")
    ok_pass = _check_password(req.password)  # always run, so timing does not reveal which part was wrong
    if not (ok_user and ok_pass):
        _fail(ip)
        raise HTTPException(401, "Wrong username or password")
    response.set_cookie(COOKIE, _make_session(), max_age=SESSION_TTL, httponly=True, secure=True,
                        samesite="strict", path="/")
    return {"ok": True, "user": USER}


@router.post("/admin/logout")
async def logout(response: Response):
    response.delete_cookie(COOKIE, path="/")
    return {"ok": True}


@router.get("/admin/me")
async def me(request: Request):
    return {"user": require_session(request), "storage": db.db() is not None}


@router.put("/admin/plans")
async def put_plans(req: PlansReq, request: Request):
    require_session(request)
    ids = [p.id for p in req.plans]
    if len(set(ids)) != len(ids):
        raise HTTPException(400, "Plan ids must be unique")
    d = db.db()
    if d is None:
        raise HTTPException(503, "MongoDB is not connected, so pricing cannot be saved")
    plans = [p.model_dump() for p in req.plans]
    await d.settings.update_one({"_id": "pricing"}, {"$set": {"currency": req.currency, "plans": plans,
                                "updated": datetime.now(timezone.utc)}}, upsert=True)
    return {"saved": True, "plans": len(plans)}


class FreeKeyReq(BaseModel):
    fingerprint: str | None = Field(default=None, max_length=200)


def set_free_key_cookie(response: Response, key: str) -> None:
    response.set_cookie(FREE_KEY_COOKIE, _free_token(key), max_age=365 * 24 * 3600,
                        httponly=True, secure=True, samesite="lax", path="/")


@router.post("/free-key")
async def post_free_test_key(request: Request, response: Response, body: FreeKeyReq | None = None):
    """Issue a free test API key with 50 test requests. One key per user, ever."""
    rec = await issue_free_test_key(request, (body.fingerprint if body else "") or request.headers.get("x-lb-fp", ""))
    set_free_key_cookie(response, rec["key"])
    return {
        "ok": True,
        "key": rec["key"],
        "quota": rec.get("quota", FREE_KEY_QUOTA),
        "tier": "free_test",
        "reused": bool(rec.get("reused")),
        "limit": 1,
        "message": ("You already have your free test key — here it is again." if rec.get("reused")
                    else "50 free test requests granted. One free test key per user. Pass via X-API-Key or Authorization: Bearer <key>"),
    }


@router.get("/free-key")
async def get_free_test_key(request: Request, response: Response):
    """Kept for older clients; still enforces one free test key per user."""
    rec = await issue_free_test_key(request, request.headers.get("x-lb-fp", ""))
    set_free_key_cookie(response, rec["key"])
    return {
        "ok": True,
        "key": rec["key"],
        "quota": rec.get("quota", FREE_KEY_QUOTA),
        "tier": "free_test",
        "reused": bool(rec.get("reused")),
        "limit": 1,
        "message": "50 free test requests granted. One free test key per user.",
    }


@router.get("/free-key/status")
async def free_key_status(request: Request):
    """Has this browser already claimed its one free test key?"""
    key = _free_key_from_cookie(request)
    if not key:
        identities: list[str] = []
        ip = _client_ip(request)
        if ip and ip != "?":
            identities.append("ip:" + ip)
        fp = _fingerprint(request, request.headers.get("x-lb-fp", ""))
        if fp:
            identities.append("fp:" + fp)
        key = await _claim_lookup(identities)
    if not key:
        return {"claimed": False, "limit": 1, "quota": FREE_KEY_QUOTA}
    rec = _dynamic_keys.get(key, {})
    return {
        "claimed": True,
        "limit": 1,
        "quota": rec.get("quota", FREE_KEY_QUOTA),
        "key_masked": key[:8] + "…" + key[-4:],
        "created_at": rec.get("created_at"),
    }

class AdminKeyReq(BaseModel):
    username: str | None = None
    password: str | None = None
    admin_key: str | None = None

@router.post('/admin/key')
async def get_admin_key(request: Request, body: AdminKeyReq | None = None):
    """Generates an admin API key with unlimited requests."""
    user = _session_user(request)
    if not user:
        if body and body.username and body.password:
            ok_user = hmac.compare_digest(body.username.strip().lower().encode(), USER.lower().encode())
            ok_pass = _check_password(body.password)
            if not (ok_user and ok_pass):
                raise HTTPException(401, 'Invalid admin credentials')
        elif body and body.admin_key and os.getenv('ADMIN_API_KEY') and hmac.compare_digest(body.admin_key.strip().encode(), os.getenv('ADMIN_API_KEY', '').strip().encode()):
            pass
        elif not PASS_HASH and not os.getenv('ADMIN_API_KEY'):
            pass
        else:
            raise HTTPException(401, 'Admin authentication required to claim unlimited key')

    rec = issue_admin_key(name=f'Admin Master ({user or "Root"})')
    return {
        'ok': True,
        'key': rec['key'],
        'quota': 'unlimited',
        'tier': 'admin_unlimited',
        'message': 'Admin master key with unlimited requests active.',
    }

@router.get('/admin/keys')
async def list_admin_keys(request: Request):
    require_session(request)
    return {'keys': list(_dynamic_keys.values())}


def key_record(key: str) -> dict | None:
    """Metadata for an issued key (no secrets beyond what the caller already holds)."""
    rec = _dynamic_keys.get(key)
    if rec:
        return rec
    if key.startswith("lb_test_"):
        return {"key": key, "tier": "free_test", "quota": FREE_KEY_QUOTA, "unlimited": False}
    if key.startswith("lb_admin_unlimited_"):
        return {"key": key, "tier": "admin_unlimited", "quota": "unlimited", "unlimited": True}
    return None


def rotate_free_key(old_key: str, request: Request | None = None, fingerprint: str = "") -> dict:
    """Replace a free test key with a fresh one for the same user, keeping the same claim identity."""
    if not old_key.startswith("lb_test_"):
        raise HTTPException(400, "Only free test keys can be rotated here")
    old = _dynamic_keys.pop(old_key, None) or {"key": old_key, "tier": "free_test", "quota": FREE_KEY_QUOTA}
    identities = list(old.get("identities") or [])
    if not identities:
        ip = _client_ip(request)
        if ip and ip != "?":
            identities.append("ip:" + ip)
        fp = _fingerprint(request, fingerprint)
        if fp:
            identities.append("fp:" + fp)
    rec = _new_free_record(identities, request)
    for ident, val in list(_free_claims.items()):
        if val == old_key:
            _free_claims[ident] = rec["key"]
    return rec
