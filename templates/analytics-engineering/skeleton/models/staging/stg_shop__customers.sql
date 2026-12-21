with source as (
    select * from {{ source('shop', 'customers') }}
),

renamed as (
    select
        id as customer_id,
        first_name,
        last_name,
        cast(created_at as timestamp) as created_at
    from source
)

select * from renamed
