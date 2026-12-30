"""
ai_providers/factory.py — GoF: Factory
Copied from monolith. Unchanged.
"""

from .anthropic_provider import AnthropicProvider
from .base import AIProvider
from .flexi_provider import FlexiProvider
from .gemini_provider import GeminiProvider
from .mock_provider import MockProvider
from .openai_provider import OpenAIProvider

_REGISTRY: dict[str, type[AIProvider]] = {
    "flexi":   FlexiProvider,
    "gemini":  GeminiProvider,
    "gpt":     OpenAIProvider,
    "claude":  AnthropicProvider,
}


class AIProviderFactory:
    @staticmethod
    def create(model_name: str) -> AIProvider:
        for prefix, provider_cls in _REGISTRY.items():
            if model_name.startswith(prefix):
                return provider_cls(model_name)
        return MockProvider(model_name)
