"""Tool: query_table — Executes a read-only SELECT query against a database."""

import json
import os
import re

from db.connection import get_adapter

CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "config.json")

MAX_ROWS = 500

# Patterns that indicate write/DDL operations — must be rejected
_FORBIDDEN_PATTERNS = re.compile(
    r"^\s*(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|TRUNCATE|REPLACE|MERGE|GRANT|REVOKE|EXEC|EXECUTE|CALL)\b",
    re.IGNORECASE,
)


def _load_connection_config(connection_name: str) -> dict:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        config = json.load(f)
    for c in config.get("connections", []):
        if c["name"] == connection_name:
            return c
    raise ValueError(
        f"Connection '{connection_name}' not found. "
        "Use get_connections to see available connections."
    )


def _validate_select_only(sql: str) -> None:
    """Ensure the SQL is a SELECT statement and not a write/DDL operation."""
    stripped = sql.strip()
    if not stripped:
        raise ValueError("SQL query cannot be empty.")

    if _FORBIDDEN_PATTERNS.match(stripped):
        raise ValueError(
            "Only SELECT queries are allowed. "
            "Write operations (INSERT, UPDATE, DELETE, DROP, etc.) are rejected."
        )

    # Also verify it starts with SELECT, WITH, or EXPLAIN (common read patterns)
    if not re.match(r"^\s*(SELECT|WITH|EXPLAIN)\b", stripped, re.IGNORECASE):
        raise ValueError(
            "Only SELECT queries are allowed. "
            "The query must start with SELECT, WITH, or EXPLAIN."
        )


def query_table(connection_name: str, sql: str) -> dict:
    """Execute a read-only query and return results."""
    _validate_select_only(sql)

    cfg = _load_connection_config(connection_name)
    adapter = get_adapter(cfg)
    rows, truncated = adapter.execute_query(sql, max_rows=MAX_ROWS)

    result = {
        "rows": rows,
        "row_count": len(rows),
    }
    if truncated:
        result["note"] = f"Results truncated to {MAX_ROWS} rows. The full result set is larger."
    return result
