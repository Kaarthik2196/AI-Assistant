"""
ai_providers/factory.py
────────────────────────
GoF Pattern: Factory (+ Open/Closed Principle)
────────────────────────
AIProviderFactory maps a model name string to the correct AIProvider strategy.

To add a new AI vendor:
  1. Create a new concrete provider in this package.
  2. Add its model-name prefix to _REGISTRY below.
  That is the ONLY change needed — no view, service, or URL code changes required.
"""

from .anthropic_provider import AnthropicProvider
from .base import AIProvider
from .flexi_provider import FlexiProvider
from .gemini_provider import GeminiProvider
from .mock_provider import MockProvider
from .openai_provider import OpenAIProvider

# Registry: model-name prefix → concrete AIProvider class.
# Order matters: more-specific prefixes should come before broader ones.
_REGISTRY: dict[str, type[AIProvider]] = {
    "flexi":   FlexiProvider,
    "gemini":  GeminiProvider,
    "gpt":     OpenAIProvider,
    "claude":  AnthropicProvider,
}


class AIProviderFactory:
    """
    Factory that resolves a model name to the appropriate AIProvider strategy.

    Usage:
        provider = AIProviderFactory.create("claude-sonnet-4.6")
        result   = provider.generate(message)
    """

    @staticmethod
    def create(model_name: str) -> AIProvider:
        """
        Return a concrete AIProvider instance for *model_name*.
        Falls back to MockProvider for unrecognised prefixes.
        """
        for prefix, provider_cls in _REGISTRY.items():
            if model_name.startswith(prefix):
                return provider_cls(model_name)
        return MockProvider(model_name)
