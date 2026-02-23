class MortgageCalculator:
    def __init__(self, principal, annual_interest_rate, years, extra_payments=None):
        """
        :param principal: Initial loan amount.
        :param annual_interest_rate: Annual interest rate (percentage, e.g., 5.0 for 5%).
        :param years: Duration of the loan in years.
        :param extra_payments: Dictionary mapping month index (1-based) to (amount, type).
                               Types: 'reduction_term' or 'reduction_installment'.
        """
        self.principal = float(principal)
        self.annual_interest_rate = float(annual_interest_rate) / 100.0
        self.monthly_interest_rate = self.annual_interest_rate / 12.0
        self.total_months = int(years * 12)
        self.extra_payments = extra_payments or {}

    def calculate_monthly_installment(self, current_principal, remaining_months):
        if self.monthly_interest_rate == 0:
            return current_principal / remaining_months
        
        numerator = self.monthly_interest_rate * (1 + self.monthly_interest_rate) ** remaining_months
        denominator = (1 + self.monthly_interest_rate) ** remaining_months - 1
        return current_principal * (numerator / denominator)

    def generate_schedule(self):
        schedule = []
        balance = self.principal
        monthly_installment = self.calculate_monthly_installment(self.principal, self.total_months)
        
        total_interest = 0
        total_paid = 0

        for month in range(1, self.total_months + 1):
            if balance <= 0:
                break

            interest_payment = balance * self.monthly_interest_rate
            principal_payment = min(monthly_installment - interest_payment, balance)
            
            # Handle edge case where installment is less than interest
            if principal_payment < 0:
                principal_payment = 0
            
            balance -= principal_payment
            
            # Record base values
            extra_amount = 0
            extra_type = None
            
            # Apply extra payment if any
            if month in self.extra_payments:
                extra_amount, extra_type = self.extra_payments[month]
                extra_amount = min(extra_amount, balance)
                balance -= extra_amount
                
                # Recalculate monthly installment if it's reduction_installment
                if extra_type == 'reduction_installment' and balance > 0:
                    remaining_months = self.total_months - month
                    if remaining_months > 0:
                        monthly_installment = self.calculate_monthly_installment(balance, remaining_months)

            total_interest += interest_payment
            total_paid += (interest_payment + principal_payment + extra_amount)

            schedule.append({
                'month': month,
                'installment': interest_payment + principal_payment,
                'interest': interest_payment,
                'principal': principal_payment,
                'extra_payment': extra_amount,
                'extra_type': extra_type,
                'balance': max(0, balance),
                'total_interest_so_far': total_interest,
                'total_paid_so_far': total_paid
            })

            if balance <= 0:
                break

        return {
            'schedule': schedule,
            'summary': {
                'total_interest': total_interest,
                'total_paid': total_paid,
                'total_extra': sum(p[0] for p in self.extra_payments.values()),
                'months_saved': self.total_months - len(schedule),
                'final_month': len(schedule)
            }
        }
