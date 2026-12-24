"""Executive overview: the numbers a manager reads first."""
from __future__ import annotations

import plotly.express as px
import streamlit as st

import data
import ui

ui.setup("Executive overview")
st.title("Olist commerce: executive overview")
st.caption(
    "A Brazilian marketplace, Sep 2016 to Oct 2018. Revenue excludes canceled and "
    "unavailable orders, and no product cost exists in this data, so this page reports "
    "revenue, not margin."
)

start, end, states_sel, categories_sel = ui.filters()

kpi = ui.guard(data.kpis, start, end, states_sel, categories_sel)
if not kpi or not kpi.get("orders"):
    st.info("No orders match these filters. Widen the period or clear a filter.")
    st.stop()

ui.kpi_cards([
    ("GMV", ui.money(kpi["gmv"]), "Merchandise plus freight, revenue orders only"),
    ("Orders", ui.number(kpi["orders"]), "Orders placed in the period"),
    ("Average order value", ui.money(kpi["avg_order_value"]), "GMV divided by orders"),
    ("Customers", ui.number(kpi["customers"]), "Distinct people, not order rows"),
    ("Average review", ui.number(kpi["avg_review_score"], 2), "1 to 5, from customer surveys"),
    ("Late deliveries", ui.percent(kpi["late_rate_pct"]), "Delivered after the promised date"),
])

st.divider()

monthly = ui.guard(data.monthly, start, end, states_sel, categories_sel)
left, right = st.columns(2)
with left:
    st.subheader("GMV by month")
    fig = px.line(monthly, x="month", y="gmv", markers=True)
    fig.update_layout(yaxis_title="GMV (R$)", xaxis_title=None, margin=dict(t=10))
    st.plotly_chart(fig, width="stretch")
with right:
    st.subheader("Orders and customers by month")
    fig = px.line(monthly, x="month", y=["orders", "customers"], markers=True)
    fig.update_layout(yaxis_title="Count", xaxis_title=None, legend_title=None, margin=dict(t=10))
    st.plotly_chart(fig, width="stretch")

st.subheader("Where the revenue comes from")
cat = ui.guard(data.by_category, start, end, states_sel, categories_sel)
state = ui.guard(data.by_state, start, end, categories_sel)

left, right = st.columns(2)
with left:
    top_cat = cat.head(12)
    fig = px.bar(top_cat, x="revenue", y="category", orientation="h")
    fig.update_layout(yaxis_title=None, xaxis_title="Revenue (R$)", margin=dict(t=10),
                      yaxis=dict(autorange="reversed"))
    st.plotly_chart(fig, width="stretch")
with right:
    top_state = state.head(12)
    fig = px.bar(top_state, x="gmv", y="customer_state", orientation="h")
    fig.update_layout(yaxis_title=None, xaxis_title="GMV (R$)", margin=dict(t=10),
                      yaxis=dict(autorange="reversed"))
    st.plotly_chart(fig, width="stretch")

st.caption(
    f"Period: {start:%b %Y} to {end:%b %Y}. "
    f"States: {', '.join(states_sel) if states_sel else 'all'}. "
    f"Categories: {len(categories_sel) or 'all'} selected."
)
