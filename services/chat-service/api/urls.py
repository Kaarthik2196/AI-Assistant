"""
api/urls.py — Chat Service
Only chat-related URL patterns are served here.
"""

from django.urls import path

from api.views.base import as_csrf_exempt_view
from api.views.chat_views import ChatHistoryView, ChatView
from api.views.search_view import SearchView

urlpatterns = [
    path("chat/",         as_csrf_exempt_view(ChatView),        name="chat"),
    path("chat-history/", as_csrf_exempt_view(ChatHistoryView), name="get_chat_history"),
    path("search/",       as_csrf_exempt_view(SearchView),      name="search"),
]
