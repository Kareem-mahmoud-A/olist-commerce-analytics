import {
  ChartFrame, CHART_MARGIN, axisX, axisY, gridProps, KpiCard, EmptyState, BarList, ContextStrip, Alert,
} from "@kareem/portfolio-ui";
import React, { useMemo, useState } from "react";
import {
  Area, AreaChart, Bar, BarChart, CartesianGrid, ComposedChart, Legend, Line,
  ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";

import FilterBar from "../components/FilterBar.jsx";
import { compactMoney, money, monthLabel, number, percent, shortMonth } from "../lib/format.js";
import {
  aggregateCategories, aggregateStateMonths, countCustomers, deltaText, monthIndex, previousWindow,
} from "../lib/aggregate.js";

const tooltipStyle = {
  background: "var(--surface)",
  border: "1px solid var(--hairline-strong)",
  borderRadius: 8,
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

    return {
      totals: current.totals, prevTotals: prev.totals, monthly, byState, categoriesAgg, people,
      comparable: previous.comparable,
    };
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
    .map((row) => ({
      name: meta.categories[row.c],
      revenue: row.revenue,
      share: totalCategoryRevenue ? (100 * row.revenue) / totalCategoryRevenue : 0,
    }))
    .reverse();

  // Dynamic data-backed takeaways computed strictly from the current filtered slice
  const peakMonth = monthly.reduce((best, r) => (r.gmv > best.gmv ? r : best), monthly[0]);
  const topState = byState[byState.length - 1];
  const topStateShare = topState && totals.gmv ? (100 * topState.gmv) / totals.gmv : 0;
  const avgMonthlyOrders = monthly.length ? totals.orders / monthly.length : 0;
  const topCat = categoryBars[categoryBars.length - 1];

  return (
    <main className="main">
      <div className="topbar">
        <div>
          <p className="eyebrow">Olist Marketplace · E-Commerce Analytics</p>
          <h1>Where does Olist revenue come from, and where does delivery fail?</h1>
          <p className="subtitle">
            Rebuilt from a tested Postgres + dbt warehouse over Brazilian marketplace orders. Filter by period, state,
            or product category to inspect GMV concentration, order volume, and delivery reliability.
          </p>
        </div>
        <div className="topbar-right">
          <span className="period-badge">{monthLabel(from)} – {monthLabel(to)}</span>
        </div>
      </div>

      <ContextStrip items={[
        { label: "Data Source & Type", value: "Olist Public Marketplace Dataset (Real · CC BY-NC-SA 4.0)" },
        { label: "Analysis Window", value: `${monthLabel(from)} – ${monthLabel(to)} (${monthly.length} months)` },
        { label: "Records in View", value: `${number(totals.orders)} orders · ${number(view.people.count)} customers` },
        { label: "Decision Scope", value: "Regional logistics SLA & category mix (no COGS/margin in source)" },
      ]} />

      <FilterBar meta={meta} from={from} to={to} onFrom={setFrom} onTo={setTo}
                 states={states} onStates={setStates} categories={categories} onCategories={setCategories}
                 note="The category filter applies to the category mix; every other panel follows the period and state filters." />

      <div className="kpi-grid">
        <KpiCard label="Gross Merchandise Value" value={money(totals.gmv)} unit="BRL"
                 formula="Merchandise + freight on non-canceled orders"
                 delta={delta(totals.gmv, prevTotals.gmv)} />
        <KpiCard label="Confirmed Orders" value={number(totals.orders)} unit="orders"
                 formula="Excludes canceled & unavailable orders"
                 delta={delta(totals.orders, prevTotals.orders)} />
        <KpiCard label="Avg Order Value" value={money(aov)} unit="BRL"
                 formula="GMV ÷ confirmed orders"
                 delta={delta(aov, prevAov)} />
        <KpiCard label="Distinct Customers" value={number(view.people.count)} unit="buyers"
                 formula="Unique buyer IDs (not order rows)" />
        <KpiCard label="Customer Review" value={number(review, 2)} unit="/ 5.0"
                 formula="Mean score across surveyed orders" />
        <KpiCard label="Late Delivery Rate" value={percent(lateRate)}
                 formula="Delivered after promised date ÷ delivered" />
      </div>

      <div className="grid-2">
        <ChartFrame
          title="How did monthly marketplace GMV evolve over time?"
          note="Monthly Gross Merchandise Value (BRL, merchandise + freight) across the selected period."
          takeaway={peakMonth
            ? `Peak GMV occurred in ${monthLabel(peakMonth.month)} at ${money(peakMonth.gmv)} (${number(peakMonth.orders)} orders).`
            : null}
          height={270}
        >
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={monthly} margin={CHART_MARGIN}>
              <defs>
                <linearGradient id="gmvFill" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="var(--accent)" stopOpacity={0.14} />
                  <stop offset="100%" stopColor="var(--accent)" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid {...gridProps} />
              <XAxis dataKey="label" {...axisX} />
              <YAxis {...axisY} tickFormatter={compactMoney} />
              <Tooltip contentStyle={tooltipStyle} formatter={(value) => [money(value), "GMV (BRL)"]}
                       labelFormatter={(label, payload) => payload?.[0]?.payload?.month || label} />
              <Area isAnimationActive={false} type="monotone" dataKey="gmv" stroke="var(--accent)" strokeWidth={2.2}
                    fill="url(#gmvFill)" />
            </AreaChart>
          </ResponsiveContainer>
        </ChartFrame>

        <ChartFrame
          title="Which Brazilian states generate the most revenue?"
          note="Top ten customer states ranked by GMV (BRL) in the selected period."
          takeaway={topState
            ? `${topState.state} leads the selected slice with ${money(topState.gmv)} (${percent(topStateShare)} of total GMV).`
            : null}
          height={270}
        >
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={byState} layout="vertical" margin={{ ...CHART_MARGIN, left: 8 }}>
              <CartesianGrid stroke="var(--grid)" horizontal={false} />
              <XAxis type="number" {...axisX} tickFormatter={compactMoney} />
              <YAxis type="category" dataKey="state" {...axisY} width={44} />
              <Tooltip contentStyle={tooltipStyle} formatter={(value) => [money(value), "GMV (BRL)"]} />
              <Bar isAnimationActive={false} dataKey="gmv" fill="var(--accent)" radius={[0, 4, 4, 0]} barSize={14} />
            </BarChart>
          </ResponsiveContainer>
        </ChartFrame>
      </div>

      <div className="grid-2b">
        <ChartFrame
          title="How does monthly order volume track against its 3-month average?"
          note="Bars show monthly orders; line shows the trailing 3-month rolling average."
          takeaway={`Averaged ${number(Math.round(avgMonthlyOrders))} confirmed orders per month across the ${monthly.length}-month window.`}
          height={285}
        >
          <ResponsiveContainer width="100%" height="100%">
            <ComposedChart data={monthly} margin={CHART_MARGIN}>
              <CartesianGrid {...gridProps} />
              <XAxis dataKey="label" {...axisX} />
              <YAxis {...axisY} />
              <Tooltip contentStyle={tooltipStyle} formatter={(value, name) => [number(Math.round(value)), name]}
                       labelFormatter={(label, payload) => payload?.[0]?.payload?.month || label} />
              <Legend verticalAlign="top" height={28} wrapperStyle={{ fontSize: 12, color: "var(--muted)" }} />
              <Bar isAnimationActive={false} dataKey="orders" name="Monthly orders" fill="var(--accent)"
                   fillOpacity={0.28} radius={[3, 3, 0, 0]} barCategoryGap="22%" />
              <Line isAnimationActive={false} type="monotone" dataKey="ordersAvg" name="3-month average"
                    stroke="var(--accent)" strokeWidth={2} dot={false} />
            </ComposedChart>
          </ResponsiveContainer>
        </ChartFrame>

        <ChartFrame
          title="Which product categories drive merchandise revenue?"
          note="Top eight categories by merchandise value (BRL) and share of category revenue."
          takeaway={topCat
            ? `${topCat.name} is #1 at ${money(topCat.revenue)} (${percent(topCat.share)} of filtered category sales).`
            : null}
          height={285}
        >
          <div className="panel-fill"><BarList
            rows={[...categoryBars].reverse().map((row) => ({ label: row.name, value: row.revenue, share: row.share }))}
            valueFormat={money}
            shareFormat={percent}
          /></div>
        </ChartFrame>
      </div>

      <Alert tone="info" title="What this data supports — and what it cannot say">
        Use the <strong>Delivery &amp; payments</strong> and <strong>Geography</strong> tabs to see how late deliveries
        outside the southeast drive lower review scores. Because the public Olist dataset contains no product cost
        (COGS) or ad spend, gross margin and customer acquisition cost cannot be calculated here.
      </Alert>

      <p className="footer-note">
        Source: {meta.source} ({meta.licence}). Revenue excludes canceled and unavailable orders.
        Complete months are Jan 2017 to Aug 2018. Aggregated client-side from dbt warehouse exports.
      </p>
    </main>
  );
}
