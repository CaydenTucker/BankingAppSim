from dataclasses import dataclass
from pathlib import Path
import os

@dataclass(frozen=True)
class Settings:
    app_name: str = "BankingAppSim"
    db_path: str = "data/banking_app.db"
    default_currency: str = "USD"
    pbkdf2_iterations: int = 300_000
    session_timeout_hours: int = 1

    @classmethod
    def load(cls, dp_path: str | None = None) -> "Settings":
        base_path = Path(__file__).resolve().parent.parent
        resolved_db = dp_path or os.getenv("BANKING_APP_DB_PATH") or str(base_dir / "data" / "banking_app.db")
        return cls(db_path=resolved_db)