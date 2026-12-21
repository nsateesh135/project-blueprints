with source as (
    select * from {{ source('shop', 'orders') }}
),

renamed as (
    select
        id as order_id,
        customer_id,
        status as order_status,
        cast(amount as numeric) as order_amount,
        cast(created_at as timestamp) as ordered_at
    from source
)

select * from renamed
