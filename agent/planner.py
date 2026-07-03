"""Fixed planner for the MentorScout Agent demo.

The planner is intentionally simple: it returns a transparent sequence of
steps that can be inspected in the trace. This keeps the demo focused on the
agent harness loop rather than hidden framework behavior.
"""


def build_plan() -> list[dict]:
    """Return the fixed task plan for analyzing a mentor or lab homepage."""
    return [
        {
            "step_name": "build_lab_profile",
            "skill_name": "LabProfileSkill",
            "description": "Fetch and parse the mentor or lab homepage into a reusable lab profile.",
        },
        {
            "step_name": "extract_info",
            "skill_name": "llm_client.extract_structured_info",
            "description": "Use the LLM layer to organize research directions, papers, recruitment info, and keywords.",
        },
        {
            "step_name": "generate_report",
            "skill_name": "reporter.generate_report",
            "description": "Generate a structured fit-analysis report.",
        },
        {
            "step_name": "generate_application_brief",
            "skill_name": "ApplicationBriefSkill",
            "description": "Generate application preparation notes through a reusable skill.",
        },
    ]
