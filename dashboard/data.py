"""Data access for the dashboard.

Every query reads a mart. The fact tables are marts too, which is why filtered
views (any date range, any set of states or categories) are still mart queries
and never touch the raw layer.
"""
from __future__ import annotations

import os
from contextlib import contextmanager
from datetime import date
from decimal import Decimal
from typing import Any, Iterable, Sequence

import psycopg2
import psycopg2.extras
import pandas as pd
import streamlit as st

def _resolve_dsn() -> str:
    """Environment first, then Streamlit Cloud secrets.

    Render and local runs set DATABASE_URL; Streamlit Community Cloud has no
    environment variables, so the same value is read from app secrets there.
    """
    value = os.environ.get("DATABASE_URL")
    if value:
        return value
    try:
        return str(st.secrets["DATABASE_URL"])
    except Exception:
        return ""


DSN = _resolve_dsn()


class DataUnavailable(RuntimeError):
    """Raised when the warehouse cannot be reached, so the UI can say so plainly."""


@contextmanager
def _conn():
    if not DSN:
        raise DataUnavailable("DATABASE_URL is not set")
    try:
        conn = psycopg2.connect(DSN)
    except psycopg2.Error as exc:
        raise DataUnavailable(f"cannot reach the warehouse: {exc.__class__.__name__}") from exc
    try:
        yield conn
    finally:
        conn.close()


def _frame(sql: str, params: dict[str, Any] | None = None) -> pd.DataFrame:
    with _conn() as conn:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(sql, params or {})
            rows = [{k: float(v) if isinstance(v, Decimal) else v for k, v in dict(r).items()}
                    for r in cur.fetchall()]
    return pd.DataFrame(rows)


@st.cache_data(ttl=300, show_spinner=False)
def months() -> list[date]:
    df = _frame("select month_start from marts.mart_kpi_monthly order by 1")
    return [r.date() if hasattr(r, "date") else r for r in df["month_start"]]


@st.cache_data(ttl=300, show_spinner=False)
def states() -> list[str]:
    df = _frame("select customer_state from marts.mart_revenue_by_state order by revenue desc")
    return list(df["customer_state"])


@st.cache_data(ttl=300, show_spinner=False)
def categories() -> list[str]:
    df = _frame("select category from marts.mart_product_performance order by revenue desc")
    return list(df["category"])


@st.cache_data(ttl=300, show_spinner=False)
def kpis(start: date, end: date, states_sel: Sequence[str], categories_sel: Sequence[str]) -> dict[str, Any]:
    sql = """
    select count(*)                                          as orders,
           coalesce(sum(order_value), 0)                     as gmv,
           coalesce(sum(item_value), 0)                      as merchandise_revenue,
           coalesce(sum(freight_value), 0)                   as freight_revenue,
           count(distinct customer_unique_id)                as customers,
           avg(order_value)                                  as avg_order_value,
           avg(review_score)                                 as avg_review_score,
           avg(case when is_delivered then case when is_late then 1.0 else 0.0 end end) * 100 as late_rate_pct,
           avg(delivery_days)                                as avg_delivery_days
    from marts.fct_orders
    where is_revenue_order
      and purchase_month between %(start)s and %(end)s
      and (%(states)s is null or customer_state = any(%(states)s))
      and (%(categories)s is null or order_id in (
            select i.order_id from marts.fct_order_items i
            where i.category_name = any(%(categories)s)))
    """
    df = _frame(sql, {"start": start, "end": end,
                      "states": list(states_sel) or None,
                      "categories": list(categories_sel) or None})
    return df.iloc[0].to_dict() if not df.empty else {}


@st.cache_data(ttl=300, show_spinner=False)
def monthly(start: date, end: date, states_sel: Sequence[str], categories_sel: Sequence[str]) -> pd.DataFrame:
    sql = """
    select purchase_month as month,
           count(*)                          as orders,
           sum(order_value)                  as gmv,
           avg(order_value)                  as avg_order_value,
           count(distinct customer_unique_id) as customers,
           avg(review_score)                 as avg_review_score,
           avg(case when is_delivered then case when is_late then 1.0 else 0.0 end end) * 100 as late_rate_pct
    from marts.fct_orders
    where is_revenue_order
      and purchase_month between %(start)s and %(end)s
      and (%(states)s is null or customer_state = any(%(states)s))
      and (%(categories)s is null or order_id in (
            select i.order_id from marts.fct_order_items i
            where i.category_name = any(%(categories)s)))
    group by purchase_month
    order by purchase_month
    """
    return _frame(sql, {"start": start, "end": end,
                        "states": list(states_sel) or None,
                        "categories": list(categories_sel) or None})


@st.cache_data(ttl=300, show_spinner=False)
def by_state(start: date, end: date, categories_sel: Sequence[str]) -> pd.DataFrame:
    sql = """
    select customer_state,
           count(*)              as orders,
           sum(order_value)      as gmv,
           avg(order_value)      as avg_order_value,
           count(distinct customer_unique_id) as customers
    from marts.fct_orders
    where is_revenue_order
      and purchase_month between %(start)s and %(end)s
      and (%(categories)s is null or order_id in (
            select i.order_id from marts.fct_order_items i
            where i.category_name = any(%(categories)s)))
    group by customer_state
    order by gmv desc
    """
    return _frame(sql, {"start": start, "end": end, "categories": list(categories_sel) or None})


@st.cache_data(ttl=300, show_spinner=False)
def by_category(start: date, end: date, states_sel: Sequence[str], categories_sel: Sequence[str]) -> pd.DataFrame:
    sql = """
    select i.category_name as category,
           count(distinct i.order_id) as orders,
           count(*)                   as units,
           sum(i.price)               as revenue,
           avg(i.price)               as avg_item_price,
           avg(i.review_score)        as avg_review_score
    from marts.fct_order_items i
    where i.is_revenue_order
      and i.purchase_month between %(start)s and %(end)s
      and (%(states)s is null or i.customer_state = any(%(states)s))
      and (%(categories)s is null or i.category_name = any(%(categories)s))
    group by i.category_name
    order by revenue desc
    """
    return _frame(sql, {"start": start, "end": end,
                        "states": list(states_sel) or None,
                        "categories": list(categories_sel) or None})


@st.cache_data(ttl=300, show_spinner=False)
def rfm_segments() -> pd.DataFrame:
    return _frame("""
        select segment, count(*) as customers, sum(monetary) as monetary,
               avg(recency_days) as avg_recency_days, avg(frequency) as avg_frequency
        from marts.mart_rfm
        group by segment
        order by monetary desc
    """)


@st.cache_data(ttl=300, show_spinner=False)
def rfm_customers(segment: str | None, limit: int = 100) -> pd.DataFrame:
    return _frame("""
        select customer_unique_id, segment, recency_days, frequency, monetary, r_score, f_score, m_score
        from marts.mart_rfm
        where (%(segment)s is null or segment = %(segment)s)
        order by monetary desc
        limit %(limit)s
    """, {"segment": segment, "limit": limit})


@st.cache_data(ttl=300, show_spinner=False)
def cohorts() -> pd.DataFrame:
    return _frame("""
        select cohort_month, cohort_size, month_index, customers, retention_pct
        from marts.mart_cohort_retention
        order by cohort_month, month_index
    """)


@st.cache_data(ttl=300, show_spinner=False)
def top_products(start: date, end: date, categories_sel: Sequence[str], limit: int = 20) -> pd.DataFrame:
    return _frame("""
        select i.product_id, max(i.category_name) as category, count(*) as units,
               sum(i.price) as revenue, avg(i.price) as avg_price,
               avg(i.review_score) as avg_review_score
        from marts.fct_order_items i
        where i.is_revenue_order
          and i.purchase_month between %(start)s and %(end)s
          and (%(categories)s is null or i.category_name = any(%(categories)s))
        group by i.product_id
        order by revenue desc
        limit %(limit)s
    """, {"start": start, "end": end, "categories": list(categories_sel) or None, "limit": limit})


@st.cache_data(ttl=300, show_spinner=False)
def delivery(start: date, end: date, states_sel: Sequence[str]) -> pd.DataFrame:
    return _frame("""
        select customer_state,
               count(*) filter (where is_delivered) as delivered_orders,
               avg(delivery_days) filter (where is_delivered) as avg_delivery_days,
               avg(estimated_days) filter (where is_delivered) as avg_promised_days,
               avg(case when is_delivered then case when is_late then 1.0 else 0.0 end end) * 100 as late_rate_pct,
               avg(review_score) filter (where is_delivered and is_late) as review_when_late,
               avg(review_score) filter (where is_delivered and not is_late) as review_when_on_time
        from marts.fct_orders
        where is_revenue_order
          and purchase_month between %(start)s and %(end)s
          and (%(states)s is null or customer_state = any(%(states)s))
        group by customer_state
        having count(*) filter (where is_delivered) > 0
        order by delivered_orders desc
    """, {"start": start, "end": end, "states": list(states_sel) or None})


@st.cache_data(ttl=300, show_spinner=False)
def payment_mix(start: date, end: date, states_sel: Sequence[str]) -> pd.DataFrame:
    return _frame("""
        select p.payment_type, count(distinct p.order_id) as orders, sum(p.payment_value) as value,
               avg(p.payment_installments) as avg_installments
        from staging.stg_order_payments p
        join marts.fct_orders o on o.order_id = p.order_id
        where o.is_revenue_order
          and o.purchase_month between %(start)s and %(end)s
          and (%(states)s is null or o.customer_state = any(%(states)s))
        group by p.payment_type
        order by value desc
    """, {"start": start, "end": end, "states": list(states_sel) or None})
