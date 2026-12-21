select
    order_id,
    customer_id,
    order_status,
    order_amount,
    ordered_at
from {{ ref('int_orders_with_customers') }}
