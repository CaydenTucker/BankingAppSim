from pathlib import Path

from requests import session
from config.settings import Settings 
from config.banking_rules import BankingRules 
from database.database import DatabaseManager
from security.password_manager import PasswordManager
from security.audit_log import AuditLog
from security.authentication import AuthService
from security.permissions import PermissionGuard
from services.account_service import AccountService
from services.transaction_service import TransactionService
from services.notification_service import NotificationService
from services.reporting_service import ReportingService
from core.payment_scheduler import PaymentScheduler
from interface.dashboard import DashboardView
from interface.accounts import AccountsView
from interface.transactions import TransactionsView
from interface.transfers import TransfersView
from interface.profile import ProfileView
from interface.admin import AdminView

# Function to build and initialize the banking application components
def build_app(dp_path: str | None = None):
    settings = Settings.load(dp_path = dp_path)
    rules = BankingRules()
    Path(settings.dp_path).parent.mkdir(parents=True, exist_ok=True)
    # Initialize the database manager with the specified database path and set up the initial schema
    db = DatabaseManager(settings.db_path)
    db.initialize()
    # Initialize the audit log, password manager, authentication service, and permission guard
    audit_log = AuditLog(db)
    pw_manager = PasswordManager(iterations = settings.pbkdf2_iterations)
    auth = AuthService(db, pw_manager, audit_log)
    perms = PermissionGuard(db)
    # Initialize the notification service, account service, transaction service, reporting service, and payment scheduler
    notifications = NotificationService()
    account_service = AccountService(db, rules, audit_log, notifications)
    transaction_service = TransactionService(db, rules, audit_log, notifications)
    reporting_service = ReportingService(db)
    payment_scheduler = PaymentScheduler(db, transaction_service)

    # Return a dictionary containing all the initialized components of the application
    return {
        "settings": settings,
        "rules": rules,
        "db": db,
        "audit_log": audit_log,
        "pw_manager": pw_manager,
        "auth": auth,
        "perms": perms,
        "notifications": notifications,
        "account_service": account_service,
        "transaction_service": transaction_service,
        "reporting_service": reporting_service,
        "payment_scheduler": payment_scheduler,
    }

# Main function to run the command-line interface (CLI) for the banking application
def run_cli():
    ctx = build_app()
    auth = ctx["auth"]
    perms = ctx["perms"]
    acc_svs = ctx["account_service"]
    trans_svs = ctx["transaction_service"]
    rep_svs = ctx["reporting_service"]

    print("=== Welcome to the Banking Application CLI ===")
    while True:
        # Display the main menu options for the user
        print("\nPlease choose an option:")
        print("1. Login")
        print("2. Register")
        print("3. Exit")
        choice = input("Enter your choice: ").strip()
        # Handle user input and perform actions based on the selected option
        if choice == "3":
            break
        elif choice == "1":
            username = input("Username: ").strip()
            password = input("Password: ").strip()
            user = auth.login(username, password)
            if user:
                print(f"Welcome, {user.username}!")
                continue

            dash = DashboardView(acc_svc, trans_svc, rep_svc)
            acc_view = AccountsView(acc_svs)
            trans_view = TransactionsView(trans_svs)
            tr_view = TransfersView(tr_svs)
            prof_view = ProfileView(auth)
            admin_view = AdminView(perms, rep_svs, ctx["payment_scheduler"])
            # Enter the main loop for the logged-in user to perform various banking actions
            while True:
                # Render the dashboard view for the logged-in user and display available actions
                dash.render(session)
                # Display the available actions for the user to choose from
                print(
                    "[A]ccounts | [D]eposits | [W]ithdrawals | [T]ransfers "
                    "[H]istory | [P]rofile | [R]eports | [L]ogout"
                )
                act = input("Choose an action: ").strip().upper()
                # Handle the user's selected action and call the corresponding view or service
                if act == "L":
                    auth.logout(session["token"])
                    break
                elif act == "A":
                    # Render the accounts view for the logged-in user and display account-related options
                    acc_view.menu(session)
                elif act == "D":
                    # Render the deposits view for the logged-in user and handle deposit transactions
                    trans_view.deposit(session)
                elif act == "W":
                    # Render the withdrawals view for the logged-in user and handle withdrawal transactions
                    trans_view.withdraw(session)
                elif act == "T":
                    # Render the transfers view for the logged-in user and handle transfer transactions
                    tr_view.transfer(session)
                elif act == "H":
                    # Render the transaction history view for the logged-in user and display past transactions
                    trans_view.history(session)
                elif act == "P":
                    # 
                    prof_view.show(session)
                elif act == "M":
                    # Render the admin view for the logged-in user with administrative privileges
                    admin_view.menu(session)
        elif choice == "2":
            # Prompt the user to enter registration details and create a new user account
            email = input("Enter your email: ").strip()
            username = input("Choose a username: ").strip()
            password = input("Choose a password: ").strip()
            full_name = input("Enter your full name: ").strip()
            user = auth.register(username, password, email, full_name)
            # If registration is successful, display a confirmation message and prompt the user to log in
            print(f"Registered user: {user['username']} (ID: {user['id']}). Please log in.")

if __name__ == "__main__":
    # Run the command-line interface (CLI) for the banking application when the script is executed directly
    run_cli()