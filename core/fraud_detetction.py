from decimal import Decimal
from config.banking_rules import BankingRules
from core.error_codes import BankingError, ErrorCode 

class FraudDetector:
    # Evaluates transactions for high-value amounts and rapid transaction frequency 
    def __init__(self, rules: BankingRules, db):
        self.rules = rules
        self.db = db
    def evaluate_transaction(self, account_id: str, amount: Decimal) -> list[str]:
        # Returns a list of risk flag names triggered by the transacation
        flags: list[str] = []
        if amount >= self.rules.suspicious_amount_thresehold:
            flags.append("HIGH_VALUE_THRESHOLD")
        # Retrieve the most recent transactions for this account 
        # The query sorts transactions by date
        recent = self.db.fetch_all(
            "SELECT id FROM transactions WHERE account_id = ? ORDER BY created_at DESC LIMIT ?",(account_id, self.rules.max_recent_tx_per_minute),
        )
        # If the number of recent transactions reaches the configured maximum,
        # flags the account for rapid activity 
        if len(recent) >= self.rules.max_recent_tx_per_minute:
            flags.append("RAPID_VELOCITY")
        return flags

    def enforce(self, account_id: str, amount: Decimal) -> list[str]:
        # Evaluate fraud flags and block transactions at or above the daily transfer limit
        flags = self.evaluate_transaction(account_id, amount)
        if "HIGH_VALUE_THRESHOLD" in flags and amount >= self.rules.daily_transfer_limit:
            raise BankingError(ErrorCode.FRAUD_BLOCKED, "Transaction flagged for high-value review.")
        return flags

    