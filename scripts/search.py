"""SkillAtlas Scout read-only search CLI.

Queries the SkillAtlas read-only Worker API (`GET /api/skills`) for a bounded
candidate window, applies deterministic keyword-based ranking and optional
resource-type filtering, and prints up to 3 matching resources.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
from typing import Any

from _client import build_search_url, fetch_json, format_trust_level

CANDIDATE_WINDOW = 10
DEFAULT_LIMIT = 3
_TOKEN_RE = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    """Extract normalized alphanumeric tokens from `text`."""
    return _TOKEN_RE.findall(text.lower())


def unique_tokens(text: str) -> list[str]:
    """Return distinct normalized tokens from `text` in order of appearance."""
    seen: set[str] = set()
    result: list[str] = []
    for tok in tokenize(text):
        if tok not in seen:
            seen.add(tok)
            result.append(tok)
    return result


def score_candidate(query_tokens: list[str], skill: dict[str, Any]) -> tuple[int, int]:
    """Score a candidate deterministically using distinct whole-token matches.

    Returns `(primary_hits, tag_hits)` where:
    - `primary_hits` counts distinct query tokens found as whole tokens in the
      resource name, description, `what_it_does`, or `best_for`.
    - `tag_hits` counts remaining distinct query tokens found only as whole
      tokens in `tags` (avoiding substring matches such as `api` in `asyncapi`).
    """
    if not query_tokens:
        return (0, 0)

    primary_parts = [
        str(skill.get("name") or ""),
        str(skill.get("clean_description") or skill.get("description") or ""),
        str(skill.get("what_it_does") or ""),
    ]
    best_for = skill.get("best_for")
    if isinstance(best_for, list):
        primary_parts.extend(str(item) for item in best_for)

    primary_token_set = set(tokenize(" ".join(primary_parts)))

    tags = skill.get("tags")
    tag_text = " ".join(str(t) for t in tags) if isinstance(tags, list) else ""
    tag_token_set = set(tokenize(tag_text))

    primary_hits = 0
    tag_hits = 0
    for token in query_tokens:
        if token in primary_token_set:
            primary_hits += 1
        elif token in tag_token_set:
            tag_hits += 1

    return (primary_hits, tag_hits)


def rank_candidates(query: str, skills: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Rank candidates by whole-token relevance, preserving API order on ties."""
    query_tokens = unique_tokens(query)
    if not query_tokens:
        return list(skills)

    scored = [
        (score_candidate(query_tokens, skill), -idx, skill)
        for idx, skill in enumerate(skills)
    ]
    scored.sort(key=lambda item: (item[0][0], item[0][1], item[1]), reverse=True)
    return [item[2] for item in scored]


def filter_primary_type(
    skills: list[dict[str, Any]],
    resource_type: str,
) -> list[dict[str, Any]]:
    """Filter candidates to exact `primary_resource_type` matches (case-insensitive)."""
    target = resource_type.strip().lower()
    return [
        skill
        for skill in skills
        if str(skill.get("primary_resource_type") or "").strip().lower() == target
    ]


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
        help='Optional associated resource type filter (e.g., "MCP Server").',
    )
    parser.add_argument(
        "--primary-type",
        action="store_true",
        help="Require --type to match primary_resource_type exactly (applied to bounded candidates).",
    )
    return parser.parse_args(argv)


def format_resource_types(skill: dict[str, Any]) -> str:
    """Format primary and associated resource types when they differ."""
    primary = str(skill.get("primary_resource_type") or "Unknown").strip() or "Unknown"
    raw_types = skill.get("resource_types")
    if isinstance(raw_types, list):
        extras = [
            str(t).strip()
            for t in raw_types
            if str(t).strip() and str(t).strip().lower() != primary.lower()
        ]
        if extras:
            return f"{primary} (also: {', '.join(extras)})"
    return primary


def format_skill(index: int, skill: dict[str, Any]) -> str:
    """Format a single SkillAtlas resource into a readable text block."""
    skill_id = str(skill.get("id") or "unknown")
    name = str(skill.get("name") or "Unknown")
    source_url = str(skill.get("source") or "Unknown")
    resource_type = format_resource_types(skill)
    capability = str(skill.get("primary_capability") or "Unknown")
    match_reason = str(skill.get("match_reason") or "").strip()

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
    ]
    if match_reason:
        lines.append(f"   Match Reason: {match_reason}")
    lines.append(f"   Trust Level: {trust_level}")
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    """CLI entry point for searching the SkillAtlas catalogue."""
    try:
        args = parse_args(argv[1:])
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) else 2

    query = args.query.strip()
    if not query:
        print(
            'Usage: python scripts/search.py "<query>" [--agent "<agent>"] '
            '[--type "<resource_type>" [--primary-type]]',
            file=sys.stderr,
        )
        return 2

    if args.primary_type and not (args.resource_type and args.resource_type.strip()):
        print("Error: --primary-type requires --type <resource_type>.", file=sys.stderr)
        return 2

    url = build_search_url(
        query,
        limit=CANDIDATE_WINDOW,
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

    raw_skills = data.get("skills")
    if not isinstance(raw_skills, list):
        raw_skills = []

    candidates = [s for s in raw_skills if isinstance(s, dict)]
    if args.primary_type and args.resource_type:
        candidates = filter_primary_type(candidates, args.resource_type)

    ranked = rank_candidates(query, candidates)
    top_results = ranked[:DEFAULT_LIMIT]
    total = data.get("total", len(candidates))

    if not top_results:
        print(f'No resources found in SkillAtlas for "{query}".')
        return 0

    print(
        f'SkillAtlas Scout results for "{query}" '
        f'(showing {len(top_results)} of {total}; keyword-ranked from top {len(candidates)} candidates):\n'
    )
    for idx, skill in enumerate(top_results, start=1):
        print(format_skill(idx, skill))
        if idx < len(top_results):
            print()

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
