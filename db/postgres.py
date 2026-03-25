"""PostgreSQL database adapter."""

import psycopg2
import psycopg2.extras


class PostgresAdapter:
    def __init__(self, config: dict):
        self._config = config

    def _connect(self):
        return psycopg2.connect(
            host=self._config.get("host", "localhost"),
            port=self._config.get("port", 5432),
            database=self._config["database"],
            user=self._config.get("username", ""),
            password=self._config.get("password", ""),
        )

    def list_tables(self) -> list[str]:
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT table_name FROM information_schema.tables "
                    "WHERE table_schema = 'public' ORDER BY table_name"
                )
                return [row[0] for row in cur.fetchall()]
        finally:
            conn.close()

    def get_table_schema(self, table_name: str) -> list[dict]:
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                # Check table exists
                cur.execute(
                    "SELECT 1 FROM information_schema.tables "
                    "WHERE table_schema = 'public' AND table_name = %s",
                    (table_name,),
                )
                if not cur.fetchone():
                    raise ValueError(f"Table '{table_name}' does not exist.")

                cur.execute(
                    """
                    SELECT
                        c.column_name,
                        c.data_type,
                        c.is_nullable,
                        CASE WHEN kcu.column_name IS NOT NULL THEN true ELSE false END AS is_pk
                    FROM information_schema.columns c
                    LEFT JOIN information_schema.table_constraints tc
                        ON tc.table_schema = c.table_schema
                        AND tc.table_name = c.table_name
                        AND tc.constraint_type = 'PRIMARY KEY'
                    LEFT JOIN information_schema.key_column_usage kcu
                        ON kcu.constraint_name = tc.constraint_name
                        AND kcu.table_schema = tc.table_schema
                        AND kcu.column_name = c.column_name
                    WHERE c.table_schema = 'public' AND c.table_name = %s
                    ORDER BY c.ordinal_position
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
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(sql)
                rows = cur.fetchmany(max_rows + 1)
                truncated = len(rows) > max_rows
                if truncated:
                    rows = rows[:max_rows]
                return [dict(row) for row in rows], truncated
        finally:
            conn.close()
