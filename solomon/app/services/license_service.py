"""HMAC-SHA256 commercial license keys.

Key format:  SLM-<TIER>-<NONCE>-<SIGNATURE>
  TIER      INDIE ($49) | PRO ($149) | AGENCY ($499)
  NONCE     12 random hex chars
  SIGNATURE first 12 hex chars of HMAC-SHA256(secret, "SLM-<TIER>-<NONCE>")
"""
import hashlib
import hmac
import os
import secrets

TIERS = {
    "INDIE": {"name": "Indie", "price_usd": 49},
    "PRO": {"name": "Pro", "price_usd": 149},
    "AGENCY": {"name": "Agency White-Label", "price_usd": 499},
}


def _secret() -> bytes:
    return os.environ.get("LICENSE_SECRET", "dev-secret-change-me").encode()


def _sign(body: str) -> str:
    return hmac.new(_secret(), body.encode(), hashlib.sha256).hexdigest()[:12].upper()


def generate_license(tier: str) -> str:
    tier = tier.upper()
    if tier not in TIERS:
        raise ValueError(f"Unknown tier: {tier}")
    nonce = secrets.token_hex(6).upper()
    body = f"SLM-{tier}-{nonce}"
    return f"{body}-{_sign(body)}"


def verify_license(key: str) -> dict:
    parts = (key or "").strip().upper().split("-")
    if len(parts) != 4 or parts[0] != "SLM" or parts[1] not in TIERS:
        return {"valid": False, "reason": "format"}
    body = "-".join(parts[:3])
    if not hmac.compare_digest(_sign(body), parts[3]):
        return {"valid": False, "reason": "signature"}
    info = TIERS[parts[1]]
    return {"valid": True, "tier": parts[1], "tier_name": info["name"],
            "price_usd": info["price_usd"]}
