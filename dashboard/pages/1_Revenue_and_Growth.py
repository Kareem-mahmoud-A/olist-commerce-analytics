"""Revenue trend, growth and concentration."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import plotly.express as px
import streamlit as st

import data
import ui

ui.setup("Revenue and growth")
st.title("Revenue and growth")
st.caption("Monthly revenue, month-on-month growth, and how concentrated the revenue is.")

start, end, states_sel, categories_sel = ui.filters()
monthly = ui.guard(data.monthly, start, end, states_sel, categories_sel)
if monthly.empty:
    st.info("No orders in this period. Widen the period or clear a filter.")
    st.stop()

monthly = monthly.assign(
    mom_growth_pct=monthly["gmv"].pct_change() * 100,
    avg_order_value=monthly["avg_order_value"].astype(float),
)

ui.kpi_cards([
    ("Total GMV", ui.money(monthly["gmv"].sum()), None),
    ("Best month", ui.money(monthly["gmv"].max()), monthly.loc[monthly["gmv"].idxmax(), "month"].strftime("%b %Y")),
    ("Months with growth", f"{(monthly['mom_growth_pct'] > 0).sum()} of {len(monthly) - 1}", "Month on month"),
    ("Average order value", ui.money(monthly["avg_order_value"].mean()), "Average of monthly values"),
])

st.subheader("GMV and month-on-month growth")
fig = px.bar(monthly, x="month", y="gmv", labels={"gmv": "GMV (R$)"})
fig.add_scatter(x=monthly["month"], y=monthly["mom_growth_pct"], name="MoM growth %", yaxis="y2", mode="lines+markers")
fig.update_layout(
    yaxis=dict(title="GMV (R$)"),
    yaxis2=dict(title="Growth %", overlaying="y", side="right", showgrid=False),
    xaxis_title=None, legend_title=None, margin=dict(t=10),
)
st.plotly_chart(fig, width="stretch")

st.subheader("Revenue concentration by state")
state = ui.guard(data.by_state, start, end, categories_sel)
state = state.assign(share_pct=100 * state["gmv"] / state["gmv"].sum())
st.dataframe(
    state.assign(
        gmv=state["gmv"].round(0),
        share_pct=state["share_pct"].round(2),
        avg_order_value=state["avg_order_value"].round(2),
    ),
    width="stretch", hide_index=True,
)
st.caption(
    f"Top three states carry {state['share_pct'].head(3).sum():.1f}% of GMV in this period. "
    "The concentration is a fact about the data, not a recommendation."
)
