"""
ai_providers/router.py — Model Router
─────────────────────────────────────
Routes every chat request to one of two Gemini models:

  • gemini-3.1-pro   — complex reasoning, mathematics, algorithm analysis,
                       proofs, logic puzzles, and multi-step problems.
  • gemini-3.8-flash — general conversation, simple questions, quick facts,
                       creative writing, and everyday tasks.

Routing is performed by a two-step heuristic:
  1. Fast keyword scan (no API call) for clear mathematical/complex signals.
  2. If ambiguous, uses gemini-3.8-flash as the routing classifier (1 lightweight call).

Design notes (SOLID):
  - Open/Closed: adding a third model only requires adding to _COMPLEX_KEYWORDS and the
    LLM prompt. No other file changes needed.
  - Single Responsibility: routing logic lives only here.
"""

from api.infrastructure.clients import get_gemini_client

# ── Model constants ──────────────────────────────────────────────────────────
MODEL_PRO:   str = "gemini-3.1-pro"    # heavy tasks: math, reasoning, complex problems
MODEL_FLASH: str = "gemini-3.8-flash"  # light tasks: chat, Q&A, creative, simple facts

_DEFAULT_MODEL: str = MODEL_FLASH
_ROUTING_MODEL: str = MODEL_FLASH      # use flash to classify (cheap & fast)

# Keywords that strongly signal a complex/mathematical prompt
_COMPLEX_KEYWORDS: frozenset[str] = frozenset({
    # Mathematics
    "integral", "derivative", "differential", "eigenvalue", "eigenvector",
    "matrix", "determinant", "gradient", "divergence", "curl", "laplacian",
    "fourier", "laplace", "linear algebra", "calculus", "statistics", "probability",
    "combinatorics", "permutation", "modular arithmetic", "prime", "factorial",
    # Proofs & logic
    "prove", "proof", "theorem", "lemma", "corollary", "axiom", "induction",
    "contradiction", "logic", "propositional", "predicate", "formal",
    # Algorithm & CS theory
    "algorithm", "complexity", "big-o", "time complexity", "space complexity",
    "dynamic programming", "recursion", "graph theory", "tree traversal",
    "sorting algorithm", "search algorithm", "nondeterministic", "np-hard",
    # Physics / engineering
    "physics", "quantum", "relativity", "thermodynamics", "entropy",
    "electromagnetic", "circuit", "signal processing",
    # General complex problem markers
    "optimize", "minimize", "maximize", "constraint", "solve", "equation",
    "system of equations", "polynomial", "regression", "machine learning model",
    "neural network architecture",
})


class ModelRouter:
    """Routes a user message to the appropriate Gemini model."""

    def __init__(self) -> None:
        self._client = get_gemini_client()

    def route(self, message: str, has_documents: bool = False) -> str:
        """
        Return the model ID most appropriate for the given message.

        Strategy:
          1. Fast keyword scan — O(n) string search, no API call.
          2. If no clear signal, use a lightweight LLM call to classify.
          3. Fall back to MODEL_FLASH on any error.
        """
        # Step 1: fast keyword heuristic
        lower = message.lower()
        for keyword in _COMPLEX_KEYWORDS:
            if keyword in lower:
                print(f"[Router] Keyword hit '{keyword}' → {MODEL_PRO}")
                return MODEL_PRO

        # Step 2: LLM classification for ambiguous prompts
        if not self._client:
            return _DEFAULT_MODEL
        try:
            classifier_prompt = (
                "You are a routing agent. Classify the following user prompt as either "
                "'complex' or 'simple'.\n\n"
                "Rules:\n"
                "- 'complex': requires deep mathematical reasoning, multi-step proofs, "
                "advanced algorithm design, or intricate scientific problem-solving.\n"
                "- 'simple': general chat, factual Q&A, creative writing, summaries, "
                "translations, or everyday tasks.\n\n"
                f'User Prompt: "{message}"\n\n'
                "Respond with ONLY the single word 'complex' or 'simple'."
            )
            response = self._client.models.generate_content(
                model=_ROUTING_MODEL,
                contents=classifier_prompt,
            )
            label = response.text.strip().lower()
            if "complex" in label:
                print(f"[Router] LLM classified as complex → {MODEL_PRO}")
                return MODEL_PRO
            print(f"[Router] LLM classified as simple → {MODEL_FLASH}")
            return MODEL_FLASH
        except Exception as exc:
            print(f"[Router] Classification failed: {exc}. Falling back to {_DEFAULT_MODEL}.")
        return _DEFAULT_MODEL

