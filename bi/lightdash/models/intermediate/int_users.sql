-- Users enriched with the region lookup.
select
    u.user_id,
    u.user_name,
    u.user_email,
    u.country_name,
    cr.region       as country_region,
    u.signup_date
from {{ ref('stg_users') }} u
left join {{ ref('country_regions') }} cr
    on u.country_name = cr.country
