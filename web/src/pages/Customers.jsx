import React, { useMemo, useState } from "react";

import ChartFrame from "../components/ChartFrame.jsx";
import FilterBar from "../components/FilterBar.jsx";
import KpiCard from "../components/KpiCard.jsx";
import BarList from "../components/BarList.jsx";
import PageShell from "../components/PageShell.jsx";
import { money, monthLabel, number, percent } from "../lib/format.js";
import { countCustomers, monthIndex } from "../lib/aggregate.js";

export default function Customers({ data, customers }) {
  const { meta, customers: index } = data;
  const [from, setFrom] = useState(meta.completeMonths[0]);
  const [to, setTo] = useState(meta.completeMonths[1]);
  const [states, setStates] = useState([]);
  const [categories, setCategories] = useState([]);

  const view = useMemo(() => {
    const lo = Math.min(monthIndex(meta, from), monthIndex(meta, to));
    const hi = Math.max(monthIndex(meta, from), monthIndex(meta, to));
    const stateIdx = states.map((code) => meta.states.indexOf(code)).filter((i) => i >= 0);
    const people = countCustomers(index, { fromIdx: lo, toIdx: hi, states: stateIdx });
    // Month-1 retention is pooled, not an average of cohort rates: a mean over
    // cohorts lets a one-person cohort at 100% outweigh a 6,000-person cohort at 0.4%.
    const monthOne = customers.cohorts.filter((row) => row[1] === 1);
    const returned = monthOne.reduce((sum, row) => sum + row[2], 0);
    const eligible = monthOne.reduce((sum, row) => sum + row[4], 0);
    const retention = eligible ? (100 * returned) / eligible : null;
    const cohorts = new Map();
    for (const [cohortIdx, monthIdx, count, pct, size] of customers.cohorts) {
      // Cohorts under 100 people are left out of the heatmap: a handful of
      // customers would swing their cells between 0% and 100%.
      if (size < 100) continue;
      if (!cohorts.has(cohortIdx)) cohorts.set(cohortIdx, []);
      cohorts.get(cohortIdx).push([monthIdx, count, pct]);
    }
    const total = customers.repeat.customers;
    return {
      people: people.count,
      retention,
      repeatRate: total ? (100 * customers.repeat.repeatCustomers) / total : null,
      segments: customers.segments,
      cohorts,
      champions: customers.segments.find((s) => s.segment === "Champions")?.customers ?? 0,
    };
  }, [meta, from, to, states, index, customers]);

  const revenueTotal = view.segments.reduce((sum, row) => sum + row.monetary, 0);
  const peopleTotal = view.segments.reduce((sum, row) => sum + row.customers, 0);

  return (
    <PageShell
      eyebrow="Olist marketplace · commerce analytics"
      title="Customers: value and retention"
      subtitle="Segments and cohorts are computed per person over the whole extract, which is how the warehouse defines them. The customer count follows the period and state filters."
      badge={`${monthLabel(from)} – ${monthLabel(to)}`}
      filters={<FilterBar meta={meta} from={from} to={to} onFrom={setFrom} onTo={setTo}
                          states={states} onStates={setStates}
                          categories={categories} onCategories={setCategories}
                          note="Segments and cohorts are all-time; the category filter does not apply here." />}
      footer={`Source: ${meta.source} (${meta.licence}). RFM recency is measured from the last purchase in the extract, not from today. Repeat rate counts people with more than one revenue order.`}
    >
      <div className="kpi-grid">
        <KpiCard label="Customers" value={number(view.people)} hint="Distinct people in the selected period and states" />
        <KpiCard label="Repeat customers" value={percent(view.repeatRate)} hint="Share with more than one order, whole extract" />
        <KpiCard label="Month-1 retention" value={percent(view.retention, 2)} hint="Share who buy again the month after their first purchase, pooled over cohorts" />
        <KpiCard label="Champions" value={number(view.champions)} hint="Four or more orders and recent activity" />
      </div>

      <div className="grid-2">
        <ChartFrame title="Customers by segment" note={`Every customer in the extract sits in exactly one RFM segment. Shares are of the ${number(peopleTotal)} people in the extract; the ${number(view.people)} in the KPI above counts only those who bought inside the selected period.`} height="auto">
          <BarList rows={[...view.segments].sort((a, b) => b.customers - a.customers)
            .map((row) => ({ label: row.segment, value: row.customers,
                             share: peopleTotal ? (100 * row.customers) / peopleTotal : 0 }))}
            valueFormat={(v) => number(v)} shareFormat={percent} />
        </ChartFrame>

        <ChartFrame title="Revenue by segment" note="Lifetime value per segment across the whole extract, with its share of all-time revenue." height="auto">
          <BarList rows={[...view.segments].sort((a, b) => b.monetary - a.monetary)
            .map((row) => ({ label: row.segment, value: row.monetary,
                             share: revenueTotal ? (100 * row.monetary) / revenueTotal : 0 }))}
            valueFormat={(v) => money(v)} shareFormat={percent} />
        </ChartFrame>
      </div>

      <section className="section">
        <h2 className="section-title">Cohort retention</h2>
        <p className="section-note">
          Each row is the month a customer first bought; columns count months forward. Cells are the share of
          that cohort buying in that month, in percent: 100 means the whole cohort in its first month, 0.4 means
          four in a thousand a month later. Cohorts under 100 customers are omitted, and the KPI above is these
          cells pooled, not their average. Lighter cells are weaker retention.
        </p>
        <div className="chart-card">
          <div className="heatmap">
            <div className="heatmap-row">
              <span className="heatmap-label" />
              {Array.from({ length: 13 }, (_, i) => <span key={i} className="heatmap-head">{i}</span>)}
            </div>
            {[...view.cohorts.entries()].map(([cohortIdx, cells]) => (
              <div className="heatmap-row" key={cohortIdx}>
                <span className="heatmap-label">{monthLabel(meta.months[cohortIdx])}</span>
                {Array.from({ length: 13 }, (_, i) => {
                  const cell = cells.find(([m]) => m === i);
                  const value = cell ? cell[2] : null;
                  const opacity = value === null ? 0 : Math.min(0.96, 0.06 + 0.9 * Math.sqrt(Math.min(1, value / 3)));
                  return (
                    <span key={i} className="heatmap-cell"
                          title={value === null ? "" : `${percent(value)} retained`}
                          style={{ background: value === null ? "transparent" : `color-mix(in srgb, var(--accent) ${Math.round(opacity * 100)}%, transparent)` }}>
                      {value === null ? "" : value >= 10 ? Math.round(value) : value.toFixed(1)}
                    </span>
                  );
                })}
              </div>
            ))}
          </div>
        </div>
      </section>
    </PageShell>
  );
}
