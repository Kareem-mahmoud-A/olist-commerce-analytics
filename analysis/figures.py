"""Regenerate the charts used in the README and the management report.

These are the same measures the dashboard shows, drawn from the same marts, so
the static images cannot disagree with the app.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from common import rows  # noqa: E402

OUT = Path(__file__).resolve().parent / "figures"
WINDOW = "month_start between date '2017-01-01' and date '2018-08-01'"


def save(fig, name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / name
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
    print("wrote", path)


def main() -> None:
    monthly = pd.DataFrame(rows(f"""
        select month_start, gmv, orders, late_rate_pct, avg_review_score
        from marts.mart_kpi_monthly where {WINDOW} order by month_start
    """))

    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(monthly["month_start"], monthly["gmv"], marker="o", color="#1f4e79")
    ax.set_title("Monthly GMV, Jan 2017 to Aug 2018")
    ax.set_ylabel("GMV (R$)")
    ax.grid(alpha=0.3)
    save(fig, "01_monthly_gmv.png")

    fig, ax = plt.subplots(figsize=(9, 4))
    ax.bar(monthly["month_start"], monthly["late_rate_pct"], color="#c0504d")
    ax.set_title("Share of delivered orders that arrived late")
    ax.set_ylabel("% late")
    ax.grid(alpha=0.3, axis="y")
    save(fig, "02_late_rate.png")

    cats = pd.DataFrame(rows("""
        select category, revenue from marts.mart_product_performance order by revenue desc limit 12
    """)).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(cats["category"], cats["revenue"], color="#4f81bd")
    ax.set_title("Revenue by category (all complete months)")
    ax.set_xlabel("Revenue (R$)")
    save(fig, "03_category_revenue.png")

    delivery = pd.DataFrame(rows("""
        select customer_state, late_rate_pct, delivered_orders
        from marts.mart_delivery_performance
        where delivered_orders > 200 order by late_rate_pct desc limit 12
    """)).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(delivery["customer_state"], delivery["late_rate_pct"], color="#9bbb59")
    ax.set_title("Late rate by state (states with more than 200 delivered orders)")
    ax.set_xlabel("% late")
    save(fig, "04_late_rate_by_state.png")

    segments = pd.DataFrame(rows("""
        select segment, count(*) as customers from marts.mart_rfm group by segment order by customers desc
    """))
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.bar(segments["segment"], segments["customers"], color="#8064a2")
    ax.set_title("Customers by RFM segment")
    ax.set_ylabel("Customers")
    plt.setp(ax.get_xticklabels(), rotation=20, ha="right")
    save(fig, "05_rfm_segments.png")


if __name__ == "__main__":
    main()
