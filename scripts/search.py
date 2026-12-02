"""SkillAtlas Scout read-only search CLI.

Queries the SkillAtlas read-only Worker API (`GET /api/skills`) for up to
3 matching resources and prints a concise, readable summary.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error

from _client import build_search_url, fetch_json, format_trust_level

DEFAULT_LIMIT = 3


def parse_args(argv: list[str]) -> argparse.Namespace:
    """Parse CLI arguments for the SkillAtlas search script."""
    parser = argparse.ArgumentParser(
        prog="python scripts/search.py",
        description="Search the read-only SkillAtlas catalogue.",
    )
    parser.add_argument("query", help="Search query in natural language or keywords.")
    parser.add_argument(
        "--agent",
        default=None,
        help='Optional target AI agent/IDE filter (e.g., "cursor").',
    )
    parser.add_argument(
        "--type",
        dest="resource_type",
        default=None,
        help='Optional resource type filter (e.g., "MCP Server").',
    )
    return parser.parse_args(argv)


def format_skill(index: int, skill: dict) -> str:
    """Format a single SkillAtlas resource into a readable text block."""
    skill_id = str(skill.get("id") or "unknown")
    name = str(skill.get("name") or "Unknown")
    source_url = str(skill.get("source") or "Unknown")
    resource_type = str(skill.get("primary_resource_type") or "Unknown")
    capability = str(skill.get("primary_capability") or "Unknown")

    best_for_raw = skill.get("best_for")
    if isinstance(best_for_raw, list) and best_for_raw:
        best_for = "; ".join(str(item) for item in best_for_raw)
    else:
        best_for = "Not specified"

    trust_level = format_trust_level(skill)

    lines = [
        f"{index}. {name} (id: {skill_id})",
        f"   URL: {source_url}",
        f"   Resource Type: {resource_type}",
        f"   Capability: {capability}",
        f"   Best For: {best_for}",
        f"   Trust Level: {trust_level}",
    ]
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    """CLI entry point for searching the SkillAtlas catalogue."""
    try:
        args = parse_args(argv[1:])
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) else 2

    query = args.query.strip()
    if not query:
        print('Usage: python scripts/search.py "<query>" [--agent "<agent>"] [--type "<resource_type>"]', file=sys.stderr)
        return 2

    url = build_search_url(
        query,
        limit=DEFAULT_LIMIT,
        agent=args.agent,
        resource_type=args.resource_type,
    )

    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as exc:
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

    if not data.get("ok"):
        print("Error: SkillAtlas API reported an unsuccessful response.", file=sys.stderr)
        return 1

    skills = data.get("skills") or []
    total = data.get("total", len(skills))

    if not skills:
        print(f'No resources found in SkillAtlas for "{query}".')
        return 0

    print(f'SkillAtlas Scout results for "{query}" (showing {len(skills)} of {total}):\n')
    for idx, skill in enumerate(skills[:DEFAULT_LIMIT], start=1):
        print(format_skill(idx, skill))
        if idx < min(len(skills), DEFAULT_LIMIT):
            print()

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
