"""Skill registry for MentorScout Agent."""

from __future__ import annotations

from typing import Any

from skills.application_brief_skill import ApplicationBriefSkill
from skills.base import BaseSkill
from skills.lab_profile_skill import LabProfileSkill


class SkillRegistry:
    """Simple in-process registry for reusable agent skills."""

    def __init__(self) -> None:
        self._skills: dict[str, BaseSkill] = {}

    def register(self, skill: BaseSkill) -> None:
        self._skills[skill.name] = skill

    def get(self, name: str) -> BaseSkill:
        if name not in self._skills:
            available = ", ".join(sorted(self._skills)) or "none"
            raise KeyError(f"Unknown skill: {name}. Available skills: {available}")
        return self._skills[name]

    def list_skills(self) -> list[dict[str, Any]]:
        return [skill.metadata() for skill in self._skills.values()]


def build_default_registry() -> SkillRegistry:
    """Register all built-in MentorScout skills."""
    registry = SkillRegistry()
    registry.register(LabProfileSkill())
    registry.register(ApplicationBriefSkill())
    return registry
