-- Date dimension spanning the full range of observed transactions.
with bounds as (
    select
        min(purchase_day) as min_day,
        max(purchase_day) as max_day
    from {{ ref('stg_purchases') }}
),

-- One row per day between the bounds. ClickHouse has no generate_series;
-- arrayJoin(range(...)) expands each bounds row into the day offsets.
spine as (
    select
        addDays(min_day, number) as date_day
    from bounds
    array join range(dateDiff('day', min_day, max_day) + 1) as number
)

select
    date_day                                  as date_key,
    date_day,
    toYear(date_day)                          as year_number,
    toQuarter(date_day)                       as quarter_number,
    toMonth(date_day)                         as month_number,
    formatDateTime(date_day, '%Y-%m')         as year_month,
    monthName(date_day)                       as month_name,
    toDayOfMonth(date_day)                    as day_of_month,
    toDayOfWeek(date_day)                     as day_of_week,
    case toDayOfWeek(date_day)
        when 1 then 'Monday'
        when 2 then 'Tuesday'
        when 3 then 'Wednesday'
        when 4 then 'Thursday'
        when 5 then 'Friday'
        when 6 then 'Saturday'
        else 'Sunday'
    end                                       as day_name,
    toDayOfWeek(date_day) >= 6                as is_weekend
from spine