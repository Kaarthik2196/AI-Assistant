"""
api/connectors/__init__.py
─────────────────────────
MCP Connector implementations package.
Each module exposes a concrete connector class that handles OAuth and live API reads.
"""
from .registry import get_connector, CONNECTOR_REGISTRY  # noqa: F401
