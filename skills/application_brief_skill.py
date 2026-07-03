"""Skill for generating an application preparation brief."""

from __future__ import annotations

from typing import Any

from agent.llm_client import extract_structured_info
from agent.reporter import generate_application_brief
from skills.base import BaseSkill


class ApplicationBriefSkill(BaseSkill):
    """Generate an application preparation brief from lab signals and a profile."""

    name = "ApplicationBriefSkill"
    description = "Create an application preparation brief from a lab profile and applicant background."
    input_schema = {
        "lab_profile": "dictionary produced by LabProfileSkill",
        "user_profile": "string applicant background",
    }
    output_schema = {
        "application_brief": "full Markdown brief",
        "matching_points": "list of extracted matching research directions",
        "background_to_highlight": "list of applicant strengths to highlight",
        "skills_to_improve": "list of preparation gaps",
        "possible_entry_points": "list of low-friction contribution entry points",
        "questions_to_ask": "list of questions for mentor or senior students",
        "full_text": "same as application_brief, kept for downstream compatibility",
    }

    def run(self, **kwargs: Any) -> dict[str, Any]:
        lab_profile = kwargs.get("lab_profile", {})
        user_profile = str(kwargs.get("user_profile", ""))
        structured_info = kwargs.get("structured_info")

        if not isinstance(lab_profile, dict):
            return {"status": "error", "error": "lab_profile must be a dictionary"}
        if not user_profile:
            return {"status": "error", "error": "Missing required input: user_profile"}

        parsed_page = self._parsed_page_from_lab_profile(lab_profile)
        if structured_info is None:
            structured_info = extract_structured_info(parsed_page=parsed_page, user_profile=user_profile)

        brief = generate_application_brief(
            structured_info=structured_info,
            user_profile=user_profile,
            url=str(lab_profile.get("url", "")),
        )

        return {
            "status": "success",
            "application_brief": brief,
            "matching_points": structured_info.get("research_directions", []),
            "background_to_highlight": self._background_to_highlight(user_profile),
            "skills_to_improve": self._skills_to_improve(structured_info),
            "possible_entry_points": self._possible_entry_points(structured_info),
            "questions_to_ask": [
                "Which current project needs reliable engineering support?",
                "Are there papers, repos, or benchmarks I should read first?",
                "Would implementing tools, traces, or evaluation scripts be a useful first contribution?",
            ],
            "full_text": brief,
            "structured_info": structured_info,
        }

    def _parsed_page_from_lab_profile(self, lab_profile: dict[str, Any]) -> dict[str, Any]:
        return {
            "title": lab_profile.get("title", ""),
            "headings": lab_profile.get("headings", []),
            "links": lab_profile.get("links", []),
            "possible_papers": lab_profile.get("candidate_papers", []),
            "recruitment_snippets": lab_profile.get("recruiting_snippets", []),
            "keywords": lab_profile.get("keywords", []),
            "text": lab_profile.get("raw_text_preview", ""),
        }

    def _background_to_highlight(self, user_profile: str) -> list[str]:
        highlights = []
        lowered = user_profile.lower()
        if "agent" in lowered:
            highlights.append("Interest in Agent systems and tool-use workflows")
        if "mlsys" in lowered or "ai 系统" in user_profile:
            highlights.append("Interest in MLSys and AI systems")
        if "软件工程" in user_profile or "software" in lowered:
            highlights.append("Software engineering background for implementation work")
        if "数学" in user_profile or "math" in lowered:
            highlights.append("Mathematical foundation for reading technical papers")
        return highlights or ["Motivation to start from reading, reproduction, and tool implementation"]

    def _skills_to_improve(self, structured_info: dict[str, Any]) -> list[str]:
        gaps = [
            "Read the lab's recent papers and summarize one possible reproduction task",
            "Prepare a concise explanation of this Agent Harness demo",
            "Add citation checking before relying on extracted paper titles",
        ]
        if not structured_info.get("representative_papers"):
            gaps.append("Find representative papers through the lab publication page or scholarly search")
        return gaps

    def _possible_entry_points(self, structured_info: dict[str, Any]) -> list[str]:
        entry_points = [
            "Implement small tools or skills for an existing agent workflow",
            "Build trace logging and evaluation scripts for tool-calling experiments",
            "Reproduce a paper or benchmark related to agent harnesses or AI systems",
        ]
        if structured_info.get("recruitment_info"):
            entry_points.append("Use the extracted recruiting signals to ask about a suitable starter task")
        return entry_points
