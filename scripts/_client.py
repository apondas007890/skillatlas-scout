"""Shared read-only HTTP client and formatting helpers for SkillAtlas Scout."""

from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from typing import Any

API_BASE_URL = "https://skillatlas.apondas007890.workers.dev/api/skills"
REQUEST_TIMEOUT_SECONDS = 15
USER_AGENT = "SkillAtlas-Scout/0.1"
_AGENT_SEP_RE = re.compile(r"[\s_]+")


def fetch_json(url: str) -> dict[str, Any]:
    """Fetch a JSON object from the SkillAtlas read-only API."""
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
        payload = response.read().decode("utf-8")

    data = json.loads(payload)
    if not isinstance(data, dict):
        raise ValueError("Unexpected API response format (expected JSON object).")
    return data


def normalize_agent(agent: str) -> str:
    """Normalize an agent identifier to lowercase kebab-case without assuming aliases."""
    cleaned = agent.strip().lower()
    if not cleaned:
        return ""
    return _AGENT_SEP_RE.sub("-", cleaned)


def build_search_url(
    query: str,
    limit: int,
    agent: str | None = None,
    resource_type: str | None = None,
) -> str:
    """Build the `/api/skills` search URL with optional `agent` and `resource_type` filters."""
    params: dict[str, str | int] = {"q": query, "limit": limit}
    if agent:
        normalized_agent = normalize_agent(agent)
        if normalized_agent:
            params["agent"] = normalized_agent
    if resource_type and resource_type.strip():
        params["resource_type"] = resource_type.strip()
    return f"{API_BASE_URL}?{urllib.parse.urlencode(params)}"


def build_details_url(skill_id: str) -> str:
    """Build the `/api/skills/<id>` URL for `skill_id`."""
    encoded_id = urllib.parse.quote(skill_id, safe="")
    return f"{API_BASE_URL}/{encoded_id}"


def format_trust_level(skill: dict[str, Any]) -> str:
    """Summarize review evidence from `tested` flag and `verdict`."""
    tested = skill.get("tested")
    verdict = str(skill.get("verdict") or "").strip()

    if tested is True:
        label = "Hands-on tested"
    elif tested is False:
        label = "Repo Signals only (not independently hands-on tested)"
    else:
        label = "Unknown"

    if verdict:
        return f"{label} — {verdict}"
    return label
