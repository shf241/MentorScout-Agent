"""Web fetching tool for MentorScout Agent."""

from __future__ import annotations

from typing import Any

import requests

from config import REQUEST_TIMEOUT_SECONDS


def fetch_webpage(url: str) -> dict[str, Any]:
    """Fetch a webpage and return HTML plus request metadata.

    Network failures are returned as structured error data so the executor can
    write them into the trace without crashing the entire demo.
    """
    headers = {
        "User-Agent": "MentorScout-Agent/0.1 (+https://github.com/demo/mentorscout-agent)"
    }

    try:
        response = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT_SECONDS)
        response.raise_for_status()
        return {
            "ok": True,
            "url": url,
            "final_url": response.url,
            "status_code": response.status_code,
            "content_type": response.headers.get("content-type", ""),
            "html": response.text,
            "text_length": len(response.text),
        }
    except requests.RequestException as exc:
        return {
            "ok": False,
            "url": url,
            "error": str(exc),
            "html": "",
            "text_length": 0,
        }
