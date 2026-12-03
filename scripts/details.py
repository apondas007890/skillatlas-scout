"""SkillAtlas Scout read-only local detail-lookup CLI.

Reads the local SkillAtlas JSON catalogue snapshot (`data/catalogue/skills.json`)
and prints a clean summary of a single resource record without querying the Worker API.
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from _client import (
    format_resource_types,
    format_snapshot_freshness,
    format_trust_level,
    load_catalogue_snapshot,
)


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
    """Summarize prerequisite/environment fields present in the catalogue record."""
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
    resource_type = format_resource_types(skill)
    capability = str(skill.get("primary_capability") or "Unknown")
    stars_val = skill.get("stars")
    stars_label = str(stars_val) if isinstance(stars_val, int) and not isinstance(stars_val, bool) else "Unknown"
    license_val = str(skill.get("license") or "").strip() or "unknown"
    description = str(
        skill.get("clean_description")
        or skill.get("description")
        or "Not specified"
    )
    best_for = format_list(skill.get("best_for"))
    requirements = format_requirements(skill)
    limitations = format_list(skill.get("limitations"))
    compatibility = format_agent_compatibility(skill)
    evidence = format_trust_level(skill)

    lines = [
        f"Name: {name} (id: {skill_id})",
        f"URL: {source_url}",
        f"Resource Type: {resource_type}",
        f"Capability: {capability}",
        f"Stars: {stars_label} | License: {license_val}",
        f"Description: {description}",
        f"Best For: {best_for}",
        f"Requirements: {requirements}",
        f"Limitations: {limitations}",
        f"Agent Compatibility: {compatibility}",
        f"Review Evidence: {evidence}",
    ]
    return "\n".join(lines)


def find_skill_by_id(skills: list[dict[str, Any]], skill_id: str) -> dict[str, Any] | None:
    """Find a single skill record by exact `id` in the local snapshot."""
    for skill in skills:
        if skill.get("id") == skill_id:
            return skill
    return None


def parse_args(argv: list[str]) -> argparse.Namespace:
    """Parse CLI arguments for the SkillAtlas local detail script."""
    parser = argparse.ArgumentParser(
        prog="python scripts/details.py",
        description="Inspect a SkillAtlas resource from the local JSON snapshot.",
    )
    parser.add_argument("skill_id", help="Exact SkillAtlas resource ID.")
    parser.add_argument(
        "--snapshot",
        default=None,
        help="Optional path to a local SkillAtlas JSON snapshot.",
    )
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    """CLI entry point for looking up details of a single SkillAtlas resource."""
    try:
        args = parse_args(argv[1:])
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) else 2

    skill_id = args.skill_id.strip()
    if not skill_id:
        print('Usage: python scripts/details.py "<id>" [--snapshot <path>]', file=sys.stderr)
        return 2

    try:
        meta, skills = load_catalogue_snapshot(args.snapshot)
    except (FileNotFoundError, json.JSONDecodeError, ValueError) as exc:
        print(f"Error: Could not load local SkillAtlas snapshot ({exc}).", file=sys.stderr)
        return 1

    skill = find_skill_by_id(skills, skill_id)
    if skill is None:
        print(f'Skill "{skill_id}" was not found in the local SkillAtlas snapshot.', file=sys.stderr)
        return 1

    print(format_details(skill))
    print(format_snapshot_freshness(meta))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
