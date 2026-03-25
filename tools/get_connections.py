"""Tool: get_connections — Returns configured database connections (without passwords)."""

import json
import os

CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "config.json")


def get_connections() -> list[dict]:
    """Read config.json and return connection list with name and type only."""
    if not os.path.exists(CONFIG_PATH):
        raise FileNotFoundError("config.json not found. Please create it with your database connections.")

    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        config = json.load(f)

    connections = config.get("connections", [])
    return [
        {"name": c["name"], "type": c["type"]}
        for c in connections
    ]
