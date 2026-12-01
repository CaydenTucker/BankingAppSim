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
            return self._conn.execute(sql, params)
    def executemany(self, sql: str, seq_params: list) -> sqlite3.Cursor:
        with self._lock:
            return self._conn.executemany(sql, seq_params)
    def fetch_one(self, sql: str, params: tuple = ()) -> sqlite3.Row | None:
        with self._lock:
            return self._conn.execute(sql, params).fetchone()
    def fetch_all(self, sql: str, params: tuple = ()) -> list[sqlite3.Row]:
        with self._lock:
            return self._conn.execute(sql, params).fetchall()
    def transaction(self):
        return _TransContext(self)
    def initialize_schema(self):
        with self._lock:
            self._conn.executescript(INITIAL_SCHEMA_SQL)
    def close(self) -> None:
        with self._lock:
            self._conn.close()

class _TransContext:
    def __init__(self, db: DatabaseManager):
        self._db = db
    def __enter__(self):
        self._db._lock.acquire()
        self._db._conn.execute("BEGIN IMMEDIATE;")
        return self._db._conn
    def __exit__(self, exc_type, exc_val, exc_tb):
        try:
            if exc_type is None:
                self._db._conn.execute("COMMIT;")
            else:
                self._db._conn.execute("ROLLBACK;")
        finally:
            self._db._lock.release()
        return False 