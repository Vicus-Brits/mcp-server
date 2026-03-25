"""SQLite database adapter."""

import sqlite3
import os


class SQLiteAdapter:
    def __init__(self, config: dict):
        db_path = config["database"]
        # Resolve relative paths against the config file directory (project root)
        if not os.path.isabs(db_path):
            db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), db_path)
        self._db_path = os.path.normpath(db_path)

    def _connect(self):
        if not os.path.exists(self._db_path):
            raise FileNotFoundError(f"SQLite database file not found: {self._db_path}")
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def list_tables(self) -> list[str]:
        conn = self._connect()
        try:
            cur = conn.cursor()
            cur.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
            )
            return [row["name"] for row in cur.fetchall()]
        finally:
            conn.close()

    def get_table_schema(self, table_name: str) -> list[dict]:
        conn = self._connect()
        try:
            cur = conn.cursor()
            # Validate table exists
            cur.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
                (table_name,),
            )
            if not cur.fetchone():
                raise ValueError(f"Table '{table_name}' does not exist.")

            cur.execute(f'PRAGMA table_info("{table_name}")')
            columns = []
            for row in cur.fetchall():
                columns.append({
                    "name": row["name"],
                    "data_type": row["type"] or "TEXT",
                    "nullable": not bool(row["notnull"]),
                    "primary_key": bool(row["pk"]),
                })
            return columns
        finally:
            conn.close()

    def execute_query(self, sql: str, max_rows: int = 500) -> tuple[list[dict], bool]:
        conn = self._connect()
        try:
            cur = conn.cursor()
            cur.execute(sql)
            rows = cur.fetchmany(max_rows + 1)
            truncated = len(rows) > max_rows
            if truncated:
                rows = rows[:max_rows]
            result = [dict(row) for row in rows]
            return result, truncated
        finally:
            conn.close()
