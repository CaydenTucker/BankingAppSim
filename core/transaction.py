from dataclasses import dataclass
from decimal import Decimal
from database.models import new_id, utc_now_iso

@dataclass(frozen = True)
class Transaction:
    # Defines the Transactional model and its sttributes, storing transaction details, account information,
    # financial ammounts, optional references, descriptions, and creation timestamps 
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
        # Defines a class method that accepts the transaction deatils needed to create a new Transaction
        cls, account_id: str, trans_type: str, ammount: Decimal, balance_after: Decimal,
        reference_id: str | None = None, description: str = "",
    ) -> "Transaction":
        return cls(
            # Creates and returns a Transaction object, generating a unique transaction ID and recording the current UTC timestamp
            id = new_id(transaction)
            account_id = account_id
            trans_type = trans_type
            amount = amount
            balance_after = balance_after
            reference_id = reference_id
            description = description
            created_at = utc_now_iso()
        )
