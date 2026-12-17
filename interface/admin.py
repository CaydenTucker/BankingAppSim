from core.error_codes import BankingError

class AdminView:
    # Restricted administration view for deposit totals, scheduled runs and audit

    def __init__(self, permission_guard, reporting_service, scheduler):
        self.permission_guard = permission_guard
        self.reporting_service = reporting_service
        self.scheduler = scheduler

    def menu(self, session: dict) -> None:
        # Check admin permission, then display totals, run due payments, and show audit logs
        try:
            self.permission_guard.require(session["role"], "view_audit_logs")
            print(f"Total Bank Deposits: {self.reporting_service.total_bank_deposits()}")
            count = self.scheduler.run_due_payments()
            print(f"Executed due scheduled payments: {count}")
            for entry in self.reporting_service.audit_summary(10):
                print(f"  {entry['created_at']} | {entry['action']} | {entry['target_type']}:{entry['target_id']}")
        except BankingError as e:
            print(f"Access denied [{e.code}]: {e.message}")