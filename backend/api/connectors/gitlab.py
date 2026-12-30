"""
api/connectors/gitlab.py
─────────────────────────
GitLab OAuth 2.0 connector (supports gitlab.com and self-hosted).

Setup:
  1. https://gitlab.com/-/profile/applications → Add new application
  2. Redirect URI: http://localhost:8000/api/connectors/oauth/callback/
  3. Scopes: read_api, read_user, read_repository
  4. Set GITLAB_CLIENT_ID, GITLAB_CLIENT_SECRET in backend/.env
     Optional: GITLAB_BASE_URL defaults to https://gitlab.com
"""

import requests
from .base import BaseConnector


class GitLabConnector(BaseConnector):

    _BASE = "https://gitlab.com"

    @property
    def OAUTH_AUTHORIZE_URL(self):
        return f"{self._env('GITLAB_BASE_URL', self._BASE)}/oauth/authorize"

    @property
    def OAUTH_TOKEN_URL(self):
        return f"{self._env('GITLAB_BASE_URL', self._BASE)}/oauth/token"

    def get_auth_url(self, connector_id: str, state: str, redirect_uri: str) -> str:
        return self._build_url(self.OAUTH_AUTHORIZE_URL, {
            "client_id":     self._env("GITLAB_CLIENT_ID"),
            "redirect_uri":  redirect_uri,
            "response_type": "code",
            "scope":         "read_api read_user read_repository",
            "state":         state,
        })

    def exchange_code(self, code: str, redirect_uri: str) -> dict:
        resp = requests.post(self.OAUTH_TOKEN_URL, data={
            "code":          code,
            "client_id":     self._env("GITLAB_CLIENT_ID"),
            "client_secret": self._env("GITLAB_CLIENT_SECRET"),
            "redirect_uri":  redirect_uri,
            "grant_type":    "authorization_code",
        }, timeout=10)
        data = resp.json()
        data.setdefault("expires_in", 7200)
        data.setdefault("refresh_token", data.get("refresh_token", ""))
        return data

    def refresh_access_token(self, refresh_token: str) -> dict:
        resp = requests.post(self.OAUTH_TOKEN_URL, data={
            "refresh_token": refresh_token,
            "client_id":     self._env("GITLAB_CLIENT_ID"),
            "client_secret": self._env("GITLAB_CLIENT_SECRET"),
            "grant_type":    "refresh_token",
        }, timeout=10)
        return resp.json()

    def get_context(self, connector_id: str, access_token: str) -> str:
        base = self._env("GITLAB_BASE_URL", self._BASE)
        headers = {"Authorization": f"Bearer {access_token}"}
        try:
            user_r = requests.get(f"{base}/api/v4/user", headers=headers, timeout=8)
            if user_r.status_code != 200:
                return "GitLab: Connected (profile unavailable)"
            user = user_r.json()

            projects_r = requests.get(
                f"{base}/api/v4/projects",
                headers=headers,
                params={"membership": True, "order_by": "last_activity_at", "per_page": 5},
                timeout=8,
            )
            projects = projects_r.json() if projects_r.status_code == 200 else []

            mrs_r = requests.get(
                f"{base}/api/v4/merge_requests",
                headers=headers,
                params={"scope": "assigned_to_me", "state": "opened", "per_page": 4},
                timeout=8,
            )
            mrs = mrs_r.json() if mrs_r.status_code == 200 else []

            lines = [f"GitLab – {user.get('username','?')} ({user.get('name','')})"]
            if isinstance(projects, list) and projects:
                p_lines = [f'  • {p["path_with_namespace"]}' for p in projects[:5]]
                lines.append("Recent projects:\n" + "\n".join(p_lines))
            if isinstance(mrs, list) and mrs:
                mr_lines = [f'  • [{m.get("references",{}).get("full","?")}] {m.get("title","")}' for m in mrs[:4]]
                lines.append("Open MRs assigned to you:\n" + "\n".join(mr_lines))
            return "\n".join(lines)
        except Exception as e:
            return f"GitLab: Connected (error: {e})"
