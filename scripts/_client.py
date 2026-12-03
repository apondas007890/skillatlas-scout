"""Shared local catalogue loader and formatting helpers for SkillAtlas Scout."""

from __future__ import annotations

import json
import os
import pathlib
import re
from datetime import datetime, timezone
from typing import Any

DEFAULT_SNAPSHOT_PATH = (
    pathlib.Path(__file__).resolve().parent.parent / "data" / "catalogue" / "skills.json"
)
EXPECTED_SCHEMA_VERSION = "skillatlas.catalogue.v1"
_AGENT_SEP_RE = re.compile(r"[\s_]+")


def normalize_agent(agent: str) -> str:
    """Normalize an agent identifier to lowercase kebab-case without assuming aliases."""
    cleaned = agent.strip().lower()
    if not cleaned:
        return ""
    return _AGENT_SEP_RE.sub("-", cleaned)


def resolve_snapshot_path(snapshot_path: str | pathlib.Path | None = None) -> pathlib.Path:
    """Resolve the local catalogue snapshot path from argument, env var, or default."""
    if snapshot_path:
        return pathlib.Path(snapshot_path).expanduser().resolve()
    env_path = os.environ.get("SKILLATLAS_SNAPSHOT_PATH", "").strip()
    if env_path:
        return pathlib.Path(env_path).expanduser().resolve()
    return DEFAULT_SNAPSHOT_PATH


def load_catalogue_snapshot(
    snapshot_path: str | pathlib.Path | None = None,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Load and validate the local SkillAtlas catalogue JSON snapshot."""
    path = resolve_snapshot_path(snapshot_path)
    if not path.is_file():
        raise FileNotFoundError(
            f"Local catalogue snapshot not found at {path}. "
            "Run scripts/sync-scout-snapshot.mjs from SkillAtlas to sync data/catalogue/skills.json."
        )

    raw = path.read_text(encoding="utf-8")
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError("Invalid catalogue snapshot format (expected top-level JSON object).")

    schema_version = data.get("schema_version")
    if schema_version != EXPECTED_SCHEMA_VERSION:
        raise ValueError(
            f"Unsupported snapshot schema_version {schema_version!r} "
            f"(expected {EXPECTED_SCHEMA_VERSION!r})."
        )

    skills = data.get("skills")
    if not isinstance(skills, list):
        raise ValueError("Invalid catalogue snapshot format (missing 'skills' array).")

    valid_skills = [item for item in skills if isinstance(item, dict)]
    meta = {
        "schema_version": schema_version,
        "generated_at": str(data.get("generated_at") or ""),
        "source": str(data.get("source") or ""),
        "catalogue_version": str(data.get("catalogue_version") or ""),
        "source_revision": str(data.get("source_revision") or ""),
        "total_skills": data.get("total_skills", len(valid_skills)),
        "path": str(path),
    }
    return meta, valid_skills


def format_snapshot_freshness(
    meta: dict[str, Any],
    now: datetime | None = None,
) -> str:
    """Format a concise snapshot freshness line from snapshot metadata."""
    generated_at = str(meta.get("generated_at") or "").strip()
    total_skills = meta.get("total_skills", "?")
    version = str(meta.get("catalogue_version") or "").strip()

    age_label = "unknown age"
    if generated_at:
        try:
            parsed = datetime.fromisoformat(generated_at.replace("Z", "+00:00"))
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=timezone.utc)
            current = now or datetime.now(timezone.utc)
            delta_seconds = max(0, int((current - parsed).total_seconds()))
            days = delta_seconds // 86400
            hours = (delta_seconds % 86400) // 3600
            if days > 0:
                age_label = f"{days}d {hours}h ago"
            elif hours > 0:
                age_label = f"{hours}h ago"
            else:
                minutes = delta_seconds // 60
                age_label = f"{minutes}m ago"
        except ValueError:
            age_label = "unparsed timestamp"

    version_part = f", version {version}" if version else ""
    ts_part = generated_at or "unknown"
    return f"Local Snapshot: {ts_part} ({age_label}{version_part}, {total_skills} skills)"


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
