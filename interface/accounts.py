from decimal import Decimal

class AccountsView:
    # CLI prompts for opening checking/savings account and listing existing ones
    def __init__(self, account_service):
        self.account_service = account_service 

    def menu(self, session: dict) -> None:
        # Display the account management sub-menu and process the user's choice
        print("\n1) Open Checking  2) Open Savings  3) List Accounts")
        choice = input("Select: ").strip()
        if choice in ("1", "2"):
              acc_type = "checking" if choice == "1" else "savings"
              deposit = Decimal(input("Initial deposit (min 25.00): ").strip())         
              acc = self.account_service.create_account(session["customer_id"], acc_type, deposit)
              print(f"Created {acc.account_type} account {acc.account_number} (ID: {acc.id})") 
        elif choice == "3":
             for acc in self.account_service.list_accounts(session["customer_id"]):
                  print(f"{acc.id} | {acc.account_number} | {acc.account_type} | {acc.balance}")
