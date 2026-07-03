"""Skill for building a structured profile from a lab or mentor homepage."""

from __future__ import annotations

from typing import Any

from skills.base import BaseSkill
from tools.html_parser import parse_html
from tools.web_fetcher import fetch_webpage


class LabProfileSkill(BaseSkill):
    """Fetch and parse a lab homepage into a compact profile."""

    name = "LabProfileSkill"
    description = "Fetch a lab homepage and extract title, links, papers, recruiting snippets, and keywords."
    input_schema = {
        "lab_url": "string URL for a mentor or lab homepage",
    }
    output_schema = {
        "status": "success | warning | error",
        "lab_profile": {
            "url": "source URL",
            "title": "page title",
            "headings": "list of heading strings",
            "links": "list of link dictionaries",
            "candidate_papers": "list of paper-like strings",
            "recruiting_snippets": "list of recruiting-related snippets",
            "keywords": "list of keyword strings",
            "raw_text_preview": "short text preview",
            "content_summary": "compact extraction summary",
        },
        "error": "optional error message",
    }

    def run(self, **kwargs: Any) -> dict[str, Any]:
        lab_url = str(kwargs.get("lab_url", "")).strip()
        if not lab_url:
            return {
                "status": "error",
                "error": "Missing required input: lab_url",
                "lab_profile": self._empty_profile(""),
            }

        fetched_page = fetch_webpage(lab_url)
        parsed_page = parse_html(fetched_page.get("html", ""), source_url=lab_url)
        lab_profile = self._build_lab_profile(lab_url, fetched_page, parsed_page)

        if not fetched_page.get("ok"):
            return {
                "status": "error",
                "error": fetched_page.get("error", "Failed to fetch webpage."),
                "lab_profile": lab_profile,
                "fetch_metadata": self._fetch_metadata(fetched_page),
                "parsed_page": parsed_page,
            }

        status = "success" if parsed_page.get("text") else "warning"
        result: dict[str, Any] = {
            "status": status,
            "lab_profile": lab_profile,
            "fetch_metadata": self._fetch_metadata(fetched_page),
            "parsed_page": parsed_page,
        }
        if status == "warning":
            result["error"] = "Parsed page text is empty or very limited."
        return result

    def _build_lab_profile(
        self,
        lab_url: str,
        fetched_page: dict[str, Any],
        parsed_page: dict[str, Any],
    ) -> dict[str, Any]:
        text = parsed_page.get("text", "")
        return {
            "url": lab_url,
            "final_url": fetched_page.get("final_url", lab_url),
            "title": parsed_page.get("title", ""),
            "headings": parsed_page.get("headings", []),
            "links": parsed_page.get("links", []),
            "candidate_papers": parsed_page.get("possible_papers", []),
            "recruiting_snippets": parsed_page.get("recruitment_snippets", []),
            "keywords": parsed_page.get("keywords", []),
            "raw_text_preview": text[:800],
            "content_summary": self._content_summary(parsed_page),
        }

    def _empty_profile(self, lab_url: str) -> dict[str, Any]:
        return {
            "url": lab_url,
            "title": "",
            "headings": [],
            "links": [],
            "candidate_papers": [],
            "recruiting_snippets": [],
            "keywords": [],
            "raw_text_preview": "",
            "content_summary": "No content extracted.",
        }

    def _content_summary(self, parsed_page: dict[str, Any]) -> str:
        return (
            f"title={parsed_page.get('title', '')!r}; "
            f"headings={len(parsed_page.get('headings', []))}; "
            f"links={len(parsed_page.get('links', []))}; "
            f"candidate_papers={len(parsed_page.get('possible_papers', []))}; "
            f"recruiting_snippets={len(parsed_page.get('recruitment_snippets', []))}; "
            f"keywords={len(parsed_page.get('keywords', []))}"
        )

    def _fetch_metadata(self, fetched_page: dict[str, Any]) -> dict[str, Any]:
        return {
            "ok": fetched_page.get("ok", False),
            "url": fetched_page.get("url"),
            "final_url": fetched_page.get("final_url"),
            "status_code": fetched_page.get("status_code"),
            "content_type": fetched_page.get("content_type"),
            "text_length": fetched_page.get("text_length", 0),
        }
