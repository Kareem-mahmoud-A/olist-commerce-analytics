select month_start, customer_state, count(*) as rows
from {{ ref('mart_state_monthly') }}
group by month_start, customer_state
having count(*) > 1
