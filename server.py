"""MCP Database Query Server — stdio transport for VS Code integration."""

import json
import sys
import os

# Ensure the project root is on the path so db/ and tools/ are importable
sys.path.insert(0, os.path.dirname(__file__))

from mcp.server.fastmcp import FastMCP

from tools.get_connections import get_connections as _get_connections
from tools.list_tables import list_tables as _list_tables
from tools.get_table_schema import get_table_schema as _get_table_schema
from tools.query_table import query_table as _query_table

mcp = FastMCP("database-query", instructions=(
    "You are a database query assistant. Use the tools in this order:\n"
    "1. get_connections — discover available databases\n"
    "2. list_tables — see what tables a database has\n"
    "3. get_table_schema — inspect column details for a table\n"
    "4. query_table — run a read-only SELECT query to answer the user's question"
))


# ── Tool 1: get_connections ──────────────────────────────────────────────────

@mcp.tool()
def get_connections() -> str:
    """Return the list of configured database connections (name and type only — no passwords)."""
    try:
        connections = _get_connections()
        return json.dumps(connections, indent=2)
    except Exception as e:
        return json.dumps({"error": str(e)})


# ── Tool 2: list_tables ─────────────────────────────────────────────────────

@mcp.tool()
def list_tables(connection_name: str) -> str:
    """List all user tables in the specified database connection.

    Args:
        connection_name: The name of the connection from get_connections.
    """
    try:
        tables = _list_tables(connection_name)
        return json.dumps(tables, indent=2)
    except Exception as e:
        return json.dumps({"error": str(e)})


# ── Tool 3: get_table_schema ────────────────────────────────────────────────

@mcp.tool()
def get_table_schema(connection_name: str, table_name: str) -> str:
    """Return column definitions (name, data type, nullable, primary key) for a table.

    Args:
        connection_name: The name of the connection from get_connections.
        table_name: The table to inspect.
    """
    try:
        schema = _get_table_schema(connection_name, table_name)
        return json.dumps(schema, indent=2)
    except Exception as e:
        return json.dumps({"error": str(e)})


# ── Tool 4: query_table ─────────────────────────────────────────────────────

@mcp.tool()
def query_table(connection_name: str, sql: str) -> str:
    """Execute a read-only SQL SELECT query and return results.

    Only SELECT statements are allowed. Results are limited to 500 rows.

    Args:
        connection_name: The name of the connection from get_connections.
        sql: The SQL SELECT query to execute.
    """
    try:
        result = _query_table(connection_name, sql)
        return json.dumps(result, indent=2, default=str)
    except Exception as e:
        return json.dumps({"error": str(e)})


# ── Entry point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    mcp.run(transport="stdio")
