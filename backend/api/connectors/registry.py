"""
api/connectors/registry.py
───────────────────────────
Maps connector_id strings → concrete BaseConnector instances.

Adding a new connector:
  1. Create a new module in this package.
  2. Add its connector_id → class entry to CONNECTOR_REGISTRY below.
  No other file needs to change.
"""

from .google    import GoogleConnector
from .github    import GitHubConnector
from .gitlab    import GitLabConnector
from .slack     import SlackConnector
from .discord   import DiscordConnector
from .notion    import NotionConnector
from .microsoft import MicrosoftConnector
from .jira      import JiraConnector
from .dropbox   import DropboxConnector

# connector_id → concrete connector class
CONNECTOR_REGISTRY: dict = {
    # Google workspace — all handled by GoogleConnector
    "gmail":           GoogleConnector,
    "google_drive":    GoogleConnector,
    "google_calendar": GoogleConnector,
    "google_docs":     GoogleConnector,

    # Developer tools
    "github":          GitHubConnector,
    "gitlab":          GitLabConnector,
    "jira":            JiraConnector,

    # Communication
    "slack":           SlackConnector,
    "discord":         DiscordConnector,

    # Productivity
    "notion":          NotionConnector,
    "microsoft_365":   MicrosoftConnector,

    # Storage
    "dropbox":         DropboxConnector,
}


def get_connector(connector_id: str):
    """
    Return an instantiated BaseConnector for the given connector_id.
    Returns None if the connector_id is not yet implemented (e.g. coming_soon).
    """
    cls = CONNECTOR_REGISTRY.get(connector_id)
    return cls() if cls else None
