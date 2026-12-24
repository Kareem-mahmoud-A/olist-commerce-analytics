"""API tests. They run against the real warehouse, because the point is to prove
the SQL and the marts agree, not to prove a mock returns a mock."""
from __future__ import annotations


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["marts"]["orders"] > 90_000


def test_monthly_kpis_have_expected_shape(client):
    r = client.get("/kpis/monthly")
    assert r.status_code == 200
    rows = r.json()
    assert len(rows) > 20
    first = rows[0]
    for key in ("month_start", "orders", "gmv", "avg_review_score", "late_rate_pct"):
        assert key in first
    assert all(row["gmv"] >= 0 for row in rows)


def test_month_filter_reduces_rows(client):
    all_rows = client.get("/kpis/monthly").json()
    some_rows = client.get("/kpis/monthly", params={"start": "2018-01-01", "end": "2018-03-01"}).json()
    assert 0 < len(some_rows) < len(all_rows)
    assert some_rows[0]["month_start"].startswith("2018-01")


def test_state_filter_changes_the_numbers(client):
    national = client.get("/kpis/summary", params={"start": "2017-01-01", "end": "2017-06-01"}).json()
    sao_paulo = client.get(
        "/kpis/summary", params={"start": "2017-01-01", "end": "2017-06-01", "state": "SP"}
    ).json()
    assert sao_paulo["gmv"] < national["gmv"]
    assert sao_paulo["gmv"] > 0


def test_invalid_range_is_rejected(client):
    r = client.get("/kpis/monthly", params={"start": "2018-05-01", "end": "2017-01-01"})
    assert r.status_code == 422


def test_bad_state_length_is_rejected(client):
    assert client.get("/kpis/monthly", params={"state": "SAO"}).status_code == 422


def test_rfm_segments_sum_to_all_customers(client):
    segments = client.get("/customers/rfm/segments").json()
    health = client.get("/health").json()
    assert sum(s["customers"] for s in segments) == health["marts"]["rfm_customers"]
    assert all(0 <= s["revenue_share_pct"] <= 100 for s in segments)


def test_rfm_limit_is_enforced(client):
    rows = client.get("/customers/rfm", params={"limit": 5}).json()
    assert len(rows) == 5
    assert client.get("/customers/rfm", params={"limit": 0}).status_code == 422
    assert client.get("/customers/rfm", params={"limit": 501}).status_code == 422


def test_top_products_sorted_and_bounded(client):
    rows = client.get("/products/top", params={"limit": 10}).json()
    assert len(rows) == 10
    revenues = [r["revenue"] for r in rows]
    assert revenues == sorted(revenues, reverse=True)


def test_cohorts_are_bounded(client):
    rows = client.get("/customers/cohorts").json()
    assert rows
    assert all(0 <= r["retention_pct"] <= 100 for r in rows)


def test_delivery_and_payments(client):
    delivery = client.get("/delivery/performance").json()
    assert len(delivery) > 20
    assert all(0 <= d["late_rate_pct"] <= 100 for d in delivery)
    payments = client.get("/payments/mix").json()
    assert sum(p["orders"] for p in payments) > 0
