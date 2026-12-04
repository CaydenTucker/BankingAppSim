from datetime import datetime, timedelta, timezone 
import secrets 
from database.models import new_id, utc_now_iso
from security.password_manager import PasswordManager
from security.audit_log import AuditLog

class AuthService:
    # Handles user registration, credential login, session tokens, and experition
    def __init__(self, db, password_manager: PasswordManager, audit_log: AuditLog, ttl_hours: int = 24):
        # Initialize the authentication manager with the database, password_manager, audit_log, and session expiration time 
        self.db = db
        self.password_manager = password_manager
        self.audit_log = audit_log
        self.ttl_hours = ttl_hours 

    def registers(self, username: str, full_name: str, email: str, password: str, role: str = "customer",) -> dict:
        # Create a new customer record with a hashed password and log the event
        user_id = new_id("usr")
        pw_hash = self.password_manager.hash_password(password)
        now = utc_now_iso()
        # Insert the new customer informartion into the databse, password is stores as a hash
        self.db.execute(
            "INSERT INTO customers (id, username, full_name, email, password_hash, role, is_active, created_at) VALUES (?, ?, ?, ?, ?, ?, 1, ?)",
            (user_id, username, full_name, email, pw_hash, role, now),
        )
        # Record the successful registration in the audit_log 
        self.audit_log.record(user_id, "USER_REGISTERED", "customer", user_id, f"username={username}")
        # return the newly created customer's basic account information 
        return{
            "id": user_id, "username": username, "full_name": full_name, "email": email, "role": role
        }

    def login(self, username: str, password: str) -> dict | None:
        # Validate credentials, issue a session token, and return session info or None
        row = self.db.fetch_one("SELECT * FROM customers WHERE username = ? AND is_active = 1", (username,))
        if not row or not self.password_manager.verify_password(password, row["password_hash"]):
            # record failed login attempt 
            self.audit_log.record(None, "LOGIN_FAILED", "customer", username, "invalid credentials")
            # stop login process if authentication fails 
            return None
        # Generate a secure session token for authenticated user, get current UTC time, calculate when session while expire 
        token = secrets.token_urlsafe(24)
        now = datetime.now(timezone.utc)
        expires = (now + timedelta(hours=self.ttl_hours)).isoformat()
        # Save the session token, customer ID, experation time, 
        # and creation time in the database
        self.db.execute(
            "INSERT INTO sessions (token, customer_id, expires_at, created_at) VALUES (?, ?, ?, ?)",
            (token, row["id"], expires, now.isoformat()),
        )

    def logout(self, token: str) -> None:
        # Invalidate a session token by deleting it from the table 
        self.db.execute("DELETE FROM sessions WHERE token = ?", (token,))

    def get_session(self, token: str) -> dict | None:
        # return active session details for token, purging expired sessions automatically
        row = self.db.fetch_one(
           "SELECT s.token, s.expires_at, c.id AS customer_id, c.username, c.full_name, c.role ", 
           "FROM sessions s JOIN customers c ON c.id = s.customer_id WHERE s.token = ?", (token,),
        )
        # checks if matching session exists, if not, return None if not found 
        if not row:
            return None
        # Compare the session expiation time with the current UTC time 
        if datetime.fromisoformat(row["expires_at"]) <= datetime.now(timezone.utc):
            # Delete the expired session so it cannot be used again
            self.logout(token)
            return None
        return dict(row)