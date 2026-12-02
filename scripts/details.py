"""SkillAtlas Scout read-only detail-fetching CLI.

Queries `GET /api/skills/<id>` on the SkillAtlas read-only Worker API
and prints a clean summary of the full resource record.
"""

from __future__ import annotations

import json
import sys
import urllib.error
from typing import Any

from _client import build_details_url, fetch_json, format_trust_level


def format_list(value: Any, empty_label: str = "Not specified") -> str:
    """Format a list of strings cleanly."""
    if isinstance(value, list) and value:
        return "; ".join(str(item) for item in value)
    return empty_label


def format_agent_compatibility(skill: dict[str, Any]) -> str:
    """Format verified or declared agent compatibility entries."""
    entries = skill.get("agent_compatibility")
    if isinstance(entries, list) and entries:
        formatted = []
        for entry in entries:
            if isinstance(entry, dict):
                agent = str(entry.get("agent") or "unknown")
                evidence = str(entry.get("evidence") or "unknown")
                relation = str(entry.get("relation") or "unknown")
                formatted.append(f"{agent} (evidence: {evidence}, relation: {relation})")
            else:
                formatted.append(str(entry))
        return "; ".join(formatted)

    compatible = skill.get("compatible_agents")
    if isinstance(compatible, list) and compatible:
        return ", ".join(str(agent) for agent in compatible)

    return "Not specified / Unverified"


def format_requirements(skill: dict[str, Any]) -> str:
    """Summarize prerequisite/environment fields present in the API record."""
    parts: list[str] = []
    for label, key in (
        ("Environments", "environments"),
        ("Access Methods", "access_methods"),
    ):
        val = skill.get(key)
        if isinstance(val, list) and val:
            parts.append(f"{label}: {', '.join(str(v) for v in val)}")

    for label, key in (
        ("Usage Model", "usage_model"),
        ("Model Compatibility", "model_compatibility"),
        ("License", "license"),
        ("Installation Notes", "installation"),
    ):
        val = str(skill.get(key) or "").strip()
        if val and val.lower() not in {"unknown", "none"}:
            parts.append(f"{label}: {val}")

    return " | ".join(parts) if parts else "Not specified"


def format_details(skill: dict[str, Any]) -> str:
    """Format a full SkillAtlas resource record into a readable summary."""
    name = str(skill.get("name") or "Unknown")
    skill_id = str(skill.get("id") or "unknown")
    source_url = str(skill.get("source") or "Unknown")
    resource_type = str(skill.get("primary_resource_type") or "Unknown")
    description = str(
        skill.get("clean_description")
        or skill.get("description")
        or "Not specified"
    )
    requirements = format_requirements(skill)
    limitations = format_list(skill.get("limitations"))
    compatibility = format_agent_compatibility(skill)
    evidence = format_trust_level(skill)

    lines = [
        f"Name: {name} (id: {skill_id})",
        f"URL: {source_url}",
        f"Resource Type: {resource_type}",
        f"Description: {description}",
        f"Requirements: {requirements}",
        f"Limitations: {limitations}",
        f"Agent Compatibility: {compatibility}",
        f"Review Evidence: {evidence}",
    ]
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    """CLI entry point for fetching details of a single SkillAtlas resource."""
    if len(argv) != 2 or not argv[1].strip():
        print('Usage: python scripts/details.py "<id>"', file=sys.stderr)
        return 2

    skill_id = argv[1].strip()

    try:
        data = fetch_json(build_details_url(skill_id))
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            print(f'Skill "{skill_id}" was not found in SkillAtlas (HTTP 404).', file=sys.stderr)
            return 1
        print(f"Error: SkillAtlas API returned HTTP {exc.code} ({exc.reason}).", file=sys.stderr)
        return 1
    except urllib.error.URLError as exc:
        print(f"Error: Could not reach SkillAtlas API ({exc.reason}).", file=sys.stderr)
        return 1
    except (json.JSONDecodeError, ValueError) as exc:
        print(f"Error: Invalid response from SkillAtlas API ({exc}).", file=sys.stderr)
        return 1
    except TimeoutError:
        print("Error: Request to SkillAtlas API timed out.", file=sys.stderr)
        return 1

    if not data.get("ok") or not isinstance(data.get("skill"), dict):
        print("Error: SkillAtlas API did not return a valid skill record.", file=sys.stderr)
        return 1

    print(format_details(data["skill"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
