"""Customer value and retention."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import plotly.express as px
import streamlit as st

import data
import ui

ui.setup("Customers")
st.title("Customers: value and retention")
st.caption(
    "RFM segments and monthly cohorts, computed on customer_unique_id (the person). "
    "Recency is measured from the last purchase date in the extract, not from today."
)

start, end, states_sel, categories_sel = ui.filters()

segments = ui.guard(data.rfm_segments)
if segments.empty:
    st.info("No customers in the warehouse yet.")
    st.stop()

segments = segments.assign(share_pct=100 * segments["customers"] / segments["customers"].sum())
left, right = st.columns(2)
with left:
    st.subheader("Customers by segment")
    fig = px.bar(segments, x="customers", y="segment", orientation="h",
                 hover_data={"share_pct": ":.1f"})
    fig.update_layout(yaxis_title=None, xaxis_title="Customers",
                      yaxis=dict(autorange="reversed"), margin=dict(t=10))
    st.plotly_chart(fig, width="stretch")
with right:
    st.subheader("Revenue by segment")
    fig = px.bar(segments, x="monetary", y="segment", orientation="h")
    fig.update_layout(yaxis_title=None, xaxis_title="Lifetime value (R$)",
                      yaxis=dict(autorange="reversed"), margin=dict(t=10))
    st.plotly_chart(fig, width="stretch")

st.dataframe(
    segments.assign(monetary=segments["monetary"].round(0),
                    avg_recency_days=segments["avg_recency_days"].round(1),
                    avg_frequency=segments["avg_frequency"].round(2),
                    share_pct=segments["share_pct"].round(2)),
    width="stretch", hide_index=True,
)

st.subheader("Cohort retention")
st.caption(
    "Each row is the month a customer first bought. Month 0 is that month; "
    "later columns show how many of the same cohort bought again."
)
cohorts = ui.guard(data.cohorts)
if cohorts.empty:
    st.info("No cohort data for this warehouse.")
    st.stop()

pivot = cohorts.pivot_table(index="cohort_month", columns="month_index", values="retention_pct")
pivot = pivot.loc[:, [c for c in pivot.columns if c <= 12]]
fig = px.imshow(pivot, text_auto=".1f", aspect="auto", color_continuous_scale="Blues",
                labels=dict(x="Months since first purchase", y="Cohort", color="Retained %"))
fig.update_layout(margin=dict(t=10), yaxis=dict(type="category"))
st.plotly_chart(fig, width="stretch")

first_month = cohorts[cohorts["month_index"] == 1]
if not first_month.empty:
    st.caption(
        f"Average share of a cohort that buys again in month 1: "
        f"{first_month['retention_pct'].mean():.1f}%. "
        "This is a repeat-purchase rate, not a subscription renewal."
    )

st.subheader("Highest-value customers")
segment = st.selectbox("Segment", ["All"] + sorted(segments["segment"].tolist()))
customers = ui.guard(data.rfm_customers, None if segment == "All" else segment, 100)
if customers.empty:
    st.info("No customers in that segment.")
else:
    st.dataframe(customers.assign(monetary=customers["monetary"].round(2)), width="stretch",
                 hide_index=True)
