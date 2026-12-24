"""Build index.html for the Olist commerce analytics page.

    python build_demo.py

Reads the exported JSON that `analysis/export_json.py` writes from the dbt marts
and inlines the parts the page shows. Nothing is recomputed from raw CSVs here and
nothing is invented: the monthly series is not on the page because the exported
array columns are not documented, and a chart built on a guessed column would be a
made-up number. Everything shown comes from a named field, and the build fails if a
pinned figure moves.
"""

import json
from pathlib import Path

R = Path("data")
overview = json.loads((R / "overview.json").read_text())
customers = json.loads((R / "customers.json").read_text())
products = json.loads((R / "products.json").read_text())
delivery = json.loads((R / "delivery.json").read_text())
geography = json.loads((R / "geography.json").read_text())
report = json.loads(Path("report_numbers.json").read_text())

# pinned headline figures, straight from docs/report_numbers.json
assert report["orders"] == 97910, report["orders"]
assert round(report["gmv"], 2) == 15683706.74, report["gmv"]
assert round(report["avg_order_value"], 2) == 160.18, report["avg_order_value"]
assert round(report["avg_review_score"], 2) == 4.12, report["avg_review_score"]
assert round(report["late_rate_pct"], 2) == 6.79, report["late_rate_pct"]
assert report["distinct_customers"] == 94707, report["distinct_customers"]
assert round(report["repeat_rate_pct"], 2) == 3.04, report["repeat_rate_pct"]
assert round(report["month_1_retention_pct"], 2) == 0.45, report["month_1_retention_pct"]
assert report["window"] == "2017-01 to 2018-08 (complete months)"

states = sorted(geography["states"], key=lambda s: -s["revenue"])
top_states = states[:10]
assert round(top_states[0]["share"], 2) == 37.36, top_states[0]["share"]
assert top_states[0]["state"] == "SP", top_states[0]["state"]

cats = sorted(products["categories"], key=lambda c: -c["revenue"])[:10]
assert len(cats) == 10

late_states = sorted(delivery["states"], key=lambda s: -s["lateRate"])[:8]
assert late_states[0]["state"] in {s["state"] for s in states}

segments = sorted(customers["segments"], key=lambda s: -s["customers"])
payments = sorted(delivery["payments"], key=lambda p: -p["orders"])

payload = {
    "window": report["window"],
    "headline": {
        "orders": report["orders"],
        "gmv": report["gmv"],
        "aov": report["avg_order_value"],
        "review": report["avg_review_score"],
        "late": report["late_rate_pct"],
        "customers": report["distinct_customers"],
        "repeat": report["repeat_rate_pct"],
        "retention": report["month_1_retention_pct"],
        "freight_pct": report["freight_pct_of_merchandise"],
    },
    "states": [
        {"s": s["state"], "share": s["share"], "revenue": s["revenue"], "orders": s["orders"], "aov": s["aov"], "late": s["lateRate"]}
        for s in top_states
    ],
    "categories": [
        {"c": c["category"].replace("_", " "), "revenue": c["revenue"], "orders": c["orders"], "review": c["review"], "late": c["lateRate"], "units": c["units"]}
        for c in cats
    ],
    "delivery": [
        {"s": d["state"], "late": d["lateRate"], "avgDays": d["avgDays"], "promised": d["promisedDays"], "p90": d["p90Days"], "reviewLate": d["reviewLate"], "reviewOnTime": d.get("reviewOnTime")}
        for d in late_states
    ],
    "payments": [{"type": p["type"].replace("_", " "), "orders": p["orders"], "value": p["value"], "instalments": p["installments"]} for p in payments],
    "segments": [{"name": s["segment"], "customers": s["customers"], "monetary": s["monetary"], "recency": s["avgRecency"], "frequency": s["avgFrequency"]} for s in segments],
    "licence": overview["meta"]["licence"],
    "source": overview["meta"]["source"],
}

template = Path("demo_template.html").read_text()
assert "__DATA__" in template
html = template.replace("__DATA__", json.dumps(payload, separators=(",", ":")))
Path("index.html").write_text(html)
print(f"wrote index.html {len(html):,} chars · {len(payload['states'])} states · {len(payload['categories'])} categories")
