select 'mart_kpi_monthly' as model, month_start::text as key,
       'late_rate_pct' as metric, late_rate_pct as value
from {{ ref('mart_kpi_monthly') }} where late_rate_pct < 0 or late_rate_pct > 100
union all
select 'mart_kpi_monthly', month_start::text, 'avg_review_score', avg_review_score
from {{ ref('mart_kpi_monthly') }} where avg_review_score < 1 or avg_review_score > 5
union all
select 'mart_cohort_retention', cohort_month::text, 'retention_pct', retention_pct
from {{ ref('mart_cohort_retention') }} where retention_pct < 0 or retention_pct > 100
union all
select 'mart_rfm', customer_unique_id, 'r_score', r_score::numeric
from {{ ref('mart_rfm') }} where r_score not between 1 and 5
union all
select 'mart_delivery_performance', customer_state, 'late_rate_pct', late_rate_pct
from {{ ref('mart_delivery_performance') }} where late_rate_pct < 0 or late_rate_pct > 100
