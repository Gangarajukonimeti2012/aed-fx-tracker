-- The dirham is pegged at 3.6725 per US dollar, so 1 AED should stay near 0.2723 USD.
select *
from {{ ref('stg_fx_rates') }}
where currency = 'USD' and abs(rate - 1 / 3.6725) > 0.001
