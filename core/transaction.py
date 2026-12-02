from dataclasses import dataclass
from decimal import Decimal
from core.error_codes import BankingError, ErrorCode
from core.account import money

@dataclass(frozen=True)
# Represents an tranfer record in the banking application
# Stores essential information about source account ID, Destination account ID, amount and description
class TransferRequest:
    from_account_id: str
    to_account_id: str
    amount: Decimal
    description: str = "Account transfer"


class TransferValidator:
    from_account_id: str
    to_account_id: str
    amount: Decimal
    description: str = "Account transfer"