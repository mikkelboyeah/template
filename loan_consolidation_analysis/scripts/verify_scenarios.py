
import sys
import os
import numpy_financial as npf
import pandas as pd
import numpy as np
from datetime import date
from dateutil.relativedelta import relativedelta

# Add src to path to import Loan utility
sys.path.append(os.path.abspath('loan_consolidation_analysis/src'))
try:
    from loan_utils import Loan
except ImportError:
    # Fallback if running from root
    sys.path.append(os.path.abspath('src'))
    from loan_utils import Loan

def verify_scenarios():
    sim_start = date(2026, 1, 1)
    
    # --- SCENARIO A (Status Quo) ---
    # 1. Private Loan (unchanged)
    # Note: Principal from previous context was ~5.75M. 
    # User didn't specify changing private_base principal, only IN loans.
    # We'll use the value from the notebook (5752781) or infer it? 
    # User said "private_base: Unchanged."
    # Let's start with the one in the notebook: 5,752,781
    private_principal = 5752781
    private_base = Loan("Private", private_principal, 0.049, 25, sim_start, 12, 60, fixed_payment=31136)
    
    # 2. IN1 - New size 295816
    # deductibles: 620.83, interest: 1284.90 -> Total: 1905.73
    # User says: "sum of deductibles and interest is the monthly annuity"
    in1_annuity = 620.83 + 1284.90
    in1 = Loan("IN1", 295816, 0.0519, 21.75, sim_start, 12, 0, fixed_payment=in1_annuity)
    # Note: User mentioned monthly values? "montly deductibles". 
    # Standard IN loans are usually quarterly, but user explicitly said "monthly".
    # We will treat them as monthly for the "monthly annuity" check.
    
    # 3. IN2 - New size 122060
    # deductibles: 370.42, interest: 531.16 -> Total: 901.58
    in2_annuity = 370.42 + 531.16
    in2 = Loan("IN2", 122060, 0.0519, 17.25, sim_start, 12, 0, fixed_payment=in2_annuity)
    
    # Verify Total Annuity
    # Private (31136) + IN1 (1905.73) + IN2 (901.58)
    total_annuity_A = 31136 + in1_annuity + in2_annuity
    print(f"Scenario A - Calculated Total Annuity: {total_annuity_A:.2f}")
    
    expected_annuity_A = 33943.31
    diff_A = total_annuity_A - expected_annuity_A
    print(f"Scenario A - Expected: {expected_annuity_A}")
    print(f"Scenario A - Diff: {diff_A:.2f}")
    
    if abs(diff_A) < 1.0:
        print("[OK] Scenario A Verified")
    else:
        print("[FAIL] Scenario A Mismatch")

    # --- Consolidation Prep ---
    consolidation_fee = 5000
    combined_principal = private_principal + 295816 + 122060 + consolidation_fee
    print(f"\nConsolidated Principal (incl 5k fee): {combined_principal}")

    # --- SCENARIO B ---
    # Consolidate IN1 + IN2 into private_base. 
    # Duration: 30 years. Rate: 0.0484. Fee: 60 per term.
    # Target Annuity: ~32740
    
    rate_B = 0.0484
    term_B_years = 30
    
    # Create a loan to find the payment
    # We use the Loan class logic or npf.pmt directly
    # Loan class uses npf.pmt if fixed_payment is None
    loan_b = Loan("Scenario B", combined_principal, rate_B, term_B_years, sim_start, 12, 60, fixed_payment=None)
    df_b = loan_b.generate_schedule()
    
    # The first payment (PMT + fee)
    # Note: Loan class adds fee to the calculated PMT
    annuity_B = df_b.iloc[0]['Total_Payment']
    print(f"Scenario B - Calculated Annuity: {annuity_B:.2f}")
    print(f"Scenario B - Target: ~32740")
    
    if abs(annuity_B - 32740) < 100:
        print("[OK] Scenario B Reasonable Match")
    else:
        print("[FAIL] Scenario B Deviation > 100kr")

    # --- SCENARIO C ---
    # Consolidated, fixed total annuity = 33943.31
    # We need to find the duration or just simulate it until payoff?
    # Actually, Loan class supports fixed_payment.
    # We just instantiate with the fixed_payment and let it run.
    annuity_C = 33943.31
    # We assume same rate as Scenario B? Or private base? 
    # User said "Scenario B... change nominal interest rate to 0.0484"
    # User didn't specify rate for C, but usually consolidation implies the new rate.
    # We will assume Rate C = Rate B = 0.0484 unless otherwise specified.
    # Wait, "Consolidate in1 and in2 into private_base". 
    # If we assume the new deal (0.0484) applies to all consolidations, we use 0.0484.
    rate_C = 0.0484 
    
    loan_c = Loan("Scenario C", combined_principal, rate_C, 100, sim_start, 12, 60, fixed_payment=annuity_C) # 100 years max
    df_c = loan_c.generate_schedule()
    duration_C_years = len(df_c) / 12
    print(f"\nScenario C - Duration: {duration_C_years:.2f} years")
    
    # --- SCENARIO D ---
    # Same IRR as Scenario A.
    # 1. Calc IRR of A
    df_a_priv = private_base.generate_schedule()
    df_a_in1 = in1.generate_schedule()
    df_a_in2 = in2.generate_schedule()
    
    # Combined cash flows for A
    # Initial inflow: Total Principal (without the fee, as that's cost? Or is it Principal?)
    # IRR is based on the cash received vs cash paid. 
    # "Principal" is the debt amount.
    # For Status Quo, the principal is the current outstanding debt.
    # Cash Flow 0 = + (private_principal + 295816 + 122060)
    # Cash Flows 1..n = - Payments
    
    current_debt_A = private_principal + 295816 + 122060
    
    def get_combined_cashflows(dfs, principal_at_start):
        # Merge all dfs on Date? Or just sum payments by month?
        # Simpler: List of (Date, -Payment)
        flows = []
        for df in dfs:
            flows.extend([(d, -p) for d, p in zip(df['Date'], df['Total_Payment'])])
        
        # Add initial inflow
        # We need a date for inflow. One month before first payment? 
        # Schedule starts 2026-02-01. So 2026-01-01.
        flows.append((date(2026, 1, 1), principal_at_start))
        
        # Sort and sum by month
        df_flows = pd.DataFrame(flows, columns=['Date', 'Flow'])
        df_flows['Date'] = pd.to_datetime(df_flows['Date'])
        # Group by month
        monthly_flows = df_flows.groupby(pd.Grouper(key='Date', freq='MS')).sum().reset_index()
        return monthly_flows['Flow'].values

    cf_A = get_combined_cashflows([df_a_priv, df_a_in1, df_a_in2], current_debt_A)
    irr_A = npf.irr(cf_A)
    irr_A_annual = (1 + irr_A)**12 - 1
    print(f"\nScenario A - Monthly IRR: {irr_A:.6f}")
    print(f"Scenario A - Annual IRR: {irr_A_annual:.4%}")
    
    # Solve for Annuity D that gives same IRR
    # Scenario D is Consolidated (Principal + 5k fee).
    # We assume Rate = 0.0484? Or Rate = whatever makes IRR match?
    # No, "Scenario D be the scenario with the same IRR as scenario A, but with different annuity."
    # With a fixed Interest Rate, the IRR of a loan is... the Interest Rate (plus fees effect).
    # If we have a consolidated loan at 4.84% + 60kr fee, the IRR is largely determined by that.
    # Changing the Annuity (duration) changes the weight of the fee, slightly shifting IRR.
    # BUT, if Scenario A has IRR ~5.05% (due to IN loans being 5.19%), and Consolidation is 4.84%,
    # it might be impossible to match IRR if the new rate is significantly lower.
    # Wait, "same IRR as scenario A". 
    # If Scenario A IRR is 5.1%, and we consolidate at 4.84%, we are getting a strictly better rate.
    # To *increase* the IRR of the consolidated loan to match 5.1%, we would need to... pay huge fees?
    # Or maybe "Scenario D" implies we *change the loan conditions*? 
    # "Let Scenario D be the scenario with the same IRR as scenario A, but with different annuity."
    # If the rate is fixed at 4.84%, adjusting annuity only changes the amortization schedule.
    # The IRR of a 4.84% loan is usually very close to 4.84% (plus fee impact).
    # If A is 5.1%, we can't calculate an annuity that makes a 4.84% loan have a 5.1% IRR 
    # UNLESS the "Annuity" implies we are paying *more* interest? No.
    #
    # Perhaps the user implies specific payoff structure differences.
    #
    # Let's check what the IRR of A roughly is.
    # Private 4.9% (large), IN 5.19% (small). Weighted avg around 4.95%.
    # Scenario B/C Rate is 4.84%.
    # 
    # Maybe the "same IRR" means "same total cost" or something?
    # "IRR" is internal rate of return.
    # If I offer you a loan at 4.84%, the IRR for you (cost) is ~4.9%.
    # If Status Quo IRR is ~5.0%, and I want a loan with IRR ~5.0%, I need to increase the effective rate?
    # 
    # Maybe "Scenario D" means "What if we *didn't* get the lower rate, or we keep the effective cost same?"
    # 
    # Let's try to optimize annuity for D. 
    # If it's impossible (because rate is lower), we will report that.
    # 
    # Or maybe I misunderstood "IRR as scenario A". 
    # Could it be "Same NPV"?
    # 
    # Let's write the solver function and see if it finds a solution.
    # We vary the fixed_payment.
    
    # Solver for Scenario D (Target IRR)
    # We want to find 'payment' such that irr(flow(payment)) == irr_A
    print("\nSimulating Scenario D search...")
    
    def get_irr_diff(payment_guess):
        # Create loan with this payment
        try:
            l = Loan("Temp", combined_principal, 0.0484, 100, sim_start, 12, 60, fixed_payment=payment_guess)
            sched = l.generate_schedule()
            # Cash flow for IRR: Initial Inflow (Positive), Payments (Negative)
            # Principal is Inflow.
            # We need to include the Fee in the flows? IRR is based on Total Payment.
            cf = [-r.Total_Payment for r in sched.itertuples()]
            # Prepend inflow
            cf.insert(0, combined_principal)
            
            irr = npf.irr(cf)
            if np.isnan(irr): return -1
            return irr - irr_A
        except Exception as e:
            return -1

    # Simple Bisection/Secant Search
    # Target is diff = 0
    # Payment range: [Interest Only, Very High]
    # Interest only ~ 4.84%/12 * 6M ~= 24k. 
    # High ~ 100k.
    
    p_low = 25000
    p_high = 60000
    p_sol = None
    
    diff_low = get_irr_diff(p_low)
    diff_high = get_irr_diff(p_high)
    
    if diff_low * diff_high > 0:
        print(f"Cannot bracket solution. Diff Low: {diff_low}, Diff High: {diff_high}")
        print("Likely that the Target IRR is not achievable with the new Rate + Fee structure.")
    else:
        # Bisection
        for _ in range(20):
            p_mid = (p_low + p_high) / 2
            diff_mid = get_irr_diff(p_mid)
            if abs(diff_mid) < 1e-7:
                p_sol = p_mid
                break
            if diff_low * diff_mid < 0:
                p_high = p_mid
                diff_high = diff_mid
            else:
                p_low = p_mid
                diff_low = diff_mid
        p_sol = (p_low + p_high) / 2
        
    if p_sol:
        print(f"\nScenario D - Solved Annuity: {p_sol:.2f}")
    else:
        print("\nScenario D - Could not solve for annuity.")
    
if __name__ == "__main__":
    verify_scenarios()
