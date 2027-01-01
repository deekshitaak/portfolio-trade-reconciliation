from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_filtered_mismatches_are_paginated():
    first = client.get("/api/mismatches", params={"field": "quantity", "page_size": 2}).json()
    second = client.get(
        "/api/mismatches", params={"field": "quantity", "page_size": 2, "page": 2}
    ).json()
    assert first["total"] == first["counts"]["quantity"]
    assert all(row["field"] == "quantity" for row in first["rows"])
    assert {row["trade_id"] for row in first["rows"]}.isdisjoint(
        row["trade_id"] for row in second["rows"]
    )


def test_batch_comparison_reports_changed_fields():
    trade = {
        "id": "T-1",
        "symbol": "ACME",
        "quantity": 10,
        "price": "42.00",
        "settlement_date": "2026-06-12",
    }
    response = client.post("/api/reconcile", json={
        "internal": {"trades": [trade]},
        "broker": {"trades": [{**trade, "price": "42.50", "quantity": 15}]},
    })
    assert response.status_code == 200
    assert [row["field"] for row in response.json()] == ["quantity", "price"]
    assert client.post("/api/trades/validate", json={"trades": [trade, trade]}).status_code == 422


def test_demo_session():
    assert client.get("/api/session").status_code == 401
    response = client.get("/api/session", headers={"Authorization": "Bearer demo-analyst"})
    assert response.json()["role"] == "reconciliation_viewer"
