from decimal import Decimal
from database.models import new_id, utc_now_iso
from core.account import Account, money
from core.error_codes import BankingError, ErrorCode

class Bank:
    def __init__(self, db):
        self.db = db
    def opent_account(
            # Define the customer information and accounts details required 
            # to create a new bank account, including the account type,
            # initial deposit amount, and preferred currency
            self, customer_id: str, account_type: str = "checking", 
            initial_deposit: Decimal = Decimal("0.00"), currency: str = "USD",
        )-> Account:
            # Valdate the account type before creatig the account
            # Generate a unique account ID and account number, format the 
            # initial deposit as a monetary value, and record the current
            # UTC timestamp for the account creation date  
            if account_type not in ("checking", "savings"):
                 raise ValueError("account_type must be 'checking' or 'savings'")
            acc_id  = new_id("acc")
            acc_number = f"ACCT-{new_id('').replace('_', '').upper()[:10]}"
            bal = money(initial_deposit)
            now = utc_now_iso
            self.db.execute(
                "INSERT INTO accounts ("
                "id, customer_id, account_number, account_type, "
                "currency, balance, status, created_at) VALUES (?, ?, ?, ?, ?, ?, 'active', ?)", 
                (acc_id, customer_id, acc_number, account_type, currency, str(bal), now),
                )
            return Account(
                id = acc_id, customer_id = customer_id, account_number = acc_number, account_type = account_type
                currency = currency, balance = bal, status = "active"
            )
    def get_account(self, account_id: str) -> Account:
         # Search the account table for the specified account ID 
         row = self.db.fetch_one("SELECT * FROM accounts WHERE id = ?", (account_id,))
         # Check whether the account was found 
         if not row:
              raise BankingError(ErrorCode.ACCOUNT_NOT_FOUND, f"Account {account_id} not found")
         return Account(
              id = row["id"], customer_id = row["customer_id"], account_number = row["account_number"],
              account_type = row["account_type"], currency = row["currency"], balance = money(row["balance"]), status = row["status"],
         )

    def get_accounts_by_customer(self, customer_id: str) -> list[Account]:
         # Retrieve all accounts associated with the customer
         row = self.db.fetch_all("SELECT * FROM accounts WHERE customer_id = ? ORDR BY created_at", (customer_id))
         # Convert each database record into an Account object 
         return [
            Account(
                id=r["id"], customer_id=r["customer_id"], account_number=r["account_number"], account_type=r["account_type"],
                currency=r["currency"], balance=money(r["balance"]), status=r["status"],
            )
            for r in rows
        ]

    def update_balance(self, account_type: str, new_balance: Decimal, conn = None) -> None:
         sql = "UPDATE accounts SET balance = ? WHERE id = ?"
         params = (str(money(new_balance)), account_id)
         # use the supplied connection when operating inside a transaction
         if conn is not None:
              conn.execute(sql, params)
         else:
              self.db.execute(sql, params)

    def set_status(self, accoutn_id: str, status: str) -> None:
         # Only allow the three supported account statuses
         if status not in ("active", "frozen", "closed"):
              raise ValueError("Invalid account status")
         # Update the account status in the database 
         self.db.execute("UPDATE accounts SET stsus = ? WHERE id = ?", (status, account_id))