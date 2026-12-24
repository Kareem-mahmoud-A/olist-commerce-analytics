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
header = st.container()
start, end, states_sel, categories_sel = ui.filters()
with header:
    ui.topbar(
        "Customers: value and retention",
        "RFM segments and monthly cohorts, computed per person and measured from the last purchase in the extract.",
        f"{start:%b %Y} – {end:%b %Y}",
    )

segments = ui.guard(data.rfm_segments)
if segments.empty:
    ui.empty("No customers in the warehouse yet.")

segments = segments.assign(share_pct=100 * segments["customers"] / segments["customers"].sum())
cohorts = ui.guard(data.cohorts)
# Pooled, not the mean of cohort rates: a one-person cohort at 100% would
# outweigh a 6,000-person cohort at 0.4%.
_month_one = cohorts[cohorts["month_index"] == 1] if not cohorts.empty else cohorts
month_one = (100 * _month_one["customers"].sum() / _month_one["cohort_size"].sum()
             if not _month_one.empty else None)

ui.kpi_cards([
    ("Customers", ui.number(segments["customers"].sum()), "People with at least one revenue order"),
    ("Repeat customers", ui.percent(100 * segments.loc[segments["avg_frequency"] > 1, "customers"].sum()
                                    / segments["customers"].sum()), "Share with more than one order"),
    ("Month-1 retention", ui.percent(month_one), "Pooled share who buy again the month after their first purchase"),
    ("Champions", ui.number(segments.loc[segments["segment"] == "Champions", "customers"].sum()),
     "Four or more orders and recent activity"),
])

ui.section("Segments", "Every customer is placed in one segment; the two charts show the same split by people and by revenue.")
left, right = st.columns([1.25, 1], gap="medium")
with left:
    ordered = segments.sort_values("customers")
    fig = px.bar(ordered, x="customers", y="segment", orientation="h")
    fig.update_traces(marker_color=ui.ACCENT, marker_line_width=0)
    fig.update_layout(xaxis_title=None, yaxis_title=None, showlegend=False)
    ui.show(fig, 330)
with right:
    donut = segments.assign(
        label=segments["segment"] + " · "
        + (100 * segments["monetary"] / segments["monetary"].sum()).round(1).astype(str) + "%"
    )
    fig = px.pie(donut, names="label", values="monetary", hole=0.62,
                 color_discrete_sequence=ui.SERIES)
    fig.update_traces(textinfo="none", marker=dict(line=dict(color=ui.BG, width=2)),
                      sort=False)
    fig.update_layout(showlegend=True, margin=dict(l=10, r=10, t=30, b=10),
                      legend=dict(orientation="v", yanchor="middle", y=0.5, x=1.0,
                                  font=dict(size=11)))
    ui.show(fig, 330)

st.dataframe(
    segments.assign(monetary=segments["monetary"].round(0),
                    avg_recency_days=segments["avg_recency_days"].round(0),
                    avg_frequency=segments["avg_frequency"].round(2),
                    share_pct=segments["share_pct"].round(2)),
    width="stretch", hide_index=True,
    column_config={
        "segment": "Segment",
        "customers": st.column_config.NumberColumn("Customers", format="%d"),
        "monetary": st.column_config.NumberColumn("Revenue", format="R$ %.0f"),
        "avg_recency_days": st.column_config.NumberColumn("Days since last order", format="%.0f"),
        "avg_frequency": st.column_config.NumberColumn("Orders per customer", format="%.2f"),
        "share_pct": st.column_config.NumberColumn("Share of customers", format="%.1f%%"),
    },
)

ui.section("Cohort retention",
           "Each row is the month a customer first bought; columns count months forward. Cells are the "
           "share of that cohort buying in that month, in percent: 100 means the whole cohort in its first "
           "month, 0.4 means four in a thousand a month later. Cohorts under 100 customers are omitted.")
if cohorts.empty:
    st.info("No cohort data for this warehouse.")
    st.stop()

big = cohorts[cohorts["cohort_size"] >= 100]
pivot = big.pivot_table(index="cohort_month", columns="month_index", values="retention_pct")
pivot = pivot.loc[:, [c for c in pivot.columns if c <= 12]]
fig = px.imshow(pivot, text_auto=".1f", aspect="auto",
                color_continuous_scale=[[0, "#131820"], [1, ui.ACCENT]])
fig.update_traces(textfont=dict(size=9, color=ui.MUTED_2))
fig.update_coloraxes(cmin=0, cmax=3)
fig.update_layout(xaxis_title="Months since first purchase", yaxis_title=None,
                  coloraxis_showscale=False,
                  yaxis=dict(type="category", gridcolor="rgba(0,0,0,0)"),
                  xaxis=dict(gridcolor="rgba(0,0,0,0)"))
ui.show(fig, 430)

ui.section("Highest-value customers", "Top 100 by lifetime value in the selected segment.")
segments_list = ["All"] + sorted(segments["segment"].tolist())
segment = st.selectbox("Segment", segments_list)
customers = ui.guard(data.rfm_customers, None if segment == "All" else segment, 100)
if customers.empty:
    st.info("No customers in that segment.")
else:
    st.dataframe(
        customers.assign(monetary=customers["monetary"].round(2)),
        width="stretch", hide_index=True, height=320,
        column_config={
            "customer_unique_id": "Customer",
            "segment": "Segment",
            "recency_days": st.column_config.NumberColumn("Days since last order", format="%d"),
            "frequency": st.column_config.NumberColumn("Orders", format="%d"),
            "monetary": st.column_config.NumberColumn("Lifetime value", format="R$ %.2f"),
            "r_score": "R", "f_score": "F", "m_score": "M",
        },
    )

ui.footer(start, end, states_sel, categories_sel)
