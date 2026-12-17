from datetime import datetime, timezone 
from decimal import Decimal
from config.banking_rules import BankingRules
from core.account import money
from core.bank import Bank
from core.ledger import Ledger 
from core.transfers import TransferRequest, TransferValidator
from core.fraud_detetction import FraudDetector 
from core.error_codes import BankingError, ErrorCode 
from database.models import new_id, utc_now_iso

class TransactionService:
    # Executes deposits, withdrawals, and double-entry transfers wth limit and fraud checks

    def __init__(self, db, rules: BankingRules, audit_log, notification_service):
        self.db = db
        self.rules = rules
        self.bank = Bank(db)
        self.ledger = Ledger(db)
        self.transfer_validator = TransferValidator()
        self.fraud = FraudDetector(rules, db)
        self.audit_log = audit_log
        self.notifications = notification_service

    def _insert_tx(self, conn, account_id: str, tx_type: str, amount: Decimal, balance_after: Decimal, ref_id: str | None, desc: str) -> str:
        # Insert a transaction row inside an active database transaction
        tx_id = new_id("tx")
        conn.execute(
            "INSERT INTO transactions (id, account_id, tx_type, amount, balance_after, reference_id, description, created_at) "
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (tx_id, account_id, tx_type, str(money(amount)), str(money(balance_after)), ref_id, desc, utc_now_iso()),
        )
        return tx_id

    def _daily_outflow(self, account_id: str, tx_types: tuple[str, ...]) -> Decimal:
       # Sum today's UTC transactions of tx_types for an account to enforce daily caps
       today_prefix = datetime.now(timezone.utc).date().isoformat()
       placeholders = ",".join("?" for _ in tx_types)
       rows = self.db.fetch_all(
           f"SELECT amount FROM transactions"
           "WHERE account_id = ? AND tx_type IN ({placeholders}) AND created_at LIKE ?",
           (account_id, *tx_types, f"{today_prefix}%"),
       )
       return sum((money(r["amount"]) for r in rows), Decimal("0.00"))

    def deposit(self, account_id: str, amount: Decimal, description: str = "Deposit") -> Decimal:
        # Credit an active account, record a deposit transaction, and return the new balance
        if amt < self.rules.min_transaction_amount:
            raise BankingError(ErrorCode.INVALID_AMOUNT, "Deposit amount too small.")

        acc = self.bank.get_account(account_id)
        acc.ensure_active()
        self.fraud.enforce(account_id, amt)
        new_bal = money(acc.balance + amt)
        with self.db.transaction() as conn:
            conn.execute("UPDATE accounts SET balance = ? WHERE id = ?", (str(new_bal), acc.id))
            self._insert_tx(conn, acc.id, "deposit", amt, new_bal, None, description)
        self.audit_log.record(acc.customer_id, "DEPOSIT", "account", acc.id, f"amount={amt}")
        return new_bal

