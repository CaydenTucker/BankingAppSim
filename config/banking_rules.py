from dataclasses import dataclass
from decimal import Decimal

@dataclass(frozen=True)
class BankingRules:
    min_opening_deposit: Decimal = Decimal("25.00")
    min_transaction_amount: Decimal = Decimal("0.01")
    daily_withdrawal_limit: Decimal = Decimal("2500.00")
    daily_transfer_limit: Decimal = Decimal("10000.00")
    low_balance_threshold: Decimal = Decimal("100.00")
    overdraft_fee: Decimal = Decimal("35.00")
    wire_transfer_fee: Decimal = Decimal("15.00")
    savings_annual_rate: Decimal = Decimal("0.0425")
    checking_annual_rate: Decimal = Decimal("0.0025")
    suspicious_amount_threshold: Decimal = Decimal("9500.00")
    max_recent_tx_per_minute: int = 10