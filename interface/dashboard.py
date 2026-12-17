class DashboardView:
    # Renders the logged in user's header and account summary
    def __init__(self, account_service, transaction_service, reporting_service):
        self.account_service = account_service
        self.transaction_service = transaction_service
        self.reporting_service = reporting_service 

    def render(self, session: dict) -> None:
        # Print the customer's name, role, and current accounts
        accounts = self.account_service.list_accounts(session["customer_id"])
        print(f"\n--- Welcome, {session['full_name']} ({session['role']}) ---")
        if not accounts:
            print("No accounts yet.")
            return
        for acc in accounts:
            print(f"  [{acc.id}] {acc.account_number} ({acc.account_type}) | {acc.currency} {acc.balance} | {acc.status}")