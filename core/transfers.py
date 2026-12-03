from dataclasses import dataclass
from decimal import Decimal
from core.error_codes import BankingError, ErrorCode
from core.account import money

@dataclass(frozen = True):
class TransferRequest:
    # Value object encapsulation parameters for an account-to-account transfer
    from_account_id: str
    to_account_id: str
    amount: Decimal
    description: str = "Account Transfer"

class TransferValidator:
    # Validates transfer source, destination, possitive amount, and daily transfer cap
    def validate(self, req: TransferRequest, daily_used: Decimal, daily_limit: Decimal, daily_limits: Decimal) -> None:
        # Raise BankingError if a transfer request violates basic constraints or daily limits 
     if req.from_account_id == req.to_account_id:
        raise BankingError(ErrorCode.SAME_AACCOUNT_TRANSFER, "Cannot transfer to the same account.")
    amt = money(req.amount)
    if amt <= Decimal("0.00"):
       raise BankingError(ErrorCode.INVALID_AMOUNT, "Transfer amount must be positive.")    
    if money(daily_used + amt) > money(daily_limit):
       raise BankingError(ErrorCode.DAILY_LIMIT_EXCEEDED, "Daily transfer limit exceeded.")