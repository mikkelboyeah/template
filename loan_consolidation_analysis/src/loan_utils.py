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
        
        prev_date = self.start_date
        
        for i in range(1, max_periods + 1):
            pay_date = self.start_date + relativedelta(months=i*months_per_period)
            
            # Calculate ACT/365 interest
            days_in_period = (pay_date - prev_date).days
            interest = balance * self.nominal_rate * (days_in_period / 365.0)

            if self.fixed_payment:
                payment = self.fixed_payment
            else:
                remaining_periods = (self.term_years * periods_per_year) - (i - 1)
                if remaining_periods <= 0: remaining_periods = 1
                # Recalculate PMT based on current balance? Or standard annuity?
                # Standard annuity formula assumes equal periods. 
                # For simplicity in 'variable days' model, we might still use the standard PMT formula for the 'payment' amount target
                # taking the rate/periods_per_year as approximation.
                payment = -npf.pmt(current_rate / periods_per_year, remaining_periods, balance)

            # Cap payment if loan is ending
            if balance + interest < payment:
                payment = balance + interest
            
            amortization = payment - interest
            
            # Prevent negative amortization if payment is too low (though shouldn't happen with standard PMT)
            # if amortization < 0: amortization = 0 # Optional safety
            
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
                
        return pd.DataFrame(schedule)
