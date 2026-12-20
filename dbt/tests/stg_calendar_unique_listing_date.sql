select
    listing_id,
    calendar_date,
    count(*) as row_count
from {{ ref('stg_calendar') }}
group by listing_id, calendar_date
having count(*) > 1