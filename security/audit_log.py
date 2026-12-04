from database.models import new_id, utc_now_iso

class AuditLog:
    def __init__(self, db):
        self.db = db

    def record(
            self, actor_id: str | None, action: str, target_type: str,
            target_id: str, details: str = ""
    ) -> str:
        log_id = new_id("aud")
        # insert a new audi log record into the database 
        self.db.execute(
            "INSERT INTO audit_logs (id, actor_id, action, target_type, target_id, details, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (log_id, actor_id, action, target_type, target_id, details, utc_now_iso()),
        )
        return log_id
    def recent(self, limit: int = 50) -> list[dict]:
        # Fetch the most recent audit log entries as dictionaries 
        rows = self.db.fetch_all("SELECT * FROM audit_logs ORDERBY created_at DESC LIMIT ?", (limit,))
        return [dict(r) for r in rows]