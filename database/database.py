import sqlite3
import threading
from pathlib import Path
from database.migrations.m001_initial_schema import INITIAL_SCHEMA_SQL

class DatabaseManager:
    def __init__(self, db_path: str):
        # Store the database path for future reference
        self.db_path = db_path
        # Initialize a reentrant lock to ensure thread-safe access to the database
        self._lock = threading.RLock()

        # Create the database file and its parent directories if they don't exist
        if db_path != ":memory:":
            # Create parent directories for the database file if they don't exist
            Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        # Establish a connection to the SQLite database with the specified path
        self._connection = sqlite3.connect(db_path, check_same_thread=False, isolation_level=None)
        # Set the row factory to sqlite3.Row to return rows as dictionaries
        self._conn.row_factory = sqlite3.Row
        with self._lock:
            # Enable foreign key support in SQLite
            self._conn.execute("PRAGMA foreign_keys = ON;")
            # Set the journal mode to Write-Ahead Logging (WAL) for better concurrency
            self._conn.execute("PRAGMA journal_mode = WAL;")

    # Execute a single SQL statement
    def execute (self, sql:str, params: tuple = ()) -> sqlite3.Cursor:
        # Acquire the lock to ensure thread-safe access to the database
        with self._lock:
            # Execute the SQL statement with the provided parameters and return the cursor
            return self._conn.execute(sql, params)
    # Execute multiple SQL statements with different parameters  
    def executemany(self, sql: str, seq_params: list) -> sqlite3.Cursor:
        with self._lock:
            # Execute the SQL statement with a sequence of parameters and return the cursor
            return self._conn.executemany(sql, seq_params)
    # Fetch a single row from the database
    def fetch_one(self, sql: str, params: tuple = ()) -> sqlite3.Row | None:
        with self._lock:
            # Execute the SQL statement and fetch one row from the result set
            return self._conn.execute(sql, params).fetchone()
    # Fetch all rows from the database
    def fetch_all(self, sql: str, params: tuple = ()) -> list[sqlite3.Row]:
        with self._lock:
            # Execute the SQL statement and fetch all rows from the result set
            return self._conn.execute(sql, params).fetchall()
    # Context manager for database transactions
    def transaction(self):
        return _TransContext(self)
    # Initialize the database schema
    def initialize_schema(self):
        with self._lock:
            # Execute the initial schema SQL script to set up the database structure
            self._conn.executescript(INITIAL_SCHEMA_SQL)
    # Close the database connection        
    def close(self) -> None:
        with self._lock:
            self._conn.close()

# Context manager class for handling database transactions
class _TransContext:
    # Initialize the context manager with a reference to the DatabaseManager
    def __init__(self, db: DatabaseManager):
        self._db = db
    # Enter method for the context manager to begin a transaction
    def __enter__(self):
        self._db._lock.acquire()
        self._db._conn.execute("BEGIN IMMEDIATE;")
        return self._db._conn
    # Exit method for the context manager to handle transaction commit or rollback
    def __exit__(self, exc_type, exc_val, exc_tb):
        try:
            if exc_type is None:
                self._db._conn.execute("COMMIT;")
            else:
                self._db._conn.execute("ROLLBACK;")
        finally:
            self._db._lock.release()
        return False 