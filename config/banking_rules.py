from dataclasses import dataclass
from decimal import Decimal

@dataclass(frozen=True)
class BankingRules:
    # Minimum opening deposit required to open a new account
    min_opening_deposit: Decimal = Decimal("25.00")
    # Minimum transaction amount allowed for deposits, withdrawals, and transfers
    min_transaction_amount: Decimal = Decimal("0.01")
    # Maximum transaction amount allowed for deposits, withdrawals, and transfers
    daily_withdrawal_limit: Decimal = Decimal("2500.00")
    daily_transfer_limit: Decimal = Decimal("10000.00")
    # Thresholds and fees for account management and transactions
    low_balance_threshold: Decimal = Decimal("100.00")
    # Fee charged for overdraft transactions
    overdraft_fee: Decimal = Decimal("35.00")
    # Fee charged for wire transfer transactions
    wire_transfer_fee: Decimal = Decimal("15.00")
    # Annual interest rates for savings and checking accounts
    savings_annual_rate: Decimal = Decimal("0.0425")
    # Annual interest rate for checking accounts
    checking_annual_rate: Decimal = Decimal("0.0025")
    # Threshold amount for flagging suspicious transactions
    suspicious_amount_threshold: Decimal = Decimal("9500.00")
    # Maximum number of recent transactions allowed per minute to prevent abuse
    max_recent_tx_per_minute: int = 10