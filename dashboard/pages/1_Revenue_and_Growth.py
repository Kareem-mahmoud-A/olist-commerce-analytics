"""Revenue trend, growth and concentration."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import data
import ui

ui.setup("Revenue and growth")
header = st.container()
start, end, states_sel, categories_sel = ui.filters()
with header:
    ui.topbar(
        "Revenue and growth",
        "How revenue moves month to month, and how concentrated it is across states.",
        f"{start:%b %Y} – {end:%b %Y}",
    )

monthly = ui.guard(data.monthly, start, end, states_sel, categories_sel)
if monthly.empty:
    ui.empty("No orders in this period. Widen the period or clear a filter.")

monthly = monthly.assign(mom_growth_pct=monthly["gmv"].pct_change() * 100)
best = monthly.loc[monthly["gmv"].idxmax()]

ui.kpi_cards([
    ("Total GMV", ui.money(monthly["gmv"].sum()), "Sum of the selected months"),
    ("Best month", ui.money(best["gmv"]), best["month"].strftime("%B %Y")),
    ("Growing months", f"{int((monthly['mom_growth_pct'] > 0).sum())} of {len(monthly) - 1}",
     "Months with higher GMV than the month before"),
    ("Average order value", ui.money(monthly["avg_order_value"].mean()), "Mean of the monthly values"),
])

ui.section("Monthly GMV and month-on-month change",
           "Bars are GMV; the line is the percentage change against the previous month.")
fig = go.Figure()
fig.add_trace(go.Bar(x=monthly["month"], y=monthly["gmv"], name="GMV",
                     marker=dict(color=ui.ACCENT, line_width=0), yaxis="y"))
fig.add_trace(go.Scatter(x=monthly["month"], y=monthly["mom_growth_pct"], name="MoM growth %",
                         line=dict(color="#2DD4BF", width=2), mode="lines+markers",
                         marker=dict(size=4), yaxis="y2"))
fig.update_layout(
    yaxis=dict(title=None, tickprefix="R$ ", tickformat="~s"),
    yaxis2=dict(title=None, overlaying="y", side="right", showgrid=False,
                ticksuffix="%", tickfont=dict(color=ui.MUTED)),
    xaxis_title=None, hovermode="x unified", bargap=0.45,
)
ui.show(fig, 360)

ui.section("Cumulative revenue", "The same months, accumulated: the slope is the monthly run rate.")
fig = px.area(monthly.assign(cumulative=monthly["gmv"].cumsum()), x="month", y="cumulative")
fig.update_traces(line=dict(color="#8B7CF6", width=2), fillcolor="rgba(139,124,246,0.15)")
fig.update_layout(xaxis_title=None, yaxis_title=None, showlegend=False)
fig.update_yaxes(tickprefix="R$ ", tickformat="~s")
ui.show(fig, 280)

ui.section("Revenue by state", "Ranked by GMV; the share column is of the selected period.")
state = ui.guard(data.by_state, start, end, categories_sel)
state = state.assign(share_pct=(100 * state["gmv"] / state["gmv"].sum()).round(2))
left, right = st.columns([1, 1.15], gap="medium")
with left:
    fig = px.bar(state.head(12).iloc[::-1], x="gmv", y="customer_state", orientation="h")
    fig.update_traces(marker_color=ui.ACCENT, marker_line_width=0)
    fig.update_layout(xaxis_title=None, yaxis_title=None, showlegend=False)
    fig.update_xaxes(tickprefix="R$ ", tickformat="~s")
    ui.show(fig, 380)
with right:
    st.dataframe(
        state[["customer_state", "orders", "customers", "gmv", "avg_order_value", "share_pct"]],
        width="stretch", hide_index=True, height=380,
        column_config={
            "customer_state": "State",
            "orders": st.column_config.NumberColumn("Orders", format="%d"),
            "customers": st.column_config.NumberColumn("Customers", format="%d"),
            "gmv": st.column_config.NumberColumn("GMV", format="R$ %.0f"),
            "avg_order_value": st.column_config.NumberColumn("AOV", format="R$ %.2f"),
            "share_pct": st.column_config.ProgressColumn("Share", format="%.1f%%", min_value=0, max_value=40),
        },
    )

ui.footer(start, end, states_sel, categories_sel)
