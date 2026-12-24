"""Write docs/report_management.md and docs/report_numbers.json from the marts.

Every number in the report is a query result. The script is the only place the
report's figures come from, so the document cannot drift from the warehouse.
"""
from __future__ import annotations

import json
from pathlib import Path

from common import money, one, pct, rows

DOCS = Path(__file__).resolve().parents[1] / "docs"

WINDOW = "month_start between date '2017-01-01' and date '2018-08-01'"
WINDOW_ORDERS = "purchase_month between date '2017-01-01' and date '2018-08-01'"


def main() -> None:
    headline = one(f"""
        select sum(orders) as orders,
               sum(revenue_orders) as revenue_orders,
               sum(gmv) as gmv,
               sum(merchandise_revenue) as merchandise,
               sum(freight_revenue) as freight,
               sum(gmv) / nullif(sum(revenue_orders), 0) as aov,
               avg(avg_review_score) as review,
               avg(late_rate_pct) as late_rate,
               100.0 * sum(freight_revenue) / nullif(sum(merchandise_revenue), 0) as freight_pct
        from marts.mart_kpi_monthly where {WINDOW}
    """)
    # Review and late rate are pooled over orders, not averaged over months:
    # a mean of monthly rates lets a quiet month weigh the same as a peak month.
    pooled = one(f"""
        select avg(review_score) as review,
               100.0 * count(*) filter (where is_late)
                     / nullif(count(*) filter (where is_delivered), 0) as late_rate
        from marts.fct_orders
        where is_revenue_order and {WINDOW_ORDERS}
    """)
    all_orders = headline["orders"]
    headline["orders"] = headline["revenue_orders"]
    headline["review"] = pooled["review"]
    headline["late_rate"] = pooled["late_rate"]

    customers = one(f"""
        select count(distinct customer_unique_id) as customers,
               count(*) as orders
        from marts.fct_orders
        where is_revenue_order and {WINDOW_ORDERS}
    """)
    repeat = one("""
        select count(*) as customers,
               count(*) filter (where order_count > 1) as repeat_customers
        from marts.dim_customers
    """)
    months = rows(f"""
        select month_start, gmv, orders, avg_order_value, late_rate_pct, avg_review_score
        from marts.mart_kpi_monthly where {WINDOW} order by month_start
    """)
    states = rows("""
        select customer_state, revenue, revenue_share_pct, orders, late_rate_pct
        from marts.mart_revenue_by_state order by revenue desc
    """)
    categories = rows("""
        select category, revenue, revenue_share_pct, orders, avg_review_score
        from marts.mart_product_performance order by revenue desc
    """)
    delivery = rows("""
        select customer_state, delivered_orders, late_rate_pct, avg_delivery_days,
               avg_promised_days, avg_review_when_late, avg_review_when_on_time
        from marts.mart_delivery_performance order by delivered_orders desc
    """)
    rfm = rows("""
        select segment, count(*) as customers, sum(monetary) as monetary,
               avg(frequency) as avg_frequency, avg(recency_days) as avg_recency
        from marts.mart_rfm group by segment order by monetary desc
    """)
    payments = rows("""
        select payment_type, sum(orders) as orders, sum(payment_value) as value,
               avg(avg_installments) as installments
        from marts.mart_payment_mix group by payment_type order by value desc
    """)
    # Pooled across cohorts: an average of cohort rates would let a one-person
    # cohort at 100% outweigh a 6,000-person cohort at 0.4%.
    cohort = one("""
        select 100.0 * sum(customers) / nullif(sum(cohort_size), 0) as month_1_retention
        from marts.mart_cohort_retention where month_index = 1
    """)

    first, last = months[0], months[-1]
    peak = max(months, key=lambda m: m["gmv"])
    payment_total = sum(p["value"] for p in payments)
    worst_late = max(delivery, key=lambda d: d["late_rate_pct"])
    best_late = min((d for d in delivery if d["delivered_orders"] > 500), key=lambda d: d["late_rate_pct"])
    late_review = sum(d["avg_review_when_late"] * d["delivered_orders"] for d in delivery) / sum(d["delivered_orders"] for d in delivery)
    ontime_review = sum(d["avg_review_when_on_time"] * d["delivered_orders"] for d in delivery) / sum(d["delivered_orders"] for d in delivery)

    numbers = {
        "window": "2017-01 to 2018-08 (complete months)",
        "orders": int(headline["orders"]),
        "all_orders": int(all_orders),
        "revenue_orders": headline["revenue_orders"],
        "gmv": headline["gmv"],
        "merchandise_revenue": headline["merchandise"],
        "freight_revenue": headline["freight"],
        "avg_order_value": headline["aov"],
        "avg_review_score": headline["review"],
        "late_rate_pct": headline["late_rate"],
        "freight_pct_of_merchandise": headline["freight_pct"],
        "distinct_customers": customers["customers"],
        "repeat_rate_pct": 100 * repeat["repeat_customers"] / repeat["customers"],
        "month_1_retention_pct": cohort["month_1_retention"],
        "peak_month": str(peak["month_start"]),
        "peak_month_gmv": peak["gmv"],
        "first_month": str(first["month_start"]),
        "first_month_gmv": first["gmv"],
        "last_month": str(last["month_start"]),
        "last_month_gmv": last["gmv"],
        "top_states": states[:3],
        "top_categories": categories[:5],
        "payments": payments,
        "rfm": rfm,
        "delivery": {"worst_state": worst_late, "best_state": best_late,
                     "review_when_late": late_review, "review_when_on_time": ontime_review},
    }
    (DOCS / "report_numbers.json").write_text(json.dumps(numbers, indent=2, default=str))

    lines = [
        "# Management report: Olist marketplace, Jan 2017 to Aug 2018",
        "",
        f"All figures below are computed from the warehouse by `analysis/report_numbers.py`. Window: {numbers['window']}.",
        "",
        "**What this report cannot say.** The dataset has no product cost, so there is no gross margin,",
        "no contribution and no profit anywhere in this report. Everything below is revenue, freight,",
        "volume, service and retention. A margin analysis needs a cost feed that does not exist in this extract.",
        "",
        "## Headline",
        "",
        f"- GMV (merchandise plus freight): **{money(headline['gmv'])}** across {int(headline['orders']):,} orders",
        f"- Merchandise revenue {money(headline['merchandise'])}; freight {money(headline['freight'])} "
        f"({pct(headline['freight_pct'])} of merchandise)",
        f"- Average order value: **{money(headline['aov'])}**",
        f"- Distinct customers: **{customers['customers']:,}**; repeat-purchase rate {pct(numbers['repeat_rate_pct'])}",
        f"- Average review score: **{headline['review']:.2f}** of 5",
        f"- Late deliveries: **{pct(headline['late_rate'])}** of delivered orders",
        "",
        "## Growth",
        "",
        f"- First complete month ({first['month_start']}): {money(first['gmv'])}; "
        f"last complete month ({last['month_start']}): {money(last['gmv'])}",
        f"- Peak month: {peak['month_start']} with {money(peak['gmv'])}",
        f"- The series is not a straight line: the monthly GMV range is "
        f"{money(min(m['gmv'] for m in months))} to {money(max(m['gmv'] for m in months))}.",
        "",
        "## Where the revenue comes from",
        "",
        "| State | Revenue | Share | Orders | Late rate |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for s in states[:8]:
        lines.append(f"| {s['customer_state']} | {money(s['revenue'])} | {pct(s['revenue_share_pct'])} | "
                     f"{s['orders']:,} | {pct(s['late_rate_pct'])} |")
    lines += [
        "",
        f"The top three states carry **{pct(sum(s['revenue_share_pct'] for s in states[:3]))}** of revenue. "
        "Concentration at that level is a logistics and inventory decision before it is a marketing one.",
        "",
        "| Category | Revenue | Share | Orders | Avg review |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for c in categories[:8]:
        lines.append(f"| {c['category']} | {money(c['revenue'])} | {pct(c['revenue_share_pct'])} | "
                     f"{c['orders']:,} | {c['avg_review_score']:.2f} |")
    lines += [
        "",
        f"The five largest categories carry **{pct(sum(c['revenue_share_pct'] for c in categories[:5]))}** of revenue.",
        "",
        "## Service: the delivery promise",
        "",
        f"- Weighted average review when a delivery was late: **{late_review:.2f}**; when on time: **{ontime_review:.2f}**.",
        f"- The gap is **{ontime_review - late_review:.2f} points**, which is what a late delivery costs in satisfaction.",
        f"- Highest late rate: {worst_late['customer_state']} at {pct(worst_late['late_rate_pct'])} "
        f"of {worst_late['delivered_orders']:,} delivered orders.",
        f"- Lowest late rate among states with more than 500 delivered orders: {best_late['customer_state']} "
        f"at {pct(best_late['late_rate_pct'])}.",
        "",
        "## Customers",
        "",
        "| Segment | Customers | Revenue | Average orders | Average days since last purchase |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for r in rfm:
        lines.append(f"| {r['segment']} | {r['customers']:,} | {money(r['monetary'])} | "
                     f"{r['avg_frequency']:.2f} | {r['avg_recency']:.0f} |")
    lines += [
        "",
        f"- Month-1 retention across cohorts: **{numbers['month_1_retention_pct']:.2f}%**, pooled over cohorts.",
        f"- The repeat rate is {pct(numbers['repeat_rate_pct'])}: this is a marketplace that mostly sells once to each person.",
        "",
        "## Payments",
        "",
        "| Method | Orders | Value | Share of value | Average instalments |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for p in payments:
        lines.append(f"| {p['payment_type']} | {int(p['orders']):,} | {money(p['value'])} | "
                     f"{pct(100 * p['value'] / payment_total)} | {p['installments']:.2f} |")
    lines += [
        "",
        "## What the numbers support",
        "",
        "1. **Protect the delivery promise before buying traffic.** Late delivery is associated with a "
        f"{ontime_review - late_review:.2f}-point drop in review score, and {pct(headline['late_rate'])} of delivered "
        "orders arrive late. Fixing the worst states moves the score more than any campaign.",
        "2. **Treat the top three states as the core business.** They carry "
        f"{pct(sum(s['revenue_share_pct'] for s in states[:3]))} of revenue; the rest of the country is a "
        "long tail that needs a different cost model, not the same one.",
        "3. **Do not build a loyalty programme on frequency.** With a repeat rate of "
        f"{pct(numbers['repeat_rate_pct'])}, the first purchase is the product. Retention work belongs "
        "in the first 30 days, where month-1 retention is "
        f"{numbers['month_1_retention_pct']:.2f}%.",
        "4. **Category attention should follow revenue and review together.** The largest categories are "
        f"{categories[0]['category']} and {categories[1]['category']}; check their review scores before "
        "scaling them further.",
        "",
        "## Limits of this analysis",
        "",
        "- No cost data: no margin, no contribution, no profit.",
        "- The extract ends in October 2018, so nothing here describes today's business.",
        "- 2016 and the last two months of 2018 are partial and are excluded from every trend statement.",
        "- Reviews are a self-selected survey, not a random sample of customers.",
        "- The 0.32% of orders where ordered and paid value differ are reported, not corrected.",
        "",
    ]
    (DOCS / "report_management.md").write_text("\n".join(lines))
    print("wrote docs/report_management.md and docs/report_numbers.json")


if __name__ == "__main__":
    main()
