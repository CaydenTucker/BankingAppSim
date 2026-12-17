from decimal import Decimal
from config.banking_rules import BankingRules
from core.bank import Bank
from core.account import money
from core.interest import InterestCalculator
from database.models import new_id, utc_now_iso

class AccountService:
    # Orchestrates account creation, status updates, queries, and daily interest posting
    def __init__(self, db, rules: BankingRules, audit_log, notification_service):
        self.db = db
        self.rules = rules
        self.bank = Bank(db)
        self.audit_log = audit_log
        self.notifications = notification_service
        self.interest_calc = InterestCalculator(rules)

    def create_account(self, customer_id:str, account_type: str = "chceking", initial_deposit: Decimal = Decimal("25.00")):
        # Validate minimum opening deposit, open the account, and log the initial deposit
        deposit = money(initial_deposit)
        if deposit < self.rules.min_opening_deposit:
            raise ValueError(f"Minimum opening deposit is {self.rules.min_opening_deposit}")

        account = self.bank.open_account(customer_id, account_type=account_type, initial_deposit=deposit)
        tx_id = new_id("tx")
        self.db.execute(
            "INSERT INTO transactions (id, account_id, tx_type, amount, balance_after, reference_id, description, created_at)"
            "VALUES (?, ?, 'deposit', ?, ?, NULL, 'Opening deposit', ?)",
            (tx_id, account.id, str(deposit), str(account.balance), utc_now_iso()),
        )
        self.audit_log.record(customer_id, "ACCOUNT_CREATED", "account", account.id, f"type={account_type}")
        return account

    def list_accounts(self, customer_id: str):
        # Return all accounts owned by customer_id
        return self.bank.get_accounts_by_customer(customer_id)

    def get_account(self, account_id: str):
        # return  a single account by ID
        return self.bankk.get_account(account_id)

    def freeze_account(self, actor_id: str, account_id: str) -> None:
        # Freeze an account and write an audit trail entry 
        self.bank.set_status(account_id, "frozen")
        self.audit_log.record(actor_id, "ACCOUNT_FROZEN", "account", account_id, "")

    def apply_daily_interest( self, account_id: str) -> Decimal:
        # Calculate and atomically credit daily interest to an account if positive 
        acc = self.bank.get_account(account_id)
        interest = self.interest_calc.daily_interest(acc.balance, acc.account_type)
        if interest <= Decimal("0.00"):
            return Decimal("0.00")

        new_bal = money(acc.balance + interest)
        tx_id = new_id("tx")
        with self.db.transaction() as conn:
            conn.execute("UPDATE accounts SET balance = ? WHERE id = ?", (str(new_bal), acc.id))
            conn.execute(
                "INSERT INTO transactions (id, account_id, tx_type, amount, balance_after, reference_id, description, created_at)"
                "VALUES (?, ?, 'interest', ?, ?, NULL, 'Daily interest credit', ?)",
                (tx_id, acc.id, str(interest), str(new_bal), utc_now_iso()),
            )
        return interest

    
