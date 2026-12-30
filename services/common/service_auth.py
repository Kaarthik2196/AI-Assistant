"""
common/service_auth.py
───────────────────────
Internal service-to-service authentication.

Every request that travels between microservices (e.g., gateway → auth-service)
must carry the X-Internal-Service-Key header.  Each service validates it using
validate_internal_key() before processing the request.

Usage in a view:
    from common.service_auth import validate_internal_key

    if not validate_internal_key(request):
        return JsonResponse({"error": "Forbidden"}, status=403)

Usage when making outbound calls (via ServiceClient):
    The ServiceClient in http_client.py injects the key automatically.
"""

import os

from django.http import JsonResponse

# The shared secret.  All services must have the same value in their .env.
INTERNAL_SERVICE_KEY: str = os.getenv("INTERNAL_SERVICE_KEY", "dev-internal-key-change-in-prod")


def validate_internal_key(request) -> bool:
    """
    Return True if the request carries the correct internal service key.
    Used by each microservice to reject requests that didn't come through
    the gateway (or a trusted peer service).

    NOTE: In production replace this with mTLS or a signed JWT.
    """
    provided = request.META.get("HTTP_X_INTERNAL_SERVICE_KEY", "")
    return provided == INTERNAL_SERVICE_KEY


def get_auth_headers() -> dict:
    """Return the headers dict to inject into outbound inter-service requests."""
    return {"X-Internal-Service-Key": INTERNAL_SERVICE_KEY}
