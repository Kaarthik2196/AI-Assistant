"""
ai_providers/base.py
─────────────────────
GoF Pattern: Strategy (abstract interface)
─────────────────────
AIProvider is the abstract Strategy contract that every concrete AI backend
must satisfy.  AIResult is the uniform return type, decoupling callers from
vendor-specific response objects.

Multilingual support
─────────────────────
MULTILINGUAL_SYSTEM_PROMPT is a shared constant injected by every concrete
Strategy into its API call.  This instructs the underlying model to:
  • Automatically detect the script/language of the user's message.
  • Respond entirely in that same language.
  • Support English, all 22 constitutionally recognised Indian languages
    (Hindi, Bengali, Telugu, Marathi, Tamil, Gujarati, Kannada, Malayalam,
    Odia, Punjabi, Assamese, Urdu, Sanskrit, Konkani, Sindhi, Nepali,
    Bodo, Dogri, Maithili, Manipuri, Santali, Kashmiri), and any other
    language the user writes in.
No frontend UI change is needed; language selection is purely backend-driven.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field

# ── Shared multilingual instruction injected into every provider call ─────────
MULTILINGUAL_SYSTEM_PROMPT: str = (
    "You are a helpful, multilingual AI assistant. "
    "Automatically detect the language in which the user is writing or speaking "
    "and respond entirely in that same language. "
    "You must support English and all officially recognised Indian languages, "
    "including but not limited to: Hindi (हिंदी), Bengali (বাংলা), "
    "Telugu (తెలుగు), Marathi (मराठी), Tamil (தமிழ்), Gujarati (ગુજરાતી), "
    "Kannada (ಕನ್ನಡ), Malayalam (മലയാളം), Odia (ଓଡ଼ିଆ), Punjabi (ਪੰਜਾਬੀ), "
    "Assamese (অসমীয়া), Urdu (اردو), Sanskrit (संस्कृतम्), Konkani (कोंकणी), "
    "Sindhi (سنڌي), Nepali (नेपाली), Bodo (बड़ो), Dogri (डोगरी), "
    "Maithili (मैथिली), Manipuri (মৈতৈলোন্), Santali (ᱥᱟᱱᱛᱟᱲᱤ), "
    "and Kashmiri (كٲشُر). "
    "Do not translate the user's message unless they explicitly ask for a translation. "
    "Simply detect the language and reply naturally in it."
)


@dataclass
class AIResult:
    """
    Vendor-neutral result returned by every AIProvider.generate() call.

    Attributes:
        text:              The generated response text.
        prompt_tokens:     Number of input tokens consumed (0 if unreported).
        completion_tokens: Number of output tokens produced (0 if unreported).
        cost:              Estimated USD cost for this call (0.0 if free/unknown).
    """

    text: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    cost: float = 0.0


class AIProvider(ABC):
    """
    Abstract Strategy interface for AI providers.

    Concrete subclasses handle one vendor each (Gemini, OpenAI, Anthropic, …).
    Adding a new provider requires only a new subclass + Factory registration —
    no existing code needs to change (Open/Closed Principle).
    """

    @property
    @abstractmethod
    def model_name(self) -> str:
        """Return the canonical model identifier string used in API calls."""
        ...

    @abstractmethod
    def generate(self, message: str, documents: list | None = None) -> AIResult:
        """
        Generate a response for the given *message*.

        Args:
            message:   The user's text prompt.
            documents: Optional list of Django UploadedFile objects (multipart).

        Returns:
            An AIResult with at minimum a non-empty *text* field.
        """
        ...
