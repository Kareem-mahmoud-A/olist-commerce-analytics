"""Executive overview."""
from __future__ import annotations

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import data
import ui

ui.setup("Executive overview")
header = st.container()
start, end, states_sel, categories_sel = ui.filters()
with header:
    ui.topbar(
        "Executive overview",
        "Revenue, demand and service quality for the marketplace, over the selected period.",
        f"{start:%b %Y} – {end:%b %Y}",
    )

kpi = ui.guard(data.kpis, start, end, states_sel, categories_sel)
if not kpi or not kpi.get("orders"):
    ui.empty("No orders match these filters. Widen the period or clear a filter.")

months_selected = (end.year * 12 + end.month) - (start.year * 12 + start.month) + 1
prev_end = ui.shift_months(start, -1)
prev_start = ui.shift_months(prev_end, -(months_selected - 1))
prev = ui.guard(data.kpis, prev_start, prev_end, states_sel, categories_sel) or {}

comparable = ui.comparable(prev_start)
ui.kpi_cards([
    ("GMV", ui.money(kpi["gmv"]), "Merchandise plus freight on revenue orders",
     ui.change(kpi["gmv"], prev.get("gmv"), comparable)),
    ("Orders", ui.number(kpi["orders"]), "Orders placed in the period",
     ui.change(kpi["orders"], prev.get("orders"), comparable)),
    ("Avg order value", ui.money(kpi["avg_order_value"]), "GMV divided by orders",
     ui.change(kpi["avg_order_value"], prev.get("avg_order_value"), comparable)),
    ("Customers", ui.number(kpi["customers"]), "Distinct people, not order rows",
     ui.change(kpi["customers"], prev.get("customers"), comparable)),
    ("Average review", ui.number(kpi["avg_review_score"], 2), "1 to 5, customer surveys"),
    ("Late deliveries", ui.percent(kpi["late_rate_pct"]), "Delivered after the promised date"),
])

monthly = ui.guard(data.monthly, start, end, states_sel, categories_sel)

ui.section("Revenue trend", "Monthly GMV across the selected period.")
left, right = st.columns([1.55, 1], gap="medium")
with left:
    fig = px.area(monthly, x="month", y="gmv")
    fig.update_traces(line=dict(color=ui.ACCENT, width=2), fillcolor=ui.ACCENT_SOFT)
    fig.update_layout(xaxis_title=None, yaxis_title=None, showlegend=False)
    fig.update_yaxes(tickprefix="R$ ", tickformat="~s")
    ui.show(fig, 320)
with right:
    state = ui.guard(data.by_state, start, end, categories_sel).head(10).iloc[::-1]
    fig = px.bar(state, x="gmv", y="customer_state", orientation="h")
    fig.update_traces(marker_color=ui.ACCENT, marker_line_width=0)
    fig.update_layout(xaxis_title=None, yaxis_title=None, showlegend=False)
    fig.update_xaxes(tickprefix="R$ ", tickformat="~s")
    ui.show(fig, 320)

ui.section("Demand", "Orders and the number of distinct customers buying each month.")
left, right = st.columns([1.35, 1], gap="medium")
with left:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=monthly["month"], y=monthly["orders"], name="Orders",
                             line=dict(color=ui.ACCENT, width=2), mode="lines+markers",
                             marker=dict(size=4)))
    fig.add_trace(go.Scatter(x=monthly["month"], y=monthly["customers"], name="Customers",
                             line=dict(color="#2DD4BF", width=2, dash="dot"),
                             mode="lines+markers", marker=dict(size=4)))
    fig.update_layout(xaxis_title=None, yaxis_title=None, hovermode="x unified")
    ui.show(fig, 300)
with right:
    cat = ui.guard(data.by_category, start, end, states_sel, categories_sel).head(10)
    fig = px.treemap(cat, path=["category"], values="revenue", color="revenue",
                     color_continuous_scale=[[0, "#22303F"], [1, ui.ACCENT]])
    fig.update_traces(textinfo="label", marker_line_color=ui.BG, marker_line_width=3,
                      textfont=dict(size=12, color=ui.TEXT), pathbar=dict(visible=False),
                      root_color=ui.BG, tiling=dict(pad=2))
    fig.update_layout(coloraxis_showscale=False, margin=dict(l=6, r=6, t=10, b=6))
    ui.show(fig, 300)

ui.footer(start, end, states_sel, categories_sel)
