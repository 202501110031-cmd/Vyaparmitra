"""
Tests for Break-Even Analysis (Feature 8).
"""


def test_breakeven_units_calculation(client):
    payload = {
        "fixed_cost": 20000.0,
        "profit_per_unit": 100.0,
        "include_projection": True,
    }
    resp = client.post("/api/v1/breakeven", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["fixed_cost"] == 20000.0
    assert data["profit_per_unit"] == 100.0
    assert data["breakeven_units"] == 200.0
    assert "projection" in data
    assert len(data["projection"]) == 6
    assert data["projection"][-1]["breakeven_reached"] is True


def test_breakeven_invalid_margin_returns_400(client):
    payload = {
        "fixed_cost": 20000.0,
        "profit_per_unit": -10.0,
    }
    resp = client.post("/api/v1/breakeven", json=payload)
    assert resp.status_code in (400, 422)
