"""
ai_providers/gemini_provider.py
────────────────────────────────
GoF Pattern: Strategy (Concrete)
────────────────────────────────
GeminiProvider handles Google Gemini models.
Supports text-only and multipart (text + documents) requests.
"""

from google import genai

from api.infrastructure.clients import get_gemini_client
from .base import AIProvider, AIResult, MULTILINGUAL_SYSTEM_PROMPT


class GeminiProvider(AIProvider):
    """Concrete Strategy: Google Gemini family of models."""

    def __init__(self, model_name: str) -> None:
        self._model_name = model_name
        self._client = get_gemini_client()

    @property
    def model_name(self) -> str:
        return self._model_name

    def generate(self, message: str, documents: list | None = None) -> AIResult:
        # Prepend multilingual system instruction so Gemini auto-detects and
        # responds in whatever language (English or any Indian language) the
        # user wrote in — no frontend language selector needed.
        contents: list = [MULTILINGUAL_SYSTEM_PROMPT]
        if message:
            contents.append(message)
        for doc in documents or []:
            contents.append(
                genai.types.Part.from_bytes(
                    data=doc.read(), mime_type=doc.content_type
                )
            )
        response = self._client.models.generate_content(
            model=self._model_name,
            contents=contents,
        )
        return AIResult(text=response.text)
