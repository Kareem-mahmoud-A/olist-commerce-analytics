"""Design system for the dashboard: palette, typography, cards, charts, states.

Everything visual lives here so the pages stay about content. The numbers come
from `data.py` unchanged; this module only decides how they look.
"""
from __future__ import annotations

from datetime import date

import plotly.graph_objects as go
import streamlit as st

import data

# ---------------------------------------------------------------- palette
BG = "#0E1116"
SURFACE = "#151A21"
SURFACE_2 = "#1B222B"
BORDER = "#232B36"
GRID = "#1E2632"
TEXT = "#E8ECF2"
MUTED = "#8C97A8"
MUTED_2 = "#B9C2CF"
ACCENT = "#4F8CFF"
ACCENT_SOFT = "rgba(79, 140, 255, 0.16)"
POSITIVE = "#3FB950"
NEGATIVE = "#F85149"
SERIES = [ACCENT, "#2DD4BF", "#8B7CF6", "#E3B341", "#7A8699", "#F0883E"]

FONT = ('ui-sans-serif, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", '
        'Arial, sans-serif')

DATA_NOTE = (
    "Source: Olist Brazilian E-Commerce Public Dataset (CC BY-NC-SA 4.0). "
    "Revenue excludes canceled and unavailable orders. "
    "2017-01 to 2018-08 are the complete months."
)

CSS = f"""
<style>
  /* ---------- shell ---------- */
  header[data-testid="stHeader"], div[data-testid="stToolbar"],
  div[data-testid="stDecoration"], footer {{ display: none !important; }}
  #MainMenu {{ visibility: hidden; }}
  .stApp {{ background: {BG}; }}
  .block-container {{ padding: 1.4rem 2.2rem 3rem 2.2rem; max-width: 1480px; }}
  html, body, [class*="css"] {{ font-family: {FONT}; }}
  p, li, span, label {{ color: {MUTED_2}; }}
  h1, h2, h3, h4 {{ color: {TEXT}; letter-spacing: -0.01em; font-weight: 600; }}
  a {{ color: {ACCENT}; }}

  /* ---------- sidebar ---------- */
  section[data-testid="stSidebar"] {{
      background: {SURFACE}; border-right: 1px solid {BORDER};
  }}
  section[data-testid="stSidebar"] > div {{ padding-top: 1.1rem; }}
  section[data-testid="stSidebar"] a {{
      border-radius: 8px; color: {MUTED_2}; font-size: 0.9rem; padding: 0.35rem 0.6rem;
      transition: background 120ms ease, color 120ms ease;
  }}
  section[data-testid="stSidebar"] a:hover {{ background: {SURFACE_2}; color: {TEXT}; }}
  section[data-testid="stSidebar"] a[aria-current="page"] {{
      background: {ACCENT_SOFT}; color: {TEXT}; font-weight: 600;
      box-shadow: inset 2px 0 0 {ACCENT};
  }}

  /* ---------- topbar ---------- */
  .app-topbar {{
      display: flex; align-items: baseline; justify-content: space-between;
      gap: 1rem; padding-bottom: 0.9rem; margin-bottom: 0.4rem;
      border-bottom: 1px solid {BORDER};
  }}
  .app-eyebrow {{
      font-size: 0.72rem; letter-spacing: 0.14em; text-transform: uppercase;
      color: {MUTED}; margin: 0 0 0.35rem 0;
  }}
  h1 {{ font-size: 1.7rem !important; font-weight: 600 !important; color: {TEXT} !important;
       padding: 0 !important; margin: 0.1rem 0 0.2rem 0 !important; line-height: 1.2; }}
  .topbar-rule {{ height: 1px; background: {BORDER}; margin: 0.2rem 0 0.9rem 0; }}
  .app-sub {{ font-size: 0.88rem; color: {MUTED}; margin: 0.35rem 0 0 0; max-width: 70ch; }}
  .app-meta {{ font-size: 0.78rem; color: {MUTED}; text-align: right; white-space: nowrap; }}

  /* ---------- sections ---------- */
  .section-head {{ margin: 1.6rem 0 0.55rem 0; }}
  .section-title {{ font-size: 1rem; font-weight: 600; color: {TEXT}; margin: 0; }}
  .section-note {{ font-size: 0.82rem; color: {MUTED}; margin: 0.2rem 0 0 0; }}

  /* ---------- KPI cards ---------- */
  div[data-testid="stMetric"] {{
      background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 12px;
      padding: 0.95rem 1.05rem; height: 100%;
      transition: border-color 140ms ease, background 140ms ease;
  }}
  div[data-testid="stMetric"]:hover {{ border-color: #33415A; background: {SURFACE_2}; }}
  div[data-testid="stMetricLabel"] p {{
      font-size: 0.74rem !important; letter-spacing: 0.08em; text-transform: uppercase;
      color: {MUTED} !important; font-weight: 500;
  }}
  div[data-testid="stMetricValue"] {{ font-size: 1.72rem; font-weight: 600; color: {TEXT}; }}
  div[data-testid="stMetricDelta"] {{ font-size: 0.8rem; }}

  /* ---------- controls ---------- */
  div[data-testid="stSelectbox"] div[data-baseweb="select"] > div,
  div[data-testid="stMultiSelect"] div[data-baseweb="select"] > div {{
      background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 8px;
      min-height: 2.4rem; transition: border-color 120ms ease;
  }}
  div[data-testid="stSelectbox"] div[data-baseweb="select"] > div:hover,
  div[data-testid="stMultiSelect"] div[data-baseweb="select"] > div:hover {{ border-color: #33415A; }}
  div[data-testid="stSelectSlider"] {{ padding-top: 0.2rem; }}
  div[data-testid="stSlider"] div[role="slider"] {{ box-shadow: 0 0 0 4px {ACCENT_SOFT}; }}
  label[data-testid="stWidgetLabel"] p {{
      font-size: 0.74rem; letter-spacing: 0.08em; text-transform: uppercase; color: {MUTED};
  }}

  /* ---------- dataframes ---------- */
  div[data-testid="stDataFrame"] {{
      border: 1px solid {BORDER}; border-radius: 12px; overflow: hidden; background: {SURFACE};
  }}
  div[data-testid="stDataFrame"] * {{ font-family: {FONT}; font-size: 0.84rem; }}

  /* ---------- charts ---------- */
  div[data-testid="stPlotlyChart"] {{
      background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 12px;
      padding: 0.55rem 0.7rem 0.2rem 0.7rem;
      transition: border-color 140ms ease;
  }}
  div[data-testid="stPlotlyChart"]:hover {{ border-color: #33415A; }}
  div[data-testid="stPlotlyChart"] .modebar {{ display: none !important; }}

  /* ---------- states ---------- */
  div[data-testid="stAlert"] {{ border-radius: 10px; border: 1px solid {BORDER}; background: {SURFACE}; }}
  hr {{ border-color: {BORDER}; }}
  div[data-testid="stCaptionContainer"] p {{ color: {MUTED}; font-size: 0.78rem; }}
</style>
"""


def setup(title: str) -> None:
    st.set_page_config(
        page_title=f"{title} · Olist analytics",
        page_icon=":bar_chart:",
        layout="wide",
        # auto: expanded on desktop, collapsed on narrow screens so the page is usable
        initial_sidebar_state="auto",
    )
    st.markdown(CSS, unsafe_allow_html=True)


def topbar(title: str, subtitle: str, meta: str = "") -> None:
    """Page header: eyebrow, real st.title (kept as a title element), subtitle, period."""
    left, right = st.columns([3, 1], gap="medium")
    with left:
        st.markdown('<p class="app-eyebrow">Olist marketplace · commerce analytics</p>',
                    unsafe_allow_html=True)
        st.title(title)
        st.markdown(f'<p class="app-sub">{subtitle}</p>', unsafe_allow_html=True)
    with right:
        st.markdown(f'<div class="app-meta">{meta}</div>', unsafe_allow_html=True)
    st.markdown('<div class="topbar-rule"></div>', unsafe_allow_html=True)


def section(title: str, note: str = "") -> None:
    note_html = f'<p class="section-note">{note}</p>' if note else ""
    st.markdown(
        f'<div class="section-head"><p class="section-title">{title}</p>{note_html}</div>',
        unsafe_allow_html=True,
    )


def shift_months(value: date, months: int) -> date:
    index = value.year * 12 + (value.month - 1) + months
    return date(index // 12, index % 12 + 1, 1)


def filters() -> tuple[date, date, list[str], list[str]]:
    """Global filters, rendered as a single row under the page header."""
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

    period_col, state_col, category_col = st.columns([1.4, 1, 1])
    with period_col:
        period = st.select_slider(
            "Period",
            options=all_months,
            value=(default_start, default_end),
            format_func=lambda d: d.strftime("%b %Y"),
            help="Complete months are Jan 2017 to Aug 2018; the edges of the extract are partial.",
        )
    with state_col:
        states_sel = st.multiselect("Customer state", all_states, default=[], placeholder="All states")
    with category_col:
        categories_sel = st.multiselect("Product category", all_categories, default=[], placeholder="All categories")

    start, end = period if isinstance(period, tuple) else (period, period)
    return start, end, states_sel, categories_sel


def guard(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except data.DataUnavailable as exc:
        st.error(f"Could not load this view: {exc}")
        st.stop()


def kpi_cards(items: list[tuple]) -> None:
    """items: (label, value, help) or (label, value, help, delta, delta_color)."""
    cols = st.columns(len(items), gap="small")
    for col, item in zip(cols, items):
        label, value, help_text = item[0], item[1], item[2]
        delta = item[3] if len(item) > 3 else None
        delta_colour = item[4] if len(item) > 4 else "normal"
        col.metric(label, value, delta=delta, delta_color=delta_colour, help=help_text)


def chart(fig: go.Figure, height: int = 330) -> go.Figure:
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, size=12, color=MUTED_2),
        margin=dict(l=8, r=14, t=34, b=44),
        height=height,
        hoverlabel=dict(bgcolor=SURFACE_2, bordercolor=BORDER,
                        font=dict(color=TEXT, size=12, family=FONT)),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0,
                    bgcolor="rgba(0,0,0,0)", font=dict(color=MUTED, size=11)),
        xaxis=dict(gridcolor=GRID, zeroline=False, linecolor=BORDER,
                   tickfont=dict(color=MUTED, size=11), showspikes=False,
                   automargin=True),
        yaxis=dict(gridcolor=GRID, zeroline=False, linecolor=BORDER,
                   tickfont=dict(color=MUTED, size=11), automargin=True),
        title=dict(font=dict(size=12, color=MUTED_2), x=0, xanchor="left", y=0.98),
    )
    return fig


def show(fig: go.Figure, height: int = 330) -> None:
    st.plotly_chart(chart(fig, height), config={"displayModeBar": False, "responsive": True},
                    width="stretch")


def empty(message: str) -> None:
    st.info(message)
    st.stop()


def footer(start: date, end: date, states_sel: list[str], categories_sel: list[str]) -> None:
    st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
    st.caption(
        f"Period {start:%b %Y} – {end:%b %Y} · "
        f"states: {', '.join(states_sel) if states_sel else 'all'} · "
        f"categories: {len(categories_sel) or 'all'}. {DATA_NOTE}"
    )


def money(value: float | None) -> str:
    if value is None:
        return "—"
    if abs(value) >= 1_000_000:
        return f"R$ {value / 1_000_000:.2f}m"
    if abs(value) >= 1_000:
        return f"R$ {value / 1_000:.1f}k"
    return f"R$ {value:,.2f}"


def number(value: float | None, digits: int = 0) -> str:
    return "—" if value is None else f"{value:,.{digits}f}"


def percent(value: float | None, digits: int = 1) -> str:
    return "—" if value is None else f"{value:.{digits}f}%"


FIRST_COMPLETE_MONTH = date(2017, 1, 1)


def comparable(previous_start: date) -> bool:
    """A change is only shown when the previous window is fully inside the
    complete-months range. Comparing against the sparse 2016 tail would produce
    a mathematically correct but meaningless percentage."""
    return previous_start >= FIRST_COMPLETE_MONTH


def change(current: float | None, previous: float | None, is_comparable: bool) -> str | None:
    if not is_comparable or not previous or current is None or previous == 0:
        return None
    delta = 100 * (current - previous) / previous
    return f"{delta:+.1f}% vs previous period"
