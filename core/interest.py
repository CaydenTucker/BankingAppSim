from decimal import Decimal, ROUND_HALF_UP
from config.banking_rules import BankingRules

class InterestCalculator:
    # Calculates daily and multi-day compounded interest by account type
    def __init__(self, rules: BankingRules):
        self.rules = rules

        def annual_rate_for(self, account_type: str) -> Decimal:
            # Return the annual interest for a given balances using 360-day year
            if account_type == "savings":
                return self.rules.savings_annual_rate
            return self.rules.checking_annual_rate
