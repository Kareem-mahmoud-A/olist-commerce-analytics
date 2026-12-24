with expected as (
    select count(distinct customer_unique_id) as customers
    from {{ ref('fct_orders') }}
    where is_revenue_order
),
actual as (
    select count(*) as customers from {{ ref('mart_rfm') }}
)
select e.customers as expected_customers, a.customers as rfm_customers
from expected e, actual a
where e.customers <> a.customers
