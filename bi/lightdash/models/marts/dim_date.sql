-- Date dimension spanning the full range of observed transactions.
with bounds as (
    select
        min(purchase_day) as min_day,
        max(purchase_day) as max_day
    from {{ ref('stg_purchases') }}
),

spine as (
    select generate_series(min_day, max_day, interval '1 day')::date as date_day
    from bounds
)

select
    date_day                                  as date_key,
    date_day,
    extract(year from date_day)::int           as year_number,
    extract(quarter from date_day)::int        as quarter_number,
    extract(month from date_day)::int          as month_number,
    to_char(date_day, 'YYYY-MM')               as year_month,
    to_char(date_day, 'Month')                 as month_name,
    extract(day from date_day)::int            as day_of_month,
    extract(isodow from date_day)::int         as day_of_week,
    to_char(date_day, 'Day')                   as day_name,
    (extract(isodow from date_day)::int >= 6)  as is_weekend
from spine
