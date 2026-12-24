select order_id, count(*) as rows
from {{ ref('stg_order_reviews') }}
group by order_id
having count(*) > 1
