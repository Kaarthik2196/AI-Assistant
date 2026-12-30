"""
ai_providers/base.py — GoF: Strategy (abstract interface)
Copied from monolith. Unchanged.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class AIResult:
    text: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    cost: float = 0.0


class AIProvider(ABC):
    @property
    @abstractmethod
    def model_name(self) -> str: ...

    @abstractmethod
    def generate(self, message: str, documents: list | None = None) -> AIResult: ...
