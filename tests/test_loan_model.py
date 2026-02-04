import pytest
import sys
import os
from datetime import date
import pandas as pd

# Ensure src is in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'loan_consolidation_analysis', 'src')))
from loan_utils import Loan

# Provided by user
# Note: Dates are "Feb. 2026", "Mar. 2026" ... implying the payment at end of that month.
EXPECTED_DATA = [
    {"Month": 2, "Payment": 31136, "Amortization": 7135, "Interest": 23941, "Fee": 60, "Balance": 5745646},
    {"Month": 3, "Payment": 31136, "Amortization": 9479, "Interest": 21597, "Fee": 60, "Balance": 5736167},
    {"Month": 4, "Payment": 31136, "Amortization": 7204, "Interest": 23872, "Fee": 60, "Balance": 5728963},
    {"Month": 5, "Payment": 31136, "Amortization": 8003, "Interest": 23073, "Fee": 60, "Balance": 5720960},
    {"Month": 6, "Payment": 31136, "Amortization": 7268, "Interest": 23808, "Fee": 60, "Balance": 5713692},
    {"Month": 7, "Payment": 31136, "Amortization": 8064, "Interest": 23012, "Fee": 60, "Balance": 5705628},
    {"Month": 8, "Payment": 31136, "Amortization": 7332, "Interest": 23744, "Fee": 60, "Balance": 5698296},
    {"Month": 9, "Payment": 31136, "Amortization": 7361, "Interest": 23715, "Fee": 60, "Balance": 5690935},
    {"Month": 10, "Payment": 31136, "Amortization": 8157, "Interest": 22919, "Fee": 60, "Balance": 5682778},
    {"Month": 11, "Payment": 31136, "Amortization": 7426, "Interest": 23650, "Fee": 60, "Balance": 5675352},
    {"Month": 12, "Payment": 31136, "Amortization": 8219, "Interest": 22857, "Fee": 60, "Balance": 5667133},
]

def test_private_loan_schedule_2026():
    # Setup
    sim_start = date(2026, 1, 1)
    # Using parameters from run_analysis.py logic
    # Note: User provided "Feb. 2026" as first payment. 
    # This implies the loan starts Jan 1, first period is Jan, payment Feb 1? 
    # Or start Dec 31?
    # Let's assume sim_start = Jan 1, 2026.
    
    # 5,752,781 is the start balance (implied from run_analysis. "Feb" balance is 5,745,646? 
    # Let's check: 5752781 - 7135 = 5745646. Yes, confirmed.)
    
    # User's 31136 input includes the 60kr fee. Model adds fee on top of fixed_payment parameter.
    # So we must input 31136 - 60.
    loan = Loan("Private", 5752781, 0.049, 25, sim_start, 12, 60, fixed_payment=31136 - 60)
    df = loan.generate_schedule()
    
    # Filter for 2026
    df['Date'] = pd.to_datetime(df['Date'])
    df['Month'] = df['Date'].dt.month
    df['Year'] = df['Date'].dt.year
    df_2026 = df[df['Year'] == 2026].copy()
    
    print("\nGenerated Schedule Head:")
    print(df_2026.head(3))
    
    for i, expected in enumerate(EXPECTED_DATA):
        # Align rows. Expected[0] is Month 2 (Feb). 
        # Our schedule starts... when? 
        # If start_date = Jan 1, first payment (i=1) is Jan 31 or Feb 1?
        # loan_utils uses: pay_date = start + i * (12//12) months. 
        # i=1 -> Jan 1 + 1 month = Feb 1? Or Jan 31?
        # relativedelta(months=1) on Jan 1 usually gives Feb 1.
        # But interest for "Feb" usually means "accrued in Jan".
        
        # Let's find the row for the expected month
        month = expected["Month"]
        row = df_2026[df_2026['Month'] == month]
        
        assert not row.empty, f"No payment found for Month {month}"
        row = row.iloc[0]
        
        # Tolerances
        # Interest: +/- 5 kr
        # Amortization: +/- 5 kr
        
        print(f"Checking Month {month}: Exp Int {expected['Interest']} vs Act {row['Interest']:.2f}")
        
        # Check Interest
        diff_int = abs(row['Interest'] - expected['Interest'])
        assert diff_int < 5, f"Month {month} Interest mismatch: Exp {expected['Interest']}, Act {row['Interest']:.2f}"
        
        # Check Amortization
        diff_amort = abs(row['Amortization'] - expected['Amortization'])
        assert diff_amort < 5, f"Month {month} Amortization mismatch: Exp {expected['Amortization']}, Act {row['Amortization']:.2f}"

        # Check Balance
        diff_bal = abs(row['Remaining_Balance'] - expected['Balance'])
        assert diff_bal < 5, f"Month {month} Balance mismatch: Exp {expected['Balance']}, Act {row['Remaining_Balance']:.2f}"

if __name__ == "__main__":
    test_private_loan_schedule_2026()
