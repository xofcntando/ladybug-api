import asyncio

import pytest
from fastapi import HTTPException

from app import config, security


def _call(key):
    return asyncio.run(security.require_internal(None, key, None))


def test_owner_key_gets_through(monkeypatch):
    monkeypatch.setattr(config, "API_KEYS", ["ownerkey"])
    assert _call("ownerkey") == "ownerkey"


def test_admin_and_test_prefixes_get_through(monkeypatch):
    monkeypatch.setattr(config, "API_KEYS", ["ownerkey"])
    assert _call("lb_admin_unlimited_abc").startswith("lb_admin_unlimited_")
    assert _call("lb_test_abc").startswith("lb_test_")


def test_customer_key_is_refused_even_though_it_is_valid(monkeypatch):
    # A key sold through pricing passes require_key everywhere else, but not on our own supply.
    monkeypatch.setattr(config, "API_KEYS", ["ownerkey"])
    monkeypatch.setattr(security, "INTERNAL_KEYS", [])
    from app import pricing
    monkeypatch.setattr(pricing, "is_valid_dynamic_key", lambda k: k == "lb_customer_key")
    with pytest.raises(HTTPException) as e:
        _call("lb_customer_key")
    assert e.value.status_code == 403
    assert "internal" in e.value.detail.lower()


def test_extra_internal_keys_from_env(monkeypatch):
    monkeypatch.setattr(config, "API_KEYS", ["ownerkey"])
    monkeypatch.setattr(security, "INTERNAL_KEYS", ["botkey"])
    assert _call("botkey") == "botkey"


def test_missing_key_is_still_401(monkeypatch):
    monkeypatch.setattr(config, "API_KEYS", ["ownerkey"])
    with pytest.raises(HTTPException) as e:
        _call("")
    assert e.value.status_code == 401
