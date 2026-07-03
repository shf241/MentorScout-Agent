"""HTML parsing tool for MentorScout Agent."""

from __future__ import annotations

import re
from collections import Counter
from typing import Any
from urllib.parse import urljoin

from bs4 import BeautifulSoup


RECRUITMENT_TERMS = [
    "recruit",
    "join",
    "opening",
    "intern",
    "student",
    "phd",
    "master",
    "招生",
    "招收",
    "实习",
    "本科生",
    "研究生",
]

STOPWORDS = {
    "about",
    "after",
    "also",
    "and",
    "are",
    "for",
    "from",
    "have",
    "home",
    "http",
    "https",
    "lab",
    "more",
    "our",
    "page",
    "paper",
    "research",
    "the",
    "this",
    "with",
    "www",
}


def parse_html(html: str, source_url: str = "") -> dict[str, Any]:
    """Extract useful text, links, paper-like titles, and keyword signals."""
    soup = BeautifulSoup(html or "", "html.parser")

    for tag in soup(["script", "style", "noscript", "svg"]):
        tag.decompose()

    title = _clean_text(soup.title.get_text(" ")) if soup.title else ""
    text = _clean_text(soup.get_text(" "))
    headings = [_clean_text(tag.get_text(" ")) for tag in soup.find_all(["h1", "h2", "h3"])]
    links = _extract_links(soup, source_url)
    possible_papers = _extract_possible_papers(soup, text)
    recruitment_snippets = _extract_recruitment_snippets(text)
    keywords = _extract_keywords(text)

    return {
        "title": title,
        "headings": [item for item in headings if item][:30],
        "text": text,
        "links": links[:80],
        "possible_papers": possible_papers[:30],
        "recruitment_snippets": recruitment_snippets[:20],
        "keywords": keywords[:30],
        "text_length": len(text),
    }


def _extract_links(soup: BeautifulSoup, source_url: str) -> list[dict[str, str]]:
    links = []
    for tag in soup.find_all("a"):
        href = tag.get("href")
        label = _clean_text(tag.get_text(" "))
        if not href:
            continue
        links.append(
            {
                "text": label[:120],
                "url": urljoin(source_url, href),
            }
        )
    return links


def _extract_possible_papers(soup: BeautifulSoup, text: str) -> list[str]:
    candidates: list[str] = []

    for tag in soup.find_all(["li", "p", "a"]):
        item = _clean_text(tag.get_text(" "))
        if _looks_like_paper_title(item):
            candidates.append(item)

    for line in re.split(r"[\n。；;]", text):
        item = _clean_text(line)
        if _looks_like_paper_title(item):
            candidates.append(item)

    return _deduplicate(candidates)


def _looks_like_paper_title(text: str) -> bool:
    lowered = text.lower()
    if len(text) < 25 or len(text) > 220:
        return False
    if any(term in lowered for term in ["recruiting", "intern", "students should", "how to join"]):
        return False
    paper_signals = [
        "proceedings",
        "conference",
        "journal",
        "arxiv",
        "neurips",
        "icml",
        "iclr",
        "acl",
        "emnlp",
        "sigcomm",
        "osdi",
        "sosp",
        "isca",
        "micro",
        "hpca",
        "paper",
    ]
    title_shape = text.count(" ") >= 3 and not text.endswith(":")
    return title_shape and any(signal in lowered for signal in paper_signals)


def _extract_recruitment_snippets(text: str) -> list[str]:
    sentences = re.split(r"(?<=[.!?。！？])\s+", text)
    snippets = []
    for sentence in sentences:
        lowered = sentence.lower()
        if any(term in lowered for term in RECRUITMENT_TERMS):
            snippets.append(sentence[:300])
    return _deduplicate(snippets)


def _extract_keywords(text: str) -> list[str]:
    words = re.findall(r"[A-Za-z][A-Za-z0-9_-]{2,}", text.lower())
    filtered = [word for word in words if word not in STOPWORDS]
    counts = Counter(filtered)
    return [word for word, _ in counts.most_common(30)]


def _clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def _deduplicate(items: list[str]) -> list[str]:
    seen = set()
    result = []
    for item in items:
        normalized = item.lower()
        if normalized in seen:
            continue
        seen.add(normalized)
        result.append(item)
    return result
