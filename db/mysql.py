"""MySQL database adapter."""

import mysql.connector


class MySQLAdapter:
    def __init__(self, config: dict):
        self._config = config

    def _connect(self):
        return mysql.connector.connect(
            host=self._config.get("host", "localhost"),
            port=self._config.get("port", 3306),
            database=self._config["database"],
            user=self._config.get("username", ""),
            password=self._config.get("password", ""),
        )

    def list_tables(self) -> list[str]:
        conn = self._connect()
        try:
            cur = conn.cursor()
            cur.execute("SHOW TABLES")
            tables = [row[0] for row in cur.fetchall()]
            cur.close()
            return tables
        finally:
            conn.close()

    def get_table_schema(self, table_name: str) -> list[dict]:
        conn = self._connect()
        try:
            cur = conn.cursor()
            # Check table exists
            cur.execute("SHOW TABLES LIKE %s", (table_name,))
            if not cur.fetchone():
                raise ValueError(f"Table '{table_name}' does not exist.")

            cur.execute(
                """
                SELECT
                    COLUMN_NAME, DATA_TYPE, IS_NULLABLE, COLUMN_KEY
                FROM information_schema.COLUMNS
                WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = %s
                ORDER BY ORDINAL_POSITION
                """,
                (table_name,),
            )
            columns = []
            for row in cur.fetchall():
                columns.append({
                    "name": row[0],
                    "data_type": row[1],
                    "nullable": row[2] == "YES",
                    "primary_key": row[3] == "PRI",
                })
            cur.close()
            return columns
        finally:
            conn.close()

    def execute_query(self, sql: str, max_rows: int = 500) -> tuple[list[dict], bool]:
        conn = self._connect()
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute(sql)
            rows = cur.fetchmany(max_rows + 1)
            truncated = len(rows) > max_rows
            if truncated:
                rows = rows[:max_rows]
            cur.close()
            return rows, truncated
        finally:
            conn.close()
