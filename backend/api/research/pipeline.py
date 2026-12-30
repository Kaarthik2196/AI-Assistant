"""
research/pipeline.py
─────────────────────
GoF Pattern: Chain of Responsibility
─────────────────────
The deep-research pipeline is modelled as three chained handlers.  Each
handler processes one step of the research workflow and passes a shared
ResearchContext dict to the next link in the chain.

Chain:
    PlannerHandler
        → ResearcherHandler
            → SynthesizerHandler

A handler can short-circuit the chain by not calling _pass_to_next(), though
none do so in the current implementation (all must succeed for a valid report).
"""

from __future__ import annotations

import json
import re
import threading
from abc import ABC, abstractmethod


# ── Abstract Handler ──────────────────────────────────────────────────────────

class ResearchHandler(ABC):
    """
    Abstract base for all research pipeline handlers.
    Subclasses receive and mutate a shared *context* dict then pass it on.
    """

    def __init__(self) -> None:
        self._next: ResearchHandler | None = None

    def set_next(self, handler: ResearchHandler) -> ResearchHandler:
        """Chain *handler* after self and return it (enables fluent chaining)."""
        self._next = handler
        return handler

    @abstractmethod
    def handle(self, context: dict) -> dict:
        """Process the context and (usually) forward it to the next handler."""
        ...

    def _pass_to_next(self, context: dict) -> dict:
        if self._next:
            return self._next.handle(context)
        return context


# ── Concrete Handler 1: Planner ───────────────────────────────────────────────

class PlannerHandler(ResearchHandler):
    """
    Step 1 — Decompose the research query into exactly 5 focused sub-questions.
    Writes context['sub_questions'] (list[str]) before passing on.
    """

    def __init__(self, client, model: str) -> None:
        super().__init__()
        self._client = client
        self._model = model

    def handle(self, context: dict) -> dict:
        query: str = context["query"]

        prompt = (
            "You are a research planning expert. A user wants to deeply research "
            "the following topic:\n\n"
            f'"{query}"\n\n'
            "Break this down into exactly 5 focused sub-questions that, when "
            "answered together, will give a comprehensive understanding of the "
            "topic. Each sub-question should address a distinct aspect (e.g., "
            "definition, current state, challenges, applications, future outlook).\n\n"
            "Respond ONLY with a JSON array of 5 strings. Example format:\n"
            '["sub-question 1", "sub-question 2", "sub-question 3", '
            '"sub-question 4", "sub-question 5"]'
        )

        response = self._client.models.generate_content(
            model=self._model, contents=prompt
        )
        plan_text = response.text.strip()

        # Parse — strip markdown fences if present
        json_match = re.search(r"\[.*?\]", plan_text, re.DOTALL)
        sub_questions: list[str] = json.loads(
            json_match.group(0) if json_match else plan_text
        )
        context["sub_questions"] = sub_questions[:5]  # Safety cap

        return self._pass_to_next(context)


# ── Concrete Handler 2: Researcher ────────────────────────────────────────────

class ResearcherHandler(ResearchHandler):
    """
    Step 2 — Research each sub-question in parallel threads.
    Writes context['answers'] (list[str | None]) before passing on.
    """

    def __init__(self, client, model: str) -> None:
        super().__init__()
        self._client = client
        self._model = model

    def handle(self, context: dict) -> dict:
        query: str = context["query"]
        sub_questions: list[str] = context["sub_questions"]
        answers: list[str | None] = [None] * len(sub_questions)

        def _research(idx: int, sq: str) -> None:
            try:
                prompt = (
                    "You are a knowledgeable research assistant. Answer the "
                    "following question thoroughly and factually in 2-4 concise "
                    "paragraphs. Use markdown formatting where appropriate "
                    "(bold key terms, bullet points for lists).\n\n"
                    f"Question: {sq}\n\n"
                    "Context: This question is part of a deep research on the "
                    f'broader topic: "{query}"'
                )
                resp = self._client.models.generate_content(
                    model=self._model, contents=prompt
                )
                answers[idx] = resp.text.strip()
            except Exception as exc:
                answers[idx] = f"*Research unavailable for this sub-question: {exc}*"

        threads = [
            threading.Thread(target=_research, args=(i, sq))
            for i, sq in enumerate(sub_questions)
        ]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=60)

        context["answers"] = answers
        return self._pass_to_next(context)


# ── Concrete Handler 3: Synthesizer ──────────────────────────────────────────

class SynthesizerHandler(ResearchHandler):
    """
    Step 3 — Synthesize sub-question answers into a structured markdown report.
    Writes context['report'] (str) and context['sections'] (list[dict]).
    This is the terminal handler — it does NOT call _pass_to_next().
    """

    def __init__(self, client, model: str) -> None:
        super().__init__()
        self._client = client
        self._model = model

    def handle(self, context: dict) -> dict:
        query: str = context["query"]
        sub_questions: list[str] = context["sub_questions"]
        answers: list[str | None] = context["answers"]

        # Build the aggregated sub-research block
        sub_research_text = ""
        for i, (sq, ans) in enumerate(zip(sub_questions, answers), 1):
            sub_research_text += (
                f"\n\n### Sub-Question {i}: {sq}\n\n"
                f"{ans or '*No answer generated*'}"
            )

        synthesis_prompt = (
            "You are an expert academic writer. Using the research findings "
            "below, write a comprehensive, well-structured deep research report "
            "on the topic:\n\n"
            f"**Topic: {query}**\n\n"
            f"Research Findings:{sub_research_text}\n\n"
            "Write a full report in markdown with these exact sections:\n"
            "1. ## Executive Summary (2-3 sentences summarizing the entire research)\n"
            "2. ## Introduction (background and importance of the topic)\n"
            "3. ## Key Findings (the main discoveries organized clearly, use subsections with ###)\n"
            "4. ## Analysis & Insights (deeper patterns, implications, and connections between findings)\n"
            "5. ## Conclusion (summary and outlook)\n\n"
            "Use rich markdown formatting: bold key terms, use bullet points "
            "and numbered lists where appropriate, include relevant headers and "
            "subheaders. Make it thorough, insightful, and publication-quality."
        )

        synthesis_response = self._client.models.generate_content(
            model=self._model, contents=synthesis_prompt
        )
        report: str = synthesis_response.text.strip()

        # Extract named sections for structured frontend rendering
        section_patterns = [
            ("Executive Summary", r"## Executive Summary(.*?)(?=## |\Z)"),
            ("Introduction",      r"## Introduction(.*?)(?=## |\Z)"),
            ("Key Findings",      r"## Key Findings(.*?)(?=## |\Z)"),
            ("Analysis & Insights", r"## Analysis & Insights(.*?)(?=## |\Z)"),
            ("Conclusion",        r"## Conclusion(.*?)(?=## |\Z)"),
        ]
        sections: list[dict] = []
        for title, pattern in section_patterns:
            match = re.search(pattern, report, re.DOTALL)
            if match:
                sections.append({"title": title, "content": match.group(1).strip()})

        context["report"] = report
        context["sections"] = sections
        return context  # Terminal — chain ends here
