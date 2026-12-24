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
header = st.container()
start, end, states_sel, categories_sel = ui.filters()
with header:
    ui.topbar(
        "Products and categories",
        "What sells, what it earns and how it is reviewed. Revenue only: the data has no product cost.",
        f"{start:%b %Y} – {end:%b %Y}",
    )

cat = ui.guard(data.by_category, start, end, states_sel, categories_sel)
if cat.empty:
    ui.empty("No sales in this period. Widen the period or clear a filter.")

ui.kpi_cards([
    ("Categories sold", ui.number(len(cat)), "Distinct categories with at least one sale"),
    ("Units", ui.number(cat["units"].sum()), "Items sold"),
    ("Revenue", ui.money(cat["revenue"].sum()), "Merchandise value, no freight"),
    ("Average item price", ui.money(cat["revenue"].sum() / cat["units"].sum()), "Revenue divided by units"),
])

ui.section("Revenue against review score",
           "Each bubble is a category. Further right is more revenue; higher is better reviewed; bubble size is units sold.")
plot = cat.dropna(subset=["avg_review_score"]).copy()
fig = px.scatter(plot, x="revenue", y="avg_review_score", size="units", hover_name="category",
                 color_discrete_sequence=[ui.ACCENT])
fig.update_traces(marker=dict(opacity=0.75, line=dict(width=1, color=ui.BG)))
fig.update_layout(xaxis_title=None, yaxis_title=None)
fig.update_xaxes(tickprefix="R$ ", tickformat="~s")
fig.update_yaxes(range=[3.2, 4.6], tickformat=".1f")
ui.show(fig, 400)

ui.section("Largest categories", "Ranked by revenue in the selected period.")
left, right = st.columns([1.3, 1], gap="medium")
with left:
    top = cat.head(12).iloc[::-1]
    fig = px.bar(top, x="revenue", y="category", orientation="h")
    fig.update_traces(marker_color=ui.ACCENT, marker_line_width=0)
    fig.update_layout(xaxis_title=None, yaxis_title=None, showlegend=False)
    fig.update_xaxes(tickprefix="R$ ", tickformat="~s")
    ui.show(fig, 380)
with right:
    st.dataframe(
        cat.head(20)[["category", "units", "orders", "revenue", "avg_item_price", "avg_review_score"]],
        width="stretch", hide_index=True, height=380,
        column_config={
            "category": "Category",
            "units": st.column_config.NumberColumn("Units", format="%d"),
            "orders": st.column_config.NumberColumn("Order lines", format="%d"),
            "revenue": st.column_config.NumberColumn("Revenue", format="R$ %.0f"),
            "avg_item_price": st.column_config.NumberColumn("Avg price", format="R$ %.2f"),
            "avg_review_score": st.column_config.NumberColumn("Review", format="%.2f"),
        },
    )

ui.section("Top products", "The twenty products with the highest revenue in the selected period.")
products = ui.guard(data.top_products, start, end, categories_sel, 20)
if products.empty:
    st.info("No products in this period.")
else:
    st.dataframe(
        products.assign(revenue=products["revenue"].round(0),
                        avg_price=products["avg_price"].round(2),
                        avg_review_score=products["avg_review_score"].round(2)),
        width="stretch", hide_index=True, height=360,
        column_config={
            "product_id": "Product",
            "category": "Category",
            "units": st.column_config.NumberColumn("Units", format="%d"),
            "revenue": st.column_config.NumberColumn("Revenue", format="R$ %.0f"),
            "avg_price": st.column_config.NumberColumn("Avg price", format="R$ %.2f"),
            "avg_review_score": st.column_config.NumberColumn("Review", format="%.2f"),
        },
    )

ui.footer(start, end, states_sel, categories_sel)
