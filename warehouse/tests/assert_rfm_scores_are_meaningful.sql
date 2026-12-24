-- The frequency score must reflect order count: a customer scored 5 on
-- frequency must have bought 5 or more times. This guards against the
-- quintile-on-ties mistake, where single-purchase customers were scored as
-- frequent buyers.
select f_score, min(frequency) as min_frequency, max(frequency) as max_frequency, count(*) as customers
from {{ ref('mart_rfm') }}
group by f_score
having (f_score = 1 and min(frequency) <> 1)
    or (f_score = 2 and min(frequency) <> 2)
    or (f_score = 3 and min(frequency) <> 3)
    or (f_score = 4 and min(frequency) <> 4)
    or (f_score = 5 and min(frequency) < 5)
