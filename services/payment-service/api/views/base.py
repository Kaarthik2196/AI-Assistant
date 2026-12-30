"""
views/base.py — GoF: Template Method. Copied from monolith. Unchanged.
"""

import json
from functools import wraps
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt


class BaseView:
    allowed_method: str = "POST"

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

    def process(self, request, data, files) -> JsonResponse:
        raise NotImplementedError

    def _parse_request(self, request) -> tuple:
        if self.allowed_method == "GET":
            return request.GET, {}
        if "multipart/form-data" in (request.content_type or ""):
            return request.POST, request.FILES
        return json.loads(request.body), {}


def as_csrf_exempt_view(view_class: type) -> callable:
    @csrf_exempt
    @wraps(view_class)
    def _view(request, *args, **kwargs) -> JsonResponse:
        return view_class().dispatch(request, *args, **kwargs)
    return _view
