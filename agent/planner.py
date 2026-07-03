"""Fixed planner for the MentorScout Agent demo.

The planner is intentionally simple: it returns a transparent sequence of
steps that can be inspected in the trace. This keeps the demo focused on the
agent harness loop rather than hidden framework behavior.
"""


def build_plan() -> list[dict]:
    """Return the fixed task plan for analyzing a mentor or lab homepage."""
    return [
        {
            "step_name": "fetch_webpage",
            "tool_name": "web_fetcher.fetch_webpage",
            "description": "Fetch HTML from the mentor or lab homepage.",
        },
        {
            "step_name": "parse_html",
            "tool_name": "html_parser.parse_html",
            "description": "Extract title, text, links, keywords, and paper-like titles.",
        },
        {
            "step_name": "extract_info",
            "tool_name": "llm_client.extract_structured_info",
            "description": "Use the LLM layer to organize research directions, papers, recruitment info, and keywords.",
        },
        {
            "step_name": "generate_report",
            "tool_name": "reporter.generate_report",
            "description": "Generate a structured fit-analysis report.",
        },
        {
            "step_name": "generate_application_brief",
            "tool_name": "reporter.generate_application_brief",
            "description": "Generate application communication notes and preparation brief.",
        },
    ]
