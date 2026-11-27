from pathlib import Path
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
