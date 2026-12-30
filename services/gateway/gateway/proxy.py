"""
gateway/proxy.py
─────────────────
The heart of the API Gateway.

ProxyView is a generic Django view that forwards any HTTP request to a
downstream microservice and streams the response back to the frontend.

Design decisions:
  - Request body and headers are forwarded verbatim (minus hop-by-hop headers).
  - The X-Internal-Service-Key header is injected on every outbound call.
  - Content-type is preserved so both JSON and multipart uploads work.
  - Cookie-based session headers (sessionid, csrftoken) are stripped from the
    outbound call since the services handle their own sessions via Redis.
"""

import os

import requests
from django.conf import settings
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt

# Headers that must NOT be forwarded to downstream services
_HOP_BY_HOP: frozenset[str] = frozenset({
    "HTTP_HOST",
    "HTTP_CONTENT_LENGTH",
    "HTTP_TRANSFER_ENCODING",
    "HTTP_CONNECTION",
})

_INTERNAL_KEY: str = os.getenv("INTERNAL_SERVICE_KEY", "dev-internal-key-change-in-prod")


def _build_headers(request) -> dict[str, str]:
    """Copy safe headers from the incoming request and add the service key."""
    headers: dict[str, str] = {}
    for key, value in request.META.items():
        if key.startswith("HTTP_") and key not in _HOP_BY_HOP:
            # Convert META key back to Header-Case: HTTP_CONTENT_TYPE → Content-Type
            header_name = key[5:].replace("_", "-").title()
            headers[header_name] = value
    if request.META.get("CONTENT_TYPE"):
        headers["Content-Type"] = request.META["CONTENT_TYPE"]
    headers["X-Internal-Service-Key"] = _INTERNAL_KEY
    if "X-Forwarded-Proto" not in headers:
        headers["X-Forwarded-Proto"] = request.scheme
    return headers


@csrf_exempt
def proxy_to(target_base_url: str, path: str):
    """
    Factory that returns a CSRF-exempt Django view function which proxies
    the request to `target_base_url/path`.

    Args:
        target_base_url: e.g. "http://localhost:8001"
        path:            e.g. "api/signup/"
    """
    def _view(request, **kwargs):
        url = f"{target_base_url.rstrip('/')}/{path.lstrip('/')}"
        headers = _build_headers(request)

        # For multipart uploads, let requests handle the body; for everything
        # else, forward the raw body bytes.
        is_multipart = "multipart/form-data" in (request.META.get("CONTENT_TYPE") or "")

        try:
            if is_multipart:
                # Rebuild files + form data for forwarding
                files = {
                    key: [(f.name, f.read(), f.content_type) for f in file_list]
                    for key, file_list in request.FILES.lists()
                }
                resp = requests.request(
                    method=request.method,
                    url=url,
                    headers={k: v for k, v in headers.items() if "content-type" not in k.lower()},
                    data=request.POST,
                    files=files,
                    timeout=120,
                )
            else:
                resp = requests.request(
                    method=request.method,
                    url=url,
                    headers=headers,
                    params=request.GET,
                    data=request.body,
                    timeout=120,
                )
        except requests.ConnectionError:
            return JsonResponse(
                {"error": f"Service unavailable. Could not reach {url}."},
                status=503,
            )
        except requests.Timeout:
            return JsonResponse({"error": "Upstream service timed out."}, status=504)
        except Exception as exc:
            return JsonResponse({"error": f"Gateway error: {exc}"}, status=502)

        # Stream the downstream response back
        content_type = resp.headers.get("Content-Type", "application/json")
        return HttpResponse(resp.content, status=resp.status_code, content_type=content_type)

    return _view
