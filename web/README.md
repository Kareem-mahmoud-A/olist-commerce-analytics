# Web front end (React + Vite)

The reference interface for the platform. Static build, no server at runtime, no cold start.

```bash
make export      # writes web/public/data/overview.json from the warehouse marts
make web         # npm install + production build into web/dist
cd web && npm run dev   # local development on :5173
```

Deployment: `web/dist` is a static directory. On GitHub Pages, publish it as the site root (or a
subpath; `vite.config.js` sets `base: "./"` so both work).

## How the data reaches the page

`analysis/export_json.py` reads the same marts the API and the Streamlit app read, and writes one
JSON file per page. The page aggregates those rows in the browser: summing exported rows, never
re-deriving a metric. Filters are instant because nothing is recomputed server-side.

What is exported today, and why it can be aggregated client-side:

- `stateMonthly`: one row per month and customer state with orders, item value, freight, GMV,
  delivered count, late count, review sum and review count. All of these are additive.
- `categoryMonthly`: one row per month and category with units, revenue, freight, review sum/count.
- `customers`: one entry per person with their state index and the months they bought in. This is what
  makes a distinct-customer count exact for any period and state selection, instead of summing
  monthly counts and over-counting.

## Design system

- Tokens in `src/styles.css`: colour, spacing, type scale, radii. Dark is the default; `[data-theme="light"]`
  swaps the values, and the toggle persists in `localStorage`.
- Primitives: `ChartFrame` (owns the plot margins and axis defaults so a tick label cannot be clipped),
  `KpiCard`, `BarList`, `FilterBar`, `EmptyState`.
- Charts: Recharts, one visualisation per question rather than one chart type repeated.
