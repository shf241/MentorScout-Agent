"""Plan executor and trace recorder for MentorScout Agent."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

from agent.llm_client import extract_structured_info
from agent.reporter import generate_application_brief, generate_report
from config import TRACE_PATH
from tools.html_parser import parse_html
from tools.web_fetcher import fetch_webpage


class AgentExecutor:
    """Execute planned steps and save a readable JSON trace."""

    def __init__(self) -> None:
        self.trace: list[dict[str, Any]] = []
        self.errors: list[str] = []

    def run(self, plan: list[dict[str, Any]], context: dict[str, Any]) -> dict[str, Any]:
        """Run the fixed plan and persist trace after every step."""
        state = dict(context)

        for step in plan:
            step_name = step["step_name"]
            tool_name = step["tool_name"]

            try:
                if step_name == "fetch_webpage":
                    output = fetch_webpage(state["url"])
                    state["fetched_page"] = output
                    status = "success" if output.get("ok") else "error"
                    if not output.get("ok"):
                        self.errors.append(output.get("error", "Failed to fetch webpage."))
                    self._record(step_name, tool_name, {"url": state["url"]}, output, status)

                elif step_name == "parse_html":
                    fetched_page = state.get("fetched_page", {})
                    output = parse_html(fetched_page.get("html", ""), source_url=state["url"])
                    state["parsed_page"] = output
                    status = "success" if output.get("text") else "warning"
                    if status == "warning":
                        self.errors.append("Parsed page text is empty or very limited.")
                    self._record(
                        step_name,
                        tool_name,
                        {"html_length": len(fetched_page.get("html", ""))},
                        output,
                        status,
                    )

                elif step_name == "extract_info":
                    output = extract_structured_info(
                        parsed_page=state.get("parsed_page", {}),
                        user_profile=state["user_profile"],
                    )
                    state["structured_info"] = output
                    self._record(
                        step_name,
                        tool_name,
                        {
                            "parsed_title": state.get("parsed_page", {}).get("title"),
                            "profile_length": len(state["user_profile"]),
                        },
                        output,
                        "success",
                    )

                elif step_name == "generate_report":
                    output = generate_report(
                        parsed_page=state.get("parsed_page", {}),
                        structured_info=state.get("structured_info", {}),
                        user_profile=state["user_profile"],
                        url=state["url"],
                    )
                    self._record(
                        step_name,
                        tool_name,
                        {"url": state["url"]},
                        {"path": str(TRACE_PATH.parent / "report.md"), "characters": len(output)},
                        "success",
                    )

                elif step_name == "generate_application_brief":
                    output = generate_application_brief(
                        structured_info=state.get("structured_info", {}),
                        user_profile=state["user_profile"],
                        url=state["url"],
                    )
                    self._record(
                        step_name,
                        tool_name,
                        {"url": state["url"]},
                        {"path": str(TRACE_PATH.parent / "application_brief.md"), "characters": len(output)},
                        "success",
                    )

                else:
                    message = f"Unknown step: {step_name}"
                    self.errors.append(message)
                    self._record(step_name, tool_name, {}, {"error": message}, "error")

            except Exception as exc:
                message = f"{step_name} failed: {exc}"
                self.errors.append(message)
                self._record(step_name, tool_name, {}, {"error": str(exc)}, "error")

        self._save_trace()
        return {"state": state, "trace": self.trace, "errors": self.errors}

    def _record(
        self,
        step_name: str,
        tool_name: str,
        tool_input: dict[str, Any],
        output: Any,
        status: str,
    ) -> None:
        """Append one trace entry and save immediately for easier debugging."""
        self.trace.append(
            {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "step_name": step_name,
                "tool_name": tool_name,
                "input": tool_input,
                "output_summary": self._summarize_output(output),
                "status": status,
            }
        )
        self._save_trace()

    def _save_trace(self) -> None:
        TRACE_PATH.parent.mkdir(parents=True, exist_ok=True)
        TRACE_PATH.write_text(
            json.dumps(self.trace, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def _summarize_output(self, output: Any) -> Any:
        """Keep trace readable by summarizing large outputs."""
        if isinstance(output, dict):
            summary: dict[str, Any] = {}
            for key, value in output.items():
                if isinstance(value, str):
                    summary[key] = value[:500] + ("..." if len(value) > 500 else "")
                elif isinstance(value, list):
                    summary[key] = value[:10]
                    if len(value) > 10:
                        summary[f"{key}_count"] = len(value)
                else:
                    summary[key] = value
            return summary
        if isinstance(output, str):
            return output[:800] + ("..." if len(output) > 800 else "")
        return output
