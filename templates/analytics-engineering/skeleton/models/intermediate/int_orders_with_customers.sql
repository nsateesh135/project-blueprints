with orders as (
    select * from {{ ref('stg_shop__orders') }}
),

customers as (
    select * from {{ ref('stg_shop__customers') }}
)

select
    orders.order_id,
    orders.customer_id,
    orders.order_status,
    orders.order_amount,
    orders.ordered_at,
    customers.first_name,
    customers.last_name
from orders
left join customers
    on orders.customer_id = customers.customer_id
