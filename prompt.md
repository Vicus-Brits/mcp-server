# MCP Database Query Server

## Overview

Build an MCP (Model Context Protocol) server in **Python** that allows a VS Code AI agent to query user databases. The server must support multiple database types and expose a structured, step-by-step workflow through MCP tools.

## Tech Stack

- **Language:** Python
- **Protocol:** MCP (Model Context Protocol) — use the `mcp` Python SDK
- **Transport:** stdio (for VS Code integration)
- **Database support:** PostgreSQL, MySQL, SQLite, Microsoft SQL Server (at minimum)
- **Configuration:** JSON config file for connection details

## Configuration

Store database connection details in a `config.json` file alongside the server. The config should support multiple named connections, each specifying:

- **name** — a human-friendly connection label
- **type** — database engine (`postgres`, `mysql`, `sqlite`, `mssql`)
- **host** — server hostname or IP (not applicable for SQLite)
- **port** — connection port (optional, use defaults per engine)
- **database** — database name or file path (for SQLite)
- **username** — authentication user (not applicable for SQLite)
- **password** — authentication password (not applicable for SQLite)

Example `config.json`:

```json
{
  "connections": [
    {
      "name": "Production Postgres",
      "type": "postgres",
      "host": "localhost",
      "port": 5432,
      "database": "app_db",
      "username": "admin",
      "password": "secret"
    },
    {
      "name": "Local SQLite",
      "type": "sqlite",
      "database": "./data/local.db"
    }
  ]
}
```

## MCP Tools (Workflow)

The server must expose exactly **four tools**, designed to be used sequentially:

### 1. `get_connections`

- **Purpose:** Read and return the list of configured database connections from `config.json`.
- **Parameters:** None.
- **Returns:** A list of available connections with their `name` and `type` (do **not** expose passwords).
- **Usage:** The agent calls this first to understand which databases are available.

### 2. `list_tables`

- **Purpose:** Connect to a specific database and return all user tables.
- **Parameters:**
  - `connection_name` (string) — the name of the connection from `get_connections`.
- **Returns:** A list of table names in the selected database.
- **Usage:** After identifying the target database, the agent calls this to discover available tables.

### 3. `get_table_schema`

- **Purpose:** Return the column names, data types, and constraints for a specific table.
- **Parameters:**
  - `connection_name` (string) — the name of the connection.
  - `table_name` (string) — the table to inspect.
- **Returns:** A structured list of columns with their name, data type, nullable flag, and primary key indicator.
- **Usage:** The agent calls this to understand a table's structure before writing a query. It should select the table that best matches the user's prompt.

### 4. `query_table`

- **Purpose:** Execute a read-only SQL query against a database and return the results.
- **Parameters:**
  - `connection_name` (string) — the name of the connection.
  - `sql` (string) — the SQL query to execute (SELECT only).
- **Returns:** The query results as a list of row objects (column-name → value).
- **Constraints:**
  - **Read-only** — reject any query that is not a SELECT statement.
  - **Row limit** — return a maximum of 500 rows by default. If the query would return more, truncate and note that results were limited.
- **Usage:** The agent constructs a SQL query based on the schema and the user's request, then executes it here.

## Intended Agent Workflow

```
User asks a data question
        │
        ▼
  ┌─────────────┐
  │ get_connections │  →  "Which databases do I have?"
  └──────┬──────┘
         ▼
  ┌─────────────┐
  │ list_tables     │  →  "What tables exist in that database?"
  └──────┬──────┘
         ▼
  ┌──────────────────┐
  │ get_table_schema    │  →  "What columns does the relevant table have?"
  └──────┬───────────┘
         ▼
  ┌─────────────┐
  │ query_table     │  →  "Run this SELECT to answer the user's question"
  └─────────────┘
```

## Security Requirements

- Never expose database passwords in tool responses.
- Only allow SELECT statements in `query_table` — reject INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, TRUNCATE, and any other write/DDL operations.
- Parameterize queries where possible; sanitize inputs to prevent SQL injection.
- Limit result set size to prevent memory issues from unbounded queries.

## Error Handling

- Return clear, agent-friendly error messages when:
  - A connection name is not found in the config.
  - A database connection fails (wrong credentials, unreachable host).
  - A table name does not exist.
  - A query has a syntax error or is rejected for being non-SELECT.

## Project Structure

```
MCP Server/
├── config.json            # Database connection configuration
├── server.py              # Main MCP server entry point
├── db/
│   ├── __init__.py
│   ├── connection.py      # Connection factory — returns the right DB driver per type
│   ├── postgres.py        # PostgreSQL adapter
│   ├── mysql.py           # MySQL adapter
│   ├── sqlite_adapter.py  # SQLite adapter
│   └── mssql.py           # MSSQL adapter
├── tools/
│   ├── __init__.py
│   ├── get_connections.py
│   ├── list_tables.py
│   ├── get_table_schema.py
│   └── query_table.py
├── requirements.txt       # Python dependencies
└── README.md              # Setup and usage instructions
```

## Dependencies

- `mcp` — MCP Python SDK
- `psycopg2-binary` — PostgreSQL driver
- `mysql-connector-python` — MySQL driver
- `pyodbc` — MSSQL driver
- Standard library `sqlite3` — SQLite (no extra install)

## VS Code Integration

The server should be registered in VS Code's MCP settings (`.vscode/mcp.json` or user settings) as a stdio server:

```json
{
  "servers": {
    "database-query": {
      "command": "python",
      "args": ["server.py"],
      "cwd": "${workspaceFolder}/MCP Server"
    }
  }
}
```
