import sqlite3
import threading
from pathlib import Path
from database.migrations.m001_initial_schema import INITIAL_SCHEMA_SQL

class DatabaseManager:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._lock = threading.RLock()
        if db_path != ":memory:":
            Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._connection = sqlite3.connect(db_path, check_same_thread=False, isolation_level=None)
        self._conn.row_factory = sqlite3.Row
        with self._lock:
            self._conn.execute("PRAGMA foreign_keys = ON;")
            self._conn.execute("PRAGMA journal_mode = WAL;")

    def execute (self, sql:str, params: tuple = ()) -> sqlite3.Cursor:
        with self._lock:
            