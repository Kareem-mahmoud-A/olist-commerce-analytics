"""Delivery promise versus reality, and how customers pay."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import data
import ui

ui.setup("Delivery and payments")
header = st.container()
start, end, states_sel, categories_sel = ui.filters()
with header:
    ui.topbar(
        "Delivery and payments",
        "What a late delivery costs in satisfaction, and how the money arrives.",
        f"{start:%b %Y} – {end:%b %Y}",
    )

delivery = ui.guard(data.delivery, start, end, states_sel)
if delivery.empty:
    ui.empty("No delivered orders in this period. Widen the period or clear a filter.")

weighted_late = (delivery["late_rate_pct"] * delivery["delivered_orders"]).sum() / delivery["delivered_orders"].sum()
late_review = delivery["review_when_late"].mean()
ontime_review = delivery["review_when_on_time"].mean()

ui.kpi_cards([
    ("Delivered orders", ui.number(delivery["delivered_orders"].sum()), "Orders with a delivery date"),
    ("Late rate", ui.percent(weighted_late), "Weighted by delivered orders"),
    ("Review when late", ui.number(late_review, 2), f"{abs(ontime_review - late_review):.2f} points below on-time"),
    ("Review when on time", ui.number(ontime_review, 2), "Average of the state averages"),
])

ui.section("Promised versus actual delivery",
           "Days from purchase to the door, against the date promised at purchase, for the largest states.")
top_states = delivery.head(12)
plot = top_states.melt(id_vars=["customer_state"],
                       value_vars=["avg_promised_days", "avg_delivery_days"],
                       var_name="measure", value_name="days")
plot["measure"] = plot["measure"].map({"avg_promised_days": "Promised", "avg_delivery_days": "Actual"})
fig = px.bar(plot, x="customer_state", y="days", color="measure", barmode="group",
             color_discrete_map={"Promised": ui.MUTED, "Actual": ui.ACCENT})
fig.update_traces(marker_line_width=0)
fig.update_layout(xaxis_title=None, yaxis_title=None, bargap=0.28, bargroupgap=0.08)
ui.show(fig, 340)

ui.section("What lateness costs, state by state",
           "Each row is a state, ordered by how often it is late. The two dots are the average review "
           "score when a delivery was late and when it was on time; the line between them is the cost.")
gap = delivery.head(12).sort_values("late_rate_pct")
fig = go.Figure()
for _, row in gap.iterrows():
    fig.add_trace(go.Scatter(
        x=[row["review_when_late"], row["review_when_on_time"]],
        y=[row["customer_state"], row["customer_state"]],
        mode="lines", line=dict(color="#2A3444", width=3),
        showlegend=False, hoverinfo="skip",
    ))
fig.add_trace(go.Scatter(
    x=gap["review_when_late"], y=gap["customer_state"], mode="markers", name="When late",
    marker=dict(color="#F0883E", size=10, line=dict(color=ui.BG, width=1)),
    hovertemplate="%{y}: %{x:.2f} when late<extra></extra>",
))
fig.add_trace(go.Scatter(
    x=gap["review_when_on_time"], y=gap["customer_state"], mode="markers", name="When on time",
    marker=dict(color=ui.ACCENT, size=10, line=dict(color=ui.BG, width=1)),
    hovertemplate="%{y}: %{x:.2f} when on time<extra></extra>",
))
fig.update_layout(xaxis=dict(range=[1.4, 4.8], tickformat=".1f", showgrid=True),
                  yaxis=dict(title=None, type="category"))
ui.show(fig, 380)

left, right = st.columns([1, 1.2], gap="medium")
with left:
    payments = ui.guard(data.payment_mix, start, end, states_sel)
    ui.section("Payment mix", "Share of payment value by method.")
    if payments.empty:
        st.info("No payments in this period.")
    else:
        fig = px.pie(payments, names="payment_type", values="value", hole=0.62,
                     color_discrete_sequence=ui.SERIES)
        fig.update_traces(textinfo="percent", textposition="outside",
                          marker=dict(line=dict(color=ui.BG, width=2)))
        fig.update_layout(margin=dict(l=10, r=10, t=20, b=10))
        ui.show(fig, 300)
with right:
    ui.section("Delivery by state", "The same measures in numbers, largest states first.")
    st.dataframe(
        delivery.head(14)[["customer_state", "delivered_orders", "avg_delivery_days",
                           "avg_promised_days", "late_rate_pct", "review_when_late", "review_when_on_time"]],
        width="stretch", hide_index=True, height=300,
        column_config={
            "customer_state": "State",
            "delivered_orders": st.column_config.NumberColumn("Delivered", format="%d"),
            "avg_delivery_days": st.column_config.NumberColumn("Actual days", format="%.1f"),
            "avg_promised_days": st.column_config.NumberColumn("Promised days", format="%.1f"),
            "late_rate_pct": st.column_config.NumberColumn("Late %", format="%.1f%%"),
            "review_when_late": st.column_config.NumberColumn("Review late", format="%.2f"),
            "review_when_on_time": st.column_config.NumberColumn("Review on time", format="%.2f"),
        },
    )

ui.footer(start, end, states_sel, categories_sel)
