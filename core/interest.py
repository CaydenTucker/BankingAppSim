from decimal import Decimal, ROUND_HALF_UP
from config.banking_rules import BankingRules

class InterestCalculator:
    # Calculates daily and multi-day compounded interest by account type
    def __init__(self, rules: BankingRules):
        self.rules = rules

    def annual_rate_for(self, account_type: str) -> Decimal:
        # Return the annual interest rate for savings or checking accounts
        if account_type == "savings":
            return self.rules.savings_annual_rate
        return self.rules.checking_annual_rate

    def daily_interest(self, balance: Decimal, account_type: str) -> Decimal:
        # Return the annual interest for a given balances using 360-day year
        if balance <= Decimal("0.00"):
            return Decimal("0.00")
        rate = self.annual_rate_for(account_type)
        raw = (balance * rate) / Decimal("365")
        return raw.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def compound_period_interest(self, principal: Decimal, account_type: str, days: int) -> Decimal:
        # Simulate daily interest compounding over a number of days and return total earned
        if principal <= Decimal("0.00") or days <= 0:
            return Decimal("0.00")
        bal = principal
        for _ in range(days):
            bal += self.daily_interest(bal, account_type)
        return (bal - principal).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)