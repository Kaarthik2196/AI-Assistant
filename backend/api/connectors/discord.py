"""
api/connectors/discord.py
──────────────────────────
Discord OAuth 2.0 connector.

Setup:
  1. Go to https://discord.com/developers/applications → New Application
  2. OAuth2 → Redirects: add http://localhost:8000/api/connectors/oauth/callback/
  3. Copy Client ID and Client Secret to backend/.env as DISCORD_CLIENT_ID / DISCORD_CLIENT_SECRET
"""

import requests
from .base import BaseConnector


class DiscordConnector(BaseConnector):

    OAUTH_AUTHORIZE_URL = "https://discord.com/oauth2/authorize"
    OAUTH_TOKEN_URL = "https://discord.com/api/oauth2/token"

    # ── OAuth ─────────────────────────────────────────────────────────────────

    def get_auth_url(self, connector_id: str, state: str, redirect_uri: str) -> str:
        return self._build_url(self.OAUTH_AUTHORIZE_URL, {
            "client_id":     self._env("DISCORD_CLIENT_ID"),
            "redirect_uri":  redirect_uri,
            "response_type": "code",
            "scope":         "identify guilds guilds.members.read",
            "state":         state,
        })

    def exchange_code(self, code: str, redirect_uri: str) -> dict:
        resp = requests.post(self.OAUTH_TOKEN_URL, data={
            "code":          code,
            "client_id":     self._env("DISCORD_CLIENT_ID"),
            "client_secret": self._env("DISCORD_CLIENT_SECRET"),
            "redirect_uri":  redirect_uri,
            "grant_type":    "authorization_code",
        }, headers={"Content-Type": "application/x-www-form-urlencoded"}, timeout=10)
        data = resp.json()
        data.setdefault("expires_in", 604800)  # Discord tokens expire in 7 days
        data.setdefault("refresh_token", data.get("refresh_token", ""))
        return data

    def refresh_access_token(self, refresh_token: str) -> dict:
        resp = requests.post(self.OAUTH_TOKEN_URL, data={
            "refresh_token": refresh_token,
            "client_id":     self._env("DISCORD_CLIENT_ID"),
            "client_secret": self._env("DISCORD_CLIENT_SECRET"),
            "grant_type":    "refresh_token",
        }, headers={"Content-Type": "application/x-www-form-urlencoded"}, timeout=10)
        return resp.json()

    # ── Live context ──────────────────────────────────────────────────────────

    def get_context(self, connector_id: str, access_token: str) -> str:
        headers = {"Authorization": f"Bearer {access_token}"}
        try:
            user_r = requests.get("https://discord.com/api/users/@me", headers=headers, timeout=8)
            if user_r.status_code != 200:
                return "Discord: Connected (profile unavailable)"
            user = user_r.json()
            username = user.get("username", "?")

            guilds_r = requests.get("https://discord.com/api/users/@me/guilds", headers=headers, timeout=8)
            guilds = guilds_r.json() if guilds_r.status_code == 200 else []

            lines = [f"Discord – {username}#{user.get('discriminator','0')}"]
            if isinstance(guilds, list) and guilds:
                guild_lines = [f'  • {g["name"]}' for g in guilds[:6]]
                lines.append("Member of servers:\n" + "\n".join(guild_lines))
            return "\n".join(lines)
        except Exception as e:
            return f"Discord: Connected (error: {e})"
