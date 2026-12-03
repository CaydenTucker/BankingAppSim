from decimal import Decimal
from config.banking_rules import BankingRules

class FeeEngine:
    # Computes overdraft and wire transfer fees based on BankingRules
    def __init__(self, rules: BankingRules):
        self.rules = rules
    def overdraft_fee(self, new_balance: Decimal) -> Decimal:
        # Return an overdraft fee if the resulting balance below zero
        if new_balance < Decimal("0.00"):
            return self.rules.overdraft_fee
        return Decimal("0.00")
    def transfer_fee(self, amount: Decimal, is_wire: bool = False) -> Decimal:
        # Return the applicable transfer fee (wire fee when requested, else zero)
        if is_wire:
            return self.rules.wire_transfer_fee
        return Decimal("0.00")
    