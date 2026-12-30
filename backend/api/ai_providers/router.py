"""
ai_providers/router.py
───────────────────────
Responsibility: Intelligent model selection via Gemini classification.
───────────────────────
ModelRouter is a helper used by ChatView when the client passes model='auto'.
It sends the user's prompt to Gemini with a routing prompt and parses the
returned model name.  It is not itself an AIProvider — it only returns a
model name string that the Factory can then resolve to a provider.
"""

from api.infrastructure.clients import get_gemini_client

_VALID_MODELS: list[str] = [
    "flexi",
    "gemini-3.8-flash",
    "gpt-5.5",
    "gpt-5.4-mini",
    "gpt-5.4",
    "claude-opus-4.7",
    "claude-sonnet-4.6",
]
_DEFAULT_MODEL: str = "gemini-3.8-flash"
_ROUTING_MODEL: str = "gemini-3.8-flash"


class ModelRouter:
    """
    Uses Gemini to classify a user prompt and return the optimal model name.
    Falls back to *_DEFAULT_MODEL* if the Gemini client is unavailable or
    if classification fails.
    """

    def __init__(self) -> None:
        self._client = get_gemini_client()

    def route(self, message: str, has_documents: bool = False) -> str:
        """
        Classify *message* and return the best model identifier string.

        Args:
            message:       The user's text prompt.
            has_documents: True when file attachments are present.

        Returns:
            A valid model name string from *_VALID_MODELS*, or *_DEFAULT_MODEL*.
        """
        if not self._client:
            return _DEFAULT_MODEL

        try:
            router_prompt = (
                "You are an intelligent request routing agent. Your job is to "
                "classify the user's prompt and select the most appropriate AI "
                "model from the following list to handle it.\n\n"
                "Options:\n"
                '- "flexi": For multi-step agentic reasoning, vector RAG retrieval, '
                "and contextual knowledge lookup.\n"
                '- "gemini-3.1-flash-lite": For general chat, quick facts, '
                "simple questions, and casual conversation.\n"
                '- "gpt-5.4": For complex reasoning, mathematics, logic '
                "puzzles, and deep analytical tasks.\n"
                '- "claude-opus-4.7": For advanced coding, creative writing, '
                "nuanced explanations, and complex text generation.\n\n"
                f'User Prompt: "{message}"\n'
            )
            if has_documents:
                router_prompt += "\nNote: The user has attached files."
            router_prompt += (
                '\nRespond ONLY with the exact string of the selected option '
                '(e.g., "gemini-3.1-flash-lite"). Do not include any other text.'
            )

            response = self._client.models.generate_content(
                model=_ROUTING_MODEL,
                contents=router_prompt,
            )
            suggested = response.text.strip().lower()
            for model in _VALID_MODELS:
                if model in suggested:
                    print(f"Router selected model: {model} for prompt '{message[:30]}...'")
                    return model
        except Exception as exc:
            print(f"Routing failed: {exc}. Falling back to default.")

        return _DEFAULT_MODEL
