
import numpy_financial as npf
import pandas as pd
from datetime import date
from dateutil.relativedelta import relativedelta
import sys
import os

# Mock Loan class to avoid import issues
class Loan:
    def __init__(self, name, principal, nominal_rate, term_years, start_date, payment_freq=12, fee_per_term=0, fixed_payment=None):
        self.name = name
        self.principal = principal
        self.nominal_rate = nominal_rate
        self.term_years = term_years
        self.start_date = start_date
        self.payment_freq = payment_freq
        self.fee_per_term = fee_per_term
        self.fixed_payment = fixed_payment

    def generate_schedule(self):
        schedule = []
        balance = self.principal
        current_rate = self.nominal_rate
        periods_per_year = self.payment_freq
        months_per_period = 12 // periods_per_year
        max_periods = int(self.term_years * periods_per_year) * 2 # Safety buffer
        prev_date = self.start_date
        
        for i in range(1, max_periods + 1):
            pay_date = self.start_date + relativedelta(months=i*months_per_period)
            days_in_period = (pay_date - prev_date).days
            interest = balance * self.nominal_rate * (days_in_period / 365.0)

            if self.fixed_payment:
                payment = self.fixed_payment - self.fee_per_term # Input includes fee usually? No, internal logic
                # Actually in our nb we do fixed_payment = target - fee. 
                # Let's assume self.fixed_payment is the P+I part.
                payment = self.fixed_payment
            else:
                # PMT approximation
                remaining_periods = (self.term_years * periods_per_year) - (i - 1)
                if remaining_periods <= 0: remaining_periods = 1
                payment = -npf.pmt(current_rate / periods_per_year, remaining_periods, balance)

            if balance + interest < payment:
                payment = balance + interest
            
            amortization = payment - interest
            balance -= amortization
            
            schedule.append({
                'Date': pay_date, 
                'Total_Payment': payment + self.fee_per_term, 
                'Amortization': amortization, 
                'Interest': interest, 
                'Fee': self.fee_per_term,
                'Remaining_Balance': balance
            })
            prev_date = pay_date
            if balance <= 0.01: break
            if i > 2000: break # Safety
                
        return pd.DataFrame(schedule)

def check_solvability():
    sim_start = date(2026, 1, 1)
    
    # 1. Calculate Target IRR (Scenario A)
    # Reconstruct A
    # Private
    priv = Loan("Priv", 5752781, 0.049, 25, sim_start, 12, 60, fixed_payment=31136-60)
    df_p = priv.generate_schedule()
    
    # IN1
    in1 = Loan("IN1", 295816, 0.0519, 21.75, sim_start, 12, 0, fixed_payment=620.83+1284.90)
    df_i1 = in1.generate_schedule()
    
    # IN2
    in2 = Loan("IN2", 122060, 0.0519, 17.25, sim_start, 12, 0, fixed_payment=370.42+531.16)
    df_i2 = in2.generate_schedule()
    
    # Combined Flows
    principal_A = 5752781 + 295816 + 122060
    flows = [-principal_A]
    # Align dates roughly? 
    # Just sum payments for simple IRR check
    # We use a monthly approximation for speed
    max_len = max(len(df_p), len(df_i1), len(df_i2))
    payments = [0] * max_len
    
    for df in [df_p, df_i1, df_i2]:
        pills = df['Total_Payment'].tolist()
        for i, p in enumerate(pills):
            payments[i] += p
            
    flows.extend(payments)
    
    irr_a = npf.irr(flows)
    irr_a_annual = (1 + irr_a)**12 - 1
    print(f"Target IRR (A): {irr_a_annual:.6%}")
    
    # 2. Check Scenario D potential
    # Rate = 4.9% (Same as Scenario A private)
    # Principal = Combined + 5000 fee
    combined_principal_D = principal_A + 5000
    rate_d = 0.0490
    
    print(f"Scenario D Params: Rate={rate_d:.2%}, Principal={combined_principal_D}")
    
    # Try different annuities
    for term in [1, 5, 10, 20, 30]:
        # Solve for payment for this term
        l = Loan("D", combined_principal_D, rate_d, term, sim_start, 12, 60)
        df_d = l.generate_schedule()
        flows_d = [-combined_principal_D] + df_d['Total_Payment'].tolist()
        irr_d = npf.irr(flows_d)
        irr_d_annual = (1 + irr_d)**12 - 1
        print(f"  Term {term}y -> IRR {irr_d_annual:.6%}")
        
    # Check max possible IRR (Shortest term)
    l_short = Loan("D_Short", combined_principal_D, rate_d, 0.5, sim_start, 12, 60) # 6 months
    df_short = l_short.generate_schedule()
    flows_short = [-combined_principal_D] + df_short['Total_Payment'].tolist()
    irr_max = (1 + npf.irr(flows_short))**12 - 1
    print(f"  Max Possible IRR (6mo term): {irr_max:.6%}")

    if irr_max < irr_a_annual:
        print("CONCLUSION: IMPOSSIBLE to match IRR.")
    else:
        print("CONCLUSION: POSSIBLE. Need to find exact annuity.")

if __name__ == "__main__":
    check_solvability()
