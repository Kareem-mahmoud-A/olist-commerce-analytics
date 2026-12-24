-- Calendar spine covering the full data range plus the surrounding months, so
-- every month can be shown even when it has no orders.
with spine as (
    select generate_series(
        date '2016-09-01', date '2018-12-31', interval '1 day'
    )::date as date_day
)

select
    date_day,
    date_trunc('month', date_day)::date as month_start,
    extract(year from date_day)::int    as year,
    extract(month from date_day)::int   as month,
    to_char(date_day, 'Mon YYYY')       as month_label,
    to_char(date_day, 'YYYY-MM')        as year_month,
    extract(quarter from date_day)::int as quarter,
    extract(isodow from date_day)::int  as iso_dow,
    to_char(date_day, 'Dy')             as day_name,
    (extract(isodow from date_day) >= 6) as is_weekend
from spine
