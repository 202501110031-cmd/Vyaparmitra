"""
Tests for Geospatial & Population Engine (Features 1 & 2).
"""


def test_market_analysis_endpoint(client):
    payload = {
        "lat": 18.5204,
        "lng": 73.8567,
        "radius_km": 5.0
    }
    resp = client.post("/api/market-analysis", json=payload)
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "success"
    assert "data" in body

    data = body["data"]
    assert data["center_coordinates"]["lat"] == 18.5204
    assert data["center_coordinates"]["lng"] == 73.8567
    assert data["radius_km"] == 5.0
    assert "population_snapshot" in data
    assert data["population_snapshot"]["estimated_population"] > 0
    assert "metrics" in data
    assert "total_shops" in data["metrics"]
    assert "pois" in data
    assert isinstance(data["pois"], list)


def test_market_analysis_v1_route(client):
    payload = {
        "lat": 18.5204,
        "lng": 73.8567,
        "radius_km": 5.0
    }
    resp = client.post("/api/v1/market-analysis", json=payload)
    assert resp.status_code == 200
    assert resp.json()["status"] == "success"
