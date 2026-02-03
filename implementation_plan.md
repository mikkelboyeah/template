# Loan Consolidation Analysis - Implementation Plan

## Goal Description
The objective is to analyze three scenarios for consolidating two housing cooperative loans (IN1, IN2) into a private housing loan. We will compare the Total Interest Cost and Internal Rate of Return (IRR) for each scenario using a Jupyter Notebook.

## User Review Required
> [!IMPORTANT]
> **Scenario 2 Definition**: I have interpreted "Consolidate ... and don't increase the annuity" as: Consolidate the loans into the private loan (increasing the principal), but keep the *monthly/term payment* of the private loan exactly as it is today (31,136 kr/month). This will significantly extend the loan term.
>
> **Scenario 3 Definition**: "Increase the annuity so that it corresponds to the total annuity that we pay for the three loans." This means the new private loan payment will be `Current Private Payment + IN1 Payment + IN2 Payment`. The term will be adjusted accordingly (likely shorter than Scenario 2).

## Proposed Changes

### Project Structure
```
loan_consolidation_analysis/
├── notebooks/
│   └── loan_analysis.ipynb
└── src/
    └── loan_utils.py  (Optional, if logic becomes complex)
```

### Logic & Implementation

#### 1. Loan Class
A Python class `Loan` to model the cash flows.
**Attributes:**
- `principal`: Remaining yearly balance.
- `nominal_rate`: Annual nominal interest rate.
- `term_years`: Remaining years.
- `start_date`: Calculation start date.
- `payment_freq`: Payments per year (12 for private, 4 for IN loans).
- `fees`: Term fees.
- `rate_changes`: Dictionary of `{date: new_rate}` (for IN loans changing in Oct 2025).

**Methods:**
- `calculate_annuity()`: Calculate standard annuity payment.
- `generate_cashflow()`: Return list of (date, amount) tuples.
- `calculate_irr()`: Compute IRR of the cash flow.
- `total_interest()`: Sum of interest payments.

#### 2. Validation
Compare the generated cash flow for the Private Loan against the user's provided 2026 payment plan:
- **Feb 2026**: Payment 31,136 | Interest 23,941 | Amortization 7,135 | Fee 60
- Allow for small rounding differences.

#### 3. Scenarios
- **Scenario 1 (Status Quo)**:
    - Simulate IN1 (quarterly, rate change Oct 2025).
    - Simulate IN2 (quarterly, rate change Oct 2025).
    - Simulate Private Loan (monthly, current terms).
    - `Total Cost = Sum(Interest of all three)`
    - `IRR`: Calculated on the combined cash flow.

- **Scenario 2 (Consolidate - Fixed Payment)**:
    - New Principal = `Private Balance + IN1 Share + IN2 Share`
    - Rate = Private Loan Rate (4.9% -> 5.03% effective)
    - Payment = Private Loan Current Payment (31,136 kr/mo)
    - Solve for `New Term`.

- **Scenario 3 (Consolidate - Fixed Total Annuity)**:
    - New Principal = `Private Balance + IN1 Share + IN2 Share`
    - Rate = Private Loan Rate
    - Payment = `Private Payment + (IN1 Quarterly / 3) + (IN2 Quarterly / 3)`
        - *Note*: IN loans are quarterly, private is monthly. We will convert IN payments to monthly equivalent for the "Total Annuity" sum.
    - Solve for `New Term` given the higher payment.

## Verification Plan

### Automated Tests
- In the notebook, run the `validate_private_loan()` function to ensure the 2026 cash flow matches the provided table.
- Print `PASSED` / `FAILED` status for validation.

### Manual Verification
- User to review the final numbers in the Notebook Markdown summary.
