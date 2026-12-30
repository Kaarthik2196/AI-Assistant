"""
common/http_client.py
──────────────────────
ServiceClient — a thin wrapper around `requests` for inter-service calls.

Usage:
    from common.http_client import ServiceClient

    client = ServiceClient(base_url="http://localhost:8001")
    response = client.post("/api/signup/", json={"email": ..., "password": ...})
    data = response.json()

Features:
  • Automatically injects the X-Internal-Service-Key header.
  • Raises ServiceError on non-2xx HTTP responses.
  • Configurable timeout (default 30 s).
"""

import requests

from .service_auth import get_auth_headers


class ServiceError(Exception):
    """Raised when a downstream microservice returns a non-2xx status."""

    def __init__(self, status_code: int, detail: str) -> None:
        self.status_code = status_code
        self.detail = detail
        super().__init__(f"Service error {status_code}: {detail}")


class ServiceClient:
    """
    HTTP client for synchronous inter-service communication.

    Args:
        base_url: Root URL of the target service, e.g. "http://localhost:8001".
        timeout:  Request timeout in seconds (default 30).
    """

    def __init__(self, base_url: str, timeout: int = 30) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self._session = requests.Session()
        self._session.headers.update(get_auth_headers())

    # ── Public methods ────────────────────────────────────────────────────────

    def get(self, path: str, params: dict | None = None) -> requests.Response:
        return self._request("GET", path, params=params)

    def post(
        self,
        path: str,
        json: dict | None = None,
        data: dict | None = None,
        files=None,
    ) -> requests.Response:
        return self._request("POST", path, json=json, data=data, files=files)

    # ── Private ───────────────────────────────────────────────────────────────

    def _request(self, method: str, path: str, **kwargs) -> requests.Response:
        url = f"{self._base_url}/{path.lstrip('/')}"
        response = self._session.request(
            method, url, timeout=self._timeout, **kwargs
        )
        if not response.ok:
            try:
                detail = response.json().get("error", response.text)
            except Exception:
                detail = response.text
            raise ServiceError(response.status_code, detail)
        return response
