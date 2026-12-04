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
        recent = self.db.fetch_all(
            "SELECT id FROM transactions WHERE account_id = ? ORDER BY created_at DESC LIMIT ?",(account_id, self.rules.max_recent_tx_per_minute),
        )
        if len(recent) >= self.rules.max_recent_tx_per_minute:
            flags.append("RAPID_VELOCITY")
        return flags