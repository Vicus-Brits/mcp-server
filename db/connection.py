"""Database connection factory — returns the right adapter per database type."""

# SQLite is always available (stdlib)
from db.sqlite_adapter import SQLiteAdapter

_ADAPTERS: dict[str, type] = {
    "sqlite": SQLiteAdapter,
}

# Optional drivers — only register adapters whose drivers are installed
try:
    from db.postgres import PostgresAdapter
    _ADAPTERS["postgres"] = PostgresAdapter
except ImportError:
    pass

try:
    from db.mysql import MySQLAdapter
    _ADAPTERS["mysql"] = MySQLAdapter
except ImportError:
    pass

try:
    from db.mssql import MSSQLAdapter
    _ADAPTERS["mssql"] = MSSQLAdapter
except ImportError:
    pass


def get_adapter(connection_config: dict):
    """Return an instantiated adapter for the given connection config."""
    db_type = connection_config.get("type", "").lower()
    adapter_cls = _ADAPTERS.get(db_type)
    if adapter_cls is None:
        raise ValueError(f"Unsupported database type: '{db_type}'. Supported: {list(_ADAPTERS.keys())}")
    return adapter_cls(connection_config)
