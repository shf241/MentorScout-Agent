"""Plan executor and trace recorder for MentorScout Agent."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

from agent.llm_client import extract_structured_info
from agent.reporter import generate_report
from config import TRACE_PATH
from skills.skill_registry import SkillRegistry, build_default_registry


class AgentExecutor:
    """Execute planned steps through the skill registry and save trace."""

    def __init__(self, skill_registry: SkillRegistry | None = None) -> None:
        self.trace: list[dict[str, Any]] = []
        self.errors: list[str] = []
        self.skill_registry = skill_registry or build_default_registry()

    def run(self, plan: list[dict[str, Any]], context: dict[str, Any]) -> dict[str, Any]:
        """Run the fixed plan and persist trace after every step."""
        state = dict(context)

        for step in plan:
            step_name = step["step_name"]
            skill_name = step.get("skill_name", step.get("tool_name", "unknown"))

            try:
                if step_name == "build_lab_profile":
                    skill = self.skill_registry.get("LabProfileSkill")
                    output = skill.run(lab_url=state["url"])
                    state["lab_profile"] = output.get("lab_profile", {})
                    state["parsed_page"] = output.get("parsed_page", {})
                    status = output.get("status", "error")
                    if status != "success":
                        self.errors.append(output.get("error", "Lab profile extraction produced a warning."))
                    self._record(step_name, skill.name, {"lab_url": state["url"]}, output, status)

                elif step_name == "extract_info":
                    output = extract_structured_info(
                        parsed_page=state.get("parsed_page", {}),
                        user_profile=state["user_profile"],
                    )
                    state["structured_info"] = output
                    self._record(
                        step_name,
                        skill_name,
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
                        skill_name,
                        {"url": state["url"]},
                        {"path": str(TRACE_PATH.parent / "report.md"), "characters": len(output)},
                        "success",
                    )

                elif step_name == "generate_application_brief":
                    skill = self.skill_registry.get("ApplicationBriefSkill")
                    output = skill.run(
                        lab_profile=state.get("lab_profile", {}),
                        structured_info=state.get("structured_info", {}),
                        user_profile=state["user_profile"],
                    )
                    state["application_brief_result"] = output
                    status = output.get("status", "error")
                    if status != "success":
                        self.errors.append(output.get("error", "Application brief skill failed."))
                    self._record(
                        step_name,
                        skill.name,
                        {
                            "lab_profile_title": state.get("lab_profile", {}).get("title"),
                            "profile_length": len(state["user_profile"]),
                        },
                        {
                            **output,
                            "path": str(TRACE_PATH.parent / "application_brief.md"),
                            "characters": len(output.get("application_brief", "")),
                        },
                        status,
                    )

                else:
                    message = f"Unknown step: {step_name}"
                    self.errors.append(message)
                    self._record(step_name, skill_name, {}, {"error": message}, "error")

            except Exception as exc:
                message = f"{step_name} failed: {exc}"
                self.errors.append(message)
                self._record(step_name, skill_name, {}, {"error": str(exc)}, "error")

        self._save_trace()
        return {"state": state, "trace": self.trace, "errors": self.errors}

    def _record(
        self,
        step_name: str,
        skill_name: str,
        skill_input: dict[str, Any],
        output: Any,
        status: str,
    ) -> None:
        """Append one trace entry and save immediately for easier debugging."""
        self.trace.append(
            {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "step_name": step_name,
                "skill_name": skill_name,
                "input": skill_input,
                "output_summary": self._summarize_output(output),
                "status": status,
                "error": output.get("error") if isinstance(output, dict) else None,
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
                elif isinstance(value, dict):
                    summary[key] = self._summarize_output(value)
                else:
                    summary[key] = value
            return summary
        if isinstance(output, str):
            return output[:800] + ("..." if len(output) > 800 else "")
        return output
