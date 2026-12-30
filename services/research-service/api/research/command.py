"""
research/command.py — GoF: Command
Copied from monolith. Unchanged.
"""

from api.infrastructure.clients import get_gemini_client
from .pipeline import PlannerHandler, ResearcherHandler, SynthesizerHandler

_RESEARCH_MODEL: str = "gemini-3.1-pro"


class DeepResearchCommand:
    def __init__(self, client=None, model: str = _RESEARCH_MODEL) -> None:
        self._client = client or get_gemini_client()
        self._model = model

    def execute(self, query: str) -> dict:
        if not self._client:
            raise RuntimeError("Gemini client not configured")
        planner = PlannerHandler(self._client, self._model)
        researcher = ResearcherHandler(self._client, self._model)
        synthesizer = SynthesizerHandler(self._client, self._model)
        planner.set_next(researcher).set_next(synthesizer)
        return planner.handle({"query": query})
