from enum import Enum

class ErrorCode(str, Enum):
    INVALID_AMOUNT = "ERROR: Invalid amount"
    INSUFFICIENT_FUNDS = "ERROR: Insufficient funds"
    ACCOUNT_NOT_FOUND = "ERROR: Account not found"
    ACCOUNT_FROZEN = "ERROR: Account is frozen"
    DAILY_LIMIT_EXCEEDED = "ERROR: Daily limit exceeded"
    SAME_ACCOUNT_TRANSFER = "ERROR: Cannot transfer to the same account"
    FRAUD_DETECTED = "ERROR: Fraud detected"
    UNAUTHORIZED_ACCESS = "ERROR: Unauthorized access"
    LEDGER_IMBALANCE = "ERROR: Ledger imbalance"

class BankingError(Exception):
    def __init__(self, code: ErrorCode, message: str):
        super().__init__(message)
        self.code
        self.message = message 