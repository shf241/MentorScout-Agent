"""Command line entry point for MentorScout Agent."""

import argparse
import sys
from pathlib import Path

from agent.executor import AgentExecutor
from agent.planner import build_plan
from config import APPLICATION_BRIEF_PATH, OUTPUT_DIR, REPORT_PATH, TRACE_PATH


def read_text_file(path: Path) -> str:
    """Read a UTF-8 text file and return stripped content."""
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    return path.read_text(encoding="utf-8").strip()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="MentorScout Agent: analyze mentor/lab homepage fit for research internship applications."
    )
    url_group = parser.add_mutually_exclusive_group(required=True)
    url_group.add_argument("--url", help="Mentor or lab homepage URL.")
    url_group.add_argument("--url-file", help="Text file containing the mentor or lab homepage URL.")
    parser.add_argument(
        "--profile",
        required=True,
        help="Path to a text file containing the applicant background profile.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    try:
        url = args.url or read_text_file(Path(args.url_file))
        user_profile = read_text_file(Path(args.profile))
    except Exception as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2

    context = {
        "url": url.strip(),
        "user_profile": user_profile,
    }

    plan = build_plan()
    executor = AgentExecutor()
    result = executor.run(plan=plan, context=context)

    print("MentorScout Agent finished.")
    print(f"Trace: {TRACE_PATH}")
    print(f"Report: {REPORT_PATH}")
    print(f"Application brief: {APPLICATION_BRIEF_PATH}")

    if result.get("errors"):
        print("\nCompleted with warnings:")
        for error in result["errors"]:
            print(f"- {error}")
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
