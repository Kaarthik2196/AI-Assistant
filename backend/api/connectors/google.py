"""
api/connectors/google.py
─────────────────────────
Google OAuth 2.0 connector covering Gmail, Google Drive, Google Calendar, and Google Docs.

All four services share the same Google OAuth app credentials (GOOGLE_CLIENT_ID /
GOOGLE_CLIENT_SECRET). Each connector_id requests its specific read-only scope.

Setup:
  1. Go to https://console.cloud.google.com/
  2. Create a project → Enable APIs: Gmail, Drive, Calendar, Docs
  3. OAuth Consent Screen → add scopes below
  4. Credentials → Create OAuth 2.0 Client ID (Web application)
  5. Add Authorized Redirect URI: http://localhost:8000/api/connectors/oauth/callback/
  6. Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET in backend/.env
"""

import requests
from .base import BaseConnector


class GoogleConnector(BaseConnector):
    """Handles all four Google workspace services."""

    OAUTH_AUTHORIZE_URL = "https://accounts.google.com/o/oauth2/v2/auth"
    OAUTH_TOKEN_URL = "https://oauth2.googleapis.com/token"

    # Per-connector read scopes
    _SCOPES = {
        "gmail": [
            "https://www.googleapis.com/auth/gmail.readonly",
            "https://www.googleapis.com/auth/userinfo.email",
        ],
        "google_drive": [
            "https://www.googleapis.com/auth/drive.readonly",
            "https://www.googleapis.com/auth/userinfo.email",
        ],
        "google_calendar": [
            "https://www.googleapis.com/auth/calendar.readonly",
            "https://www.googleapis.com/auth/userinfo.email",
        ],
        "google_docs": [
            "https://www.googleapis.com/auth/documents.readonly",
            "https://www.googleapis.com/auth/drive.readonly",
            "https://www.googleapis.com/auth/userinfo.email",
        ],
    }

    # ── OAuth ─────────────────────────────────────────────────────────────────

    def get_auth_url(self, connector_id: str, state: str, redirect_uri: str) -> str:
        scopes = self._SCOPES.get(connector_id, ["https://www.googleapis.com/auth/userinfo.email"])
        return self._build_url(self.OAUTH_AUTHORIZE_URL, {
            "client_id":     self._env("GOOGLE_CLIENT_ID"),
            "redirect_uri":  redirect_uri,
            "response_type": "code",
            "scope":         " ".join(scopes),
            "state":         state,
            "access_type":   "offline",
            "prompt":        "consent",
        })

    def exchange_code(self, code: str, redirect_uri: str) -> dict:
        resp = requests.post(self.OAUTH_TOKEN_URL, data={
            "code":          code,
            "client_id":     self._env("GOOGLE_CLIENT_ID"),
            "client_secret": self._env("GOOGLE_CLIENT_SECRET"),
            "redirect_uri":  redirect_uri,
            "grant_type":    "authorization_code",
        }, timeout=10)
        return resp.json()

    def refresh_access_token(self, refresh_token: str) -> dict:
        resp = requests.post(self.OAUTH_TOKEN_URL, data={
            "refresh_token": refresh_token,
            "client_id":     self._env("GOOGLE_CLIENT_ID"),
            "client_secret": self._env("GOOGLE_CLIENT_SECRET"),
            "grant_type":    "refresh_token",
        }, timeout=10)
        return resp.json()

    # ── Live context ──────────────────────────────────────────────────────────

    def get_context(self, connector_id: str, access_token: str) -> str:
        dispatchers = {
            "gmail":           self._gmail_context,
            "google_drive":    self._drive_context,
            "google_calendar": self._calendar_context,
            "google_docs":     self._docs_context,
        }
        fn = dispatchers.get(connector_id)
        return fn(access_token) if fn else ""

    def _gmail_context(self, token: str) -> str:
        headers = {"Authorization": f"Bearer {token}"}
        try:
            r = requests.get(
                "https://gmail.googleapis.com/gmail/v1/users/me/messages",
                headers=headers,
                params={"maxResults": 5, "labelIds": "INBOX"},
                timeout=8,
            )
            if r.status_code != 200:
                return "Gmail: Connected (inbox unavailable)"
            msgs = r.json().get("messages", [])
            lines = []
            for m in msgs[:5]:
                dr = requests.get(
                    f"https://gmail.googleapis.com/gmail/v1/users/me/messages/{m['id']}",
                    headers=headers,
                    params={"format": "metadata", "metadataHeaders": ["Subject", "From"]},
                    timeout=8,
                )
                if dr.status_code == 200:
                    hdrs = dr.json().get("payload", {}).get("headers", [])
                    subj = next((h["value"] for h in hdrs if h["name"] == "Subject"), "(no subject)")
                    frm  = next((h["value"] for h in hdrs if h["name"] == "From"), "Unknown")
                    snip = dr.json().get("snippet", "")[:120]
                    lines.append(f'  • "{subj}" from {frm} — {snip}')
            return "Gmail – recent inbox:\n" + ("\n".join(lines) if lines else "  (empty)")
        except Exception as e:
            return f"Gmail: Connected (error fetching inbox: {e})"

    def _drive_context(self, token: str) -> str:
        headers = {"Authorization": f"Bearer {token}"}
        try:
            r = requests.get(
                "https://www.googleapis.com/drive/v3/files",
                headers=headers,
                params={"pageSize": 6, "fields": "files(name,mimeType,modifiedTime)", "orderBy": "modifiedTime desc"},
                timeout=8,
            )
            if r.status_code != 200:
                return "Google Drive: Connected (files unavailable)"
            files = r.json().get("files", [])
            lines = [f'  • {f["name"]} ({f.get("mimeType","").split(".")[-1]})' for f in files]
            return "Google Drive – recent files:\n" + ("\n".join(lines) if lines else "  (no files)")
        except Exception as e:
            return f"Google Drive: Connected (error: {e})"

    def _calendar_context(self, token: str) -> str:
        from datetime import datetime, timezone
        headers = {"Authorization": f"Bearer {token}"}
        try:
            now = datetime.now(timezone.utc).isoformat()
            r = requests.get(
                "https://www.googleapis.com/calendar/v3/calendars/primary/events",
                headers=headers,
                params={"maxResults": 5, "singleEvents": True, "orderBy": "startTime", "timeMin": now},
                timeout=8,
            )
            if r.status_code != 200:
                return "Google Calendar: Connected (events unavailable)"
            events = r.json().get("items", [])
            lines = []
            for ev in events:
                start = ev.get("start", {}).get("dateTime") or ev.get("start", {}).get("date", "")
                lines.append(f'  • {ev.get("summary","(no title)")} — {start}')
            return "Google Calendar – upcoming events:\n" + ("\n".join(lines) if lines else "  (no upcoming events)")
        except Exception as e:
            return f"Google Calendar: Connected (error: {e})"

    def _docs_context(self, token: str) -> str:
        headers = {"Authorization": f"Bearer {token}"}
        try:
            r = requests.get(
                "https://www.googleapis.com/drive/v3/files",
                headers=headers,
                params={
                    "pageSize": 5,
                    "q": "mimeType='application/vnd.google-apps.document'",
                    "fields": "files(id,name,modifiedTime)",
                    "orderBy": "modifiedTime desc",
                },
                timeout=8,
            )
            if r.status_code != 200:
                return "Google Docs: Connected (docs unavailable)"
            docs = r.json().get("files", [])
            lines = [f'  • {d["name"]}' for d in docs]
            return "Google Docs – recent documents:\n" + ("\n".join(lines) if lines else "  (no documents)")
        except Exception as e:
            return f"Google Docs: Connected (error: {e})"
