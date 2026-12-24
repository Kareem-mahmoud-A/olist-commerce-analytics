select month_start, category, count(*) as rows
from {{ ref('mart_category_monthly') }}
group by month_start, category
having count(*) > 1
