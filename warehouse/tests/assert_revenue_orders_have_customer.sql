select o.order_id, o.customer_unique_id
from {{ ref('fct_orders') }} o
left join {{ ref('dim_customers') }} c on c.customer_unique_id = o.customer_unique_id
where o.is_revenue_order and c.customer_unique_id is null
