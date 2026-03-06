with source as (
    select * from {{ ref('claim_accumulating_snapshot') }}
),

renamed as (
    select
        claim_open_date_id,
        claim_loss_date_id,
        claim_estimate_date_id,
        claim_1st_payment_date_id,
        claim_most_recent_payment_date_id,
        claim_subrogation_date_id,
        claim_close_date_id,
        policyholder_id,
        claim_supervisor_id,
        agent_id,
        coverage_id,
        covered_item_id,
        claimant_id,
        claim_status_id,
        claim_profile_id,
        claim_id,
        policy_number,
        original_reserve_nok_amount as original_reserve_nok,
        estimate_nok_amount as estimate_nok,
        current_reserve_to_date_nok_amount as current_reserve_to_date_nok,
        claim_paid_to_date_nok_amount as claim_paid_to_date_nok,
        salvage_collected_to_date_nok_amount as salvage_collected_to_date_nok,
        subro_payment_collected_to_date_nok_amount as subro_payment_collected_to_date_nok,
        claim_loss_to_open_lag,
        claim_open_to_estimate_lag,
        claim_open_to_1st_payment_lag,
        claim_open_to_subrogation_lag,
        claim_open_to_closed_lag,
        number_of_claim_transactions
    from source
)

select * from renamed
