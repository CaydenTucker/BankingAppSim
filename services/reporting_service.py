from decimal import Decimal
from core.account import money

class ReportingServicce:
    def __init__(self, db):
        self.db= db

    def total_bank_depostis(self) -> Decimal:
        # Sum balances across all non-closed account 
        rows = self.db.fetch_all("SELECT balance FROM accounts WHERE status != 'closed'")
        return sum((money(r["balance"]) for r in rows), Decimal("0.00"))

    def account_statement(self, account_id: str) -> dict:
        # Return account metadata and chronological transactions for statement display
        acc = self.db.fetch_one("SELECT * FROM accounts WHERE id = ?", (account_id,))
        txs = self.db.fetch_all(
            "SELECT * FROM transactions WHERE account_id = ? ORDER BY created_at ASC",
            (account_id,),
        )
        return {
            "account": dict(acc) if acc else None,
            "transaction": [dict(t) for t in txs],
        }

    def audit_summary( self, limit: int = 20) -> list[dict]:
        # Return the latest audit log rows for administrative review
        rows = self.db.fetch_all("SELECT * FROM audit_logs ORDER BY created_at DESC LIMIT ?", (limit,))
        return [dict(r) for r in rows]