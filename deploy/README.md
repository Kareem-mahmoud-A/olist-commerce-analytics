# Deploying on free tiers

Limits below were checked on 24 December 2026 on each vendor's own page. Free tiers change; check
again before relying on them.

Nothing here has been created or deployed. These are the steps for whoever owns the accounts.

## Recommended shape

| Layer | Service | Free limits checked | Cost |
| --- | --- | --- | --- |
| Database | Neon Postgres | 1 GB storage per project, 100 CU-hours/month, 100 projects, scales to zero after 5 min idle and wakes in milliseconds, no card | $0 |
| API | Render free web service | 512 MB, spins down after 15 min without traffic, about 1 min cold start, 750 instance-hours/month | $0 |
| Dashboard | Streamlit Community Cloud | free, deploys from a public GitHub repo, app sleeps when idle | $0 |
| Showcase | GitHub Pages | static only, no backend | $0 |

Alternatives and why not: Supabase free (500 MB, pauses after a week of inactivity), Cloud Run
(always-free 180k vCPU-seconds, 360k GiB-seconds and 2M requests per month, but needs a billing
account with a card), Cloudflare D1 (SQLite, not Postgres), Hugging Face Spaces (Docker Spaces now
need PRO at $9/month), Fly.io (no free tier; smallest always-on machine about $2.19 per 30 days).

## Steps

### 1. Database on Neon

1. Create a project at https://neon.com, region closest to the audience.
2. Copy the connection string. It looks like
   `postgresql://user:password@ep-xxx.eu-central-1.aws.neon.tech/neondb?sslmode=require`.
3. From a machine with the data loaded locally, point dbt at it and build:

```bash
export DBT_HOST=ep-xxx.eu-central-1.aws.neon.tech
export DBT_PORT=5432
export DBT_USER=user
export DBT_PASSWORD=password
export DBT_DBNAME=neondb
export DBT_SCHEMA=olist
dbt build --project-dir warehouse --profiles-dir warehouse
```

4. Load the raw tables first: `python ingest/load_raw.py --dsn "<neon-url>"`. The whole warehouse is
   well under 200 MB after the geolocation aggregation, which leaves room inside the 1 GB limit.

### 2. API on Render

`deploy/render.yaml` is a blueprint: create a Blueprint from the repo in Render and set
`DATABASE_URL` to the Neon string. The free instance has 512 MB, which is enough for this API
(FastAPI plus psycopg2, no torch).

Free services spin down after 15 minutes of no traffic and take about a minute to wake, so the first
request after a quiet period is slow. Say so on the page that links to it.

### 3. Dashboard on Streamlit Community Cloud

1. Push the repo to GitHub (public).
2. At https://share.streamlit.io, create an app from the repo with entry point `dashboard/Overview.py`.
3. In the app secrets, add `DATABASE_URL = "<neon-url>"` and make sure `dashboard/data.py` reads
   `st.secrets` when the environment variable is absent.

### 4. Static showcase on GitHub Pages

GitHub Pages cannot run FastAPI, PostgreSQL or Streamlit. Use it for what it is good at: a page with
the headline numbers, the figures from `analysis/figures/`, the management report, and links to the
live API and dashboard. Regenerate the figures with `make figures` before publishing.

## What breaks on free tiers, and the answer

- **Cold starts.** The Render API takes about a minute after 15 idle minutes. Answer: a static page
  that never sleeps, and a visible note about the wait.
- **Database pauses.** Neon suspends compute after 5 minutes idle and wakes in milliseconds, so this
  is invisible in practice. Supabase's 1-week pause is not, which is why Neon is the recommendation.
- **Storage.** 1 GB on Neon. The warehouse is under 200 MB; do not load the 1,000,163-row geolocation
  table raw.
- **No free GPU.** Nothing here needs one: the heaviest job is a dbt build.
- **Streamlit sleep.** An idle app sleeps; the first visitor waits. Keep the static showcase as the
  front door.

## Cost if a paid tier ever becomes necessary

- Neon Launch: about $16/month at typical portfolio traffic.
- Render 1 CPU / 2 GB: $25/month.
- Google Cloud Run instead of Render: pay per request, roughly $0-5/month at portfolio traffic,
  but it needs a card on file.
