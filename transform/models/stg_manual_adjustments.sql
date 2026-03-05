with source as (
    select * from {{ ref('manual_adjustments') }}
),

renamed as (
    select
        adjustment_date,
        adjustment_amount,
        reason
    from source
)

select * from renamed
