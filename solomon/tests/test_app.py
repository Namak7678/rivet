import pytest

from app import create_app
from app.services.license_service import generate_license, verify_license


@pytest.fixture
def client():
    app = create_app({"ADMIN_TOKEN": "test-admin", "TESTING": True})
    return app.test_client()


def test_license_roundtrip():
    for tier in ("INDIE", "PRO", "AGENCY"):
        key = generate_license(tier)
        result = verify_license(key)
        assert result["valid"] is True
        assert result["tier"] == tier


def test_tampered_license_rejected():
    key = generate_license("PRO")
    parts = key.split("-")
    parts[1] = "AGENCY"
    assert verify_license("-".join(parts))["valid"] is False


def test_malformed_license_rejected():
    assert verify_license("nonsense")["valid"] is False
    assert verify_license("")["valid"] is False


def test_unknown_tier_raises():
    with pytest.raises(ValueError):
        generate_license("GOLD")


def test_tiers_endpoint(client):
    data = client.get("/api/v3/license/tiers").get_json()
    prices = {t["id"]: t["price_usd"] for t in data}
    assert prices == {"INDIE": 49, "PRO": 149, "AGENCY": 499}


def test_generate_requires_admin(client):
    assert client.post("/api/v3/license/generate", json={"tier": "PRO"}).status_code == 401
    resp = client.post("/api/v3/license/generate", json={"tier": "PRO"},
                       headers={"X-Admin-Token": "test-admin"})
    assert resp.status_code == 201
    assert verify_license(resp.get_json()["key"])["valid"] is True


def test_buy_intent_validation(client):
    assert client.post("/api/v3/license/buy-intent",
                       json={"tier": "PRO", "email": "bad"}).status_code == 400
    assert client.post("/api/v3/license/buy-intent",
                       json={"tier": "PRO", "email": "a@b.co"}).status_code == 201


def test_calculator(client):
    resp = client.post("/api/v3/mobile/instant-calculator",
                       json={"price": 10, "units": 3, "cost": 4})
    data = resp.get_json()
    assert data["revenue"] == 30
    assert data["profit"] == 18
    assert data["margin_pct"] == 60.0


def test_calculator_rejects_negative(client):
    resp = client.post("/api/v3/mobile/instant-calculator", json={"price": -1})
    assert resp.status_code == 400


def test_pages_served(client):
    assert client.get("/").status_code == 200
    for page in ("mobile.html", "admin.html", "index.html", "pricing.html"):
        assert client.get(f"/{page}").status_code == 200
    assert client.get("/../app/__init__.py").status_code == 404
    assert client.get("/health").get_json()["status"] == "ok"


def test_intents_persist_in_sqlite(tmp_path):
    from app.services.storage import IntentStore
    db = tmp_path / "t.db"
    IntentStore(str(db)).add("PRO", "a@b.co")
    store = IntentStore(str(db))
    assert store.count() == 1
    assert store.list()[0]["tier"] == "PRO"


def test_pitch_deck_served(client):
    assert client.get("/pitch-deck.html").status_code == 200
