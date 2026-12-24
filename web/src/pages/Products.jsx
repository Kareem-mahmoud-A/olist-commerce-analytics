import React, { useMemo, useState } from "react";
import { CartesianGrid, ResponsiveContainer, Scatter, ScatterChart, Tooltip, XAxis, YAxis, ZAxis } from "recharts";

import ChartFrame, { CHART_MARGIN, axisX, axisY, gridProps } from "../components/ChartFrame.jsx";
import FilterBar from "../components/FilterBar.jsx";
import KpiCard from "../components/KpiCard.jsx";
import BarList from "../components/BarList.jsx";
import DataTable from "../components/DataTable.jsx";
import PageShell from "../components/PageShell.jsx";
import { compactMoney, money, moneyExact, monthLabel, number, percent } from "../lib/format.js";
import { aggregateCategories, monthIndex } from "../lib/aggregate.js";

const tooltipStyle = { background: "var(--surface-2)", border: "1px solid var(--border)",
  borderRadius: 4, color: "var(--text)", fontSize: 12 };

export default function Products({ data, products }) {
  const { meta, categoryMonthly } = data;
  const [from, setFrom] = useState(meta.completeMonths[0]);
  const [to, setTo] = useState(meta.completeMonths[1]);
  const [states, setStates] = useState([]);
  const [categories, setCategories] = useState([]);

  const view = useMemo(() => {
    const lo = Math.min(monthIndex(meta, from), monthIndex(meta, to));
    const hi = Math.max(monthIndex(meta, from), monthIndex(meta, to));
    const categoryIdx = categories.map((name) => meta.categories.indexOf(name)).filter((i) => i >= 0);
    const rows = aggregateCategories(categoryMonthly, { fromIdx: lo, toIdx: hi, categories: categoryIdx });
    const named = rows.map((row) => ({ ...row, name: meta.categories[row.c] }));
    const revenue = named.reduce((sum, row) => sum + row.revenue, 0);
    const units = named.reduce((sum, row) => sum + row.units, 0);
    return { named, revenue, units, avgPrice: units ? revenue / units : null };
  }, [meta, from, to, categories, categoryMonthly]);

  const scatter = view.named.filter((row) => row.review !== null && row.units > 40);

  return (
    <PageShell
      eyebrow="Olist marketplace · commerce analytics"
      title="Products and categories"
      subtitle="What sells, what it earns and how it is reviewed. Revenue only: the data has no product cost, so there is no margin here."
      badge={`${monthLabel(from)} – ${monthLabel(to)}`}
      filters={<FilterBar meta={meta} from={from} to={to} onFrom={setFrom} onTo={setTo}
                          states={states} onStates={setStates}
                          categories={categories} onCategories={setCategories}
                          note="The state filter does not apply: the category mart is not split by state." />}
      footer={`Source: ${meta.source} (${meta.licence}). Category revenue is merchandise only, without freight. The product table is all-time.`}
    >
      <div className="kpi-grid">
        <KpiCard label="Categories sold" value={number(view.named.length)} hint="Categories with at least one sale in the period" />
        <KpiCard label="Units" value={number(view.units)} hint="Items sold in the period" />
        <KpiCard label="Revenue" value={money(view.revenue)} hint="Merchandise value, no freight" />
        <KpiCard label="Average item price" value={money(view.avgPrice)} hint="Revenue divided by units" />
      </div>

      <div className="grid-2">
        <ChartFrame title="Revenue against review score"
                     note="Each bubble is a category with at least 40 units. Further right is more revenue; higher is better reviewed; bubble size is units." height={300}>
          <ResponsiveContainer width="100%" height="100%">
            <ScatterChart margin={{ ...CHART_MARGIN, bottom: 10 }}>
              <CartesianGrid {...gridProps} vertical />
              <XAxis type="number" dataKey="revenue" name="Revenue" {...axisX} scale="log"
                     domain={[3000, "dataMax"]} allowDataOverflow tickFormatter={compactMoney} />
              <YAxis type="number" dataKey="review" name="Review" {...axisY} domain={[3.2, 4.6]} tickFormatter={(v) => v.toFixed(1)} />
              <ZAxis type="number" dataKey="units" range={[40, 420]} />
              <Tooltip contentStyle={tooltipStyle} cursor={{ strokeDasharray: "3 3" }}
                       formatter={(value, name) => name === "Revenue" ? [money(value), name]
                         : name === "Review" ? [number(value, 2), name] : [number(value), name]} />
              <Scatter isAnimationActive={false} data={scatter} fill="var(--accent)" fillOpacity={0.65} />
            </ScatterChart>
          </ResponsiveContainer>
        </ChartFrame>

        <ChartFrame title="Largest categories" note="Merchandise revenue, top eight in the selected period." height={300}>
          <div className="panel-fill"><BarList rows={view.named.slice(0, 8).map((row) => ({ label: row.name, value: row.revenue,
              share: view.revenue ? (100 * row.revenue) / view.revenue : 0 }))}
            valueFormat={money} shareFormat={percent} /></div>
        </ChartFrame>
      </div>

      <section className="section">
        <h2 className="section-title">Top products</h2>
        <p className="section-note">
          The twenty products with the highest revenue across the whole extract. The public extract carries no
          product names, so each product is identified by the first eight characters of its identifier.
        </p>
        <DataTable
          rows={products.topProducts.map((row, index) => ({ ...row, id: row.product, rank: index + 1 }))}
          columns={[
            { key: "rank", label: "#", align: "right", render: (r) => number(r.rank) },
            { key: "category", label: "Category" },
            { key: "product", label: "Product ref", render: (r) => r.product.slice(0, 8) },
            { key: "units", label: "Units", align: "right", render: (r) => number(r.units) },
            { key: "revenue", label: "Revenue", align: "right", render: (r) => money(r.revenue) },
            { key: "avgPrice", label: "Avg price", align: "right", render: (r) => moneyExact(r.avgPrice) },
            { key: "review", label: "Review", align: "right", render: (r) => number(r.review, 2) },
          ]}
        />
      </section>
    </PageShell>
  );
}
