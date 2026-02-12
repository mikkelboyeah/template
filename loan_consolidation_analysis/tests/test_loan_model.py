
import pytest
from datetime import date
from loan_utils import Loan
import pandas as pd
import sys
import os

# Ensure src is in path
sys.path.append(os.path.abspath("loan_consolidation_analysis/src"))
from loan_utils import Loan

def test_fixed_payment_fee_handling():
    """
    Verify that if we want a specific Total Monthly Outflow (Target),
    we must initialize fixed_payment as (Target - Fee).
    """
    target_total = 10000
    fee = 50
    principal = 500000
    rate = 0.05
    start_date = date(2026, 1, 1)
    
    # 1. Naive Initialization (Wrong)
    loan_wrong = Loan("Wrong", principal, rate, 20, start_date, 12, fee, fixed_payment=target_total)
    df_wrong = loan_wrong.generate_schedule()
    first_payment_wrong = df_wrong.iloc[0]['Total_Payment']
    
    assert first_payment_wrong == target_total + fee, "Naive init should result in Target + Fee"
    
    # 2. Correct Initialization (Subtract Fee)
    loan_correct = Loan("Correct", principal, rate, 20, start_date, 12, fee, fixed_payment=target_total - fee)
    df_correct = loan_correct.generate_schedule()
    first_payment_correct = df_correct.iloc[0]['Total_Payment']
    
    assert abs(first_payment_correct - target_total) < 0.01, f"Correct init should match Target. Got {first_payment_correct}"

def test_scenario_c_matching():
    """
    Verify Scenario C logic matches Scenario A total.
    Scenario A Total = 33943.31 (User Target)
    Scenario C is Consolidated Loan with Fixed Payment = Scenario A Total.
    """
    target_annuity = 33943.31
    consolidation_fee_monthly = 60
    
    # Initialize Scenario C loan
    loan_c = Loan("Scenario C", 6000000, 0.0484, 100, date(2026,1,1), 12, 
                  consolidation_fee_monthly, 
                  fixed_payment=target_annuity - consolidation_fee_monthly)
                  
    df_c = loan_c.generate_schedule()
    actual_annuity = df_c.iloc[0]['Total_Payment']
    
    assert abs(actual_annuity - target_annuity) < 0.01, f"Scenario C Annuity {actual_annuity} should match target {target_annuity}"

if __name__ == "__main__":
    try:
        test_fixed_payment_fee_handling()
        test_scenario_c_matching()
        print("All tests passed!")
    except AssertionError as e:
        print(f"Test Failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"An error occurred: {e}")
        sys.exit(1)
