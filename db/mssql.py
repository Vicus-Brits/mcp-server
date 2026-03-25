"""Microsoft SQL Server database adapter."""

import pyodbc


class MSSQLAdapter:
    def __init__(self, config: dict):
        self._config = config

    def _connect(self):
        host = self._config.get("host", "localhost")
        port = self._config.get("port", 1433)
        database = self._config["database"]
        username = self._config.get("username", "")
        password = self._config.get("password", "")

        conn_str = (
            f"DRIVER={{ODBC Driver 17 for SQL Server}};"
            f"SERVER={host},{port};"
            f"DATABASE={database};"
            f"UID={username};"
            f"PWD={password};"
        )
        return pyodbc.connect(conn_str)

    def list_tables(self) -> list[str]:
        conn = self._connect()
        try:
            cur = conn.cursor()
            cur.execute(
                "SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES "
                "WHERE TABLE_TYPE = 'BASE TABLE' ORDER BY TABLE_NAME"
            )
            return [row[0] for row in cur.fetchall()]
        finally:
            conn.close()

    def get_table_schema(self, table_name: str) -> list[dict]:
        conn = self._connect()
        try:
            cur = conn.cursor()
            # Check table exists
            cur.execute(
                "SELECT 1 FROM INFORMATION_SCHEMA.TABLES "
                "WHERE TABLE_TYPE = 'BASE TABLE' AND TABLE_NAME = ?",
                (table_name,),
            )
            if not cur.fetchone():
                raise ValueError(f"Table '{table_name}' does not exist.")

            cur.execute(
                """
                SELECT
                    c.COLUMN_NAME,
                    c.DATA_TYPE,
                    c.IS_NULLABLE,
                    CASE WHEN kcu.COLUMN_NAME IS NOT NULL THEN 1 ELSE 0 END AS is_pk
                FROM INFORMATION_SCHEMA.COLUMNS c
                LEFT JOIN INFORMATION_SCHEMA.TABLE_CONSTRAINTS tc
                    ON tc.TABLE_NAME = c.TABLE_NAME
                    AND tc.TABLE_SCHEMA = c.TABLE_SCHEMA
                    AND tc.CONSTRAINT_TYPE = 'PRIMARY KEY'
                LEFT JOIN INFORMATION_SCHEMA.KEY_COLUMN_USAGE kcu
                    ON kcu.CONSTRAINT_NAME = tc.CONSTRAINT_NAME
                    AND kcu.TABLE_SCHEMA = tc.TABLE_SCHEMA
                    AND kcu.COLUMN_NAME = c.COLUMN_NAME
                WHERE c.TABLE_NAME = ?
                ORDER BY c.ORDINAL_POSITION
                """,
                (table_name,),
            )
            columns = []
            for row in cur.fetchall():
                columns.append({
                    "name": row[0],
                    "data_type": row[1],
                    "nullable": row[2] == "YES",
                    "primary_key": bool(row[3]),
                })
            return columns
        finally:
            conn.close()

    def execute_query(self, sql: str, max_rows: int = 500) -> tuple[list[dict], bool]:
        conn = self._connect()
        try:
            cur = conn.cursor()
            cur.execute(sql)
            columns = [desc[0] for desc in cur.description]
            rows_raw = cur.fetchmany(max_rows + 1)
            truncated = len(rows_raw) > max_rows
            if truncated:
                rows_raw = rows_raw[:max_rows]
            rows = [dict(zip(columns, row)) for row in rows_raw]
            return rows, truncated
        finally:
            conn.close()
