with source as (
    select * from {{ ref('claim_accumulating_snapshot') }}
),

renamed as (
    select
        "Claim Open Date Key" as claim_open_date,
        "Claim Loss Date Key" as claim_loss_date,
        "Claim Estimate Date Key" as claim_estimate_date,
        "Claim 1st Payment Date Key" as claim_1st_payment_date,
        "Claim Most Recent Payment Date Key" as claim_most_recent_payment_date,
        "Claim Subrogation Date Key" as claim_subrogation_date,
        "Claim Close Date Key" as claim_close_date,
        "Policyholder Key" as policyholder_id,
        "Claim Supervisor Key" as claim_supervisor_id,
        "Agent Key" as agent_id,
        "Coverage Key" as coverage_id,
        "Covered Item Key" as covered_item_id,
        "Claimant Key" as claimant_id,
        "Claim Status Key" as claim_status_id,
        "Claim Profile Key" as claim_profile_id,
        "Claim Key" as claim_id,
        "Policy Number" as policy_number,
        "Original Reserve NOK Amount" as original_reserve_nok,
        "Estimate NOK Amount" as estimate_nok,
        "Current Reserve to Date NOK Amount" as current_reserve_to_date_nok,
        "Claim Paid to Date NOK Amount" as claim_paid_to_date_nok,
        "Salvage Collected to Date NOK Amount" as salvage_collected_to_date_nok,
        "Subro Payment Collected to Date NOK Amount" as subro_payment_collected_to_date_nok,
        "Claim Loss to Open Lag" as claim_loss_to_open_lag,
        "Claim Open to Estimate Lag" as claim_open_to_estimate_lag,
        "Claim Open to 1st Payment Lag" as claim_open_to_1st_payment_lag,
        "Claim Open to Subrogation Lag" as claim_open_to_subrogation_lag,
        "Claim Open to Closed Lag" as claim_open_to_closed_lag,
        "Number of Claim Transactions" as number_of_claim_transactions
    from source
)

select * from renamed
