"""
Tests for Competitor Mapping (Feature 3).
"""
from unittest.mock import patch


def test_competitors_endpoint_with_mocked_upstream(client):
    mock_elements = [
        {
            "lat": 19.9980,
            "lon": 73.7900,
            "tags": {"name": "Gokul Dairy", "shop": "dairy"},
        },
        {
            "lat": 20.0050,
            "lon": 73.7950,
            "tags": {"name": "Amul Milk Point", "shop": "dairy"},
        },
    ]

    with patch("app.services.competitor.fetch_competitors_raw", return_value=mock_elements):
        payload = {
            "category": "dairy",
            "lat": 19.9975,
            "lng": 73.7898,
            "radius_km": 5.0,
        }
        resp = client.post("/api/v1/competitors", json=payload)
        assert resp.status_code == 200
        body = resp.json()
        assert body["category"] == "dairy"
        assert body["count"] == 2
        assert len(body["competitors"]) == 2
        assert body["competitors"][0]["name"] == "Gokul Dairy"
        assert body["competitors"][0]["distance_km"] <= body["competitors"][1]["distance_km"]


def test_competitors_validation_error(client):
    # Missing required lat/lng
    resp = client.post("/api/v1/competitors", json={"category": "dairy"})
    assert resp.status_code == 422
