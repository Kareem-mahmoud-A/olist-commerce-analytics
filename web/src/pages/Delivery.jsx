import React, { useMemo, useState } from "react";
import { Bar, BarChart, CartesianGrid, Legend, Line, LineChart, ResponsiveContainer,
  Tooltip, XAxis, YAxis } from "recharts";

import ChartFrame, { CHART_MARGIN, axisX, axisY, gridProps } from "../components/ChartFrame.jsx";
import FilterBar from "../components/FilterBar.jsx";
import KpiCard from "../components/KpiCard.jsx";
import BarList from "../components/BarList.jsx";
import PageShell from "../components/PageShell.jsx";
import { money, monthLabel, number, percent, shortMonth } from "../lib/format.js";
import { aggregateStateMonths, monthIndex } from "../lib/aggregate.js";

const tooltipStyle = { background: "var(--surface-2)", border: "1px solid var(--border)",
  borderRadius: 4, color: "var(--text)", fontSize: 12 };

export default function Delivery({ data, delivery }) {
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
    const monthly = [...agg.byMonth.values()].sort((a, b) => a.m - b.m).map((row) => ({
      label: shortMonth(meta.months[row.m]),
      month: meta.months[row.m],
      lateRate: row.delivered ? (100 * row.late) / row.delivered : null,
      orders: row.orders,
    }));
    const top = delivery.states.filter((s) => s.delivered > 200).slice(0, 10);
    const totalDelivered = delivery.states.reduce((sum, s) => sum + s.delivered, 0);
    const weightedLate = delivery.states.reduce((sum, s) => sum + s.lateRate * s.delivered, 0) / totalDelivered;
    const lateReview = delivery.states.reduce((sum, s) => sum + (s.reviewLate ?? 0) * s.delivered, 0) / totalDelivered;
    const onTimeReview = delivery.states.reduce((sum, s) => sum + (s.reviewOnTime ?? 0) * s.delivered, 0) / totalDelivered;
    return { agg, monthly, top, lateReview, onTimeReview, allTimeLate: weightedLate };
  }, [meta, from, to, states, stateMonthly, delivery]);

  const paymentTotal = delivery.payments.reduce((sum, p) => sum + p.value, 0);
  const periodLate = view.agg.totals.delivered
    ? (100 * view.agg.totals.late) / view.agg.totals.delivered : null;

  return (
    <PageShell
      eyebrow="Olist marketplace · commerce analytics"
      title="Delivery and payments"
      subtitle="What the delivery promise costs in satisfaction, and how the money arrives. Delivery per state and the payment mix are all-time figures from their marts; the late-rate trend follows the filters."
      badge={`${monthLabel(from)} – ${monthLabel(to)}`}
      filters={<FilterBar meta={meta} from={from} to={to} onFrom={setFrom} onTo={setTo}
                          states={states} onStates={setStates}
                          categories={categories} onCategories={setCategories}
                          note="The period drives the late-rate trend and the delivered count; state panels are all-time." />}
      footer={`Source: ${meta.source} (${meta.licence}). Late means delivered after the date promised at purchase. Review averages are weighted by delivered orders.`}
    >
      <div className="kpi-grid">
        <KpiCard label="Delivered orders" value={number(view.agg.totals.delivered)} hint="Orders with a delivery date in the selected period" />
        <KpiCard label="Late rate" value={percent(periodLate)} hint="Share of delivered orders that arrived after the promise" />
        <KpiCard label="Review when late" value={number(view.lateReview, 2)} hint="All-time, weighted by delivered orders" />
        <KpiCard label="Review when on time" value={number(view.onTimeReview, 2)} hint="All-time, weighted by delivered orders" />
      </div>

      <div className="grid-2">
        <ChartFrame title="Late deliveries by month" note="Share of delivered orders that arrived late, in the selected period." height={280}>
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={view.monthly} margin={CHART_MARGIN}>
              <CartesianGrid {...gridProps} />
              <XAxis dataKey="label" {...axisX} />
              <YAxis {...axisY} tickFormatter={(v) => `${v}%`} />
              <Tooltip contentStyle={tooltipStyle} labelFormatter={(l, p) => p?.[0]?.payload?.month || l}
                       formatter={(v) => [percent(v), "Late"]} />
              <Line isAnimationActive={false} type="monotone" dataKey="lateRate" stroke="var(--accent)" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </ChartFrame>

        <ChartFrame title="Late rate by state" note="All-time, states with more than 200 delivered orders." height={280}>
          <div className="panel-fill"><BarList rows={[...delivery.states].filter((s) => s.delivered > 200)
            .sort((a, b) => b.lateRate - a.lateRate).slice(0, 10)
            .map((s) => ({ label: s.state, value: s.lateRate, share: s.delivered }))}
            valueFormat={(v) => percent(v)} shareFormat={(v) => `${number(v)} orders`} /></div>
        </ChartFrame>
      </div>

      <div className="grid-2b">
        <ChartFrame title="Promised versus actual" note="Days from purchase to the door against the date promised, largest ten states, all-time." height={300}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={view.top} margin={CHART_MARGIN} barGap={2}>
              <CartesianGrid {...gridProps} />
              <XAxis dataKey="state" {...axisX} />
              <YAxis {...axisY} tickFormatter={(v) => `${v}d`} />
              <Tooltip contentStyle={tooltipStyle} formatter={(v, n) => [`${number(v, 1)} days`, n]} />
              <Legend verticalAlign="top" height={26} wrapperStyle={{ fontSize: 12, color: "var(--muted)" }} />
              <Bar isAnimationActive={false} dataKey="promisedDays" name="Promised" fill="var(--series-categorical-2)" radius={[3, 3, 0, 0]} />
              <Bar isAnimationActive={false} dataKey="avgDays" name="Actual" fill="var(--accent)" radius={[3, 3, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartFrame>

        <ChartFrame title="Payment mix" note="Share of payment value by method, all-time." height="auto">
          <BarList rows={delivery.payments.map((p) => ({ label: p.type, value: p.value,
              share: paymentTotal ? (100 * p.value) / paymentTotal : 0 }))}
            valueFormat={money} shareFormat={percent} />
        </ChartFrame>
      </div>
    </PageShell>
  );
}
