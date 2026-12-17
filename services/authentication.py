from datetime import datetime, timedelta, timezone
import secrets
from database.models import new_id, utc_now_iso
from security.password_manager import PasswordManager
from security.audit_log import AuditLog

class AuthService:
    # Handles user registration, credential login, session token, and expiration
    def __init__(self, db, password_manager: PasswordManager, audit_log: AuditLog, ttl_hours: int = 24):
        self.db = db
        self.password_manager = password_manager
        self.audit_log = audit_log
        self.ttl_hours = ttl_hours

    def register(self, username: str, full_name: str, email: str, password: str, role: str = "customer") -> dict:
        # create a new customer record with a hashed password and log the event
        user_id = new_id("usr")
        pw_hash = self.password_manager.hash_password(password)
        now = utc_now_iso
        self.db.execute(
            "INSERT INTO customers (id, username, full_name, email, password_hash, role, is_active, created_at)"
            "VALUES (?, ?, ?, ?, ?, ?, 1, ?)",
            (user_id, username, full_name, email, pw_hash, role, now),
        )
        self.audit_log.record(user_id, "USER_REGISTERED", "customer", user_id, f"username={username}")
        return{
            "id": user_id, "username": username, "full_name": full_name, "email": email, "role": role
        }

    
