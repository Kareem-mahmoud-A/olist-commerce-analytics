import React, { useMemo, useState } from "react";
import {
  Area, AreaChart, Bar, BarChart, CartesianGrid, ComposedChart, Legend, Line,
  ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";

import ChartFrame, { CHART_MARGIN, axisX, axisY, gridProps } from "../components/ChartFrame.jsx";
import FilterBar from "../components/FilterBar.jsx";
import KpiCard from "../components/KpiCard.jsx";
import EmptyState from "../components/EmptyState.jsx";
import BarList from "../components/BarList.jsx";
import { compactMoney, money, monthLabel, number, percent, shortMonth } from "../lib/format.js";
import {
  aggregateCategories, aggregateStateMonths, countCustomers, deltaText, monthIndex, previousWindow,
} from "../lib/aggregate.js";

const tooltipStyle = {
  background: "var(--surface-2)",
  border: "1px solid var(--border)",
  borderRadius: 4,
  color: "var(--text)",
  fontSize: 12,
};

export default function Overview({ data }) {
  const { meta, stateMonthly, categoryMonthly, customers } = data;
  const defaultFrom = meta.completeMonths[0];
  const defaultTo = meta.completeMonths[1];
  const [from, setFrom] = useState(defaultFrom);
  const [to, setTo] = useState(defaultTo);
  const [states, setStates] = useState([]);
  const [categories, setCategories] = useState([]);

  const view = useMemo(() => {
    const fromIdx = monthIndex(meta, from);
    const toIdx = monthIndex(meta, to);
    const lo = Math.min(fromIdx, toIdx);
    const hi = Math.max(fromIdx, toIdx);

    // the export stores state indices, the filter holds state codes
    const stateIdx = states.map((code) => meta.states.indexOf(code)).filter((i) => i >= 0);

    const current = aggregateStateMonths(stateMonthly, { fromIdx: lo, toIdx: hi, states: stateIdx });
    const previous = previousWindow(meta, lo, hi);
    const prev = aggregateStateMonths(stateMonthly, {
      fromIdx: Math.max(previous.prevFrom, 0), toIdx: Math.max(previous.prevTo, -1), states: stateIdx,
    });
    const people = countCustomers(customers, { fromIdx: lo, toIdx: hi, states: stateIdx });
    const categoryIdx = categories.map((name) => meta.categories.indexOf(name)).filter((i) => i >= 0);
    const categoriesAgg = aggregateCategories(categoryMonthly, { fromIdx: lo, toIdx: hi, categories: categoryIdx });

    const ordered = [...current.byMonth.values()]
      .sort((a, b) => a.m - b.m)
      .map((row) => ({
        month: meta.months[row.m],
        label: shortMonth(meta.months[row.m]),
        gmv: row.gmv,
        orders: row.orders,
        customers: people.perMonth.get(row.m) || 0,
      }));
    const monthly = ordered.map((row, i) => {
      const window = ordered.slice(Math.max(0, i - 2), i + 1);
      return { ...row, ordersAvg: window.reduce((total, item) => total + item.orders, 0) / window.length };
    });

    const byState = [...current.byState.values()]
      .map((row) => ({ state: meta.states[row.s], gmv: row.gmv, orders: row.orders }))
      .sort((a, b) => b.gmv - a.gmv)
      .slice(0, 10)
      .reverse();

    return { totals: current.totals, prevTotals: prev.totals, monthly, byState, categoriesAgg, people,
             comparable: previous.comparable };
  }, [stateMonthly, categoryMonthly, customers, meta, from, to, states, categories]);

  const { totals, prevTotals, monthly, byState, categoriesAgg, comparable } = view;
  const aov = totals.orders ? totals.gmv / totals.orders : null;
  const prevAov = prevTotals.orders ? prevTotals.gmv / prevTotals.orders : null;
  const review = totals.reviewCount ? totals.reviewSum / totals.reviewCount : null;
  const lateRate = totals.delivered ? (100 * totals.late) / totals.delivered : null;
  const delta = (current, previous) => (comparable ? deltaText(current, previous) : null);

  if (!totals.orders) {
    return (
      <main className="main">
        <div className="topbar">
          <div>
            <p className="eyebrow">Olist marketplace · commerce analytics</p>
            <h1>Executive overview</h1>
            <p className="subtitle">Revenue, demand and service quality for the marketplace.</p>
          </div>
        </div>
        <FilterBar meta={meta} from={from} to={to} onFrom={setFrom} onTo={setTo}
                   states={states} onStates={setStates} categories={categories} onCategories={setCategories} />
        <EmptyState>No orders match these filters. Widen the period or clear a filter.</EmptyState>
      </main>
    );
  }

  const totalCategoryRevenue = categoriesAgg.reduce((sum, row) => sum + row.revenue, 0);
  const categoryBars = categoriesAgg.slice(0, 8)
    .map((row) => ({ name: meta.categories[row.c], revenue: row.revenue,
                     share: totalCategoryRevenue ? (100 * row.revenue) / totalCategoryRevenue : 0 }))
    .reverse();

  return (
    <main className="main">
      <div className="topbar">
        <div>
          <p className="eyebrow">Olist marketplace · commerce analytics</p>
          <h1>Executive overview</h1>
          <p className="subtitle">
            Revenue, demand and service quality for the selected period. Revenue counts orders that are not
            canceled or unavailable; the data has no product cost, so there is no margin here.
          </p>
        </div>
        <div className="topbar-right">
          <span className="period-badge">{monthLabel(from)} – {monthLabel(to)}</span>
        </div>
      </div>

      <FilterBar meta={meta} from={from} to={to} onFrom={setFrom} onTo={setTo}
                 states={states} onStates={setStates} categories={categories} onCategories={setCategories}
                 note="The category filter applies to the category mix; every other panel follows the period and state filters." />

      <div className="kpi-grid">
        <KpiCard label="GMV" value={money(totals.gmv)} hint="Merchandise plus freight on revenue orders"
                 delta={delta(totals.gmv, prevTotals.gmv)} />
        <KpiCard label="Orders" value={number(totals.orders)} hint="Orders placed in the period"
                 delta={delta(totals.orders, prevTotals.orders)} />
        <KpiCard label="Avg order value" value={money(aov)} hint="GMV divided by orders"
                 delta={delta(aov, prevAov)} />
        <KpiCard label="Customers" value={number(view.people.count)} hint="Distinct people, not order rows" />
        <KpiCard label="Average review" value={number(review, 2)} hint="1 to 5, from customer surveys" />
        <KpiCard label="Late deliveries" value={percent(lateRate)} hint="Delivered after the promised date" />
      </div>

      <div className="grid-2">
        <ChartFrame title="Revenue trend" note="Monthly GMV across the selected period." height={280}>
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={monthly} margin={CHART_MARGIN}>
              <defs>
                <linearGradient id="gmvFill" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="var(--accent)" stopOpacity={0.1} />
                  <stop offset="100%" stopColor="var(--accent)" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid {...gridProps} />
              <XAxis dataKey="label" {...axisX} />
              <YAxis {...axisY} tickFormatter={compactMoney} />
              <Tooltip contentStyle={tooltipStyle} formatter={(value) => [money(value), "GMV"]}
                       labelFormatter={(label, payload) => payload?.[0]?.payload?.month || label} />
              <Area isAnimationActive={false} type="monotone" dataKey="gmv" stroke="var(--accent)" strokeWidth={2}
                    fill="url(#gmvFill)" />
            </AreaChart>
          </ResponsiveContainer>
        </ChartFrame>

        <ChartFrame title="Revenue by state" note="Top ten states by GMV in the selected period." height={280}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={byState} layout="vertical" margin={{ ...CHART_MARGIN, left: 8 }}>
              <CartesianGrid stroke="var(--grid)" horizontal={false} />
              <XAxis type="number" {...axisX} tickFormatter={compactMoney} />
              <YAxis type="category" dataKey="state" {...axisY} width={44} />
              <Tooltip contentStyle={tooltipStyle} formatter={(value) => [money(value), "GMV"]} />
              <Bar isAnimationActive={false} dataKey="gmv" fill="var(--accent)" radius={[0, 4, 4, 0]} barSize={14} />
            </BarChart>
          </ResponsiveContainer>
        </ChartFrame>
      </div>

      <div className="grid-2b">
        <ChartFrame title="Demand" height={300}
                    note="Orders placed per month, with a three-month average. Distinct customers track orders within a few percent every month, so they are charted on the Customers page.">
          <ResponsiveContainer width="100%" height="100%">
            <ComposedChart data={monthly} margin={CHART_MARGIN}>
              <CartesianGrid {...gridProps} />
              <XAxis dataKey="label" {...axisX} />
              <YAxis {...axisY} />
              <Tooltip contentStyle={tooltipStyle} formatter={(value, name) => [number(value), name]}
                       labelFormatter={(label, payload) => payload?.[0]?.payload?.month || label} />
              <Legend verticalAlign="top" height={28} wrapperStyle={{ fontSize: 12, color: "var(--muted)" }} />
              <Bar isAnimationActive={false} dataKey="orders" name="Orders" fill="var(--accent)"
                   fillOpacity={0.26} radius={[2, 2, 0, 0]} barCategoryGap="22%" />
              <Line isAnimationActive={false} type="monotone" dataKey="ordersAvg" name="Three-month average"
                    stroke="var(--accent)" strokeWidth={1.5} dot={false} />
            </ComposedChart>
          </ResponsiveContainer>
        </ChartFrame>

        <ChartFrame title="Category mix" note="Merchandise revenue by category, top eight in the selected period." height={300}>
          <div className="panel-fill"><BarList
            rows={[...categoryBars].reverse().map((row) => ({ label: row.name, value: row.revenue, share: row.share }))}
            valueFormat={money}
            shareFormat={percent}
          /></div>
        </ChartFrame>
      </div>

      <p className="footer-note">
        Source: {meta.source} ({meta.licence}). Revenue excludes canceled and unavailable orders.
        Complete months are Jan 2017 to Aug 2018. Figures are computed from the warehouse marts and
        exported by <code>analysis/export_json.py</code>; the page aggregates them in the browser and
        never invents a value.
      </p>
    </main>
  );
}
