"""Product and category performance."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import plotly.express as px
import streamlit as st

import data
import ui

ui.setup("Products")
st.title("Products and categories")
st.caption("What sells, what it earns, and how it is reviewed. No cost data exists, so this is revenue, not margin.")

start, end, states_sel, categories_sel = ui.filters()

cat = ui.guard(data.by_category, start, end, states_sel, categories_sel)
if cat.empty:
    st.info("No sales in this period. Widen the period or clear a filter.")
    st.stop()

ui.kpi_cards([
    ("Categories sold", ui.number(len(cat)), None),
    ("Units", ui.number(cat["units"].sum()), None),
    ("Revenue", ui.money(cat["revenue"].sum()), None),
    ("Average item price", ui.money(cat["revenue"].sum() / cat["units"].sum()), "Revenue divided by units"),
])

left, right = st.columns(2)
with left:
    st.subheader("Revenue by category")
    fig = px.bar(cat.head(15), x="revenue", y="category", orientation="h")
    fig.update_layout(yaxis_title=None, xaxis_title="Revenue (R$)",
                      yaxis=dict(autorange="reversed"), margin=dict(t=10))
    st.plotly_chart(fig, width="stretch")
with right:
    st.subheader("Average review score by category")
    reviewed = cat.dropna(subset=["avg_review_score"]).sort_values("avg_review_score")
    fig = px.bar(reviewed.head(15), x="avg_review_score", y="category", orientation="h",
                 range_x=[1, 5])
    fig.update_layout(yaxis_title=None, xaxis_title="Average review (1-5)", margin=dict(t=10))
    st.plotly_chart(fig, width="stretch")

st.subheader("Top products by revenue")
products = ui.guard(data.top_products, start, end, categories_sel, 20)
if products.empty:
    st.info("No products in this period.")
else:
    st.dataframe(
        products.assign(revenue=products["revenue"].round(0),
                        avg_price=products["avg_price"].round(2),
                        avg_review_score=products["avg_review_score"].round(2)),
        width="stretch", hide_index=True,
    )
