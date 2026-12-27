with calendar_totals as (
    select
        count(*) as recorded_days,
        count(*) filter (where is_available) as available_days
    from {{ ref('stg_calendar') }}
),

mart_totals as (
    select
        coalesce(sum(recorded_days), 0) as recorded_days,
        coalesce(sum(available_days), 0) as available_days
    from {{ ref('mart_neighbourhood_monthly_availability') }}
)

select
    c.recorded_days as calendar_recorded_days,
    m.recorded_days as mart_recorded_days,
    c.available_days as calendar_available_days,
    m.available_days as mart_available_days
from calendar_totals as c
cross join mart_totals as m
where c.recorded_days <> m.recorded_days
    or c.available_days <> m.available_days
