{{ config(materialized='table') }}

with listing_days as (
    select
        coalesce(l.neighbourhood, 'Sin barrio') as neighbourhood,
        cast(date_trunc('month', c.calendar_date) as date) as month_start,
        c.listing_id,
        c.is_available
    from {{ ref('stg_calendar') }} as c
    left join {{ ref('stg_listings') }} as l
        on c.listing_id = l.listing_id
),

monthly as (
    select
        neighbourhood,
        month_start,
        count(distinct listing_id) as listing_count,
        count(*) as recorded_days,
        count(*) filter (where is_available) as available_days
    from listing_days
    group by neighbourhood, month_start
)

select
    neighbourhood,
    month_start,
    listing_count,
    recorded_days,
    available_days,
    round(100.0 * available_days / recorded_days, 2) as availability_pct
from monthly
