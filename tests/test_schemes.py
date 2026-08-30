"""
Tests for Scheme Matching, Explanation & Comparison Matrix (Features 10, 11, 12).
"""
from app.config import get_settings


def test_scheme_matching_food_processing(client):
    payload = {
        "business_type": "Food Processing",
        "project_cost": 800000,
        "location": "Rural",
        "category": "Eligible Category",
    }
    resp = client.post("/api/schemes/match", json=payload)
    assert resp.status_code == 200
    data = resp.json()

    matched = set(data["matched_scheme_ids"])
    assert {"PMFME", "PMEGP", "MUDRA"}.issubset(matched)

    for res in data["results"]:
        cond_names = [c["condition"] for c in res["conditions"]]
        assert "Final eligibility subject to government/lender verification" in cond_names


def test_scheme_explanation_conditions(client):
    payload = {
        "business_type": "Food Processing",
        "project_cost": 800000,
        "location": "Rural",
        "category": "Eligible Category",
    }
    resp = client.post("/api/schemes/explain", json=payload)
    assert resp.status_code == 200
    data = resp.json()

    assert len(data["explanations"]) >= 3
    for expl in data["explanations"]:
        assert len(expl["conditions"]) >= 4
        for cond in expl["conditions"]:
            assert "condition" in cond
            assert "passed" in cond
            assert "actual" in cond
            assert "expected" in cond

    assert data["mandatory_disclaimer"] == get_settings().mandatory_disclaimer


def test_scheme_list(client):
    resp = client.get("/api/schemes")
    assert resp.status_code == 200
    data = resp.json()
    ids = {s["scheme_id"] for s in data["schemes"]}
    assert {"PMFME", "PMEGP", "MUDRA"}.issubset(ids)


def test_scheme_comparison_matrix(client):
    resp = client.get("/api/v1/schemes/comparison")
    assert resp.status_code == 200
    data = resp.json()
    assert set(data["schemes"]) == {"PMEGP", "PMFME", "MUDRA"}
    assert len(data["criteria"]) >= 4
