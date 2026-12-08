-- One row per date and currency. Windows use calendar days, so gaps do not distort averages.
with rates as (
    select * from {{ ref('stg_fx_rates') }}
)

select
    rate_key,
    rate_date,
    currency,
    rate,
    avg(rate) over (
        partition by currency order by rate_date
        range between interval 6 day preceding and current row
    ) as avg_7d,
    avg(rate) over (
        partition by currency order by rate_date
        range between interval 29 day preceding and current row
    ) as avg_30d,
    (rate / lag(rate) over (partition by currency order by rate_date) - 1) * 100
        as daily_change_pct
from rates
