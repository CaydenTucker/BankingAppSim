from dataclasses import dataclass
from decimal import Decimal
from database.models import new_id, utc_now_iso

@dataclass(frozen = True)
class Transaction:
    id: str
    account_id: str
    trans_type: str
    amount: Decimal
    balamce_after: Decimal
    reference: str | None = None
    description: str = ""
    created_at: str = ""

    @classmethod
    def create (
        cls, account_id: str, trans_type: str, ammount: Decimal, balance_after: Decimal,
        reference_id: str | Npne = None, description: str = "",
    ) -> "Transaction":
        return 