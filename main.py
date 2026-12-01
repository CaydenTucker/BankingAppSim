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

def build_app(dp_path: str | None = None):
    settings = Settings.load(dp_path = dp_path)
    rules = BankingRules()
    Path(settings.dp_path).parent.mkdir(parents=True, exist_ok=True)

    db = DatabaseManager(settings.db_path)
    db.initialize()

    audit_log = AuditLog(db)
    pw_manager = PasswordManager(iterations = settings.pbkdf2_iterations)
    auth = AuthService(db, pw_manager, audit_log)
    perms = PermissionGuard(db)

    notifications = NotificationService()
    account_service = AccountService(db, rules, audit_log, notifications)
    transaction_service = TransactionService(db, rules, audit_log, notifications)
    reporting_service = ReportingService(db)
    payment_scheduler = PaymentScheduler(db, transaction_service)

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

def run_cli():
    ctx = build_app()
    auth = ctx["auth"]
    perms = ctx["perms"]
    acc_svs = ctx["account_service"]
    trans_svs = ctx["transaction_service"]
    rep_svs = ctx["reporting_service"]

    print("=== Welcome to the Banking Application CLI ===")
    while True:
        print("\nPlease choose an option:")
        print("1. Login")
        print("2. Register")
        print("3. Exit")
        choice = input("Enter your choice: ").strip()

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

            while True:
                dash.render(session)
                print(
                    "[A]ccounts | [D]eposits | [W]ithdrawals | [T]ransfers "
                    "[H]istory | [P]rofile | [R]eports | [L]ogout"
                )
                act = input("Choose an action: ").strip().upper()
                if act == "L":
                    auth.logout(session["token"])
                    break
                elif act == "A":
                    acc_view.menu(session)
                elif act == "D":
                    trans_view.deposit(session)
                elif act == "W":
                    trans_view.withdraw(session)
                elif act == "T":
                    tr_view.transfer(session)
                elif act == "H":
                    trans_view.history(session)
                elif act == "P":
                    prof_view.show(session)
                elif act == "M":
                    admin_view.menu(session)
        elif choice == "2":
            email = input("Enter your email: ").strip()
            username = input("Choose a username: ").strip()
            password = input("Choose a password: ").strip()
            full_name = input("Enter your full name: ").strip()
            user = auth.register(username, password, email, full_name)
            print(f"Registered user: {user['username']} (ID: {user['id']}). Please log in.")

if __name__ == "__main__":
    run_cli()