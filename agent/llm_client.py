"""LLM client with OpenAI and mock modes.

The rest of the agent calls this module instead of depending on a specific
LLM SDK. If OPENAI_API_KEY is missing, deterministic mock content is returned
so the project remains runnable in demos and offline reviews.
"""

from __future__ import annotations

import json
import os
from typing import Any

import requests

from config import DEFAULT_MODEL, OPENAI_API_URL, REQUEST_TIMEOUT_SECONDS


class LLMClient:
    """Small wrapper around OpenAI Chat Completions with a mock fallback."""

    def __init__(self, model: str = DEFAULT_MODEL) -> None:
        self.model = model
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.mock_mode = not bool(self.api_key)

    def complete(self, system_prompt: str, user_prompt: str) -> str:
        """Generate text using OpenAI if configured, otherwise use mock text."""
        if self.mock_mode:
            return self._mock_complete(system_prompt, user_prompt)

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.2,
        }

        try:
            response = requests.post(
                OPENAI_API_URL,
                headers=headers,
                json=payload,
                timeout=REQUEST_TIMEOUT_SECONDS,
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"].strip()
        except Exception as exc:
            return (
                "LLM call failed. Falling back to mock-style response.\n\n"
                f"Error: {exc}\n\n"
                + self._mock_complete(system_prompt, user_prompt)
            )

    def _mock_complete(self, system_prompt: str, user_prompt: str) -> str:
        """Return deterministic demo text based on the requested task."""
        lowered = system_prompt.lower() + "\n" + user_prompt.lower()

        if "structured json" in lowered:
            return json.dumps(
                {
                    "research_directions": [
                        "Agent systems and tool-use workflows",
                        "AI systems / MLSys infrastructure",
                        "Automated research assistance and evaluation",
                    ],
                    "representative_papers": [
                        "Example paper title detected from homepage or lab profile",
                        "A Systems View of Agent Harness Design",
                    ],
                    "recruitment_info": [
                        "Look for project openings, internship notes, or contact instructions on the homepage.",
                    ],
                    "keywords": [
                        "agent",
                        "tool calling",
                        "workflow automation",
                        "AI systems",
                        "research internship",
                    ],
                    "fit_summary": "The applicant profile shows a good starting fit for agent harness work because it combines software engineering, mathematical foundations, and interest in AI systems.",
                },
                ensure_ascii=False,
                indent=2,
            )

        if "application brief" in lowered:
            return """# Application Brief

## Positioning

I am interested in starting from concrete engineering and reading tasks: reproducing papers, implementing tools/skills, building evaluation traces, and improving the agent harness.

## Talking Points

- Emphasize interest in Agent systems, tool calling, automated workflows, MLSys, and AI systems.
- Explain that this demo is intentionally small but complete: plan, tool execution, parsing, LLM synthesis, and trace logging.
- Ask what current lab projects need reliable engineering support.

## Questions To Ask

- Which agent harness capabilities are most valuable for current lab work?
- Are there existing benchmarks, tools, or papers I should read first?
- What would be a useful first two-week contribution?
"""

        return """# Mentor / Lab Fit Report

## Summary

This mock report demonstrates the expected structure. With an API key, the LLM will generate a page-specific analysis based on parsed homepage content and the applicant profile.

## Research Fit

The applicant's interests in Agent systems, tool calling, automated workflows, MLSys, and AI systems are directionally aligned with a lab that studies agent harnesses or AI infrastructure.

## Evidence From Page

- Parsed homepage title, visible text, links, and paper-like items are used as evidence.
- Recruitment information is searched through simple keyword heuristics.

## Suggested Preparation

- Read recent lab papers.
- Prepare a short explanation of this demo.
- Identify one concrete harness-related improvement to propose.
"""


def extract_structured_info(parsed_page: dict[str, Any], user_profile: str) -> dict[str, Any]:
    """Ask the LLM layer to organize parsed page information into JSON."""
    client = LLMClient()
    if client.mock_mode:
        keywords = parsed_page.get("keywords", [])[:10]
        possible_papers = parsed_page.get("possible_papers", [])[:5]
        recruitment_snippets = parsed_page.get("recruitment_snippets", [])[:5]
        directions = _infer_mock_research_directions(keywords, parsed_page.get("text", ""))
        return {
            "research_directions": directions,
            "representative_papers": possible_papers,
            "recruitment_info": recruitment_snippets,
            "keywords": keywords,
            "fit_summary": (
                "Mock mode summary based on parsed page signals: the applicant profile "
                "matches best where the page emphasizes agent systems, tools, workflows, "
                "MLSys, AI systems, or reproducible evaluation."
            ),
            "mock_mode": True,
        }

    page_digest = {
        "title": parsed_page.get("title"),
        "keywords": parsed_page.get("keywords", [])[:25],
        "possible_papers": parsed_page.get("possible_papers", [])[:15],
        "recruitment_snippets": parsed_page.get("recruitment_snippets", [])[:10],
        "text_excerpt": parsed_page.get("text", "")[:6000],
    }

    system_prompt = (
        "You extract mentor/lab information for research internship preparation. "
        "Return structured JSON only."
    )
    user_prompt = (
        "Applicant profile:\n"
        f"{user_profile}\n\n"
        "Parsed homepage digest:\n"
        f"{json.dumps(page_digest, ensure_ascii=False, indent=2)}\n\n"
        "Return structured JSON with keys: research_directions, representative_papers, "
        "recruitment_info, keywords, fit_summary."
    )
    raw = client.complete(system_prompt=system_prompt, user_prompt=user_prompt)

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {
            "research_directions": [],
            "representative_papers": parsed_page.get("possible_papers", [])[:5],
            "recruitment_info": parsed_page.get("recruitment_snippets", [])[:5],
            "keywords": parsed_page.get("keywords", [])[:10],
            "fit_summary": raw,
            "raw_llm_output": raw,
        }


def _infer_mock_research_directions(keywords: list[str], text: str) -> list[str]:
    """Infer simple research directions from parsed page signals in mock mode."""
    lowered = " ".join(keywords).lower() + " " + text.lower()
    directions = []
    if any(term in lowered for term in ["agent", "tool", "workflow", "harness"]):
        directions.append("Agent systems, tool calling, and workflow harnesses")
    if any(term in lowered for term in ["mlsys", "systems", "runtime", "osdi"]):
        directions.append("AI systems / MLSys infrastructure")
    if any(term in lowered for term in ["architecture", "compiler", "isca", "micro"]):
        directions.append("Computer architecture and compiler support for AI")
    if any(term in lowered for term in ["evaluation", "benchmark", "reproducible"]):
        directions.append("Evaluation and reproducibility for AI agents")
    return directions or ["Research directions need manual verification from the homepage"]
