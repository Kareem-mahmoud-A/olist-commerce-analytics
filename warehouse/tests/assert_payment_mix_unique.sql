select month_start, payment_type, count(*) as rows
from {{ ref('mart_payment_mix') }}
group by month_start, payment_type
having count(*) > 1
