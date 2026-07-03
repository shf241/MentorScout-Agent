"""Base interface for reusable MentorScout agent skills."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class BaseSkill(ABC):
    """Small interface for skills that can be called by the executor."""

    name: str = "base_skill"
    description: str = "Base skill interface."
    input_schema: dict[str, Any] = {}
    output_schema: dict[str, Any] = {}

    @abstractmethod
    def run(self, **kwargs: Any) -> dict[str, Any]:
        """Execute the skill and return a trace-friendly dictionary."""
        raise NotImplementedError

    def metadata(self) -> dict[str, Any]:
        """Return registry metadata for this skill."""
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": self.input_schema,
            "output_schema": self.output_schema,
        }
