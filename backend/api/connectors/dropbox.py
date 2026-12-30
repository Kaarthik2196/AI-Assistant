"""
api/connectors/dropbox.py
──────────────────────────
Dropbox OAuth 2.0 connector.

Setup:
  1. https://www.dropbox.com/developers/apps → Create app → Scoped access → Full Dropbox
  2. Permissions: files.metadata.read, account_info.read
  3. OAuth2 → Redirect URIs: http://localhost:8000/api/connectors/oauth/callback/
  4. Set DROPBOX_CLIENT_ID and DROPBOX_CLIENT_SECRET in backend/.env
"""

import requests
from .base import BaseConnector


class DropboxConnector(BaseConnector):

    OAUTH_AUTHORIZE_URL = "https://www.dropbox.com/oauth2/authorize"
    OAUTH_TOKEN_URL = "https://api.dropboxapi.com/oauth2/token"

    def get_auth_url(self, connector_id: str, state: str, redirect_uri: str) -> str:
        return self._build_url(self.OAUTH_AUTHORIZE_URL, {
            "client_id":     self._env("DROPBOX_CLIENT_ID"),
            "redirect_uri":  redirect_uri,
            "response_type": "code",
            "state":         state,
            "token_access_type": "offline",
        })

    def exchange_code(self, code: str, redirect_uri: str) -> dict:
        resp = requests.post(self.OAUTH_TOKEN_URL, data={
            "code":          code,
            "client_id":     self._env("DROPBOX_CLIENT_ID"),
            "client_secret": self._env("DROPBOX_CLIENT_SECRET"),
            "redirect_uri":  redirect_uri,
            "grant_type":    "authorization_code",
        }, timeout=10)
        data = resp.json()
        data.setdefault("expires_in", 14400)
        data.setdefault("refresh_token", data.get("refresh_token", ""))
        return data

    def refresh_access_token(self, refresh_token: str) -> dict:
        resp = requests.post(self.OAUTH_TOKEN_URL, data={
            "refresh_token": refresh_token,
            "client_id":     self._env("DROPBOX_CLIENT_ID"),
            "client_secret": self._env("DROPBOX_CLIENT_SECRET"),
            "grant_type":    "refresh_token",
        }, timeout=10)
        return resp.json()

    def get_context(self, connector_id: str, access_token: str) -> str:
        headers = {"Authorization": f"Bearer {access_token}", "Content-Type": "application/json"}
        try:
            # Account info
            acc_r = requests.post(
                "https://api.dropboxapi.com/2/users/get_current_account",
                headers=headers, data="null", timeout=8,
            )
            if acc_r.status_code != 200:
                return "Dropbox: Connected (account unavailable)"
            acc = acc_r.json()
            name = acc.get("name", {}).get("display_name", "?")
            email = acc.get("email", "")

            # Recent files
            files_r = requests.post(
                "https://api.dropboxapi.com/2/files/list_folder",
                headers=headers,
                json={"path": "", "recursive": False, "limit": 6},
                timeout=8,
            )
            entries = []
            if files_r.status_code == 200:
                entries = files_r.json().get("entries", [])

            lines = [f"Dropbox – {name} ({email})"]
            if entries:
                file_lines = [f'  • {e["name"]} ({e.get(".tag","")})' for e in entries[:6]]
                lines.append("Root folder contents:\n" + "\n".join(file_lines))
            return "\n".join(lines)
        except Exception as e:
            return f"Dropbox: Connected (error: {e})"
