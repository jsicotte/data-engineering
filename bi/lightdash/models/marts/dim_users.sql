-- Customer dimension.
select
    user_id         as user_key,
    user_name,
    user_email,
    country_name,
    country_region,
    signup_date
from {{ ref('stg_users') }}
