# MentorScout Agent

MentorScout Agent is a lightweight Agent Harness demo for research internship preparation. It takes a mentor or lab homepage URL plus a short applicant profile, then runs a transparent workflow for webpage fetching, HTML parsing, research signal extraction, fit-report generation, application brief generation, and trace logging.

The project is intentionally small. Its goal is not to replace manual research or build a production crawler, but to demonstrate a clear agent workflow with tools, state passing, an LLM backend, and inspectable execution traces.

## Project Overview

Given:

- a mentor or lab homepage URL
- an applicant background profile

MentorScout Agent generates:

- `outputs/report.md`: a structured mentor/lab fit report
- `outputs/application_brief.md`: communication and preparation notes
- `outputs/trace.json`: a step-by-step execution trace

The repository also includes committed sample outputs:

- `outputs/sample_trace.json`
- `outputs/sample_report.md`
- `outputs/sample_application_brief.md`

## Motivation

This project was built as a first Agent / Agent Harness demo for research internship applications. The core idea is to show that a broad task such as "analyze this lab and prepare application notes" can be decomposed into observable steps:

1. Plan the workflow.
2. Call external tools.
3. Parse and structure observations.
4. Use an LLM or local mock backend for synthesis.
5. Save trace logs for debugging and result inspection.

## Architecture

```text
main.py
  -> agent/planner.py       fixed task plan
  -> agent/executor.py      skill execution, state passing, trace logging
  -> skills/skill_registry.py
  -> skills/lab_profile_skill.py
  -> skills/application_brief_skill.py
  -> tools/web_fetcher.py   webpage fetching tool
  -> tools/html_parser.py   HTML parsing and heuristic extraction tool
  -> agent/llm_client.py    OpenAI API or mock LLM backend
  -> agent/reporter.py      report and application brief generation
```

### Harness Roles

- `Planner`: defines the task steps.
- `Skills`: wrap reusable agent capabilities with input and output schemas.
- `Tools`: perform concrete external operations such as fetching and parsing.
- `Executor`: dispatches each step through the skill registry, stores intermediate state, and records trace entries.
- `Reporter`: turns extracted signals into Markdown outputs.
- `Trace Logging`: records `step_name`, `skill_name`, `input`, `output_summary`, `status`, and `error`.
- `LLM Backend`: supports OpenAI API when `OPENAI_API_KEY` is set, and a deterministic mock mode otherwise.

## Agent Skills Design

In this project, a skill is a reusable agent capability with a clear interface. Each skill exposes:

- `name`
- `description`
- `input_schema`
- `output_schema`
- `run(**kwargs)`

This keeps the Agent Harness explicit: the planner defines what should happen, the executor asks the skill registry for the right skill, the skill performs tool calling or LLM-backed synthesis, and trace logging records what happened.

### Why Skills

Wrapping abilities as reusable agent skills makes the demo less like a one-off script and more like a small Agent Harness. It separates "what capability exists" from "when the executor calls it." This also makes it easier to add future MCP tool wrapper skills without changing the CLI or rewriting the executor.

### Built-In Skills

`LabProfileSkill` takes `lab_url` as input. It calls `tools/web_fetcher.py` and `tools/html_parser.py`, then returns a trace-friendly `lab_profile` containing:

- `url`
- `title`
- `headings`
- `links`
- `candidate_papers`
- `recruiting_snippets`
- `keywords`
- `raw_text_preview`
- `content_summary`

`ApplicationBriefSkill` takes `lab_profile` and `user_profile` as input. It uses the existing mock LLM backend or OpenAI-backed logic through `llm_client` and `reporter`, then returns:

- `application_brief`
- `matching_points`
- `background_to_highlight`
- `skills_to_improve`
- `possible_entry_points`
- `questions_to_ask`
- `full_text`

### Skill Registry

`skills/skill_registry.py` registers available skills and lets the executor retrieve them by name. Each registered skill exposes metadata, including `input_schema` and `output_schema`, so the harness can list or inspect capabilities in a consistent way.

### Trace Logging

The trace records skill execution directly. A trace item includes:

- `step_name`
- `skill_name`
- `input`
- `output_summary`
- `status`
- `error`

This makes the flow observable: a reader can see when `LabProfileSkill` fetched and parsed the page, and when `ApplicationBriefSkill` generated the preparation brief.

### Future MCP Tool Wrapper

A future MCP tool wrapper could be added as another skill, for example `PaperSearchSkill`, `PdfParserSkill`, or `CitationCheckSkill`. The executor would still call the skill through the registry, while the skill internally talks to MCP tools, browser tools, or external APIs.

## Quick Start

Install dependencies:

```bash
pip install -r requirements.txt
```

Run with a URL:

```bash
python main.py --url "https://example.com" --profile examples/sample_user_profile.txt
```

Or run with a URL file:

```bash
python main.py --url-file examples/sample_url.txt --profile examples/sample_user_profile.txt
```

Optional OpenAI API mode:

```bash
set OPENAI_API_KEY=your_api_key_here
```

On macOS or Linux:

```bash
export OPENAI_API_KEY=your_api_key_here
```

Without an API key, the project runs in mock mode and still completes the full workflow.

## Example Output

Sample trace entry:

```json
{
  "step_name": "build_lab_profile",
  "skill_name": "LabProfileSkill",
  "input": {
    "lab_url": "http://127.0.0.1:8765/sample_lab.html"
  },
  "output_summary": {
    "status": "success",
    "lab_profile": {
      "title": "Sample AI Systems and Agent Lab",
      "candidate_papers": [
        "HarnessBench: Evaluating Tool-Using Language Agents in Realistic Workflows, NeurIPS 2025.",
        "Efficient Runtime Systems for Large Language Model Agents, OSDI 2024."
      ],
      "keywords": ["systems", "agent", "language", "agents", "workflows"]
    }
  },
  "status": "success",
  "error": null
}
```

Sample report excerpt:

```md
## Extracted Research Directions

- Agent systems, tool calling, and workflow harnesses
- AI systems / MLSys infrastructure
- Computer architecture and compiler support for AI
- Evaluation and reproducibility for AI agents

## Suggested Next Steps

- Read the listed papers or the lab's latest publication page.
- Prepare a concise explanation of this MentorScout Agent demo.
- Ask what small tool, benchmark, or reproduction task would be useful as a first contribution.
```

## What This Demonstrates

- A fixed planner that makes the workflow explicit.
- Reusable agent skills through `LabProfileSkill` and `ApplicationBriefSkill`.
- Tool calling through small, testable Python modules.
- Skill registry based execution.
- State passing between steps through the executor.
- Trace logging for observability and debugging.
- A replaceable LLM backend with OpenAI API and mock modes.
- Practical output artifacts for application preparation.

## Limitations

- The planner is fixed, not dynamically generated.
- HTML parsing uses lightweight heuristics and may miss complex page structures.
- JavaScript-rendered pages may not expose useful content through `requests`.
- PDF, image-only, and Google Scholar-style content are not parsed yet.
- Paper extraction and recruitment detection are heuristic and need manual review.
- The mock backend is useful for demos, but it is not a substitute for real model reasoning.
- Citations and factual verification are not implemented.

## Future Work

- Add PDF paper parsing.
- Add search tools for DBLP, Semantic Scholar, or lab publication pages.
- Add citation grounding and result verification.
- Add dynamic planning based on page observations.
- Add MCP tools for browser/search/document workflows.
- Add a Streamlit frontend for interactive use.
- Add multi-mentor comparison and ranking.
