-- Users as they exist in the operational system, enriched with the region lookup.
select
    u.id            as user_id,
    u.name          as user_name,
    u.email         as user_email,
    u.country       as country_name,
    cr.region       as country_region,
    toDate(u.signup_date) as signup_date
from {{ source('oltp', 'users') }} u
left join {{ ref('country_regions') }} cr
    on u.country = cr.country
