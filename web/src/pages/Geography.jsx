import React, { useMemo, useState } from "react";
import {
  Area, AreaChart, CartesianGrid, ReferenceDot, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";

import ChartFrame, { CHART_MARGIN, axisX, axisY, gridProps } from "../components/ChartFrame.jsx";
import FilterBar from "../components/FilterBar.jsx";
import KpiCard from "../components/KpiCard.jsx";
import BarList from "../components/BarList.jsx";
import DataTable from "../components/DataTable.jsx";
import PageShell from "../components/PageShell.jsx";
import { compactMoney, money, monthLabel, number, percent } from "../lib/format.js";
import { aggregateStateMonths, monthIndex } from "../lib/aggregate.js";

const tooltipStyle = { background: "var(--surface-2)", border: "1px solid var(--hairline-strong)",
  borderRadius: 4, color: "var(--text)", fontSize: 12 };

export default function Geography({ data, geography }) {
  const { meta, stateMonthly } = data;
  const [from, setFrom] = useState(meta.completeMonths[0]);
  const [to, setTo] = useState(meta.completeMonths[1]);
  const [states, setStates] = useState([]);
  const [categories, setCategories] = useState([]);

  const view = useMemo(() => {
    const lo = Math.min(monthIndex(meta, from), monthIndex(meta, to));
    const hi = Math.max(monthIndex(meta, from), monthIndex(meta, to));
    const stateIdx = states.map((code) => meta.states.indexOf(code)).filter((i) => i >= 0);
    const agg = aggregateStateMonths(stateMonthly, { fromIdx: lo, toIdx: hi, states: stateIdx });
    const coords = new Map(geography.states.map((row) => [row.state, row]));
    const rows = [...agg.byState.values()].map((row) => {
      const code = meta.states[row.s];
      const geo = coords.get(code) || {};
      return {
        state: code,
        orders: row.orders,
        revenue: row.gmv,
        share: agg.totals.gmv ? (100 * row.gmv) / agg.totals.gmv : 0,
        customers: geo.customers ?? null,
        aov: row.orders ? row.gmv / row.orders : null,
        lateRate: geo.lateRate ?? null,
        lat: geo.lat ?? null,
        lng: geo.lng ?? null,
      };
    }).filter((row) => row.lat !== null).sort((a, b) => b.revenue - a.revenue);
    return { rows, totals: agg.totals };
  }, [meta, from, to, states, stateMonthly, geography]);

  const top = view.rows.slice(0, 6);
  const cumulative = (() => {
    let running = 0;
    return view.rows.map((row) => {
      running += row.share;
      return { state: row.state, cumulative: running };
    });
  })();

  return (
    <PageShell
      eyebrow="Olist marketplace · commerce analytics"
      title="Geography"
      subtitle="Where the revenue is: how concentrated it is across states, which states lead, and every state with its orders, revenue and late rate."
      badge={`${monthLabel(from)} – ${monthLabel(to)}`}
      filters={<FilterBar meta={meta} from={from} to={to} onFrom={setFrom} onTo={setTo}
                          states={states} onStates={setStates}
                          categories={categories} onCategories={setCategories}
                          note="Revenue, orders and share follow the filters. Customers and late rates are all-time per state." />}
      footer={`Source: ${meta.source} (${meta.licence}). Revenue and share follow the filters; customers and late rate are all-time per state. State geolocation is not charted: the warehouse has coordinates, but a coordinate plot of 27 states reads as a cluster, so the panel shows concentration instead.`}
    >
      <div className="kpi-grid">
        <KpiCard label="States with orders" value={number(view.rows.length)} hint="States with at least one revenue order in the period" />
        <KpiCard label="Revenue" value={money(view.totals.gmv)} hint="Merchandise plus freight in the period" />
        <KpiCard label="Orders" value={number(view.totals.orders)} hint="Orders placed in the period" />
        <KpiCard label="Top state share" value={percent(top[0]?.share)} hint={`${top[0]?.state ?? "—"} share of revenue in the period`} />
      </div>

      <div className="grid-2">
        <ChartFrame title="Revenue concentration" height={340}
                     note="States ranked by revenue; the line is the cumulative share. A steep start means revenue is concentrated in a few states.">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={cumulative} margin={CHART_MARGIN}>
              <defs>
                <linearGradient id="concFill" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="var(--accent)" stopOpacity={0.12} />
                  <stop offset="100%" stopColor="var(--accent)" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid {...gridProps} />
              <XAxis dataKey="state" {...axisX} tick={false} height={16} />
              <YAxis {...axisY} width={46} domain={[0, 100]} tickFormatter={(v) => `${v}%`} />
              <Tooltip contentStyle={tooltipStyle} formatter={(value) => [percent(value), "Cumulative share"]} />
              <ReferenceLine y={50} stroke="#d3c7b2" strokeDasharray="3 4"
                             label={{ value: "half of revenue", position: "insideTopLeft", fill: "#8a8178", fontSize: 10 }} />
              {["SP", "RJ", "MG"].map((code) => {
                const point = cumulative.find((row) => row.state === code);
                if (!point) return null;
                return (
                  <ReferenceDot key={code} x={code} y={point.cumulative} r={2.5} fill="#8a6a2f" stroke="none"
                                label={{ value: `${code} ${point.cumulative.toFixed(1)}%`, position: "right",
                                         fill: "#57504a", fontSize: 10, offset: 6 }} />
                );
              })}
              <Area isAnimationActive={false} type="monotone" dataKey="cumulative" stroke="var(--accent)"
                    strokeWidth={1.5} fill="url(#concFill)" dot={false} />
            </AreaChart>
          </ResponsiveContainer>
        </ChartFrame>

        <ChartFrame title="Largest states" note="Revenue in the selected period." height={340}>
          <div className="panel-fill"><BarList rows={view.rows.slice(0, 10).map((row) => ({ label: row.state, value: row.revenue, share: row.share }))}
                   valueFormat={money} shareFormat={percent} /></div>
        </ChartFrame>
      </div>

      <section className="section">
        <h2 className="section-title">Every state</h2>
        <p className="section-note">Revenue and share follow the filters; customers and late rate are all-time per state.</p>
        <DataTable
          rows={view.rows.map((row) => ({ ...row, id: row.state }))}
          columns={[
            { key: "state", label: "State" },
            { key: "orders", label: "Orders", align: "right", render: (r) => number(r.orders) },
            { key: "revenue", label: "Revenue", align: "right", render: (r) => money(r.revenue) },
            { key: "share", label: "Share", align: "right", render: (r) => percent(r.share) },
            { key: "aov", label: "Avg order", align: "right", render: (r) => money(r.aov) },
            { key: "lateRate", label: "Late rate", align: "right", render: (r) => percent(r.lateRate) },
          ]}
        />
      </section>
    </PageShell>
  );
}
