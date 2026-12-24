"""Shared page furniture: filters, KPI cards and error handling."""
from __future__ import annotations

from datetime import date

import streamlit as st

import data

DATA_NOTE = (
    "Source: Olist Brazilian E-Commerce Public Dataset (CC BY-NC-SA 4.0). "
    "Revenue excludes canceled and unavailable orders. "
    "2017-01 to 2018-08 are the complete months."
)


def setup(title: str) -> None:
    st.set_page_config(page_title=f"{title} | Olist analytics", page_icon=":bar_chart:", layout="wide")


def filters() -> tuple[date, date, list[str], list[str]]:
    """Sidebar filters shared by every page. Returns month start/end and selections."""
    st.sidebar.title("Filters")
    try:
        all_months = data.months()
        all_states = data.states()
        all_categories = data.categories()
    except data.DataUnavailable as exc:
        st.error(f"The warehouse is not reachable. {exc}")
        st.info("Start it with `python scripts/db.py up`, then `make ingest && make dbt`.")
        st.stop()

    if not all_months:
        st.error("The warehouse is empty: run `make ingest && make dbt` first.")
        st.stop()

    default_start = date(2017, 1, 1) if date(2017, 1, 1) in all_months else all_months[0]
    default_end = date(2018, 8, 1) if date(2018, 8, 1) in all_months else all_months[-1]

    period = st.sidebar.select_slider(
        "Period",
        options=all_months,
        value=(default_start, default_end),
        format_func=lambda d: d.strftime("%b %Y"),
        help="Complete months are Jan 2017 to Aug 2018; the edges of the extract are partial.",
    )
    start, end = period if isinstance(period, tuple) else (period, period)

    states_sel = st.sidebar.multiselect(
        "Customer state", all_states, default=[], placeholder="All states"
    )
    categories_sel = st.sidebar.multiselect(
        "Product category", all_categories, default=[], placeholder="All categories"
    )
    st.sidebar.caption(DATA_NOTE)
    return start, end, states_sel, categories_sel


def guard(fn, *args, **kwargs):
    """Call a data function and turn a warehouse failure into a readable message."""
    try:
        return fn(*args, **kwargs)
    except data.DataUnavailable as exc:
        st.error(f"Could not load this view: {exc}")
        st.stop()


def kpi_cards(items: list[tuple[str, str, str | None]]) -> None:
    cols = st.columns(len(items))
    for col, (label, value, help_text) in zip(cols, items):
        col.metric(label, value, help=help_text)


def money(value: float | None) -> str:
    if value is None:
        return "-"
    if value >= 1_000_000:
        return f"R$ {value / 1_000_000:.2f}m"
    if value >= 1_000:
        return f"R$ {value / 1_000:.1f}k"
    return f"R$ {value:,.2f}"


def number(value: float | None, digits: int = 0) -> str:
    if value is None:
        return "-"
    return f"{value:,.{digits}f}"


def percent(value: float | None, digits: int = 1) -> str:
    if value is None:
        return "-"
    return f"{value:.{digits}f}%"
