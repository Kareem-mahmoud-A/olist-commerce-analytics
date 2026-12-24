"""Delivery promise versus reality, and how customers pay."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import plotly.express as px
import streamlit as st

import data
import ui

ui.setup("Delivery and payments")
st.title("Delivery and payments")
st.caption("Late deliveries damage review scores; this page quantifies by how much.")

start, end, states_sel, categories_sel = ui.filters()

delivery = ui.guard(data.delivery, start, end, states_sel)
if delivery.empty:
    st.info("No delivered orders in this period. Widen the period or clear a filter.")
    st.stop()

weighted_late = (delivery["late_rate_pct"] * delivery["delivered_orders"]).sum() / delivery["delivered_orders"].sum()
late_review = delivery["review_when_late"].mean()
ontime_review = delivery["review_when_on_time"].mean()

ui.kpi_cards([
    ("Delivered orders", ui.number(delivery["delivered_orders"].sum()), None),
    ("Late rate", ui.percent(weighted_late), "Weighted by delivered orders"),
    ("Review when late", ui.number(late_review, 2), "Average of state averages"),
    ("Review when on time", ui.number(ontime_review, 2), "Average of state averages"),
])

left, right = st.columns(2)
with left:
    st.subheader("Promised versus actual delivery days")
    plot = delivery.head(15).melt(
        id_vars=["customer_state"],
        value_vars=["avg_promised_days", "avg_delivery_days"],
        var_name="measure", value_name="days",
    )
    plot["measure"] = plot["measure"].map(
        {"avg_promised_days": "Promised", "avg_delivery_days": "Actual"}
    )
    fig = px.bar(plot, x="customer_state", y="days", color="measure", barmode="group")
    fig.update_layout(xaxis_title=None, yaxis_title="Days", legend_title=None, margin=dict(t=10))
    st.plotly_chart(fig, width="stretch")
with right:
    st.subheader("Late rate by state")
    fig = px.bar(delivery.head(15), x="customer_state", y="late_rate_pct")
    fig.update_layout(xaxis_title=None, yaxis_title="Late rate (%)", margin=dict(t=10))
    st.plotly_chart(fig, width="stretch")

st.dataframe(
    delivery.assign(
        avg_delivery_days=delivery["avg_delivery_days"].round(1),
        avg_promised_days=delivery["avg_promised_days"].round(1),
        late_rate_pct=delivery["late_rate_pct"].round(2),
        review_when_late=delivery["review_when_late"].round(2),
        review_when_on_time=delivery["review_when_on_time"].round(2),
    ),
    width="stretch", hide_index=True,
)

st.subheader("Payment mix")
payments = ui.guard(data.payment_mix, start, end, states_sel)
if payments.empty:
    st.info("No payments in this period.")
else:
    payments = payments.assign(share_pct=100 * payments["value"] / payments["value"].sum())
    fig = px.bar(payments, x="payment_type", y="share_pct")
    fig.update_layout(xaxis_title=None, yaxis_title="Share of value (%)", margin=dict(t=10))
    st.plotly_chart(fig, width="stretch")
    st.dataframe(
        payments.assign(value=payments["value"].round(0),
                        avg_installments=payments["avg_installments"].round(2),
                        share_pct=payments["share_pct"].round(2)),
        width="stretch", hide_index=True,
    )
