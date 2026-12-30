"""
api/urls.py — Research Service
"""

from django.urls import path
from api.views.base import as_csrf_exempt_view
from api.views.research_views import DeepResearchView, GetQuotaView

urlpatterns = [
    path("deep-research/", as_csrf_exempt_view(DeepResearchView), name="deep_research"),
    path("quota/",         as_csrf_exempt_view(GetQuotaView),      name="get_quota"),
]
