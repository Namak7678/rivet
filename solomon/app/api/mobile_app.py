"""Mobile API under /api/v3/mobile - used by the iOS/Android web app."""
from flask import Blueprint, jsonify, request

bp = Blueprint("mobile", __name__, url_prefix="/api/v3/mobile")


def _num(data, key, default=0.0):
    try:
        value = float(data.get(key, default))
    except (TypeError, ValueError):
        raise ValueError(f"'{key}' must be a number")
    if value < 0:
        raise ValueError(f"'{key}' cannot be negative")
    return value


@bp.get("/summary")
def summary():
    # Demo figures; replace with live data from your store/ledger.
    return jsonify(currency="USD", revenue=0, expenses=0, profit=0,
                   note="Connect a data source to see live numbers.")


@bp.post("/instant-calculator")
def instant_calculator():
    data = request.get_json(silent=True) or {}
    try:
        price = _num(data, "price")
        units = _num(data, "units", 1)
        cost = _num(data, "cost")
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    revenue = round(price * units, 2)
    total_cost = round(cost * units, 2)
    profit = round(revenue - total_cost, 2)
    margin = round((profit / revenue) * 100, 2) if revenue else 0.0
    return jsonify(revenue=revenue, cost=total_cost, profit=profit, margin_pct=margin)
