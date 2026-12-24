"""Read-only API over the Olist marts.

Run locally:
    uvicorn api.main:app --reload
Documentation is served at /docs.
"""
from __future__ import annotations

import os
from contextlib import contextmanager
from datetime import date
from decimal import Decimal
from typing import Any, Iterator

import psycopg2
import psycopg2.extras
from fastapi import FastAPI, HTTPException, Query

from api import queries

DSN = os.environ.get("DATABASE_URL")
if not DSN:
    raise RuntimeError("DATABASE_URL is not set")

app = FastAPI(
    title="Olist Commerce Analytics API",
    version="1.0.0",
    description=(
        "Read-only access to the marts built by the dbt project. "
        "Revenue counts orders that are not canceled or unavailable."
    ),
)

FIRST_MONTH = date(2016, 9, 1)
LAST_MONTH = date(2018, 12, 1)


@contextmanager
def connection() -> Iterator[Any]:
    conn = psycopg2.connect(DSN)
    try:
        yield conn
    finally:
        conn.close()


def _plain(value: Any) -> Any:
    """Decimals and dates become JSON numbers and ISO strings.

    Pydantic v2 serialises Decimal as a string in JSON, which would hand the
    dashboard strings where it expects numbers, so the conversion happens here.
    """
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, (date,)):
        return value.isoformat()
    return value


def fetch(sql: str, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    try:
        with connection() as conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(sql, params or {})
                return [{k: _plain(v) for k, v in dict(r).items()} for r in cur.fetchall()]
    except psycopg2.Error as exc:  # pragma: no cover - exercised by the error path test
        raise HTTPException(status_code=503, detail=f"database error: {exc.__class__.__name__}") from exc


def month_range(start: date | None, end: date | None) -> dict[str, date]:
    start = start or FIRST_MONTH
    end = end or LAST_MONTH
    if start > end:
        raise HTTPException(status_code=422, detail="start must be before or equal to end")
    return {"start": start.replace(day=1), "end": end.replace(day=1)}


@app.get("/health")
def health() -> dict[str, Any]:
    rows = fetch(queries.HEALTH)
    return {"status": "ok", "marts": rows[0]}


@app.get("/kpis/monthly")
def kpis_monthly(
    start: date | None = None,
    end: date | None = None,
    state: str | None = Query(default=None, min_length=2, max_length=2),
) -> list[dict[str, Any]]:
    params = month_range(start, end)
    if state:
        params["state"] = state.upper()
        return fetch(queries.MONTHLY_KPIS_BY_STATE, params)
    return fetch(queries.MONTHLY_KPIS, params)


@app.get("/kpis/summary")
def kpis_summary(
    start: date | None = None,
    end: date | None = None,
    state: str | None = Query(default=None, min_length=2, max_length=2),
) -> dict[str, Any]:
    params = month_range(start, end)
    if state:
        params["state"] = state.upper()
        rows = fetch(queries.SUMMARY_BY_STATE, params)
    else:
        rows = fetch(queries.SUMMARY, params)
    if not rows:
        raise HTTPException(status_code=404, detail="no data for that period")
    return rows[0]


@app.get("/revenue/by-state")
def revenue_by_state() -> list[dict[str, Any]]:
    return fetch(queries.REVENUE_BY_STATE)


@app.get("/revenue/by-category")
def revenue_by_category(
    start: date | None = None,
    end: date | None = None,
    category: str | None = None,
) -> list[dict[str, Any]]:
    params = month_range(start, end)
    params["category"] = category
    return fetch(queries.REVENUE_BY_CATEGORY, params)


@app.get("/customers/rfm/segments")
def rfm_segments() -> list[dict[str, Any]]:
    return fetch(queries.RFM_SEGMENTS)


@app.get("/customers/rfm")
def rfm_customers(
    segment: str | None = None,
    limit: int = Query(default=50, ge=1, le=500),
) -> list[dict[str, Any]]:
    return fetch(queries.RFM_CUSTOMERS, {"segment": segment, "limit": limit})


@app.get("/customers/cohorts")
def cohorts(start: date | None = None) -> list[dict[str, Any]]:
    params = {"start": (start or FIRST_MONTH).replace(day=1)}
    return fetch(queries.COHORTS, params)


@app.get("/products/top")
def top_products(
    start: date | None = None,
    end: date | None = None,
    limit: int = Query(default=20, ge=1, le=200),
) -> list[dict[str, Any]]:
    params = month_range(start, end)
    params["limit"] = limit
    return fetch(queries.TOP_PRODUCTS, params)


@app.get("/delivery/performance")
def delivery_performance() -> list[dict[str, Any]]:
    return fetch(queries.DELIVERY_PERFORMANCE)


@app.get("/payments/mix")
def payment_mix(start: date | None = None, end: date | None = None) -> list[dict[str, Any]]:
    return fetch(queries.PAYMENT_MIX, month_range(start, end))
