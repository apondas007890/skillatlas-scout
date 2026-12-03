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
import unicodedata
from typing import Any

from _client import (
    format_resource_types,
    format_snapshot_freshness,
    format_trust_level,
    load_catalogue_snapshot,
    normalize_agent,
)

DEFAULT_LIMIT = 3
MAX_LIMIT = 50
SORT_CHOICES = ("relevance", "quality", "stars", "name")
_TOKEN_RE = re.compile(r"[a-z0-9]+")
_BOILERPLATE_WHAT_RE = re.compile(
    r"(?:upstream documentation at \S+ is primarily [^;]+; see the source repository for full technical specifications\.|"
    r"focused on [^.]+\s+and\s+designed to work with [^.]+\.?|"
    r".+? provides reusable agent instructions and workflows for [^.]+\.)",
    re.IGNORECASE,
)
_BOILERPLATE_BEST_FOR_RE = re.compile(
    r"^(?:works with:|key topics:|primary goal:|evaluating .+ for .+ workflows|supporting .+ tasks$)",
    re.IGNORECASE,
)


_BOILERPLATE_DESC_RE = re.compile(
    r"(?:\(upstream documentation requires manual review\)\.?|"
    r"agent skill for agent workflow skills|"
    r"resource from upstream repository\.?|"
    r"\bapache[- ]2\.0\b(?:\s+license)?)",
    re.IGNORECASE,
)
_GENERIC_CAPABILITIES = frozenset({"agent workflow skills"})
_GENERIC_QUERY_TOKENS = frozenset(
    {
        "agent",
        "automated",
        "development",
        "engineering",
        "framework",
        "model",
        "note",
        "platform",
        "project",
        "review",
        "script",
        "service",
        "skill",
        "software",
        "support",
        "system",
        "technical",
        "tool",
        "workflow",
    }
)
_PASSIVE_REF_TOKENS = frozenset({"note", "collection", "awesome", "bookmark", "cheatsheet"})


def _clean_desc_for_scoring(skill: dict[str, Any]) -> str:
    """Return `clean_description`/`description` with known fallback boilerplate removed."""
    desc_raw = str(skill.get("clean_description") or skill.get("description") or "")
    return _BOILERPLATE_DESC_RE.sub(" ", desc_raw).strip()


def _strip_boilerplate_body(skill: dict[str, Any]) -> str:
    """Return `what_it_does` and `best_for` with known catalogue boilerplate removed."""
    what_raw = str(skill.get("what_it_does") or "")
    what_clean = _BOILERPLATE_WHAT_RE.sub(" ", what_raw).strip()
    parts = [what_clean] if what_clean else []

    best_for = skill.get("best_for")
    if isinstance(best_for, list):
        for item in best_for:
            text = str(item).strip()
            if text and not _BOILERPLATE_BEST_FOR_RE.match(text):
                parts.append(text)
    return " ".join(parts)


def _fold_token(token: str) -> str:
    """Normalize simple English plural 's' suffix without substring matching."""
    if len(token) > 3 and token.endswith("s") and not token.endswith(("ss", "us", "is")):
        return token[:-1]
    return token


def tokenize(text: str) -> list[str]:
    """Extract normalized ASCII-folded alphanumeric tokens from `text`."""
    decomposed = unicodedata.normalize("NFKD", text)
    folded = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    return [_fold_token(tok) for tok in _TOKEN_RE.findall(folded.lower())]


def _safe_int(value: Any, default: int = 0) -> int:
    """Coerce numeric values safely to int, rejecting booleans and invalid strings."""
    if isinstance(value, bool) or value is None:
        return default
    if isinstance(value, int):
        return value
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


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


def _phrase_bigrams(tokens: list[str]) -> list[str]:
    """Build consecutive normalized 2-token phrases from `tokens`."""
    return [f"{tokens[i]} {tokens[i + 1]}" for i in range(len(tokens) - 1)]


def _extract_field_tokens(
    skill: dict[str, Any],
) -> tuple[set[str], set[str], set[str], set[str], set[str], str, str]:
    """Extract normalized token sets and normalized name/desc strings once per skill."""
    name_raw = str(skill.get("name") or "")
    desc_raw = _clean_desc_for_scoring(skill)
    cap_raw = str(skill.get("primary_capability") or "")
    if cap_raw.strip().lower() in _GENERIC_CAPABILITIES:
        cap_raw = ""
    body_clean = _strip_boilerplate_body(skill)
    tags = skill.get("tags")
    tag_text = " ".join(str(t) for t in tags) if isinstance(tags, list) else ""

    name_list = tokenize(name_raw)
    desc_list = tokenize(desc_raw)
    return (
        set(name_list),
        set(desc_list),
        set(tokenize(cap_raw)),
        set(tokenize(body_clean)),
        set(tokenize(tag_text)),
        " ".join(name_list),
        " ".join(desc_list),
    )


def score_relevance(
    query_tokens: list[str],
    skill: dict[str, Any],
) -> tuple[int, int, int, int, int, int, int, int, int]:
    """Compute a deterministic relevance tuple for `sort == 'relevance'`.

    Prioritizes:
    1. Actionable skills over passive reference collections or adjacent frameworks (`penalty` 0 > -1).
    2. Consecutive query phrase matches in name/description.
    3. Coverage of domain-specific (non-generic) query tokens in core fields and name/description.
    4. Multi-term coverage in core fields (`name`, `clean_description`, `primary_capability`, `tags`).
    5. Exact name, description, and non-boilerplate `what_it_does`/`best_for` confirmation, then tags.
    """
    if not query_tokens:
        return (0, 0, 0, 0, 0, 0, 0, 0, 0)

    (
        name_tokens,
        desc_tokens,
        cap_tokens,
        body_tokens,
        tag_tokens,
        name_norm,
        desc_norm,
    ) = _extract_field_tokens(skill)

    specific_tokens = [tok for tok in query_tokens if tok not in _GENERIC_QUERY_TOKENS]
    core_tokens = name_tokens | desc_tokens | cap_tokens | tag_tokens
    name_desc_tokens = name_tokens | desc_tokens

    specific_core_hits = sum(1 for tok in specific_tokens if tok in core_tokens)
    specific_nd_hits = sum(1 for tok in specific_tokens if tok in name_desc_tokens)

    name_hits = sum(1 for tok in query_tokens if tok in name_tokens)
    desc_hits = sum(1 for tok in query_tokens if tok in desc_tokens)
    body_hits = sum(1 for tok in query_tokens if tok in body_tokens)
    core_hits = sum(1 for tok in query_tokens if tok in core_tokens)

    primary_tokens = name_tokens | desc_tokens | cap_tokens | body_tokens
    primary_hits = sum(1 for tok in query_tokens if tok in primary_tokens)
    tag_hits = sum(1 for tok in query_tokens if tok not in primary_tokens and tok in tag_tokens)

    bigrams = _phrase_bigrams(query_tokens)
    phrase_hits = sum(1 for bg in bigrams if bg in name_norm or bg in desc_norm)

    penalty = 0
    q_set = set(query_tokens)
    # General adjacent-framework distinction (e.g., "React Native" when "native" is not requested).
    if "react" in q_set and "native" not in q_set and "react native" in f"{name_norm} {desc_norm}":
        penalty -= 1
    # Passive reference collections/notes should rank below actionable tools unless queried.
    if not (q_set & _PASSIVE_REF_TOKENS) and (
        (name_tokens & _PASSIVE_REF_TOKENS) or "curated collection" in desc_norm
    ):
        penalty -= 1

    return (
        penalty,
        phrase_hits,
        specific_core_hits,
        specific_nd_hits,
        core_hits,
        name_hits,
        desc_hits,
        body_hits,
        primary_hits + tag_hits,
    )


def evaluate_match(
    query_tokens: list[str],
    skill: dict[str, Any],
    penalty: int = 0,
) -> tuple[str, str]:
    """Classify match strength (`strong`, `partial`, `weak`, or ``) and build explanation."""
    if not query_tokens:
        return ("", "")

    name_tokens, desc_tokens, cap_tokens, body_tokens, tag_tokens, name_norm, desc_norm = _extract_field_tokens(skill)

    matched: list[str] = []
    missing: list[str] = []
    fields_hit: set[str] = set()
    core_matched = 0
    doc_matched = 0
    specific_doc_matched = 0
    specific_tokens = [tok for tok in query_tokens if tok not in _GENERIC_QUERY_TOKENS]
    for tok in query_tokens:
        in_name = tok in name_tokens
        in_desc = tok in desc_tokens
        in_cap = tok in cap_tokens
        in_body = tok in body_tokens
        in_tags = tok in tag_tokens
        if in_name or in_desc or in_cap or in_body or in_tags:
            matched.append(tok)
            if in_name or in_desc or in_cap or in_body or in_tags:
                core_matched += 1
            if in_name or in_desc or in_body:
                doc_matched += 1
            if tok not in _GENERIC_QUERY_TOKENS and (in_name or in_desc or in_body):
                specific_doc_matched += 1
            if in_name:
                fields_hit.add("name")
            if in_desc:
                fields_hit.add("description")
            if in_cap:
                fields_hit.add("capability")
            if in_body:
                fields_hit.add("details")
            if in_tags and not (in_name or in_desc or in_cap or in_body):
                fields_hit.add("tags")
        else:
            missing.append(tok)

    if not matched:
        return ("", "")
    loc = ", ".join(sorted(fields_hit))
    ratio = core_matched / len(query_tokens)
    phrase_hits = sum(
        1 for bg in _phrase_bigrams(query_tokens) if bg in name_norm or bg in desc_norm
    )
    has_strong_anchor = (
        len(query_tokens) == 1
        or phrase_hits > 0
        or "name" in fields_hit
    )
    has_specific_evidence = not specific_tokens or specific_doc_matched > 0
    has_multi_token_evidence = (
        len(query_tokens) == 1
        or (
            core_matched >= 2
            and doc_matched >= 2
            and (specific_doc_matched >= 2 or phrase_hits > 0 or "name" in fields_hit)
        )
    )
    if (
        penalty == 0
        and ratio == 1.0
        and ("name" in fields_hit or "description" in fields_hit)
        and has_strong_anchor
        and has_specific_evidence
        and has_multi_token_evidence
    ):
        strength = "strong"
    elif (
        penalty == 0
        and ratio >= 0.5
        and ("name" in fields_hit or "description" in fields_hit or "capability" in fields_hit)
        and has_specific_evidence
        and has_multi_token_evidence
    ):
        strength = "partial"
    else:
        strength = "weak"
    summary = f"[{strength}] Matched {len(matched)}/{len(query_tokens)} tokens ({', '.join(matched)} in {loc})"
    if missing:
        summary += f"; missing: {', '.join(missing)}"
    return (strength, summary)


def describe_match(
    query_tokens: list[str],
    skill: dict[str, Any],
    penalty: int = 0,
) -> str:
    """Build a truthful local match explanation showing matched, missing, and strength."""
    return evaluate_match(query_tokens, skill, penalty=penalty)[1]


def rank_candidates(query: str, skills: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Rank candidates by whole-token relevance, preserving input order on ties."""
    query_tokens = unique_tokens(query)
    if not query_tokens:
        return list(skills)

    scored = [
        (score_relevance(query_tokens, skill), -idx, skill)
        for idx, skill in enumerate(skills)
    ]
    scored.sort(key=lambda item: (item[0], item[1]), reverse=True)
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


_STRENGTH_RANK = {"strong": 2, "partial": 1, "weak": 0}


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
    include_weak: bool = False,
) -> tuple[list[dict[str, Any]], int]:
    """Filter, classify relevance, rank, and paginate local catalogue records."""
    candidates = list(skills)

    if agent and agent.strip():
        candidates = [s for s in candidates if matches_agent(s, agent)]
    if resource_type and resource_type.strip():
        candidates = filter_resource_type(candidates, resource_type, primary_only=primary_type)
    if category and category.strip():
        candidates = filter_category(candidates, category)

    query_tokens = unique_tokens(query)
    specific_tokens = [tok for tok in query_tokens if tok not in _GENERIC_QUERY_TOKENS]
    scored: list[tuple[int, tuple[int, int, int, int, int, int, int, int, int], int, dict[str, Any]]] = []
    for idx, skill in enumerate(candidates):
        rel = score_relevance(query_tokens, skill)
        if query_tokens:
            if rel[8] == 0:
                continue
            if specific_tokens and rel[2] == 0 and rel[1] == 0 and rel[4] <= 1:
                if rel[7] == 0:
                    continue
                body_tokens = _extract_field_tokens(skill)[3]
                if not any(tok in body_tokens for tok in specific_tokens):
                    continue
            strength, _ = evaluate_match(query_tokens, skill, penalty=rel[0])
            if not strength:
                continue
            if not include_weak and strength == "weak":
                continue
            strength_rank = _STRENGTH_RANK.get(strength, 0)
        else:
            strength_rank = 0
        scored.append((strength_rank, rel, idx, skill))

    if sort == "quality":
        scored.sort(
            key=lambda item: (
                _safe_int(item[3].get("quality"), 0),
                _safe_int(item[3].get("stars"), -1),
                item[0],
                item[1][2],
                item[1][4],
                item[1][5],
                -item[2],
            ),
            reverse=True,
        )
    elif sort == "stars":
        scored.sort(
            key=lambda item: (
                _safe_int(item[3].get("stars"), -1),
                _safe_int(item[3].get("quality"), 0),
                item[0],
                item[1][2],
                item[1][4],
                -item[2],
            ),
            reverse=True,
        )
    elif sort == "name":
        scored.sort(
            key=lambda item: (
                str(item[3].get("name") or "").lower(),
                str(item[3].get("id") or ""),
            )
        )
    else:  # relevance
        scored.sort(
            key=lambda item: (
                item[1],
                item[0],
                _safe_int(item[3].get("quality"), 0),
                _safe_int(item[3].get("stars"), -1),
                -item[2],
            ),
            reverse=True,
        )

    total = len(scored)
    safe_offset = max(0, offset)
    safe_limit = max(1, min(MAX_LIMIT, limit))
    page_items = [item[3] for item in scored[safe_offset : safe_offset + safe_limit]]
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
    parser.add_argument(
        "--include-weak",
        action="store_true",
        help="Include weaker related matches (excluded from normal recommendations by default).",
    )
    return parser.parse_args(argv)


def format_skill(
    index: int,
    skill: dict[str, Any],
    query_tokens: list[str] | None = None,
) -> str:
    """Format a single SkillAtlas resource into a readable text block."""
    skill_id = str(skill.get("id") or "unknown")
    name = str(skill.get("name") or "Unknown")
    source_url = str(skill.get("source") or "Unknown")
    resource_type = format_resource_types(skill)
    capability = str(skill.get("primary_capability") or "Unknown")
    match_reason = str(skill.get("match_reason") or "").strip()
    if not match_reason and query_tokens:
        penalty = score_relevance(query_tokens, skill)[0]
        match_reason = describe_match(query_tokens, skill, penalty=penalty)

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
    query_tokens = unique_tokens(query)
    if not query or not query_tokens:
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
        include_weak=args.include_weak,
    )

    freshness = format_snapshot_freshness(meta)
    if not top_results:
        if total > 0 and args.offset >= total:
            print(
                f'No results on this page for "{query}" '
                f'(offset {args.offset} >= total {total}).'
            )
        else:
            weak_total = 0
            if not args.include_weak:
                _, weak_total = search_local_skills(
                    skills,
                    query,
                    agent=args.agent,
                    resource_type=args.resource_type,
                    primary_type=args.primary_type,
                    category=args.category,
                    sort=args.sort,
                    limit=1,
                    offset=0,
                    include_weak=True,
                )
            if weak_total > 0:
                print(f'No strong or partial matches found in local SkillAtlas snapshot for "{query}".')
                noun = "match" if weak_total == 1 else "matches"
                print(
                    f"{weak_total} weaker related {noun} excluded by default; "
                    "re-run with --include-weak to inspect."
                )
            else:
                print(f'No relevant matches found in local SkillAtlas snapshot for "{query}".')
        print(freshness)
        return 0

    start_num = args.offset + 1
    end_num = args.offset + len(top_results)
    tier_counts = {"strong": 0, "partial": 0, "weak": 0}
    item_strengths: list[str] = []
    for skill in top_results:
        penalty = score_relevance(query_tokens, skill)[0]
        strength, _ = evaluate_match(query_tokens, skill, penalty=penalty)
        item_strengths.append(strength)
        if strength in tier_counts:
            tier_counts[strength] += 1

    scope_note = ", including weak matches" if args.include_weak else ""
    print(
        f'SkillAtlas Scout local results for "{query}" '
        f'(showing {start_num}-{end_num} of {total}, sorted by {args.sort}{scope_note}):'
    )
    tier_summary = f"Match Tiers (this page): Strong: {tier_counts['strong']} | Partial: {tier_counts['partial']}"
    if args.include_weak:
        tier_summary += f" | Weak: {tier_counts['weak']}"
    print(tier_summary)
    print(f"{freshness}\n")
    weak_header_printed = False
    for idx, (skill, strength) in enumerate(zip(top_results, item_strengths), start=start_num):
        if args.include_weak and strength == "weak" and not weak_header_printed:
            print("--- Weaker related matches (not recommended as primary matches) ---\n")
            weak_header_printed = True
        print(format_skill(idx, skill, query_tokens=query_tokens))
        if idx < end_num:
            print()

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
