"""
views/base.py
──────────────
GoF Pattern: Template Method
──────────────
BaseView defines the *template method* dispatch() which handles the invariant
steps of every API request:
  1. Guard the HTTP method.
  2. Parse the request body (JSON or multipart).
  3. Delegate to process() — the hook that subclasses override.
  4. Wrap all uncaught exceptions uniformly.

Subclasses only override:
  • allowed_method  (class attribute, default 'POST')
  • process()       (the business logic hook)

as_csrf_exempt_view() converts any BaseView subclass to a Django-compatible
CSRF-exempt callable, creating a fresh instance per request (thread-safe).
"""

import json
from functools import wraps

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt


class BaseView:
    """
    Template Method base for all API views.

    Invariant steps (in dispatch):
        method guard → body parse → process() → error handling

    Variable step (override in subclass):
        process(request, data, files) → JsonResponse
    """

    allowed_method: str = "POST"

    # ── Template method ───────────────────────────────────────────────────────

    def dispatch(self, request, *args, **kwargs) -> JsonResponse:
        if request.method != self.allowed_method:
            return JsonResponse({"error": "Method not allowed"}, status=405)
        try:
            data, files = self._parse_request(request)
            return self.process(request, data, files)
        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON data"}, status=400)
        except Exception as exc:
            print(f"Unhandled error in {self.__class__.__name__}: {exc}")
            return JsonResponse({"error": str(exc)}, status=500)

    # ── Hook (override in subclass) ───────────────────────────────────────────

    def process(self, request, data, files) -> JsonResponse:
        raise NotImplementedError(
            f"{self.__class__.__name__} must implement process()"
        )

    # ── Private helper ────────────────────────────────────────────────────────

    def _parse_request(self, request) -> tuple:
        """
        Returns (data, files) where:
          GET requests  → (QueryDict, {})
          multipart POST → (QueryDict, MultiValueDict)
          JSON POST     → (dict, {})
        """
        if self.allowed_method == "GET":
            return request.GET, {}
        if "multipart/form-data" in (request.content_type or ""):
            return request.POST, request.FILES
        return json.loads(request.body), {}


# ── Adapter: class → Django URL-compatible function ───────────────────────────

def as_csrf_exempt_view(view_class: type) -> callable:
    """
    Adapt a BaseView subclass to a CSRF-exempt Django view function.

    A new instance is created per HTTP request so views are safely stateless
    even when Django is running under a thread-per-request server like gunicorn.
    """
    @csrf_exempt
    @wraps(view_class)
    def _view(request, *args, **kwargs) -> JsonResponse:
        return view_class().dispatch(request, *args, **kwargs)

    return _view
