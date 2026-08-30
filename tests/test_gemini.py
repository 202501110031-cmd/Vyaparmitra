"""
Tests for Gemini LLM integration across Vyaparmitra.
"""


def test_scheme_explain_ai_endpoint(client):
    payload = {
        "business_type": "Food Processing",
        "project_cost": 800000,
        "location": "Rural",
        "category": "Eligible Category",
    }
    resp = client.post("/api/v1/schemes/explain-ai?language=english", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert "ai_narrative" in data
    assert len(data["ai_narrative"]) > 20
    assert "matched_scheme_ids" in data
    assert "PMFME" in data["matched_scheme_ids"]


def test_conversational_whatsapp_survey_parsing(client):
    # Register loan
    loan_resp = client.post(
        "/api/loans",
        json={
            "user_id": "u-gemini",
            "phone_number": "+919888877777",
            "business_name": "Sharma Sweet Mart",
            "loan_amount": 100000.0,
        },
    )
    loan_id = loan_resp.json()["loan_id"]

    # Send a conversational WhatsApp response in natural language
    resp = client.post(
        "/api/health-checks/respond",
        json={
            "loan_id": loan_id,
            "message": "Sales are falling drastically this month, we missed our loan installment, and we are facing huge supply issues",
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["sales_status"] == "FALLING"
    assert data["emi_status"] == "MISSED"
    assert data["concerning_count"] >= 2
    assert data["alert_created"] is True


def test_market_brief_ai_endpoint(client):
    payload = {
        "category": "dairy",
        "lat": 18.5204,
        "lng": 73.8567,
        "radius_km": 5.0,
    }
    resp = client.post("/api/v1/analytics/market-brief", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["category"] == "dairy"
    assert "executive_summary" in data
    assert len(data["executive_summary"]) > 30
    assert "opportunity_score" in data
