"""Tool: list_tables — Lists all user tables in a given database connection."""

import json
import os

from db.connection import get_adapter

CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "config.json")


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


def list_tables(connection_name: str) -> list[str]:
    """Return all user table names for the specified connection."""
    cfg = _load_connection_config(connection_name)
    adapter = get_adapter(cfg)
    return adapter.list_tables()
