import sys
import os
import pandas as pd
import numpy_financial as npf
from datetime import date
import numpy as np

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
from loan_utils import Loan

pd.set_option('display.float_format', '{:,.2f}'.format)

def run():
    print("Running Loan Consolidation Analysis...")
    sim_start = date(2026, 1, 1)

    # 1. Initialize Loans
    # Cooperative Shares (IN1 & IN2)
    in1_share = Loan("IN1", 252423, 0.0519, 21.75, sim_start, 4)
    in2_share = Loan("IN2", 143159, 0.0519, 17.25, sim_start, 4)

    # Private Loan (Initial)
    private_base = Loan("Private", 5752781, 0.049, 25, sim_start, 12, 60, fixed_payment=31136 - 60)

    # 2. Validation
    df_val = private_base.generate_schedule()
    expected_interest = 23941
    calculated_interest = df_val.iloc[0]['Interest']
    print(f"\n[Validation Feb 2026]")
    print(f"Expected Interest: {expected_interest}")
    print(f"Calculated:      {calculated_interest:.0f}")
    if abs(calculated_interest - expected_interest) < 5:
        print("✅ Validation PASSED")
    else:
        print("❌ Validation FAILED")

    # 3. Scenarios
    combined_principal = private_base.principal + in1_share.principal + in2_share.principal
    
    # Ratios needed for S3 payment calc
    # Note: Using fixed approximate total loan amounts from prompt for ratio calc
    ratio_in1 = 252423 / 5280792
    ratio_in2 = 143159 / 2994957
    in1_m_pmt = (101071 * ratio_in1) / 3
    in2_m_pmt = (65493 * ratio_in2) / 3

    # -- S1 Status Quo --
    df_in1 = in1_share.generate_schedule()
    df_in2 = in2_share.generate_schedule()
    df_pr = private_base.generate_schedule()
    int_s1 = df_in1.Interest.sum() + df_in2.Interest.sum() + df_pr.Interest.sum()

    # -- S2 Fixed Payment --
    s2_loan = Loan("S2", combined_principal, 0.049, 50, sim_start, 12, 60, fixed_payment=31136 - 60)
    df_s2 = s2_loan.generate_schedule()
    int_s2 = df_s2.Interest.sum()

    # -- S3 Fixed Total Annuity --
    s3_pmt = 31136 + in1_m_pmt + in2_m_pmt
    s3_loan = Loan("S3", combined_principal, 0.049, 50, sim_start, 12, 60, fixed_payment=s3_pmt - 60)
    df_s3 = s3_loan.generate_schedule()
    int_s3 = df_s3.Interest.sum()

    # 4. Results
    def calc_irr(dfs, p):
        flows = [(date(2026, 1, 1), p)]
        for df in dfs:
            for r in df.to_dict('records'):
                flows.append((r['Date'], -r['Total_Payment']))
        
        df_f = pd.DataFrame(flows, columns=['D','A'])
        df_f['D'] = pd.to_datetime(df_f['D'])
        df_f.set_index('D', inplace=True)
        monthly_net = df_f.resample('MS').sum().fillna(0)
        
        irr_monthly = npf.irr(monthly_net['A'].values)
        return (1 + irr_monthly)**12 - 1

    print("\nCalculating IRR (this may take a moment)...")
    irr_s1 = calc_irr([df_pr, df_in1, df_in2], combined_principal)
    irr_s2 = calc_irr([df_s2], combined_principal)
    irr_s3 = calc_irr([df_s3], combined_principal)

    summary = pd.DataFrame({
        'Scenario': ['1. Status Quo', '2. Consolidate (Fixed Pay)', '3. Consolidate (Fixed Tot)'],
        'Annuity (mo)': [s3_pmt, 31136, s3_pmt],
        'Total Interest': [int_s1, int_s2, int_s3],
        'IRR': [irr_s1, irr_s2, irr_s3],
        'Duration (Years)': [
            max(len(df_pr), len(df_in1)*3, len(df_in2)*3)/12, 
            len(df_s2)/12, 
            len(df_s3)/12
        ]
    })
    
    print("\n" + "="*60)
    print("FINAL RESULTS")
    print("="*60)
    print(summary.to_string(index=False))
    print("="*60)

    # 5. Cash Flow Comparison Table
    print("\n[Cash Flow Comparison - First 12 Months]")
    # Resample all to monthly to align dates
    def make_monthly(df, col_name, date_resample=True):
        df = df.copy()
        df['Date'] = pd.to_datetime(df['Date'])
        if date_resample:
            df = df.set_index('Date').resample('MS')['Total_Payment'].sum().reset_index()
        df = df.rename(columns={'Total_Payment': col_name})
        return df

    cf_in1 = make_monthly(df_in1, 'S1_IN1')
    cf_in2 = make_monthly(df_in2, 'S1_IN2')
    cf_pr = make_monthly(df_pr, 'S1_Private')
    cf_s3 = make_monthly(df_s3, 'S3_Consolidated')

    # Merge S1 components
    # We use outer join to capture all months, assuming they cover similar range
    cf_s1 = pd.merge(cf_pr, cf_in1, on='Date', how='left').fillna(0)
    cf_s1 = pd.merge(cf_s1, cf_in2, on='Date', how='left').fillna(0)
    
    cf_s1['S1_Total'] = cf_s1['S1_IN1'] + cf_s1['S1_IN2'] + cf_s1['S1_Private']
    
    # Merge S3
    cf_final = pd.merge(cf_s1, cf_s3, on='Date', how='left').fillna(0)
    
    # Select columns
    cf_final = cf_final[['Date', 'S1_IN1', 'S1_IN2', 'S1_Private', 'S1_Total', 'S3_Consolidated']]
    
    # Display first 12 months
    print(cf_final.head(12).to_string(index=False))

if __name__ == "__main__":
    run()
