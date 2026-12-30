"""
api/connectors/jira.py
───────────────────────
Atlassian (Jira + Confluence) OAuth 2.0 connector (3LO / Authorization Code flow).

Setup:
  1. https://developer.atlassian.com/console/myapps/ → Create app → OAuth 2.0
  2. Permissions → Jira API: read:jira-work, read:jira-user
  3. Authorization → Callback URL: http://localhost:8000/api/connectors/oauth/callback/
  4. Set ATLASSIAN_CLIENT_ID and ATLASSIAN_CLIENT_SECRET in backend/.env
"""

import requests
from .base import BaseConnector


class JiraConnector(BaseConnector):

    OAUTH_AUTHORIZE_URL = "https://auth.atlassian.com/authorize"
    OAUTH_TOKEN_URL = "https://auth.atlassian.com/oauth/token"

    def get_auth_url(self, connector_id: str, state: str, redirect_uri: str) -> str:
        return self._build_url(self.OAUTH_AUTHORIZE_URL, {
            "audience":      "api.atlassian.com",
            "client_id":     self._env("ATLASSIAN_CLIENT_ID"),
            "redirect_uri":  redirect_uri,
            "response_type": "code",
            "scope":         "read:jira-work read:jira-user offline_access",
            "state":         state,
            "prompt":        "consent",
        })

    def exchange_code(self, code: str, redirect_uri: str) -> dict:
        resp = requests.post(self.OAUTH_TOKEN_URL, json={
            "grant_type":    "authorization_code",
            "client_id":     self._env("ATLASSIAN_CLIENT_ID"),
            "client_secret": self._env("ATLASSIAN_CLIENT_SECRET"),
            "code":          code,
            "redirect_uri":  redirect_uri,
        }, timeout=10)
        data = resp.json()
        data.setdefault("expires_in", 3600)
        data.setdefault("refresh_token", data.get("refresh_token", ""))
        return data

    def refresh_access_token(self, refresh_token: str) -> dict:
        resp = requests.post(self.OAUTH_TOKEN_URL, json={
            "grant_type":    "refresh_token",
            "client_id":     self._env("ATLASSIAN_CLIENT_ID"),
            "client_secret": self._env("ATLASSIAN_CLIENT_SECRET"),
            "refresh_token": refresh_token,
        }, timeout=10)
        return resp.json()

    def get_context(self, connector_id: str, access_token: str) -> str:
        headers = {"Authorization": f"Bearer {access_token}", "Accept": "application/json"}
        try:
            # Get accessible resources (Jira sites)
            res_r = requests.get(
                "https://api.atlassian.com/oauth/token/accessible-resources",
                headers=headers, timeout=8,
            )
            if res_r.status_code != 200:
                return "Jira: Connected (sites unavailable)"
            sites = res_r.json()
            if not sites:
                return "Jira: Connected (no accessible sites)"

            site = sites[0]
            cloud_id = site["id"]
            site_name = site["name"]

            # Issues assigned to me
            issues_r = requests.get(
                f"https://api.atlassian.com/ex/jira/{cloud_id}/rest/api/3/search",
                headers=headers,
                params={
                    "jql": "assignee = currentUser() AND statusCategory != Done ORDER BY updated DESC",
                    "maxResults": 5,
                    "fields": "summary,status,priority",
                },
                timeout=8,
            )
            if issues_r.status_code != 200:
                return f"Jira ({site_name}): Connected (issues unavailable)"
            issues = issues_r.json().get("issues", [])
            lines = [f"Jira ({site_name}) – open issues assigned to you:"]
            for iss in issues[:5]:
                f = iss.get("fields", {})
                lines.append(f'  • [{iss["key"]}] {f.get("summary","")} ({f.get("status",{}).get("name","")})')
            return "\n".join(lines)
        except Exception as e:
            return f"Jira: Connected (error: {e})"
