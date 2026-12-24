select order_id, purchase_ts
from {{ ref('fct_orders') }}
where purchase_ts < timestamp '2016-09-01'
   or purchase_ts > timestamp '2018-10-18'
