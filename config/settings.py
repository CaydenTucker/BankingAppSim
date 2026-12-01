from dataclasses import dataclass
from pathlib import Path
import os

# Settings class to hold application configuration parameters
@dataclass(frozen=True)
class Settings:
    # Application name
    app_name: str = "BankingAppSim"
    # Default database path for the application
    db_path: str = "data/banking_app.db"
    # Default currency for transactions
    default_currency: str = "USD"
    # Number of iterations for PBKDF2 password hashing
    pbkdf2_iterations: int = 300_000
    # Session timeout duration in hours
    session_timeout_hours: int = 1

    # Class method to load settings from environment variables or a specified path
    @classmethod
    def load(cls, dp_path: str | None = None) -> "Settings":
        # Determine the base path of the application
        base_path = Path(__file__).resolve().parent.parent
        # Determine the base directory for storing data
        resolved_db = dp_path or os.getenv("BANKING_APP_DB_PATH") or str(base_dir / "data" / "banking_app.db")
        # Return an instance of the Settings class with the resolved database path
        return cls(db_path=resolved_db)