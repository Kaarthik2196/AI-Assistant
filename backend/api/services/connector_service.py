"""
api/services/connector_service.py
──────────────────────────────────
Service layer for UserConnector management and AI context building.

Responsibilities:
  - connect / disconnect a connector for a user (DB persistence)
  - get the list of active connectors for a user
  - refresh expired tokens automatically before API calls
  - build the MCP context block injected into every AI chat request
"""

import logging
from django.contrib.auth.models import User
from api.models import UserConnector
from api.connectors.registry import get_connector

logger = logging.getLogger(__name__)


class ConnectorService:
    """Facade for all connector-related database and API operations."""

    # ── Connect / Disconnect ──────────────────────────────────────────────────

    def connect(
        self,
        user: User,
        connector_id: str,
        connector_name: str,
        access_token: str,
        refresh_token: str = "",
        expires_in: int = 3600,
        scopes: str = "",
    ) -> UserConnector:
        """
        Upsert a UserConnector row in CONNECTED status with the given tokens.
        Returns the saved UserConnector instance.
        """
        obj, _ = UserConnector.objects.get_or_create(
            user=user,
            connector_id=connector_id,
            defaults={"connector_name": connector_name},
        )
        obj.connector_name = connector_name
        obj.status = UserConnector.Status.CONNECTED
        obj.set_tokens(access_token, refresh_token, expires_in, scopes)
        obj.save()
        return obj

    def disconnect(self, user: User, connector_id: str) -> bool:
        """
        Mark a connector as DISCONNECTED and clear stored tokens.
        Returns True if a row was updated, False if it didn't exist.
        """
        updated = UserConnector.objects.filter(
            user=user, connector_id=connector_id
        ).update(
            status=UserConnector.Status.DISCONNECTED,
            access_token="",
            refresh_token="",
            token_expires_at=None,
        )
        return updated > 0

    # ── Query ─────────────────────────────────────────────────────────────────

    def get_active(self, user: User) -> list[UserConnector]:
        """Return all CONNECTED UserConnector rows for the user."""
        return list(
            UserConnector.objects.filter(user=user, status=UserConnector.Status.CONNECTED)
        )

    def get_connected_ids(self, user: User) -> list[str]:
        """Return just the connector_id strings that are connected."""
        return list(
            UserConnector.objects.filter(user=user, status=UserConnector.Status.CONNECTED)
            .values_list("connector_id", flat=True)
        )

    # ── Token refresh ─────────────────────────────────────────────────────────

    def ensure_fresh_token(self, uc: UserConnector) -> str:
        """
        Return a valid access token for the given UserConnector row,
        refreshing via the provider's token endpoint if it has expired.
        """
        if not uc.is_token_expired():
            return uc.get_access_token()

        refresh_token = uc.get_refresh_token()
        if not refresh_token:
            logger.warning("Connector %s for user %s has no refresh token", uc.connector_id, uc.user)
            return uc.get_access_token()  # Return potentially expired; context fetch will fail gracefully

        connector = get_connector(uc.connector_id)
        if not connector:
            return uc.get_access_token()

        try:
            data = connector.refresh_access_token(refresh_token)
            new_token = data.get("access_token", "")
            if new_token:
                uc.set_tokens(
                    new_token,
                    data.get("refresh_token") or refresh_token,
                    data.get("expires_in", 3600),
                    uc.scopes,
                )
                uc.save()
                return new_token
        except Exception as exc:
            logger.warning("Token refresh failed for %s: %s", uc.connector_id, exc)

        return uc.get_access_token()

    # ── AI context builder ────────────────────────────────────────────────────

    def build_context_block(self, user: User) -> str:
        """
        Fetch live data from all connected services and return a formatted
        context string to prepend to the AI system prompt.

        Returns an empty string if the user has no active connectors.
        """
        active = self.get_active(user)
        if not active:
            return ""

        sections = ["=== MCP Connectors Active for this user ==="]
        for uc in active:
            connector = get_connector(uc.connector_id)
            if not connector:
                sections.append(f"• {uc.connector_name}: Connected (integration coming soon)")
                continue
            try:
                token = self.ensure_fresh_token(uc)
                ctx = connector.get_context(uc.connector_id, token)
                if ctx:
                    sections.append(f"• {ctx}")
            except Exception as exc:
                logger.warning("Context fetch failed for %s: %s", uc.connector_id, exc)
                sections.append(f"• {uc.connector_name}: Connected (data temporarily unavailable)")

        sections.append(
            "\nYou have access to the above live data. Reference it naturally when answering the user. "
            "Do not make up data — only reference what is shown above."
        )
        return "\n".join(sections)
