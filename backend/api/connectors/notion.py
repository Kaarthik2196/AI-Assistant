"""
api/connectors/notion.py
─────────────────────────
Notion OAuth 2.0 connector.

Setup:
  1. Go to https://www.notion.so/my-integrations → New integration
  2. Select type: Public → set Redirect URI: http://localhost:8000/api/connectors/oauth/callback/
  3. Set NOTION_CLIENT_ID and NOTION_CLIENT_SECRET in backend/.env
"""

import requests
from base64 import b64encode
from .base import BaseConnector


class NotionConnector(BaseConnector):

    OAUTH_AUTHORIZE_URL = "https://api.notion.com/v1/oauth/authorize"
    OAUTH_TOKEN_URL = "https://api.notion.com/v1/oauth/token"

    # ── OAuth ─────────────────────────────────────────────────────────────────

    def get_auth_url(self, connector_id: str, state: str, redirect_uri: str) -> str:
        return self._build_url(self.OAUTH_AUTHORIZE_URL, {
            "client_id":     self._env("NOTION_CLIENT_ID"),
            "redirect_uri":  redirect_uri,
            "response_type": "code",
            "owner":         "user",
            "state":         state,
        })

    def exchange_code(self, code: str, redirect_uri: str) -> dict:
        client_id     = self._env("NOTION_CLIENT_ID")
        client_secret = self._env("NOTION_CLIENT_SECRET")
        credentials   = b64encode(f"{client_id}:{client_secret}".encode()).decode()
        resp = requests.post(
            self.OAUTH_TOKEN_URL,
            json={"grant_type": "authorization_code", "code": code, "redirect_uri": redirect_uri},
            headers={"Authorization": f"Basic {credentials}", "Content-Type": "application/json"},
            timeout=10,
        )
        data = resp.json()
        data.setdefault("expires_in", 315360000)
        data.setdefault("refresh_token", "")
        return data

    def refresh_access_token(self, refresh_token: str) -> dict:
        # Notion tokens don't expire
        return {"access_token": "", "expires_in": 315360000}

    # ── Live context ──────────────────────────────────────────────────────────

    def get_context(self, connector_id: str, access_token: str) -> str:
        headers = {
            "Authorization":  f"Bearer {access_token}",
            "Notion-Version": "2022-06-28",
            "Content-Type":   "application/json",
        }
        try:
            r = requests.post(
                "https://api.notion.com/v1/search",
                headers=headers,
                json={"sort": {"direction": "descending", "timestamp": "last_edited_time"}, "page_size": 6},
                timeout=8,
            )
            if r.status_code != 200:
                return "Notion: Connected (pages unavailable)"
            results = r.json().get("results", [])
            lines = []
            for page in results[:6]:
                title = ""
                props = page.get("properties", {})
                # Try common title property names
                for key in ("title", "Name", "Title"):
                    prop = props.get(key, {})
                    rich = prop.get("title", prop.get("rich_text", []))
                    if rich:
                        title = rich[0].get("plain_text", "")
                        break
                if not title:
                    title = "(Untitled)"
                obj_type = page.get("object", "page")
                lines.append(f"  • [{obj_type}] {title}")
            return "Notion – recently edited pages:\n" + ("\n".join(lines) if lines else "  (no pages)")
        except Exception as e:
            return f"Notion: Connected (error: {e})"
