"""Tool: get_table_schema — Returns column definitions for a specific table."""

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


def get_table_schema(connection_name: str, table_name: str) -> list[dict]:
    """Return column schema (name, data_type, nullable, primary_key) for the given table."""
    cfg = _load_connection_config(connection_name)
    adapter = get_adapter(cfg)
    return adapter.get_table_schema(table_name)
