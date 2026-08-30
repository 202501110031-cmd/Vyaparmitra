"""
Tests for Post-Loan Health Checks & Mentor Alerts (Feature 9).
"""
import uuid


def _create_loan(client, loan_amount=250000.0):
    payload = {
        "user_id": f"user-{uuid.uuid4().hex[:6]}",
        "phone_number": "+919999999999",
        "business_name": "Kisan Agrotech",
        "loan_amount": loan_amount,
    }
    resp = client.post("/api/loans", json=payload)
    assert resp.status_code == 201
    return resp.json()["loan_id"]


def test_send_health_check_demo_mode(client):
    loan_id = _create_loan(client)
    resp = client.post(f"/api/health-checks/send/{loan_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["demo_mode"] is True
    assert data["loan_id"] == loan_id


def test_concerning_responses_trigger_mentor_alert(client):
    loan_id = _create_loan(client)
    resp = client.post(
        "/api/health-checks/respond",
        json={"loan_id": loan_id, "message": "FALLING, MISSED, NO"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["concerning_count"] == 2
    assert data["alert_created"] is True

    alerts_resp = client.get("/api/alerts")
    assert alerts_resp.status_code == 200
    alerts = alerts_resp.json()["alerts"]
    assert any(a["loan_id"] == loan_id for a in alerts)


def test_resolve_mentor_alert(client):
    loan_id = _create_loan(client)
    client.post(
        "/api/health-checks/respond",
        json={"loan_id": loan_id, "message": "FALLING, MISSED, YES"},
    )
    alerts = client.get("/api/alerts").json()["alerts"]
    target = next(a for a in alerts if a["loan_id"] == loan_id)

    resp = client.patch(f"/api/alerts/{target['id']}/resolve")
    assert resp.status_code == 200
    assert resp.json()["resolved"] is True
