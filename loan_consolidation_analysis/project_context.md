# Loan Consolidation Analysis - Project Context

## 1. Project Overview
**Goal**: Analyze three scenarios for consolidating two cooperative housing loans (IN1, IN2) into a private mortgage. The objective is to compare "Total Interest Cost" and "IRR" (Internal Rate of Return) to decide the best path.

**Tech Stack**: Python, Pandas, Numpy Financial, Jupyter Notebook.
**Location**: `loan_consolidation_analysis/` directory.

## 2. Key Files
- `notebooks/loan_analysis.ipynb`: The main interactive tool. User runs this to see the results table and cash flow comparison.
- `src/loan_utils.py`: Contains the `Loan` class. Implements payment schedule generation.
- `scripts/run_analysis.py`: A script version of the notebook for headless verification.
- `tests/test_loan_model.py`: Unit test verifying the model matches a known "2026 Payment Plan" provided by the user.

## 3. Scenarios
1.  **Status Quo**: IN1 + IN2 (Quarterly payments) + Private Loan (Monthly). Separate.
2.  **Consolidate (Fixed Payment)**: Merge IN1+IN2 into Private Loan. Keep monthly payment fixed at current Private level (31,136 kr/mo). Extends term.
3.  **Consolidate (Fixed Total)**: Merge all. Set monthly payment equal to the sum of all current payments (~33,790 kr/mo). Keeps cash flow neutral.

## 4. Important Logic Details
-   **Day Count Convention**: **ACT/365**. Interest is calculated based on the actual number of days in the month (28, 30, 31) divided by 365.
    -   *Logic*: `interest = balance * rate * (pay_date - prev_date).days / 365.0`
-   **Fee Handling**: The input payment amount (e.g., 31,136 kr) **includes** the 60 kr term fee. The model requires the "pure loan payment" as input, so we subtract 60 kr before initializing the Loan object.
-   **Payment Dates**:
    -   Private Loan: Monthly, end of month (e.g., Jan 31, Feb 28).
    -   IN Loans: Quarterly.
-   **Start Date**: Analysis start date is **Jan 1, 2026**.

## 5. Recent Conversation Summary (Feb 2026)
-   **Validation Bug**: Initial model failed validation against the bank's plan (~450 kr discrepancy).
    -   *Fix*: Switched from 30/360 to **ACT/365** day count.
    -   *Fix*: Adjusted simulation start date to Jan 1st to ensure the Feb payment covers a full 31-day January period.
-   **Fee Bug**: Amortization was off by 60 kr.
    -   *Fix*: Realized user input included fee. Updated code to subtract fee from `fixed_payment` parameter.
-   **Current Status**: Unit tests pass exactly against the 2026 payment plan. Notebook includes a "Cash Flow Comparison" table showing side-by-side flows for all scenarios.

## 6. How to Run
-   **Run Tests**: `uv run pytest tests/test_loan_model.py`
-   **Run Script**: `uv run python loan_consolidation_analysis/scripts/run_analysis.py`
-   **Use Notebook**: Open `loan_consolidation_analysis/notebooks/loan_analysis.ipynb` in VS Code or Jupyter.

## 7. Strategic Context & Rationale
-   **Scenario 3 (Wealth Optimization)**: This scenario relies on the "Snowball Effect". By consolidating debt to the lower-interest private loan (4.9%) but **maintaining the higher total regular payment** (matching Status Quo cash flow), the "saved" interest is automatically redirected to principal repayment. This typically results in the shortest loan duration and lowest total interest cost.
-   **Scenario 2 (Liquidity Optimization)**: By keeping the private loan payment fixed at its current level despite adding the IN loan principal, the loan term is extended significantly. This minimizes monthly obligations but maximizes total interest cost over time.

## 8. Reference Parameters (Feb 2026)
*Context from initial analysis phase:*
-   **IN Loans**: Rate 5.19% (adjusted from 5.44% in Oct 2025).
-   **Private Loan**: Rate 4.90% Nominal.
-   **IN1 Share**: ~252k kr (Term end 2047).
-   **IN2 Share**: ~143k kr (Term end 2043).
