/* Aggregation helpers. They only sum rows the warehouse exported; no metric is
   redefined here. */
const indexOf = (arr, value) => arr.indexOf(value);

export const monthIndex = (meta, iso) => indexOf(meta.months, iso);

export function aggregateStateMonths(stateMonthly, { fromIdx, toIdx, states }) {
  const selected = states && states.length ? new Set(states) : null;
  const totals = { orders: 0, item: 0, freight: 0, gmv: 0, delivered: 0, late: 0, reviewSum: 0, reviewCount: 0 };
  const byMonth = new Map();
  const byState = new Map();

  for (const row of stateMonthly) {
    const [m, s, orders, item, freight, gmv, delivered, late, reviewSum, reviewCount] = row;
    if (m < fromIdx || m > toIdx) continue;
    if (selected && !selected.has(s)) continue;

    totals.orders += orders; totals.item += item; totals.freight += freight; totals.gmv += gmv;
    totals.delivered += delivered; totals.late += late;
    totals.reviewSum += reviewSum; totals.reviewCount += reviewCount;

    const month = byMonth.get(m) || { m, orders: 0, gmv: 0, delivered: 0, late: 0, reviewSum: 0, reviewCount: 0 };
    month.orders += orders; month.gmv += gmv; month.delivered += delivered; month.late += late;
    month.reviewSum += reviewSum; month.reviewCount += reviewCount;
    byMonth.set(m, month);

    const state = byState.get(s) || { s, orders: 0, gmv: 0 };
    state.orders += orders; state.gmv += gmv;
    byState.set(s, state);
  }
  return { totals, byMonth, byState };
}

/** Distinct people in the period and states, from the exported customer index. */
export function countCustomers(customers, { fromIdx, toIdx, states }) {
  const selected = states && states.length ? new Set(states) : null;
  let count = 0;
  const perMonth = new Map();
  for (const entry of customers) {
    if (selected && !selected.has(entry[0])) continue;
    let hit = false;
    for (let i = 1; i < entry.length; i += 1) {
      const m = entry[i];
      if (m < fromIdx || m > toIdx) continue;
      hit = true;
      perMonth.set(m, (perMonth.get(m) || 0) + 1);
    }
    if (hit) count += 1;
  }
  return { count, perMonth };
}

export function aggregateCategories(categoryMonthly, { fromIdx, toIdx, categories }) {
  const selected = categories && categories.length ? new Set(categories) : null;
  const byCategory = new Map();
  for (const row of categoryMonthly) {
    const [m, c, , units, revenue, freight, avgPrice, reviewSum, reviewCount] = row;
    if (m < fromIdx || m > toIdx) continue;
    if (selected && !selected.has(c)) continue;
    const acc = byCategory.get(c) || { c, units: 0, revenue: 0, freight: 0, reviewSum: 0, reviewCount: 0, priceSum: 0 };
    acc.units += units; acc.revenue += revenue; acc.freight += freight;
    acc.reviewSum += reviewSum; acc.reviewCount += reviewCount;
    acc.priceSum += avgPrice * units;
    byCategory.set(c, acc);
  }
  return [...byCategory.values()]
    .map((a) => ({ ...a, avgPrice: a.units ? a.priceSum / a.units : null,
                   review: a.reviewCount ? a.reviewSum / a.reviewCount : null }))
    .sort((x, y) => y.revenue - x.revenue);
}

export function previousWindow(meta, fromIdx, toIdx) {
  const length = toIdx - fromIdx + 1;
  const prevTo = fromIdx - 1;
  const prevFrom = prevTo - length + 1;
  const firstComplete = monthIndex(meta, meta.completeMonths[0]);
  return { prevFrom, prevTo, comparable: prevFrom >= firstComplete };
}

export const deltaText = (current, previous) => {
  if (!previous || current === null || previous === null || previous === undefined) return null;
  const change = (100 * (current - previous)) / previous;
  return `${change >= 0 ? "+" : ""}${change.toFixed(1)}% vs previous period`;
};
