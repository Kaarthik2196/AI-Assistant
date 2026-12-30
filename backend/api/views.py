"""
api/views.py  ← DEPRECATED — DO NOT EDIT
──────────────────────────────────────────
This file has been replaced by the api/views/ package as part of the SOLID
refactoring.  Python's import system gives precedence to the api/views/ package
over this module file, so this stub is effectively dead code.

All view logic now lives in:
    api/views/base.py           ← Template Method base + as_csrf_exempt_view()
    api/views/chat_views.py     ← ChatView, ChatHistoryView
    api/views/auth_views.py     ← SignUpView, VerifyOTPView, SignInView, …
    api/views/payment_views.py  ← TokenizeCardView, ChargePaymentView, …
    api/views/research_views.py ← DeepResearchView, GetQuotaView

URL patterns in api/urls.py import from the package, not from this file.
"""
