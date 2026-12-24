select 'fct_orders' as model, order_id as key, item_value as value
from {{ ref('fct_orders') }} where item_value < 0 or freight_value < 0 or payment_value < 0
union all
select 'fct_order_items', order_id, price
from {{ ref('fct_order_items') }} where price < 0 or freight_value < 0
union all
select 'mart_kpi_monthly', month_start::text, merchandise_revenue
from {{ ref('mart_kpi_monthly') }} where merchandise_revenue < 0
