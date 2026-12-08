with monthly as (
    select
        currency,
        date_trunc('month', rate_date)::date as month_start,
        avg(rate) as avg_rate,
        min(rate) as low_rate,
        max(rate) as high_rate,
        arg_min(rate, rate_date) as first_rate,
        arg_max(rate, rate_date) as last_rate
    from {{ ref('stg_fx_rates') }}
    group by currency, date_trunc('month', rate_date)
)

select
    currency || '-' || month_start::varchar as month_key,
    currency,
    month_start,
    avg_rate,
    low_rate,
    high_rate,
    (last_rate / first_rate - 1) * 100 as change_pct
from monthly
