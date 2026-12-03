from decimal import Decimal
from database.models import new_id, utc_now_iso

class PaymentScheduler:
    # Stores and executes scheduled transfers once their timestamp is reached
    def __innit__(self, db, transaction_service):
        self.db = db
        self.transaction_service = transaction_service 

    def shedule_payment( self, from_account_id: str, to_account_id: str, amount: Decimal, run_at: str) -> str:
        # Insert a pending scheduled payment and return its ID 
        sched_id = new_id("sched")
        self.db.execute(
            """
            INSERT INTO scheduled_payments (id, from_account_id, to_account_id, amount, run_at, status, created_at)
            VALUES (?, ?, ?, ?, ?, 'pending', ?)
            """, (sched_id, from_account_id, to_account_id, str(amount), run_at, utc_now_iso()),
        )
        return sched_id

    def run_due_payments(self, as_of_iso: str | None = None) -> int:
        # Executes all pending payments due on or before as_of_iso
        cutoff = as_of_iso or utc_now_iso()
        due_rows = self.db.fetch_all(
            "SELECT * FROM scheduled_payments WHERE status = 'pending' AND run_at <= ? ORDER BY run_at ASC",
            (cutoff,),
        )
        processed = 0
        for row in due_rows:
            try:
                self.transaction_service.tranfer(
                    from_account_id = row["from_account_id"], to_account_id= row["to_account_id"],
                    amount = Decimal(row["amount"]), description = f"Scheduled payment {row['id'],}"
                )
                self.db.execute("UPDATE scheduled_payments SET status = 'executed' WHERE id = ?", (row["id"],),)
                processed += 1
            except Exception:
                self.db.execute("UPDATE scheduled_payments SET status = 'failed' WHERE id = ?", (row["id"],),)
        return processed