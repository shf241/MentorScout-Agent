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
  -> agent/executor.py      step execution, state passing, trace logging
  -> tools/web_fetcher.py   webpage fetching
  -> tools/html_parser.py   HTML parsing and heuristic extraction
  -> agent/llm_client.py    OpenAI API or mock LLM backend
  -> agent/reporter.py      report and application brief generation
```

### Harness Roles

- `Planner`: defines the task steps.
- `Tools`: perform concrete external operations such as fetching and parsing.
- `Executor`: dispatches each step, stores intermediate state, and records trace entries.
- `Reporter`: turns extracted signals into Markdown outputs.
- `Trace Logging`: records `step_name`, `tool_name`, `input`, `output_summary`, and `status`.
- `LLM Backend`: supports OpenAI API when `OPENAI_API_KEY` is set, and a deterministic mock mode otherwise.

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
  "step_name": "parse_html",
  "tool_name": "html_parser.parse_html",
  "input": {
    "html_length": 1098
  },
  "output_summary": {
    "title": "Sample AI Systems and Agent Lab",
    "possible_papers": [
      "HarnessBench: Evaluating Tool-Using Language Agents in Realistic Workflows, NeurIPS 2025.",
      "Efficient Runtime Systems for Large Language Model Agents, OSDI 2024."
    ],
    "recruitment_snippets": [
      "Openings We are recruiting motivated undergraduate interns and master students interested in agent harnesses..."
    ],
    "keywords": ["systems", "agent", "language", "agents", "workflows"]
  },
  "status": "success"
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
- Tool calling through small, testable Python modules.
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
