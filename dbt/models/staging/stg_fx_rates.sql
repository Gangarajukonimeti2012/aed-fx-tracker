select
    rate_date,
    quote_currency as currency,
    rate,
    rate_date::varchar || '-' || quote_currency as rate_key
from {{ source('raw', 'fx_rates') }}
where base_currency = 'AED'
