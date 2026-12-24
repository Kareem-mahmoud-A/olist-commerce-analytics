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


def write(name: str, payload: dict) -> None:
    path = OUT / name
    path.write_text(json.dumps(payload, separators=(",", ":")))
    print(f"wrote {path} ({path.stat().st_size / 1e3:.0f} kB)")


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

    repeat = rows("select count(*) as customers, count(*) filter (where frequency > 1) as repeat from marts.mart_rfm")[0]
    write("customers.json", {
        "repeat": {"customers": int(repeat["customers"]), "repeatCustomers": int(repeat["repeat"])},
        "segments": [
            {"segment": r["segment"], "customers": int(r["customers"]), "monetary": r["monetary"],
             "avgRecency": r["avg_recency"], "avgFrequency": r["avg_frequency"]}
            for r in rows("""
                select segment, count(*) as customers, sum(monetary) as monetary,
                       avg(recency_days) as avg_recency, avg(frequency) as avg_frequency
                from marts.mart_rfm group by segment order by monetary desc
            """)
        ],
        "cohorts": [
            [month_idx[r["cohort_month"]], int(r["month_index"]), int(r["customers"]),
             r["retention_pct"], int(r["cohort_size"])]
            for r in rows("""
                select cohort_month, month_index, customers, retention_pct, cohort_size
                from marts.mart_cohort_retention order by cohort_month, month_index
            """)
        ],
    })

    write("delivery.json", {
        "states": [
            {"state": r["customer_state"], "delivered": int(r["delivered_orders"]),
             "avgDays": r["avg_delivery_days"], "promisedDays": r["avg_promised_days"],
             "p90Days": r["p90_delivery_days"], "lateRate": r["late_rate_pct"],
             "daysLate": r["avg_days_late_when_late"], "reviewLate": r["avg_review_when_late"],
             "reviewOnTime": r["avg_review_when_on_time"]}
            for r in rows("""
                select customer_state, delivered_orders, avg_delivery_days, avg_promised_days,
                       p90_delivery_days, late_rate_pct, avg_days_late_when_late,
                       avg_review_when_late, avg_review_when_on_time
                from marts.mart_delivery_performance order by delivered_orders desc
            """)
        ],
        "payments": [
            {"type": r["payment_type"], "orders": int(r["orders"]), "value": r["value"],
             "installments": r["installments"]}
            for r in rows("""
                select payment_type, sum(orders) as orders, sum(payment_value) as value,
                       avg(avg_installments) as installments
                from marts.mart_payment_mix group by payment_type order by value desc
            """)
        ],
    })

    write("products.json", {
        "categories": [
            {"category": r["category"], "products": int(r["products"]), "orders": int(r["orders"]),
             "units": int(r["units"]), "revenue": r["revenue"], "avgPrice": r["avg_item_price"],
             "review": r["avg_review_score"], "lateRate": r["late_rate_pct"],
             "share": r["revenue_share_pct"], "rank": int(r["revenue_rank"])}
            for r in rows("""
                select category, products, orders, units, revenue, avg_item_price, avg_review_score,
                       late_rate_pct, revenue_share_pct, revenue_rank
                from marts.mart_product_performance order by revenue desc
            """)
        ],
        "topProducts": [
            {"product": r["product_id"], "category": r["category"], "units": int(r["units"]),
             "revenue": r["revenue"], "avgPrice": r["avg_price"], "review": r["avg_review"]}
            for r in rows("""
                select i.product_id, max(i.category_name) as category, count(*) as units,
                       sum(i.price) as revenue, avg(i.price) as avg_price,
                       avg(i.review_score) as avg_review
                from marts.fct_order_items i
                where i.is_revenue_order
                group by i.product_id
                order by sum(i.price) desc
                limit 20
            """)
        ],
    })

    write("geography.json", {
        "states": [
            {"state": r["customer_state"], "orders": int(r["orders"]), "customers": int(r["customers"]),
             "revenue": r["revenue"], "aov": r["avg_order_value"], "lateRate": r["late_rate_pct"],
             "share": r["revenue_share_pct"], "lat": r["lat"], "lng": r["lng"]}
            for r in rows("""
                select customer_state, orders, customers, revenue, avg_order_value, late_rate_pct,
                       revenue_share_pct, lat, lng
                from marts.mart_revenue_by_state order by revenue desc
            """)
        ],
    })


if __name__ == "__main__":
    main()
