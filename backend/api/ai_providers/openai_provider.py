"""
ai_providers/openai_provider.py
────────────────────────────────
GoF Pattern: Strategy (Concrete)
────────────────────────────────
OpenAIProvider handles GPT models.
Token-based cost is calculated here (ISP — only this class knows GPT rates).
"""

import os

import openai

from .base import AIProvider, AIResult, MULTILINGUAL_SYSTEM_PROMPT

# Per-model pricing: (input $/1k tokens, output $/1k tokens)
_RATES: dict[str, tuple[float, float]] = {
    "gpt-5.5":     (0.01,  0.03),
    "gpt-5.4-mini": (0.001, 0.002),
    "gpt-5.4":     (0.01,  0.03),
}
_DEFAULT_RATE: tuple[float, float] = (0.01, 0.03)


class OpenAIProvider(AIProvider):
    """Concrete Strategy: OpenAI GPT family of models."""

    def __init__(self, model_name: str) -> None:
        self._model_name = model_name
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OpenAI API Key missing")
        self._client = openai.OpenAI(api_key=api_key)

    @property
    def model_name(self) -> str:
        return self._model_name

    def generate(self, message: str, documents: list | None = None) -> AIResult:
        # 'system' role message instructs GPT to auto-detect and reply in the
        # user's language (English or any Indian language) without a UI selector.
        messages = [
            {"role": "system", "content": MULTILINGUAL_SYSTEM_PROMPT},
            {"role": "user", "content": message},
        ]
        response = self._client.chat.completions.create(
            model=self._model_name,
            messages=messages,
        )
        p_tokens = response.usage.prompt_tokens
        c_tokens = response.usage.completion_tokens
        rates = _RATES.get(self._model_name, _DEFAULT_RATE)
        cost = (p_tokens * rates[0] / 1_000) + (c_tokens * rates[1] / 1_000)

        return AIResult(
            text=response.choices[0].message.content,
            prompt_tokens=p_tokens,
            completion_tokens=c_tokens,
            cost=cost,
        )
