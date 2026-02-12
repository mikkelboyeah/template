# Loan Consolidation Analysis - Project Context

## 1. Project Overview
**Goal**: Analyze three scenarios for consolidating two cooperative housing loans (IN1, IN2) into a private mortgage. The objective is to evaluate liquidity (monthly cash flow) vs. wealth accumulation (total interest cost) and compare this against investing surplus cash.

**Tech Stack**: Python, Pandas, Numpy Financial, Jupyter Notebook, ipywidgets.
**Location**: `loan_consolidation_analysis/` directory.

## 2. Key Files
-   `notebooks/loan_analysis.ipynb`: The main interactive tool. Generates payment schedules and comparison tables.
-   `src/loan_utils.py`: Contains the `Loan` class. Implements payment schedule generation (ACT/365 day count).
-   `scripts/update_notebook.py`: Script to safely update the notebook's JSON structure.
-   `tests/test_loan_model.py`: **Critical verification**. Ensures the model correctly handles fees and matches the user's "Status Quo" total payment.

## 3. Scenarios (Feb 2026 Update)
1.  **Scenario A (Status Quo)**: 
    -   Keep **Private Loan** (4.90%) and **IN Loans** (5.19%) separate. 
    -   Total Monthly Payment: **~33,943 kr**.
2.  **Scenario B (Consolidated - Liquidity)**: 
    -   Merge IN1 + IN2 + **5000 kr fee** into Private Loan.
    -   New Terms: **30 Years**, **4.84%** Nominal Rate (Toggleable).
    -   Goal: Lower monthly payment (~32,740 kr).
3.  **Scenario C (Consolidated - Wealth)**: 
    -   Merge same as B.
    -   **Fix Monthly Payment** to match Scenario A (33,943 kr).
    -   Goal: Pay down debt faster by maintaining current cash flow.

## 4. Investment vs Repayment Module (Section 4)
**Objective**: Determine the optimal use of *surplus* liquidity (either a lump sum or monthly savings).

**Strategy A: ASK Fund Investment**:
-   **Structure**: Aksjesparekonto (ASK).
-   **Growth**: `Balance * (1 + Return - Fee)`.
-   **Taxation**: 
    -   **Shielding (Skjermingsfradrag)**: Risk-free rate (default 3.5%) applied to cost basis annually reduces taxable gain.
    -   **Tax on Gains**: 37.84% (2024 Rule: 22% * 1.72 adjustment factor) applied to `Gain - Shielding`.
    -   **Wealth Tax**: Ignored for this analysis (User decision).

**Strategy B: Extra Loan Repayment**:
-   **Structure**: Additional payments into the consolidated loan (Scenario C).
-   **Return**: Guaranteed "risk-free" return equal to the loan's *effective* daily rate.
-   **Taxation**: Interest payments are tax-deductible (22%).
    -   **Net Return**: `Loan Rate * (1 - 0.22)`.
-   **Wealth Effect**: Every 1 kr paid down increases Net Wealth by 1 kr.

**Comparison Metrics**:
-   **Net Wealth Trajectory** over 10-30 years.
-   Interactive Dashboard (Widgets) allows toggling: Lump Sum, Monthly Surplus, Fund Return, Fees, Loan Rate.

## 5. Important Logic Details
-   **Fee Handling Rule**: The `Loan` class adds the `fee_per_term` to the calculated payment.
    -   To target a specific *total* monthly outflow (e.g., 33,943 kr), we must initialize the loan with `fixed_payment = Target - Fee`.
    -   *Regression Test*: `tests/test_loan_model.py` verifies this logic.
-   **Day Count Convention**: **ACT/365**. Interest = `balance * rate * days / 365.0`.
-   **Consolidation Fee**: 5000 kr is added to the principal balance for Scenarios B and C.

## 6. How to Run
-   **Run Tests**: `uv run python tests/test_loan_model.py` (Must execute from project root to find `src`).
-   **Update Notebook**: `uv run python scripts/update_notebook.py`
-   **Use Notebook**: Open `notebooks/loan_analysis.ipynb` and "Run All".

## 7. Strategic Learnings & Challenges
-   **Scenario C (Wealth Optimization)**: Validated that maintaining the higher payment of Scenario A on a lower-interest loan accelerates repayment significantly (approx. 2.5 years faster than 30y term).
-   **Notebook Interactivity**:
    -   **Duplicate Graphs Issue**: Using `ipywidgets` with `matplotlib` inside a Jupyter notebook can cause plot duplication if the output context isn't strictly managed.
    -   **Solution Strategy**: Use `plt.ioff()`, explicit `widgets.Output` capture, and `display.clear_output(wait=True)` to control rendering cycles.
-   **Formatting**: Large financial figures require explicit Y-axis formatting (e.g., `ticker.StrMethodFormatter('{x:,.0f}')`) to avoid scientific notation (1e6).
