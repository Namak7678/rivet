"""Commercial licensing endpoints under /api/v3/license."""
import threading
from datetime import datetime, timezone

from flask import Blueprint, current_app, jsonify, request

from app.services.license_service import TIERS, generate_license, verify_license

bp = Blueprint("licensing", __name__, url_prefix="/api/v3/license")

_intents = []  # in-memory purchase-intent log (replace with DB/Stripe in production)
_lock = threading.Lock()


def _is_admin(req) -> bool:
    token = req.headers.get("X-Admin-Token", "")
    expected = current_app.config["ADMIN_TOKEN"]
    return bool(token) and token == expected


@bp.get("/tiers")
def tiers():
    return jsonify([{"id": k, **v} for k, v in TIERS.items()])


@bp.post("/generate")
def generate():
    if not _is_admin(request):
        return jsonify(error="unauthorized"), 401
    data = request.get_json(silent=True) or {}
    try:
        key = generate_license(data.get("tier", ""))
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    return jsonify(key=key, tier=data["tier"].upper()), 201


@bp.post("/verify")
def verify():
    data = request.get_json(silent=True) or {}
    return jsonify(verify_license(data.get("key", "")))


@bp.post("/buy-intent")
def buy_intent():
    data = request.get_json(silent=True) or {}
    tier = str(data.get("tier", "")).upper()
    email = str(data.get("email", "")).strip()
    if tier not in TIERS or "@" not in email:
        return jsonify(error="tier and a valid email are required"), 400
    record = {"tier": tier, "email": email,
              "at": datetime.now(timezone.utc).isoformat()}
    with _lock:
        _intents.append(record)
    return jsonify(status="received", next="Checkout is wired to your payment provider",
                   **record), 201


@bp.get("/intents")
def intents():
    if not _is_admin(request):
        return jsonify(error="unauthorized"), 401
    with _lock:
        return jsonify(count=len(_intents), items=list(_intents))
