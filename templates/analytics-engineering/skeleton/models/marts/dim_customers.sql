with customers as (
    select * from {{ ref('stg_shop__customers') }}
),

orders as (
    select
        customer_id,
        count(*) as lifetime_orders,
        sum(order_amount) as lifetime_value,
        min(ordered_at) as first_ordered_at
    from {{ ref('stg_shop__orders') }}
    group by customer_id
)

select
    customers.customer_id,
    customers.first_name,
    customers.last_name,
    orders.first_ordered_at,
    coalesce(orders.lifetime_orders, 0) as lifetime_orders,
    coalesce(orders.lifetime_value, 0) as lifetime_value
from customers
left join orders
    on customers.customer_id = orders.customer_id
