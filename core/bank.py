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