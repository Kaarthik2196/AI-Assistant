"""
api/connectors/base.py
──────────────────────
Abstract base class for all MCP connector implementations.

Each concrete connector must implement:
  • OAUTH_AUTHORIZE_URL  – provider's OAuth consent page
  • OAUTH_TOKEN_URL      – provider's token exchange endpoint
  • get_auth_url()       – build the full redirect URL
  • exchange_code()      – code → access_token + refresh_token
  • refresh_access_token() – refresh_token → new access_token
  • get_context()        – fetch live data and return a summary string for the AI
"""

import os
from abc import ABC, abstractmethod
from urllib.parse import urlencode


class BaseConnector(ABC):
    """Abstract interface every MCP connector must satisfy."""

    OAUTH_AUTHORIZE_URL: str = ""
    OAUTH_TOKEN_URL: str = ""

    # ── OAuth helpers ─────────────────────────────────────────────────────────

    @abstractmethod
    def get_auth_url(self, connector_id: str, state: str, redirect_uri: str) -> str:
        """Return the full OAuth consent URL to redirect the user to."""
        ...

    @abstractmethod
    def exchange_code(self, code: str, redirect_uri: str) -> dict:
        """
        Exchange an authorization code for tokens.
        Returns dict with at least: access_token, refresh_token, expires_in.
        """
        ...

    @abstractmethod
    def refresh_access_token(self, refresh_token: str) -> dict:
        """
        Use refresh_token to get a new access_token.
        Returns dict with at least: access_token, expires_in.
        """
        ...

    # ── Context for AI ────────────────────────────────────────────────────────

    @abstractmethod
    def get_context(self, connector_id: str, access_token: str) -> str:
        """
        Fetch live data from the provider and return a concise summary string
        to be injected into the AI system prompt.
        """
        ...

    # ── Shared helper ─────────────────────────────────────────────────────────

    @staticmethod
    def _build_url(base: str, params: dict) -> str:
        return base + "?" + urlencode(params)

    @staticmethod
    def _env(key: str, default: str = "") -> str:
        return os.environ.get(key, default)
