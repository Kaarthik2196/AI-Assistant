"""
api/connectors/slack.py
────────────────────────
Slack OAuth 2.0 connector.

Setup:
  1. Go to https://api.slack.com/apps → Create New App → From scratch
  2. OAuth & Permissions → Redirect URLs: http://localhost:8000/api/connectors/oauth/callback/
  3. Scopes (Bot Token Scopes): channels:read, channels:history, users:read
  4. Install App → copy Client ID and Client Secret to backend/.env
"""

import requests
from .base import BaseConnector


class SlackConnector(BaseConnector):

    OAUTH_AUTHORIZE_URL = "https://slack.com/oauth/v2/authorize"
    OAUTH_TOKEN_URL = "https://slack.com/api/oauth.v2.access"

    # ── OAuth ─────────────────────────────────────────────────────────────────

    def get_auth_url(self, connector_id: str, state: str, redirect_uri: str) -> str:
        return self._build_url(self.OAUTH_AUTHORIZE_URL, {
            "client_id":    self._env("SLACK_CLIENT_ID"),
            "redirect_uri": redirect_uri,
            "scope":        "channels:read,channels:history,users:read,team:read",
            "state":        state,
        })

    def exchange_code(self, code: str, redirect_uri: str) -> dict:
        resp = requests.post(self.OAUTH_TOKEN_URL, data={
            "code":          code,
            "client_id":     self._env("SLACK_CLIENT_ID"),
            "client_secret": self._env("SLACK_CLIENT_SECRET"),
            "redirect_uri":  redirect_uri,
        }, timeout=10)
        data = resp.json()
        # Slack wraps the bot token inside authed_user or access_token
        token = data.get("access_token") or data.get("authed_user", {}).get("access_token", "")
        return {
            "access_token":  token,
            "refresh_token": "",
            "expires_in":    315360000,
            "raw":           data,
        }

    def refresh_access_token(self, refresh_token: str) -> dict:
        # Slack tokens don't expire
        return {"access_token": "", "expires_in": 315360000}

    # ── Live context ──────────────────────────────────────────────────────────

    def get_context(self, connector_id: str, access_token: str) -> str:
        headers = {"Authorization": f"Bearer {access_token}", "Content-Type": "application/json"}
        try:
            # Workspace info
            team_r = requests.get("https://slack.com/api/team.info", headers=headers, timeout=8)
            team_name = team_r.json().get("team", {}).get("name", "?") if team_r.status_code == 200 else "?"

            # Public channels
            ch_r = requests.get(
                "https://slack.com/api/conversations.list",
                headers=headers,
                params={"limit": 5, "exclude_archived": True},
                timeout=8,
            )
            channels = ch_r.json().get("channels", []) if ch_r.status_code == 200 else []

            lines = [f"Slack workspace: {team_name}"]
            if channels:
                ch_lines = [f'  • #{c["name"]} ({c.get("num_members",0)} members)' for c in channels[:5]]
                lines.append("Channels:\n" + "\n".join(ch_lines))

                # Fetch recent messages from first channel
                first_ch = channels[0]["id"]
                hist_r = requests.get(
                    "https://slack.com/api/conversations.history",
                    headers=headers,
                    params={"channel": first_ch, "limit": 3},
                    timeout=8,
                )
                msgs = hist_r.json().get("messages", []) if hist_r.status_code == 200 else []
                if msgs:
                    msg_lines = [f'  • {m.get("text","")[:120]}' for m in msgs[:3]]
                    lines.append(f'Recent messages in #{channels[0]["name"]}:\n' + "\n".join(msg_lines))

            return "\n".join(lines)
        except Exception as e:
            return f"Slack: Connected (error: {e})"
