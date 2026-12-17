from decimal import Decimal
from core.error_codes import BankingError

class TransactionsView:
    # CLI prompts for deposits, withdrawals, and transaction history

    def __init__(self, transaction_service):
        self.transaction_service = transaction_service

    def deposit_prompt(self, session: dict) -> None:
        # Prompt for an account ID and deposit amount, then display the new balance
        acc_id = input("Account ID: ").strip()
        amt = Decimal(input("Amount: ").strip())
        try:
            bal = self.transaction_service.deposit(acc_id, amt)
            print(f"Deposit complete. New balance: {bal}")
        except BankingError as e:
            print(f"Error [{e.code}]: {e.message}")

    def withdraw_prompt(self, session: dict) -> None:
        # 
