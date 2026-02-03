import numpy_financial as npf
import pandas as pd
from dateutil.relativedelta import relativedelta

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
        
        max_periods = 100 * periods_per_year
        
        for i in range(1, max_periods + 1):
            pay_date = self.start_date + relativedelta(months=i*months_per_period)
            
            if self.fixed_payment:
                payment = self.fixed_payment
            else:
                remaining_periods = (self.term_years * periods_per_year) - (i - 1)
                if remaining_periods <= 0: remaining_periods = 1
                payment = -npf.pmt(current_rate / periods_per_year, remaining_periods, balance)

            interest = balance * (current_rate / periods_per_year)
            amortization = payment - interest
            
            if balance + interest < payment:
                payment = balance + interest
                amortization = balance
            
            balance -= amortization
            schedule.append({
                'Date': pay_date, 
                'Total_Payment': payment + self.fee_per_term, 
                'Amortization': amortization, 
                'Interest': interest, 
                'Fee': self.fee_per_term,
                'Remaining_Balance': balance
            })
            
            if balance <= 0.01: break
                
        return pd.DataFrame(schedule)
