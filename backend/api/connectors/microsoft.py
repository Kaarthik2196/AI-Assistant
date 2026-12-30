"""
api/connectors/microsoft.py
────────────────────────────
Microsoft OAuth 2.0 connector covering Microsoft 365 (Outlook, OneDrive, Word, Excel).

Setup:
  1. Go to https://portal.azure.com/ → Azure Active Directory → App registrations → New registration
  2. Set Redirect URI: http://localhost:8000/api/connectors/oauth/callback/
  3. API permissions: Mail.Read, Files.Read, Calendars.Read, User.Read
  4. Certificates & secrets → New client secret
  5. Set MICROSOFT_CLIENT_ID, MICROSOFT_CLIENT_SECRET, MICROSOFT_TENANT_ID in backend/.env
     (MICROSOFT_TENANT_ID = 'common' for multi-tenant)
"""

import requests
from .base import BaseConnector


class MicrosoftConnector(BaseConnector):

    OAUTH_AUTHORIZE_URL = "https://login.microsoftonline.com/{tenant}/oauth2/v2.0/authorize"
    OAUTH_TOKEN_URL = "https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token"

    _SCOPES = {
        "microsoft_365": [
            "https://graph.microsoft.com/Mail.Read",
            "https://graph.microsoft.com/Files.Read",
            "https://graph.microsoft.com/Calendars.Read",
            "https://graph.microsoft.com/User.Read",
            "offline_access",
        ],
    }

    def _tenant(self) -> str:
        return self._env("MICROSOFT_TENANT_ID", "common")

    # ── OAuth ─────────────────────────────────────────────────────────────────

    def get_auth_url(self, connector_id: str, state: str, redirect_uri: str) -> str:
        scopes = self._SCOPES.get(connector_id, self._SCOPES["microsoft_365"])
        return self._build_url(self.OAUTH_AUTHORIZE_URL.format(tenant=self._tenant()), {
            "client_id":     self._env("MICROSOFT_CLIENT_ID"),
            "redirect_uri":  redirect_uri,
            "response_type": "code",
            "scope":         " ".join(scopes),
            "state":         state,
            "response_mode": "query",
        })

    def exchange_code(self, code: str, redirect_uri: str) -> dict:
        scopes = self._SCOPES["microsoft_365"]
        resp = requests.post(
            self.OAUTH_TOKEN_URL.format(tenant=self._tenant()),
            data={
                "code":          code,
                "client_id":     self._env("MICROSOFT_CLIENT_ID"),
                "client_secret": self._env("MICROSOFT_CLIENT_SECRET"),
                "redirect_uri":  redirect_uri,
                "grant_type":    "authorization_code",
                "scope":         " ".join(scopes),
            },
            timeout=10,
        )
        return resp.json()

    def refresh_access_token(self, refresh_token: str) -> dict:
        resp = requests.post(
            self.OAUTH_TOKEN_URL.format(tenant=self._tenant()),
            data={
                "refresh_token": refresh_token,
                "client_id":     self._env("MICROSOFT_CLIENT_ID"),
                "client_secret": self._env("MICROSOFT_CLIENT_SECRET"),
                "grant_type":    "refresh_token",
            },
            timeout=10,
        )
        return resp.json()

    # ── Live context ──────────────────────────────────────────────────────────

    def get_context(self, connector_id: str, access_token: str) -> str:
        headers = {"Authorization": f"Bearer {access_token}"}
        parts = []
        try:
            # User profile
            me_r = requests.get("https://graph.microsoft.com/v1.0/me", headers=headers, timeout=8)
            if me_r.status_code == 200:
                me = me_r.json()
                parts.append(f"Microsoft 365 – {me.get('displayName','?')} ({me.get('mail','')})")

            # Unread emails
            mail_r = requests.get(
                "https://graph.microsoft.com/v1.0/me/messages",
                headers=headers,
                params={"$top": 4, "$select": "subject,from,receivedDateTime", "$filter": "isRead eq false", "$orderby": "receivedDateTime desc"},
                timeout=8,
            )
            if mail_r.status_code == 200:
                mails = mail_r.json().get("value", [])
                if mails:
                    mail_lines = [f'  • "{m["subject"]}" from {m["from"]["emailAddress"]["address"]}' for m in mails[:4]]
                    parts.append("Outlook – unread emails:\n" + "\n".join(mail_lines))

            # Recent OneDrive files
            files_r = requests.get(
                "https://graph.microsoft.com/v1.0/me/drive/recent",
                headers=headers,
                params={"$top": 4},
                timeout=8,
            )
            if files_r.status_code == 200:
                files = files_r.json().get("value", [])
                if files:
                    file_lines = [f'  • {f["name"]}' for f in files[:4]]
                    parts.append("OneDrive – recent files:\n" + "\n".join(file_lines))

            return "\n".join(parts) if parts else "Microsoft 365: Connected"
        except Exception as e:
            return f"Microsoft 365: Connected (error: {e})"
