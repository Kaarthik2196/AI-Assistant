"""
ai_providers/anthropic_provider.py
────────────────────────────────────
GoF Pattern: Strategy (Concrete)
────────────────────────────────────
AnthropicProvider handles Claude models.
Token-based cost is calculated here (ISP — only this class knows Claude rates).
"""

import os

import anthropic

from .base import AIProvider, AIResult, MULTILINGUAL_SYSTEM_PROMPT

# Per-model pricing: (input $/1k tokens, output $/1k tokens)
_RATES: dict[str, tuple[float, float]] = {
    "claude-opus-4.7":   (0.015, 0.075),
    "claude-sonnet-4.6": (0.003, 0.015),
}
_DEFAULT_RATE: tuple[float, float] = (0.003, 0.015)


class AnthropicProvider(AIProvider):
    """Concrete Strategy: Anthropic Claude family of models."""

    def __init__(self, model_name: str) -> None:
        self._model_name = model_name
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("Anthropic API Key missing")
        self._client = anthropic.Anthropic(api_key=api_key)

    @property
    def model_name(self) -> str:
        return self._model_name

    def generate(self, message: str, documents: list | None = None) -> AIResult:
        # Anthropic's top-level `system=` param is the correct mechanism for
        # persistent instructions.  Passing MULTILINGUAL_SYSTEM_PROMPT here
        # ensures Claude auto-detects and responds in the user's language
        # (English or any Indian language) with no frontend UI change.
        messages = [{"role": "user", "content": message}]
        response = self._client.messages.create(
            model=self._model_name,
            max_tokens=1024,
            system=MULTILINGUAL_SYSTEM_PROMPT,
            messages=messages,
        )
        p_tokens = response.usage.input_tokens
        c_tokens = response.usage.output_tokens
        rates = _RATES.get(self._model_name, _DEFAULT_RATE)
        cost = (p_tokens * rates[0] / 1_000) + (c_tokens * rates[1] / 1_000)

        return AIResult(
            text=response.content[0].text,
            prompt_tokens=p_tokens,
            completion_tokens=c_tokens,
            cost=cost,
        )
