"""Free test key limit (one per user) and the account overview dashboard."""
import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(monkeypatch):
    from app import pricing
    monkeypatch.setattr(pricing, "USER", "Ntando")
    monkeypatch.setattr(pricing, "PASS_HASH", pricing.hash_password("secret-pw"))
    monkeypatch.setattr(pricing, "SECRET", "test-secret")
    pricing._dynamic_keys.clear()
    pricing._free_claims.clear()
    pricing._fails.clear()
    from app.main import app
    return TestClient(app, base_url="https://testserver")


def test_first_free_key_is_issued_with_50_requests(client):
    r = client.post("/v1/pricing/free-key", json={"fingerprint": "fp-one"})
    assert r.status_code == 200
    d = r.json()
    assert d["key"].startswith("lb_test_")
    assert d["quota"] == 50 and d["limit"] == 1 and d["reused"] is False
    assert "lb_freekey" in r.cookies or "lb_freekey" in client.cookies


def test_same_browser_gets_the_same_key_back(client):
    a = client.post("/v1/pricing/free-key", json={"fingerprint": "fp-two"}).json()
    b = client.post("/v1/pricing/free-key", json={"fingerprint": "fp-two"}).json()
    assert a["key"] == b["key"]
    assert b["reused"] is True


def test_second_user_from_same_ip_is_refused(client):
    first = client.post("/v1/pricing/free-key", json={"fingerprint": "fp-three"})
    assert first.status_code == 200
    # clear cookies to pretend it is another person on the same network / cleared browser
    client.cookies.clear()
    again = client.post("/v1/pricing/free-key", json={"fingerprint": "fp-other"})
    assert again.status_code == 429
    assert "one free test key" in again.json()["detail"].lower()


def test_free_key_status_reports_claim(client):
    assert client.get("/v1/pricing/free-key/status").json()["claimed"] is False
    client.post("/v1/pricing/free-key", json={"fingerprint": "fp-four"})
    st = client.get("/v1/pricing/free-key/status").json()
    assert st["claimed"] is True and st["limit"] == 1
    assert st["key_masked"].startswith("lb_test_")


def test_account_overview_and_rotate(client):
    key = client.post("/v1/pricing/free-key", json={"fingerprint": "fp-five"}).json()["key"]
    r = client.get("/v1/account/overview", headers={"X-API-Key": key})
    assert r.status_code == 200
    d = r.json()
    assert d["tier"] == "free_test"
    assert d["usage"]["limit"] == 50 and d["usage"]["used"] == 0
    assert len(d["history"]) == 24
    assert isinstance(d["endpoints"], list)
    # rotating gives a new key and the old one stops being valid
    rot = client.post("/v1/account/rotate", headers={"X-API-Key": key}, json={"fingerprint": "fp-five"})
    assert rot.status_code == 200
    new_key = rot.json()["key"]
    assert new_key != key and new_key.startswith("lb_test_")
    assert client.get("/v1/account/overview", headers={"X-API-Key": new_key}).status_code == 200
    # rotation keeps the same user's claim, so no second key for a different browser
    client.cookies.clear()
    assert client.post("/v1/pricing/free-key", json={"fingerprint": "fp-new"}).status_code == 429
