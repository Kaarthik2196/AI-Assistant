"""
research/command.py
────────────────────
GoF Pattern: Command
────────────────────
DeepResearchCommand encapsulates the full research pipeline execution as a
single callable object.  It assembles the Chain of Responsibility (Planner →
Researcher → Synthesizer) and exposes one method — execute() — to invoke it.

Callers (views) issue the command without knowing the pipeline's internal
structure, satisfying SRP: the view only decides *when* to run research,
while this class decides *how*.
"""

from api.infrastructure.clients import get_gemini_client
from .pipeline import PlannerHandler, ResearcherHandler, SynthesizerHandler

_RESEARCH_MODEL: str = "gemini-3.1-pro-preview"


class DeepResearchCommand:
    """
    Command that encapsulates and executes the full deep-research pipeline.

    Usage:
        cmd    = DeepResearchCommand()
        result = cmd.execute("Quantum computing applications in cryptography")
        # result keys: query, sub_questions, answers, report, sections
    """

    def __init__(self, client=None, model: str = _RESEARCH_MODEL) -> None:
        self._client = client or get_gemini_client()
        self._model = model

    def execute(self, query: str) -> dict:
        """
        Run the full research pipeline for *query* and return the result dict.

        Raises:
            RuntimeError: If the Gemini client is not configured.
        """
        if not self._client:
            raise RuntimeError("Gemini client not configured")

        # Build and link the chain
        planner    = PlannerHandler(self._client, self._model)
        researcher = ResearcherHandler(self._client, self._model)
        synthesizer = SynthesizerHandler(self._client, self._model)

        planner.set_next(researcher).set_next(synthesizer)

        # Fire the chain with an initial context dict
        return planner.handle({"query": query})
