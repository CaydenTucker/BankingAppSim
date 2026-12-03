from decimal import Decimal
from database.models import new_id, utc_now_iso
from core.error.codes import BankingError, ErrorCode

class Ledger:
    def __init__(self, db):
        self.db = db
    def record_double_entry(
            self, debit_account_id: str, credit_account_id: str, amount: Decimal,
            description: str = "", trans_group_id: str | None = None, conn = None,
    ) -> str:
        if amount <= Decimal("0.00"):
            raise BankingError(ErrorCode.INVALID_AMOUNT, "Ledger entry amount must be positive.")

        # Generate the transaction group ID, timestamp, and unique IDs for both ledger entries 
        group = trans_group_id or new_id("grp")
        now = utc_now_iso()
        debit_id = new_id("led")
        credit_id = new_id("led")

        # prepare two sides of a double-entry transaction
        # one being debit and the other is credit
        rows = [
            (debit_id, group, debit_account_id, "debit", str(amount), description, now),
            (credit_id, group, credit_account_id, "credit", str(amount), description, now),
        ]

        # SQL statement used to insert ledger entires into database 
        sql = """
            INSERT INTO ledger_entries (id, trans_group_id, account_id, direction, amount, description, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        # If an connection is provided, use it to insert both entries within caller's transaction
        if conn is not None:
            conn.executemany(sql, rows)
        else:
            self.db.executemany(sql, rows)

        self.verify_group_balanced(group, conn = conn)
        return group

    def verify_group_balanced(self, trans_group_id: str, conn = None) -> bool:
        # retrieve all ledger entries belonging to the specific transaction group
        sql = "SELECT direction, amount FROM ledger_entries WHERE trans_group_id = ?"
        # Use the provided connection if available:
        # otherwise, retrieve the entires through the database handler 
        rows = conn.execute(sql, (trans_group_id,)).fetchall() if conn else self.db.fetch_all(sql, (trans_group_id,))
        # Calculate the total debit amount using Decimal for accurate
        # financial calculations and to avoid floating-point precisions errors
        debits = sum((Decimal(r["amount"]) for r in rows if r["direction"] == "debit"), Decimal("0.00"))
        # calculate the total credit amount 
        credits = sum((Decimal(r["amount"]) for r in rows if r["direction"] == "credit"), Decimal("0.00"))

        # Ensure that total debits equal total credits 
        # and that the transaction group is not empty
        if debits != credits or debits == Decimal("0.00"):
            raise BankingError(
                ErrorCode.LEDGER_IMBALANCE,
                f"Ledger group {trans_group_id} unbalanced: debits={debits}, credits={credits}",
            )
        return True