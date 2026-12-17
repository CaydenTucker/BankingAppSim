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
        amt = money(amount)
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

    def transfer(self, from_account_id: str, to_account_id: str, amount: Decimal, description: str = "Transfer") -> str:
        # Transfer funds between two active accounts with balanced double-entry ledger rows 
        amt = money(amount)
        src = self.bank.get_account(from_account_id)
        dst = self.bank.get_account(to_account_id)
        src.ensure_active()
        dst.ensure_active()

        used_today = self._daily_outflow(src.id, ("transfer_out",))
        req = TransferRequest(src.id, dst.id, amt, description)
        self.transfer_validator.validate(req, used_today, self.rules.daily_transfer_limit)
        self.fraud.enforce(src.id, amt)

        if src.balance < amt:
            raise BankingError(ErrorCode.INSUFFICIENT_FUNDS, "Insufficient funds for transfer.")

        new_src_bal = money(src.balance - amt)
        new_dst_bal = money(dst.balance + amt)
        ref_id = new_id("trf")

        # Update both balances, both transaction rows, and ledger entries in one transaction.
        with self.db.transaction() as conn:
            conn.execute("UPDATE accounts SET balance = ? WHERE id = ?", (str(new_src_bal), src.id))
            conn.execute("UPDATE accounts SET balance = ? WHERE id = ?", (str(new_dst_bal), dst.id))
            self._insert_tx(conn, src.id, "transfer_out", amt, new_src_bal, ref_id, description)
            self._insert_tx(conn, dst.id, "transfer_in", amt, new_dst_bal, ref_id, description)
            self.ledger.record_double_entry(
                debit_account_id = src.id, credit_account_id = dst.id, amount = amt, 
                description = description, tx_group_id = ref_id, conn = conn,
            )
        if new_src_bal < self.rules.low_balance_threshold:
            self.notifications.notify_low_balance(src.customer_id, src.account_number, new_src_bal)
        self.audit_log.record(src.customer_id, "TRANSFER", "transfer", ref_id, f"from={src.id} to={dst.id} amt={amt}")
        return ref_id

    def history(self, account_id: str, limit: int = 25) -> list[dict]:
        # Return recent transactions for an account ordered newest first
        rows = self.db.fetch_all(
            "SELECT * FROM transactions WHERE account_id = ? ORDER BY created_at DESC LIMIT ?",
            (account_id, limit),
        )
        return [dict(r) for r in rows]


