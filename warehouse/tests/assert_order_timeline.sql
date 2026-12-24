with t as (
    select
        count(*) as orders,
        count(*) filter (where approved_ts < purchase_ts) as approved_before_purchase,
        count(*) filter (where delivered_carrier_ts < approved_ts) as carrier_before_approved,
        count(*) filter (where delivered_customer_ts < delivered_carrier_ts) as delivered_before_carrier
    from {{ ref('int_orders_enriched') }}
)
select *
from t
where approved_before_purchase > 0
   or 100.0 * carrier_before_approved / nullif(orders, 0) > 2.0
   or 100.0 * delivered_before_carrier / nullif(orders, 0) > 0.1
