"""
ai_providers/mock_provider.py
──────────────────────────────
GoF Pattern: Strategy (Concrete — Null Object variant)
──────────────────────────────
MockProvider is the graceful fallback for any unrecognised or unconfigured
model name.  It returns a clear simulated response so the system degrades
predictably rather than crashing.
"""

from .base import AIProvider, AIResult


class MockProvider(AIProvider):
    """
    Concrete Strategy (fallback): returns a simulated, clearly-labelled
    response for any model name not handled by a real provider.
    """

    def __init__(self, model_name: str) -> None:
        self._model_name = model_name

    @property
    def model_name(self) -> str:
        return self._model_name

    def generate(self, message: str, documents: list | None = None) -> AIResult:
        text = (
            f"[Simulated response from {self._model_name}]\n\n"
            "To enable real responses for this model, the respective API key "
            "and backend integration need to be set up."
        )
        return AIResult(text=text)
