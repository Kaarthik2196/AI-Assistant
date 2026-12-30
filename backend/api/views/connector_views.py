"""
views/connector_views.py
─────────────────────────
MCP Connector HTTP endpoints.

Routes:
  GET  /api/connectors/              → full catalogue (existing)
  GET  /api/connectors/user/         → user's connected IDs
  POST /api/connectors/toggle/       → connect / disconnect (manual, no OAuth)
  GET  /api/connectors/oauth/init/   → returns OAuth consent URL for a connector
  GET  /api/connectors/oauth/callback/ → handles OAuth redirect callback
"""

import json
import os
import base64
import logging

from django.contrib.auth.models import User
from django.http import JsonResponse, HttpResponseRedirect
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET

from api.views.base import BaseView
from api.services.connector_service import ConnectorService
from api.connectors.registry import get_connector, CONNECTOR_REGISTRY

logger = logging.getLogger(__name__)

# ── Connector catalogue (unchanged) ───────────────────────────────────────────

CONNECTORS_CATALOGUE = [
    # ── Productivity ───────────────────────────────────────────────────────────
    {
        "id": "gmail",
        "name": "Gmail",
        "description": "Read, send, and manage your Gmail inbox. Let the AI draft replies, summarise threads, and action emails on your behalf.",
        "icon": "📧",
        "color": "#EA4335",
        "category": "Productivity",
        "status": "available",
        "docs_url": "https://developers.google.com/gmail/api",
        "tags": ["email", "google", "communication"],
    },
    {
        "id": "google_drive",
        "name": "Google Drive",
        "description": "Access, search, and analyse files stored in Google Drive. Summarise documents and extract insights from PDFs and Sheets.",
        "icon": "📁",
        "color": "#34A853",
        "category": "Storage",
        "status": "available",
        "docs_url": "https://developers.google.com/drive/api",
        "tags": ["storage", "google", "files"],
    },
    {
        "id": "google_calendar",
        "name": "Google Calendar",
        "description": "Read and write calendar events. Schedule meetings, check availability, and get AI-powered daily briefings.",
        "icon": "📅",
        "color": "#4285F4",
        "category": "Productivity",
        "status": "available",
        "docs_url": "https://developers.google.com/calendar",
        "tags": ["calendar", "google", "scheduling"],
    },
    {
        "id": "google_docs",
        "name": "Google Docs",
        "description": "Read, create, and edit Google Documents. Get AI to proofread, rewrite, and co-author long-form content.",
        "icon": "📝",
        "color": "#4285F4",
        "category": "Productivity",
        "status": "available",
        "docs_url": "https://developers.google.com/docs/api",
        "tags": ["documents", "google", "writing"],
    },
    {
        "id": "notion",
        "name": "Notion",
        "description": "Query and update your Notion workspace. Search pages, create notes, and manage databases via natural language.",
        "icon": "🗒️",
        "color": "#000000",
        "category": "Productivity",
        "status": "available",
        "docs_url": "https://developers.notion.com",
        "tags": ["notes", "wiki", "productivity"],
    },
    {
        "id": "microsoft_365",
        "name": "Microsoft 365",
        "description": "Integrate with Outlook, OneDrive, Word, and Excel. Draft emails, analyse spreadsheets, and manage files.",
        "icon": "🪟",
        "color": "#0078D4",
        "category": "Productivity",
        "status": "available",
        "docs_url": "https://learn.microsoft.com/en-us/graph/overview",
        "tags": ["microsoft", "office", "email"],
    },
    {
        "id": "trello",
        "name": "Trello",
        "description": "Manage Trello boards, cards, and lists. Create tasks, move cards, and track project progress with AI assistance.",
        "icon": "📋",
        "color": "#0052CC",
        "category": "Productivity",
        "status": "coming_soon",
        "docs_url": "https://developer.atlassian.com/cloud/trello/",
        "tags": ["project management", "kanban", "tasks"],
    },
    {
        "id": "asana",
        "name": "Asana",
        "description": "Create, assign, and track Asana tasks and projects. Get AI-generated status updates and task breakdowns.",
        "icon": "🎯",
        "color": "#F06A6A",
        "category": "Productivity",
        "status": "coming_soon",
        "docs_url": "https://developers.asana.com",
        "tags": ["project management", "tasks", "teams"],
    },
    # ── Communication ──────────────────────────────────────────────────────────
    {
        "id": "slack",
        "name": "Slack",
        "description": "Read and post Slack messages. Summarise channels, draft replies, and trigger workflows via natural language.",
        "icon": "💬",
        "color": "#4A154B",
        "category": "Communication",
        "status": "available",
        "docs_url": "https://api.slack.com",
        "tags": ["messaging", "teams", "communication"],
    },
    {
        "id": "discord",
        "name": "Discord",
        "description": "Monitor and post to Discord servers. Summarise conversations and moderate channels with AI assistance.",
        "icon": "🎮",
        "color": "#5865F2",
        "category": "Communication",
        "status": "available",
        "docs_url": "https://discord.com/developers/docs",
        "tags": ["messaging", "community", "gaming"],
    },
    {
        "id": "microsoft_teams",
        "name": "Microsoft Teams",
        "description": "Send messages, read chats, and manage meetings in Microsoft Teams using conversational AI.",
        "icon": "👥",
        "color": "#6264A7",
        "category": "Communication",
        "status": "coming_soon",
        "docs_url": "https://learn.microsoft.com/en-us/microsoftteams/platform/",
        "tags": ["microsoft", "messaging", "video calls"],
    },
    {
        "id": "telegram",
        "name": "Telegram",
        "description": "Send and receive Telegram messages and channel posts. Automate notifications and summaries.",
        "icon": "✈️",
        "color": "#2CA5E0",
        "category": "Communication",
        "status": "coming_soon",
        "docs_url": "https://core.telegram.org/bots/api",
        "tags": ["messaging", "bots", "notifications"],
    },
    {
        "id": "whatsapp",
        "name": "WhatsApp Business",
        "description": "Send and receive WhatsApp Business messages. Automate customer support and notifications.",
        "icon": "📱",
        "color": "#25D366",
        "category": "Communication",
        "status": "coming_soon",
        "docs_url": "https://developers.facebook.com/docs/whatsapp",
        "tags": ["messaging", "business", "mobile"],
    },
    {
        "id": "zoom",
        "name": "Zoom",
        "description": "Schedule and manage Zoom meetings. Generate AI meeting summaries and action items.",
        "icon": "📹",
        "color": "#2D8CFF",
        "category": "Communication",
        "status": "coming_soon",
        "docs_url": "https://developers.zoom.us",
        "tags": ["video calls", "meetings", "remote"],
    },
    # ── Developer Tools ────────────────────────────────────────────────────────
    {
        "id": "github",
        "name": "GitHub",
        "description": "Access repositories, issues, and pull requests. Let AI review code, create branches, and manage releases.",
        "icon": "🐙",
        "color": "#24292E",
        "category": "Dev Tools",
        "status": "available",
        "docs_url": "https://docs.github.com/en/rest",
        "tags": ["git", "code", "open source"],
    },
    {
        "id": "gitlab",
        "name": "GitLab",
        "description": "Connect to GitLab projects, merge requests, and CI/CD pipelines. AI-assisted code reviews and pipeline analysis.",
        "icon": "🦊",
        "color": "#FC6D26",
        "category": "Dev Tools",
        "status": "available",
        "docs_url": "https://docs.gitlab.com/ee/api/",
        "tags": ["git", "ci/cd", "devops"],
    },
    {
        "id": "jira",
        "name": "Jira",
        "description": "Create, update, and query Jira issues and sprints. Generate sprint reports and standup notes automatically.",
        "icon": "🔵",
        "color": "#0052CC",
        "category": "Dev Tools",
        "status": "available",
        "docs_url": "https://developer.atlassian.com/cloud/jira/",
        "tags": ["project management", "agile", "bugs"],
    },
    {
        "id": "linear",
        "name": "Linear",
        "description": "Manage Linear issues, projects, and cycles. Create and triage issues through natural language commands.",
        "icon": "⚡",
        "color": "#5E6AD2",
        "category": "Dev Tools",
        "status": "coming_soon",
        "docs_url": "https://developers.linear.app",
        "tags": ["project management", "engineering", "issues"],
    },
    {
        "id": "vercel",
        "name": "Vercel",
        "description": "Trigger deployments, inspect build logs, and manage environment variables on Vercel projects.",
        "icon": "▲",
        "color": "#000000",
        "category": "Dev Tools",
        "status": "coming_soon",
        "docs_url": "https://vercel.com/docs/rest-api",
        "tags": ["deployment", "hosting", "frontend"],
    },
    {
        "id": "aws",
        "name": "AWS",
        "description": "Query CloudWatch logs, manage S3 buckets, and trigger Lambda functions through conversational AI.",
        "icon": "☁️",
        "color": "#FF9900",
        "category": "Dev Tools",
        "status": "coming_soon",
        "docs_url": "https://docs.aws.amazon.com",
        "tags": ["cloud", "infrastructure", "serverless"],
    },
    # ── Storage & Data ─────────────────────────────────────────────────────────
    {
        "id": "dropbox",
        "name": "Dropbox",
        "description": "Browse, upload, and share files from Dropbox. Get AI summaries of documents stored in your Dropbox.",
        "icon": "📦",
        "color": "#0061FF",
        "category": "Storage",
        "status": "available",
        "docs_url": "https://www.dropbox.com/developers",
        "tags": ["storage", "files", "sharing"],
    },
    {
        "id": "onedrive",
        "name": "OneDrive",
        "description": "Access and manage files in Microsoft OneDrive. Search, summarise, and share documents via AI.",
        "icon": "🔷",
        "color": "#0078D4",
        "category": "Storage",
        "status": "coming_soon",
        "docs_url": "https://learn.microsoft.com/en-us/onedrive/developer/",
        "tags": ["microsoft", "storage", "files"],
    },
    {
        "id": "airtable",
        "name": "Airtable",
        "description": "Query and update Airtable bases and tables. Generate reports and summaries from structured data.",
        "icon": "🟡",
        "color": "#FFBF00",
        "category": "Storage",
        "status": "coming_soon",
        "docs_url": "https://airtable.com/developers/web/api",
        "tags": ["database", "spreadsheet", "no-code"],
    },
    # ── Finance & Business ──────────────────────────────────────────────────────
    {
        "id": "stripe",
        "name": "Stripe",
        "description": "Query revenue, subscriptions, and customer data from Stripe. Get AI-generated financial summaries.",
        "icon": "💳",
        "color": "#635BFF",
        "category": "Finance",
        "status": "coming_soon",
        "docs_url": "https://stripe.com/docs/api",
        "tags": ["payments", "subscriptions", "finance"],
    },
    {
        "id": "hubspot",
        "name": "HubSpot",
        "description": "Access CRM contacts, deals, and pipelines. Generate sales summaries and automate follow-up tasks.",
        "icon": "🧲",
        "color": "#FF7A59",
        "category": "Finance",
        "status": "coming_soon",
        "docs_url": "https://developers.hubspot.com",
        "tags": ["crm", "sales", "marketing"],
    },
    {
        "id": "salesforce",
        "name": "Salesforce",
        "description": "Query leads, opportunities, and accounts in Salesforce. Automate CRM updates with natural language.",
        "icon": "☁️",
        "color": "#00A1E0",
        "category": "Finance",
        "status": "coming_soon",
        "docs_url": "https://developer.salesforce.com",
        "tags": ["crm", "enterprise", "sales"],
    },
    # ── Social & Media ─────────────────────────────────────────────────────────
    {
        "id": "twitter_x",
        "name": "X (Twitter)",
        "description": "Read timelines, post tweets, and monitor mentions. Summarise trending topics and draft responses.",
        "icon": "🐦",
        "color": "#000000",
        "category": "Social",
        "status": "coming_soon",
        "docs_url": "https://developer.twitter.com",
        "tags": ["social media", "posts", "trending"],
    },
    {
        "id": "linkedin",
        "name": "LinkedIn",
        "description": "Post content, read notifications, and analyse your LinkedIn network with AI assistance.",
        "icon": "💼",
        "color": "#0A66C2",
        "category": "Social",
        "status": "coming_soon",
        "docs_url": "https://learn.microsoft.com/en-us/linkedin/",
        "tags": ["social media", "professional", "networking"],
    },
    # ── AI & Automation ────────────────────────────────────────────────────────
    {
        "id": "zapier",
        "name": "Zapier",
        "description": "Trigger Zapier automations (Zaps) from natural language. Connect 6,000+ apps through conversational AI.",
        "icon": "⚡",
        "color": "#FF4A00",
        "category": "Automation",
        "status": "coming_soon",
        "docs_url": "https://platform.zapier.com",
        "tags": ["automation", "no-code", "workflows"],
    },
    {
        "id": "make",
        "name": "Make (Integromat)",
        "description": "Build and trigger Make scenarios via natural language. Automate workflows across hundreds of apps.",
        "icon": "🔧",
        "color": "#6D00CC",
        "category": "Automation",
        "status": "coming_soon",
        "docs_url": "https://www.make.com/en/api-documentation",
        "tags": ["automation", "integration", "workflows"],
    },
    {
        "id": "n8n",
        "name": "n8n",
        "description": "Trigger n8n workflows and monitor executions. Build self-hosted automations driven by AI commands.",
        "icon": "🔁",
        "color": "#EA4B71",
        "category": "Automation",
        "status": "coming_soon",
        "docs_url": "https://docs.n8n.io/api/",
        "tags": ["automation", "self-hosted", "open source"],
    },
]


# ── Helper: redirect URI ──────────────────────────────────────────────────────

def _redirect_uri(request=None) -> str:
    """
    Build the OAuth callback redirect URI.

    When a Django request is available, derive scheme+host from the actual
    incoming request so the redirect URI exactly matches what IIS / the
    reverse-proxy received (avoids HTTP 400 "Invalid Hostname" when Google
    sends the browser back and IIS rejects a mis-matched Host header).

    Falls back to BACKEND_URL env-var when no request is supplied.
    """
    if request is not None:
        # request.build_absolute_uri already handles X-Forwarded-Proto,
        # X-Forwarded-Host etc. if USE_X_FORWARDED_HOST is enabled.
        # Strip any existing path/query from the absolute URI and append
        # only the callback path so the URI is always canonical.
        scheme = request.scheme
        host   = request.get_host()          # e.g. "localhost:8000" or "127.0.0.1:8000"
        return f"{scheme}://{host}/api/connectors/oauth/callback/"

    # Fallback: use explicit env-var
    backend_url = os.environ.get("BACKEND_URL", "http://localhost:8000")
    return f"{backend_url}/api/connectors/oauth/callback/"

def _frontend_url() -> str:
    return os.environ.get("FRONTEND_URL", "http://localhost:5173")

def _encode_state(user_email: str, connector_id: str) -> str:
    payload = json.dumps({"email": user_email, "cid": connector_id})
    return base64.urlsafe_b64encode(payload.encode()).decode()

def _decode_state(state: str) -> dict:
    try:
        payload = base64.urlsafe_b64decode(state.encode()).decode()
        return json.loads(payload)
    except Exception:
        return {}


# ── Views ─────────────────────────────────────────────────────────────────────

class ConnectorsView(BaseView):
    """
    GET /api/connectors/
    Returns the full MCP connector catalogue with optional category filtering.
    """
    allowed_method = "GET"

    def process(self, request, data, files):
        category      = data.get("category", "").strip().lower()
        status_filter = data.get("status",   "").strip().lower()

        connectors = CONNECTORS_CATALOGUE

        if category:
            connectors = [c for c in connectors if c["category"].lower() == category]
        if status_filter in ("available", "coming_soon"):
            connectors = [c for c in connectors if c["status"] == status_filter]

        all_categories = sorted({c["category"] for c in CONNECTORS_CATALOGUE})
        return JsonResponse({
            "connectors": connectors,
            "total":      len(connectors),
            "categories": ["All"] + all_categories,
        })


class UserConnectorsView(BaseView):
    """
    GET /api/connectors/user/?email=<user_email>
    Returns the connector_ids the user currently has CONNECTED.
    """
    allowed_method = "GET"

    def process(self, request, data, files):
        user_email = data.get("email", "").strip()
        if not user_email:
            return JsonResponse({"error": "email required"}, status=400)
        try:
            user = User.objects.get(username=user_email)
        except User.DoesNotExist:
            return JsonResponse({"connected": []})

        svc = ConnectorService()
        return JsonResponse({"connected": svc.get_connected_ids(user)})


class ConnectorToggleView(BaseView):
    """
    POST /api/connectors/toggle/
    Body: { user_email, connector_id, connector_name, action: "connect"|"disconnect" }

    For quick manual toggle (used when no OAuth flow is available for a connector).
    The OAuth-backed connect path goes through OAuthCallbackView instead.
    """
    allowed_method = "POST"

    def process(self, request, data, files):
        user_email     = data.get("user_email", "").strip()
        connector_id   = data.get("connector_id", "").strip()
        connector_name = data.get("connector_name", connector_id)
        action         = data.get("action", "connect").strip()

        if not user_email or not connector_id:
            return JsonResponse({"error": "user_email and connector_id are required"}, status=400)
        try:
            user = User.objects.get(username=user_email)
        except User.DoesNotExist:
            return JsonResponse({"error": "User not found"}, status=404)

        svc = ConnectorService()
        if action == "disconnect":
            svc.disconnect(user, connector_id)
            return JsonResponse({"status": "disconnected", "connector_id": connector_id})
        else:
            # Manual connect without tokens (for coming_soon / demo)
            svc.connect(user, connector_id, connector_name, access_token="", refresh_token="")
            return JsonResponse({"status": "connected", "connector_id": connector_id})


class OAuthInitView(BaseView):
    """
    GET /api/connectors/oauth/init/?connector_id=<id>&user_email=<email>
    Returns the OAuth consent URL to redirect the user to.
    """
    allowed_method = "GET"

    def process(self, request, data, files):
        connector_id = data.get("connector_id", "").strip()
        user_email   = data.get("user_email",   "").strip()

        if not connector_id or not user_email:
            return JsonResponse({"error": "connector_id and user_email are required"}, status=400)

        # Check user exists
        if not User.objects.filter(username=user_email).exists():
            return JsonResponse({"error": "User not found"}, status=404)

        connector = get_connector(connector_id)
        if not connector:
            return JsonResponse({"error": f"No OAuth implementation for '{connector_id}'"}, status=400)

        state        = _encode_state(user_email, connector_id)
        # Build redirect_uri from the actual incoming request so the
        # scheme+hostname always matches what IIS/the browser used.
        redirect_uri = _redirect_uri(request)

        try:
            auth_url = connector.get_auth_url(connector_id, state, redirect_uri)
        except Exception as exc:
            logger.error("OAuthInit error for %s: %s", connector_id, exc)
            return JsonResponse({"error": str(exc)}, status=500)

        return JsonResponse({"auth_url": auth_url})


@csrf_exempt
def oauth_callback(request):
    """
    GET /api/connectors/oauth/callback/
    OAuth provider redirects here after user grants access.
    Exchanges code for tokens, persists them, then redirects to the frontend.
    """
    code  = request.GET.get("code",  "")
    state = request.GET.get("state", "")
    error = request.GET.get("error", "")

    frontend = _frontend_url()

    if error:
        logger.warning("OAuth error: %s", error)
        return HttpResponseRedirect(f"{frontend}/connectors?oauth_error={error}")

    if not code or not state:
        return HttpResponseRedirect(f"{frontend}/connectors?oauth_error=missing_params")

    state_data   = _decode_state(state)
    user_email   = state_data.get("email", "")
    connector_id = state_data.get("cid",   "")

    if not user_email or not connector_id:
        return HttpResponseRedirect(f"{frontend}/connectors?oauth_error=invalid_state")

    try:
        user = User.objects.get(username=user_email)
    except User.DoesNotExist:
        return HttpResponseRedirect(f"{frontend}/connectors?oauth_error=user_not_found")

    connector = get_connector(connector_id)
    if not connector:
        return HttpResponseRedirect(f"{frontend}/connectors?oauth_error=unknown_connector")

    try:
        # Use the same dynamic redirect_uri that was sent to the provider
        # during init — must be byte-for-byte identical for Google to accept it.
        token_data = connector.exchange_code(code, _redirect_uri(request))
    except Exception as exc:
        logger.error("Token exchange failed for %s: %s", connector_id, exc)
        return HttpResponseRedirect(f"{frontend}/connectors?oauth_error=token_exchange_failed")

    access_token  = token_data.get("access_token", "")
    refresh_token = token_data.get("refresh_token", "")
    expires_in    = int(token_data.get("expires_in", 3600))
    scopes        = token_data.get("scope", "")

    if not access_token:
        err = token_data.get("error_description") or token_data.get("error") or "no_access_token"
        return HttpResponseRedirect(f"{frontend}/connectors?oauth_error={err}")

    # Find connector name from catalogue
    conn_meta    = next((c for c in CONNECTORS_CATALOGUE if c["id"] == connector_id), {})
    conn_name    = conn_meta.get("name", connector_id)

    svc = ConnectorService()
    svc.connect(user, connector_id, conn_name, access_token, refresh_token, expires_in, scopes)

    logger.info("User %s connected %s via OAuth", user_email, connector_id)
    return HttpResponseRedirect(f"{frontend}/connectors?connected={connector_id}")
