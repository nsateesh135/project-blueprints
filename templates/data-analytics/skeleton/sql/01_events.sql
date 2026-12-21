-- Daily users and conversions by channel. Grain: date x channel.
select
    event_date as date,
    channel,
    count(distinct user_id) as users,
    count(distinct if(event_name = 'purchase', user_id, null)) as conversions
from analytics.events
where event_date between @start_date and @end_date
group by 1, 2
