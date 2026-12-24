"""Shared helpers for the analysis scripts: one connection, plain types."""
from __future__ import annotations

import os
from contextlib import contextmanager
from decimal import Decimal
from typing import Any

import psycopg2
import psycopg2.extras


def dsn() -> str:
    value = os.environ.get("DATABASE_URL")
    if not value:
        raise SystemExit("DATABASE_URL is not set")
    return value


@contextmanager
def conn():
    c = psycopg2.connect(dsn())
    try:
        yield c
    finally:
        c.close()


def rows(sql: str, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    with conn() as c:
        with c.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(sql, params or {})
            return [{k: float(v) if isinstance(v, Decimal) else v for k, v in dict(r).items()}
                    for r in cur.fetchall()]


def one(sql: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    result = rows(sql, params)
    return result[0] if result else {}


def money(value: float) -> str:
    return f"R$ {value:,.2f}"


def pct(value: float, digits: int = 1) -> str:
    return f"{value:.{digits}f}%"
