from decimal import Decimal
from core.error_codes import BankingError

class TransferView:
    # CLI prompt for transferring funds between two accounts
    def __init__(self, transaction_service):
        self.transaction_service = transaction_service

    def transfer_prompt(self, session: dict) -> None:
        # Prompt for source/destination account IDs, amount, and optional descriptions
        src_id = input("From Account ID: ").strip
        dst_id = input("To Account ID: ").strip
        amt = Decimal(input("Amount: ").strip())
        desc = input("Description (optional): ").strip() or "Transfer"
        try:
            ref = self.transaction_service.transfer(src_id, dst_id, amt, desc)
            print(f"Transfer complete. Reference: {ref}")
        except BankingError as e:
            print(f"Error [{e.code}]: {e.message}")