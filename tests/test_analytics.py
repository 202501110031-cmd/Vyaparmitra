"""
Tests for AI & Analytics Engine (Features 4, 5, 6).
"""


def test_gap_analysis(client):
    payload = {
        "category": "dairy",
        "estimated_population": 15000,
        "competitor_count": 2,
    }
    resp = client.post("/api/v1/analytics/gap-analysis", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["category"] == "dairy"
    assert data["estimated_population"] == 15000
    assert data["current_pop_per_shop"] == 7500.0
    assert data["gap_status"] == "High Unmet Demand (Underserved)"
    assert data["unmet_demand_score"] > 0


def test_opportunity_score(client):
    payload = {
        "lat": 18.5204,
        "lng": 73.8567,
        "radius_km": 5.0,
        "category": "grocery",
        "fixed_cost": 15000.0,
        "profit_per_unit": 50.0,
    }
    resp = client.post("/api/v1/analytics/opportunity-score", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert "overall_opportunity_score" in data
    assert 0 <= data["overall_opportunity_score"] <= 100
    assert "grade" in data
    assert len(data["factors"]) == 3


def test_swot_analysis(client):
    payload = {
        "category": "salon",
        "estimated_population": 12000,
        "competitor_count": 2,
        "nearest_competitor_km": 2.1,
        "fixed_cost": 25000.0,
        "profit_per_unit": 150.0,
        "breakeven_units": 166.7,
    }
    resp = client.post("/api/v1/analytics/swot", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["strengths"]) >= 2
    assert len(data["weaknesses"]) >= 2
    assert len(data["opportunities"]) >= 2
    assert len(data["threats"]) >= 2
    assert "strategic_advice" in data
