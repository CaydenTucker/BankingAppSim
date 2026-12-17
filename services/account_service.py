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

    
