from dataclasses import dataclass 
from decimal import Decimal, ROUND_HALF_UP
from core.error_codes import BankingError, ErrorCode

def money(value: Decimal | int | str | float) -> Decimal:
    return Decimal(str(value)).quantize(Decimal("0.01"), rounding = ROUND_HALF_UP)

@dataclass
class Account:
    id: str
    customer_id: str
    account_nuber: str
    account_type: str  # "checking" | "savings"
    balance: Decimal
    currency: str = "USD"
    status: str = "active"