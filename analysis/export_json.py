"""Export the page data as static JSON for the React front end.

One source of truth: these queries read the same marts the Streamlit app and the
API read, with the same definitions (revenue order, late delivery, review
average). The React app never computes a number the warehouse has not produced;
it only aggregates rows the warehouse exported.
"""
from __future__ import annotations

import json
from pathlib import Path

from common import rows

OUT = Path(__file__).resolve().parents[1] / "web" / "public" / "data"
WINDOW_START = "2017-01-01"
WINDOW_END = "2018-08-01"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    months = [r["m"] for r in rows("select distinct purchase_month as m from marts.fct_orders order by 1")]
    month_idx = {m: i for i, m in enumerate(months)}
    states = [r["s"] for r in rows("select customer_state as s from marts.mart_revenue_by_state order by revenue desc")]
    state_idx = {s: i for i, s in enumerate(states)}
    categories = [r["c"] for r in rows("select category as c from marts.mart_product_performance order by revenue desc")]
    category_idx = {c: i for i, c in enumerate(categories)}

    state_monthly = rows("""
        select purchase_month as m, customer_state as s,
               count(*) as orders,
               coalesce(sum(item_value), 0) as item_value,
               coalesce(sum(freight_value), 0) as freight,
               coalesce(sum(order_value), 0) as gmv,
               count(*) filter (where is_delivered) as delivered,
               count(*) filter (where is_delivered and is_late) as late,
               coalesce(sum(review_score) filter (where review_score is not null), 0) as review_sum,
               count(review_score) as review_count
        from marts.fct_orders where is_revenue_order
        group by 1, 2 order by 1, 2
    """)

    category_monthly = rows("""
        select purchase_month as m, category_name as c,
               count(distinct order_id) as orders,
               count(*) as units,
               coalesce(sum(price), 0) as revenue,
               coalesce(sum(freight_value), 0) as freight,
               avg(price) as avg_price,
               coalesce(sum(review_score) filter (where review_score is not null), 0) as review_sum,
               count(review_score) as review_count,
               count(*) filter (where is_late) as late_units,
               count(*) filter (where is_delivered) as delivered_units
        from marts.fct_order_items where is_revenue_order
        group by 1, 2 order by 1, 2
    """)

    customer_months = rows("""
        select customer_state as s, customer_unique_id, purchase_month as m
        from marts.fct_orders where is_revenue_order
        group by 1, 2, 3 order by 2
    """)
    by_customer: dict[str, list] = {}
    for r in customer_months:
        entry = by_customer.setdefault(r["customer_unique_id"], [state_idx[r["s"]]])
        entry.append(month_idx[r["m"]])

    payload = {
        "meta": {
            "source": "Olist Brazilian E-Commerce Public Dataset",
            "licence": "CC BY-NC-SA 4.0",
            "completeMonths": [WINDOW_START, WINDOW_END],
            "generatedFrom": "marts.fct_orders, marts.fct_order_items, marts.mart_revenue_by_state, marts.mart_product_performance",
            "months": [str(m) for m in months],
            "states": states,
            "categories": categories,
        },
        "stateMonthly": [
            [month_idx[r["m"]], state_idx[r["s"]], int(r["orders"]), r["item_value"], r["freight"],
             r["gmv"], int(r["delivered"]), int(r["late"]), r["review_sum"], int(r["review_count"])]
            for r in state_monthly
        ],
        "categoryMonthly": [
            [month_idx[r["m"]], category_idx[r["c"]], int(r["orders"]), int(r["units"]),
             r["revenue"], r["freight"], r["avg_price"], r["review_sum"], int(r["review_count"]),
             int(r["late_units"]), int(r["delivered_units"])]
            for r in category_monthly
        ],
        "customers": list(by_customer.values()),
    }

    path = OUT / "overview.json"
    path.write_text(json.dumps(payload, separators=(",", ":")))
    print(f"wrote {path} ({path.stat().st_size / 1e6:.2f} MB) — "
          f"{len(payload['stateMonthly'])} state-months, {len(payload['categoryMonthly'])} category-months, "
          f"{len(payload['customers'])} customers")


if __name__ == "__main__":
    main()
