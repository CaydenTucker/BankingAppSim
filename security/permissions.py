from core.error_codes import BankingError, ErrorCode

class PermissionGuard:
    # Role-based access control (RBAC) checks for customer, teller, and admin roles
    ROLE_PERMISSIONS = {
        "customer": {"view_own_account", "transact_own_account"},
        "teller": {"view_own_account", "transact_own_account", "freeze_account"},
        "admin": {"view_own_account", "transact_own_account", "freeze_account", "view_audit_logs", "run_scheduler"},
    }

    def has_permission(self, role: str, permission: str) -> bool:
        # Return True if the given role includes the requested permission
        return permission in self.ROLE_PERMISSIONS.get(role, set())
    def require(self, role: str, permission: str) -> None:
        # Raise UNATHORIZED if the role lacks the required permission
        if not self.has_permission(role, permission):
            raise BankingError(ErrorCode.AUTHORIZED, f"Role '{role}' lacks permission '{permission}'.")