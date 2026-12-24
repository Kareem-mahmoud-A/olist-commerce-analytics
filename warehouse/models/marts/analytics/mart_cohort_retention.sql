-- Monthly acquisition cohorts and how much of each cohort buys again.
-- month_index 0 is the month of the first purchase.
with orders as (
    select * from {{ ref('fct_orders') }}
    where is_revenue_order
),

cohorts as (
    select customer_unique_id, min(purchase_month) as cohort_month
    from orders
    group by customer_unique_id
),

cohort_sizes as (
    select cohort_month, count(*) as cohort_size
    from cohorts
    group by cohort_month
),

activity as (
    select
        c.cohort_month,
        o.purchase_month as activity_month,
        (extract(year from o.purchase_month) * 12 + extract(month from o.purchase_month))
        - (extract(year from c.cohort_month) * 12 + extract(month from c.cohort_month))
            as month_index,
        o.customer_unique_id
    from orders o
    inner join cohorts c on c.customer_unique_id = o.customer_unique_id
),

agg as (
    select
        cohort_month,
        activity_month,
        month_index,
        count(distinct customer_unique_id) as customers
    from activity
    group by cohort_month, activity_month, month_index
)

select
    a.cohort_month,
    s.cohort_size,
    a.activity_month,
    a.month_index,
    a.customers,
    round(100.0 * a.customers / s.cohort_size, 2) as retention_pct
from agg a
inner join cohort_sizes s on s.cohort_month = a.cohort_month
order by a.cohort_month, a.month_index
