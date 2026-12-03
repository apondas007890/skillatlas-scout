"""SkillAtlas Scout read-only local search CLI.

Reads the local SkillAtlas JSON catalogue snapshot (`data/catalogue/skills.json`),
applies deterministic whole-token search, filtering, sorting, and pagination
without querying the SkillAtlas Worker API.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from typing import Any

from _client import (
    format_snapshot_freshness,
    format_trust_level,
    load_catalogue_snapshot,
    normalize_agent,
)

DEFAULT_LIMIT = 3
MAX_LIMIT = 50
SORT_CHOICES = ("relevance", "quality", "stars", "name")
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
    """Rank candidates by whole-token relevance, preserving input order on ties."""
    query_tokens = unique_tokens(query)
    if not query_tokens:
        return list(skills)

    scored = [
        (score_candidate(query_tokens, skill), -idx, skill)
        for idx, skill in enumerate(skills)
    ]
    scored.sort(key=lambda item: (item[0][0], item[0][1], item[1]), reverse=True)
    return [item[2] for item in scored]


def matches_agent(skill: dict[str, Any], agent: str) -> bool:
    """Check whether `skill` lists normalized `agent` as compatible."""
    target = normalize_agent(agent)
    if not target:
        return True

    entries = skill.get("agent_compatibility")
    if isinstance(entries, list) and entries:
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            entry_agent = normalize_agent(str(entry.get("agent") or ""))
            relation = str(entry.get("relation") or "").strip().lower()
            evidence = str(entry.get("evidence") or "").strip().lower()
            if entry_agent == target and relation != "not_applicable" and evidence != "not_applicable":
                return True
        return False

    compat = skill.get("compatible_agents")
    if isinstance(compat, list):
        return any(normalize_agent(str(a)) == target for a in compat)
    return False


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


def filter_resource_type(
    skills: list[dict[str, Any]],
    resource_type: str,
    primary_only: bool = False,
) -> list[dict[str, Any]]:
    """Filter skills by primary or associated `resource_types` (case-insensitive)."""
    if primary_only:
        return filter_primary_type(skills, resource_type)
    target = resource_type.strip().lower()
    matched: list[dict[str, Any]] = []
    for skill in skills:
        primary = str(skill.get("primary_resource_type") or "").strip().lower()
        if primary == target:
            matched.append(skill)
            continue
        raw_types = skill.get("resource_types")
        if isinstance(raw_types, list) and any(
            str(t).strip().lower() == target for t in raw_types
        ):
            matched.append(skill)
    return matched


def filter_category(skills: list[dict[str, Any]], category: str) -> list[dict[str, Any]]:
    """Filter skills by `primary_category` or `categories` (case-insensitive)."""
    target = category.strip().lower()
    matched: list[dict[str, Any]] = []
    for skill in skills:
        primary = str(skill.get("primary_category") or "").strip().lower()
        if primary == target:
            matched.append(skill)
            continue
        cats = skill.get("categories")
        if isinstance(cats, list) and any(str(c).strip().lower() == target for c in cats):
            matched.append(skill)
    return matched


def search_local_skills(
    skills: list[dict[str, Any]],
    query: str,
    *,
    agent: str | None = None,
    resource_type: str | None = None,
    primary_type: bool = False,
    category: str | None = None,
    sort: str = "relevance",
    limit: int = DEFAULT_LIMIT,
    offset: int = 0,
) -> tuple[list[dict[str, Any]], int]:
    """Filter, score, sort, and paginate local catalogue records."""
    candidates = list(skills)

    if agent and agent.strip():
        candidates = [s for s in candidates if matches_agent(s, agent)]
    if resource_type and resource_type.strip():
        candidates = filter_resource_type(candidates, resource_type, primary_only=primary_type)
    if category and category.strip():
        candidates = filter_category(candidates, category)

    query_tokens = unique_tokens(query)
    scored: list[tuple[tuple[int, int], int, dict[str, Any]]] = []
    for idx, skill in enumerate(candidates):
        hits = score_candidate(query_tokens, skill)
        if query_tokens and hits == (0, 0):
            continue
        scored.append((hits, idx, skill))

    if sort == "quality":
        scored.sort(
            key=lambda item: (
                int(item[2].get("quality") or 0),
                item[2].get("stars") if isinstance(item[2].get("stars"), int) else -1,
                item[0][0],
                item[0][1],
                -item[1],
            ),
            reverse=True,
        )
    elif sort == "stars":
        scored.sort(
            key=lambda item: (
                item[2].get("stars") if isinstance(item[2].get("stars"), int) else -1,
                int(item[2].get("quality") or 0),
                item[0][0],
                -item[1],
            ),
            reverse=True,
        )
    elif sort == "name":
        scored.sort(
            key=lambda item: (
                str(item[2].get("name") or "").lower(),
                str(item[2].get("id") or ""),
            )
        )
    else:  # relevance
        scored.sort(
            key=lambda item: (
                item[0][0],
                item[0][1],
                int(item[2].get("quality") or 0),
                item[2].get("stars") if isinstance(item[2].get("stars"), int) else -1,
                -item[1],
            ),
            reverse=True,
        )

    total = len(scored)
    safe_offset = max(0, offset)
    safe_limit = max(1, min(MAX_LIMIT, limit))
    page_items = [item[2] for item in scored[safe_offset : safe_offset + safe_limit]]
    return page_items, total


def parse_args(argv: list[str]) -> argparse.Namespace:
    """Parse CLI arguments for the SkillAtlas local search script."""
    parser = argparse.ArgumentParser(
        prog="python scripts/search.py",
        description="Search the local read-only SkillAtlas catalogue snapshot.",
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
        help="Require --type to match primary_resource_type exactly.",
    )
    parser.add_argument(
        "--category",
        default=None,
        help='Optional category filter (e.g., "testing", "agents").',
    )
    parser.add_argument(
        "--sort",
        choices=SORT_CHOICES,
        default="relevance",
        help="Sort order (default: relevance).",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=DEFAULT_LIMIT,
        help=f"Maximum results per page (1-{MAX_LIMIT}, default: {DEFAULT_LIMIT}).",
    )
    parser.add_argument(
        "--offset",
        type=int,
        default=0,
        help="Zero-based result offset for pagination (default: 0).",
    )
    parser.add_argument(
        "--snapshot",
        default=None,
        help="Optional path to a local SkillAtlas JSON snapshot.",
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
    """CLI entry point for searching the local SkillAtlas snapshot."""
    try:
        args = parse_args(argv[1:])
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) else 2

    query = args.query.strip()
    if not query:
        print(
            'Usage: python scripts/search.py "<query>" [--agent "<agent>"] '
            '[--type "<resource_type>" [--primary-type]] [--category "<cat>"] '
            '[--sort relevance|quality|stars|name] [--limit N] [--offset N]',
            file=sys.stderr,
        )
        return 2

    if args.primary_type and not (args.resource_type and args.resource_type.strip()):
        print("Error: --primary-type requires --type <resource_type>.", file=sys.stderr)
        return 2
    if args.limit < 1 or args.limit > MAX_LIMIT:
        print(f"Error: --limit must be between 1 and {MAX_LIMIT}.", file=sys.stderr)
        return 2
    if args.offset < 0:
        print("Error: --offset must be >= 0.", file=sys.stderr)
        return 2

    try:
        meta, skills = load_catalogue_snapshot(args.snapshot)
    except (FileNotFoundError, json.JSONDecodeError, ValueError) as exc:
        print(f"Error: Could not load local SkillAtlas snapshot ({exc}).", file=sys.stderr)
        return 1

    top_results, total = search_local_skills(
        skills,
        query,
        agent=args.agent,
        resource_type=args.resource_type,
        primary_type=args.primary_type,
        category=args.category,
        sort=args.sort,
        limit=args.limit,
        offset=args.offset,
    )

    freshness = format_snapshot_freshness(meta)
    if not top_results:
        print(f'No resources found in local SkillAtlas snapshot for "{query}".')
        print(freshness)
        return 0

    start_num = args.offset + 1
    end_num = args.offset + len(top_results)
    print(
        f'SkillAtlas Scout local results for "{query}" '
        f'(showing {start_num}-{end_num} of {total}, sorted by {args.sort}):'
    )
    print(f"{freshness}\n")
    for idx, skill in enumerate(top_results, start=start_num):
        print(format_skill(idx, skill))
        if idx < end_num:
            print()

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
