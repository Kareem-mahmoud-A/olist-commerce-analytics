-- How customers pay, per month, in value and in order count.
with payments as (
    select
        p.order_id,
        p.payment_type,
        p.payment_value,
        p.payment_installments,
        o.purchase_month,
        o.is_revenue_order
    from {{ ref('stg_order_payments') }} p
    inner join {{ ref('fct_orders') }} o on o.order_id = p.order_id
    where o.is_revenue_order
)

select
    purchase_month as month_start,
    payment_type,
    count(distinct order_id)                                   as orders,
    round(sum(payment_value), 2)                               as payment_value,
    round(avg(payment_installments)::numeric, 2)               as avg_installments,
    round(100.0 * sum(payment_value)
          / sum(sum(payment_value)) over (partition by purchase_month), 2) as pct_of_month_value
from payments
group by purchase_month, payment_type
order by purchase_month, payment_value desc
