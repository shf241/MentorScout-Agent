"""Project-level configuration for MentorScout Agent."""

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = PROJECT_ROOT / "outputs"
TRACE_PATH = OUTPUT_DIR / "trace.json"
REPORT_PATH = OUTPUT_DIR / "report.md"
APPLICATION_BRIEF_PATH = OUTPUT_DIR / "application_brief.md"

DEFAULT_MODEL = "gpt-4.1-mini"
OPENAI_API_URL = "https://api.openai.com/v1/chat/completions"
REQUEST_TIMEOUT_SECONDS = 15
