"""
ai_providers/mock_provider.py — GoF: Strategy (Null Object variant)
Copied from monolith. Unchanged.
"""

from .base import AIProvider, AIResult


class MockProvider(AIProvider):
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
