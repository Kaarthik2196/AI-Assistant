"""
api/connectors/github.py
─────────────────────────
GitHub OAuth 2.0 connector.

Setup:
  1. Go to https://github.com/settings/developers → OAuth Apps → New OAuth App
  2. Set Homepage URL: http://localhost:5173
  3. Set Authorization callback URL: http://localhost:8000/api/connectors/oauth/callback/
  4. Set GITHUB_CLIENT_ID and GITHUB_CLIENT_SECRET in backend/.env
"""

import requests
from .base import BaseConnector


class GitHubConnector(BaseConnector):

    OAUTH_AUTHORIZE_URL = "https://github.com/login/oauth/authorize"
    OAUTH_TOKEN_URL = "https://github.com/login/oauth/access_token"

    # ── OAuth ─────────────────────────────────────────────────────────────────

    def get_auth_url(self, connector_id: str, state: str, redirect_uri: str) -> str:
        return self._build_url(self.OAUTH_AUTHORIZE_URL, {
            "client_id":    self._env("GITHUB_CLIENT_ID"),
            "redirect_uri": redirect_uri,
            "scope":        "repo read:user read:org",
            "state":        state,
        })

    def exchange_code(self, code: str, redirect_uri: str) -> dict:
        resp = requests.post(self.OAUTH_TOKEN_URL, data={
            "code":          code,
            "client_id":     self._env("GITHUB_CLIENT_ID"),
            "client_secret": self._env("GITHUB_CLIENT_SECRET"),
            "redirect_uri":  redirect_uri,
        }, headers={"Accept": "application/json"}, timeout=10)
        data = resp.json()
        # GitHub uses 'token' key instead of 'access_token'
        if "token" in data and "access_token" not in data:
            data["access_token"] = data["token"]
        # GitHub tokens don't expire by default
        data.setdefault("expires_in", 315360000)  # ~10 years
        data.setdefault("refresh_token", "")
        return data

    def refresh_access_token(self, refresh_token: str) -> dict:
        # GitHub personal tokens do not expire; return empty to indicate no refresh needed
        return {"access_token": "", "expires_in": 315360000}

    # ── Live context ──────────────────────────────────────────────────────────

    def get_context(self, connector_id: str, access_token: str) -> str:
        headers = {"Authorization": f"Bearer {access_token}", "Accept": "application/vnd.github+json"}
        try:
            user_r = requests.get("https://api.github.com/user", headers=headers, timeout=8)
            if user_r.status_code != 200:
                return "GitHub: Connected (profile unavailable)"
            user = user_r.json()

            repos_r = requests.get(
                "https://api.github.com/user/repos",
                headers=headers,
                params={"sort": "updated", "per_page": 5},
                timeout=8,
            )
            repos = repos_r.json() if repos_r.status_code == 200 else []

            issues_r = requests.get(
                "https://api.github.com/issues",
                headers=headers,
                params={"filter": "assigned", "state": "open", "per_page": 4},
                timeout=8,
            )
            issues = issues_r.json() if issues_r.status_code == 200 else []

            repo_lines  = [f'  • {r["full_name"]} (⭐{r["stargazers_count"]}, {r.get("language","")})' for r in repos[:5]]
            issue_lines = [f'  • [{i["repository"]["full_name"]}] {i["title"]}' for i in issues[:4] if isinstance(i, dict) and "repository" in i]

            parts = [f"GitHub – {user.get('login','?')} ({user.get('public_repos',0)} public repos)"]
            if repo_lines:
                parts.append("Recent repos:\n" + "\n".join(repo_lines))
            if issue_lines:
                parts.append("Open issues assigned to you:\n" + "\n".join(issue_lines))
            return "\n".join(parts)
        except Exception as e:
            return f"GitHub: Connected (error: {e})"
