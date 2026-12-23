"""Search the Northwind policy handbook from the chat and evaluation notebook."""

import re
from pathlib import Path

from apparel_agent.agent.prompts import STRONG_SYSTEM_PROMPT
from apparel_agent.tools.tool_registry import ToolSpec


POLICY_PROMPT = STRONG_SYSTEM_PROMPT + """
For policy questions, use search_policy to find the applicable rule and cite its policy ID.
Reuse relevant policy evidence from earlier turns of this session. Check live tools for the order
or product facts needed to apply the rule. If no result establishes the rule, say you cannot confirm it.
"""

STOP_WORDS = {
    "a", "an", "and", "apparel", "can", "could", "does", "for", "have", "how",
    "i", "if", "in", "is", "it", "my", "of", "on", "or", "policy", "policies",
    "store", "the", "there", "to", "what", "with", "you", "northwind",
}


def load_policy_pages(path: Path) -> dict[str, dict[str, str]]:
    """Load the handbook's numbered pages from a Markdown file."""
    handbook = path.read_text(encoding="utf-8")
    parts = re.split(r"^## (POL-\d+) \| Page \d+ \| (.+)\n", handbook, flags=re.MULTILINE)
    pages = {}
    for policy_id, title, body in zip(parts[1::3], parts[2::3], parts[3::3]):
        topics, text = body.strip().split("\n\n", 1)
        pages[policy_id] = {
            "policy_id": policy_id,
            "title": title,
            "topics": topics.removeprefix("Search topics: "),
            "text": text,
        }
    return pages


def search_policy(query: str, *, pages: dict[str, dict[str, str]]) -> dict:
    """Return up to three pages ranked by matching titles, topics, and policy IDs."""
    query = query.lower()
    words = set(re.findall(r"[a-z0-9]+", query)) - STOP_WORDS
    ranked = []
    for page in pages.values():
        title_words = set(re.findall(r"[a-z0-9]+", page["title"].lower()))
        topic_words = set(re.findall(r"[a-z0-9]+", page["topics"].lower()))
        score = 3 * len(words & title_words) + len(words & topic_words)
        if page["policy_id"].lower() in query:
            score += 100
        if score:
            ranked.append((score, page))
    ranked.sort(key=lambda match: (-match[0], match[1]["policy_id"]))
    return {"success": True, "version": "1.0", "results": [page for _, page in ranked[:3]]}


def policy_tool_spec(pages: dict[str, dict[str, str]]) -> ToolSpec:
    """Bind the loaded pages to the policy search tool."""
    def lookup(query: str) -> dict:
        return search_policy(query, pages=pages)

    return ToolSpec(
        name="search_policy",
        description="Search the Northwind policy handbook for rules and exceptions. Returns policy IDs and text.",
        input_schema={
            "type": "object",
            "properties": {"query": {"type": "string"}},
            "required": ["query"],
            "additionalProperties": False,
        },
        func=lookup,
    )
