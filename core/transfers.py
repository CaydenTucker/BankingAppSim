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