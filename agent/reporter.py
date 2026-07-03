"""Report generation helpers for MentorScout Agent."""

from __future__ import annotations

import json
from typing import Any

from agent.llm_client import LLMClient
from config import APPLICATION_BRIEF_PATH, REPORT_PATH


def generate_report(
    parsed_page: dict[str, Any],
    structured_info: dict[str, Any],
    user_profile: str,
    url: str,
) -> str:
    """Generate and save the mentor/lab fit report."""
    client = LLMClient()
    if client.mock_mode:
        report = _build_mock_report(parsed_page, structured_info, user_profile, url)
        REPORT_PATH.write_text(report, encoding="utf-8")
        return report

    system_prompt = (
        "You write concise, structured research internship fit-analysis reports. "
        "Use Markdown headings and practical recommendations."
    )
    user_prompt = (
        "Generate a MentorScout Agent report.\n\n"
        f"URL: {url}\n\n"
        f"Applicant profile:\n{user_profile}\n\n"
        "Structured extracted info:\n"
        f"{json.dumps(structured_info, ensure_ascii=False, indent=2)}\n\n"
        "Parsed page title and evidence:\n"
        f"Title: {parsed_page.get('title')}\n"
        f"Keywords: {parsed_page.get('keywords', [])[:20]}\n"
        f"Possible papers: {parsed_page.get('possible_papers', [])[:10]}\n"
        f"Recruitment snippets: {parsed_page.get('recruitment_snippets', [])[:8]}\n\n"
        "Include sections: Overview, Extracted Research Directions, Representative Papers, "
        "Recruitment Signals, Fit Analysis, Risks / Unknowns, Suggested Next Steps."
    )
    report = client.complete(system_prompt=system_prompt, user_prompt=user_prompt)
    REPORT_PATH.write_text(report, encoding="utf-8")
    return report


def generate_application_brief(
    structured_info: dict[str, Any],
    user_profile: str,
    url: str,
) -> str:
    """Generate and save an application preparation brief."""
    client = LLMClient()
    if client.mock_mode:
        brief = _build_mock_application_brief(structured_info, user_profile, url)
        APPLICATION_BRIEF_PATH.write_text(brief, encoding="utf-8")
        return brief

    system_prompt = (
        "You create application briefs for research internship outreach. "
        "Make the brief concrete, honest, and preparation-oriented."
    )
    user_prompt = (
        "Generate an application brief for contacting a mentor/lab.\n\n"
        f"URL: {url}\n\n"
        f"Applicant profile:\n{user_profile}\n\n"
        "Structured extracted info:\n"
        f"{json.dumps(structured_info, ensure_ascii=False, indent=2)}\n\n"
        "Include sections: Positioning, Matching Points, Gaps To Prepare, "
        "Suggested Email Outline, Questions To Ask."
    )
    brief = client.complete(system_prompt=system_prompt, user_prompt=user_prompt)
    APPLICATION_BRIEF_PATH.write_text(brief, encoding="utf-8")
    return brief


def _build_mock_report(
    parsed_page: dict[str, Any],
    structured_info: dict[str, Any],
    user_profile: str,
    url: str,
) -> str:
    """Build a deterministic but page-aware report when no API key is available."""
    directions = _markdown_list(structured_info.get("research_directions", []))
    papers = _markdown_list(structured_info.get("representative_papers", []))
    recruitment = _markdown_list(structured_info.get("recruitment_info", []))
    keywords = ", ".join(structured_info.get("keywords", [])[:12]) or "No keywords extracted"
    title = parsed_page.get("title") or "Unknown page title"

    return f"""# Mentor / Lab Fit Report

## Overview

- URL: {url}
- Page title: {title}
- Mode: mock LLM, using parsed page signals

## Extracted Research Directions

{directions}

## Representative Papers

{papers}

## Recruitment Signals

{recruitment}

## Keyword Signals

{keywords}

## Fit Analysis

The applicant profile mentions Agent systems, tool calling, automated workflows, MLSys, and AI systems. This is a strong starting match if the extracted directions and keywords are representative of the lab's current work.

## Risks / Unknowns

- This mock report uses rule-based extraction and does not verify citations.
- JavaScript-heavy pages, PDFs, or image-only content may be missed.
- A real LLM call or manual review should be used before sending an application email.

## Suggested Next Steps

- Read the listed papers or the lab's latest publication page.
- Prepare a concise explanation of this MentorScout Agent demo.
- Ask what small tool, benchmark, or reproduction task would be useful as a first contribution.
"""


def _build_mock_application_brief(
    structured_info: dict[str, Any],
    user_profile: str,
    url: str,
) -> str:
    """Build a page-aware application brief without calling an external LLM."""
    directions = _markdown_list(structured_info.get("research_directions", []))
    recruitment = _markdown_list(structured_info.get("recruitment_info", []))

    return f"""# Application Brief

## Positioning

I am interested in contributing to agent systems and AI systems research through concrete engineering work: reading papers, reproducing results, implementing tools/skills, and building agent harness traces.

## Matching Points

{directions}

## Recruitment / Contact Signals

{recruitment}

## Suggested Email Outline

- Briefly introduce background: Tsinghua Weiyang College, mathematical foundations and software engineering, interest in Agent systems and MLSys.
- Mention this MentorScout Agent demo as evidence of understanding basic agent harness workflow.
- Connect interests to the lab directions above.
- Ask whether there is a suitable reading, reproduction, or tooling task for a research internship start.

## Questions To Ask

- Which current project needs reliable engineering support?
- Are there papers, repos, or benchmarks I should read first?
- Would implementing tools, traces, or evaluation scripts be a useful first contribution?

## Source

{url}
"""


def _markdown_list(items: list[str]) -> str:
    if not items:
        return "- No strong signal extracted."
    return "\n".join(f"- {item}" for item in items)
