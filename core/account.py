from dataclasses import dataclass 
from decimal import Decimal, ROUND_HALF_UP
from core.error_codes import BankingError, ErrorCode

def money(value: Decimal | int | str | float) -> Decimal:
    return Decimal(str(value)).quantize(Decimal("0.01"), rounding = ROUND_HALF_UP)

@dataclass
class Account:
    id: str
    customer_id: str
    account_number: str
    account_type: str  # "checking" | "savings"
    balance: Decimal
    currency: str = "USD"
    status: str = "active"

    def ensure_active(self) -> None:
        if self.status == "frozen":
            raise BankingError(ErrorCode.ACCOUNT_FROZEN, f"Account {self.account_number} is frozen.")
        if self.status == "closed":
            raise BankingError(ErrorCode.ACCOUNT_CLOSED, f"Account {self.account_number} is closed.")

    def credit(self, amount: Decimal) -> Decimal:
        self.ensure_active()
        amt = money(amount)
        if amt <= Decimal("0.00"):
            raise BankingError(ErrorCode.INVALID_AMOUNT, "Credit amount must be positive.")
        self.balance = money(self.balance + amt)
        return self.balance

    def debit(self, amount: Decimal, allow_overdraft: bool = False) -> Decimal:
        self.ensure_active()
        amt = money(amount)
        if amt <= Decimal("0.00"):
            raise BankingError(ErrorCode.INVALID_AMOUNT, "Debit amount must be positive.")
        if not allow_overdraft and self.balance < amt:
            raise BankingError(ErrorCode.INSUFFICIENT_FUNDS, "Insufficient balance.")
        self.balance = money(self.balance - amt)
        return self.balance