# System Overview

**Status:** `Implemented` (Zero-dependency Python 3 CLI + `SKILL.md` + local JSON snapshot `data/catalogue/skills.json`)
**Last Updated:** 2026-12-03

---

## 1. System Identity and Boundaries (Confirmed)

**SkillAtlas Scout** is an agent-independent AI resource discovery and recommendation assistant.

| Aspect | Confirmed Boundary |
| :--- | :--- |
| **Role** | Discovery, clarification, comparison, compatibility evaluation, and ranked recommendation assistant |
| **Relationship to SkillAtlas** | Consumes a local JSON snapshot (`data/catalogue/skills.json`) synced from the central **SkillAtlas** catalogue; does not replace or duplicate it |
| **Catalogue Access** | Offline read-only access to `data/catalogue/skills.json` (no direct Cloudflare D1 access and no runtime Worker API calls) |
| **Action Scope** | Discovery and recommendation only — never installs, configures, executes, or modifies files without explicit user permission |

---

## 2. Implemented Architecture

- **Delivery & runtime:** Zero-dependency Python 3 CLI (`scripts/search.py`, `scripts/details.py`, `scripts/_client.py`) paired with root [SKILL.md](../../SKILL.md) (see [ADR-002](../decisions/ADR-002-python3-cli-and-skill-delivery.md)).
- **Single source of truth:** SkillAtlas D1 remains the canonical source of truth; `data/catalogue/skills.json` (`skillatlas.catalogue.v1`, `4,541` skills) is synced periodically from `ai-skills-index` and verified by SHA-256.
- **Security model:** Untrusted external content (GitHub repos, READMEs, skill files) is isolated from system instructions and permission checks.

```text
User (CLI or AI coding environment via SKILL.md)
  │
  ▼
[Scout Clarification & Intent Layer]
  │  - Parses goal + optional --agent / --type / --primary-type / --category / --sort / --include-weak
  ▼
[Local Snapshot Search & Detail Engine] (`scripts/search.py`, `scripts/details.py`)
  │  └──► [data/catalogue/skills.json] (Offline, read-only, SHA-256-synced from SkillAtlas)
  ▼
[Relevance Classification & Deterministic Ranking]
  │  - Classifies [strong], [partial], [weak] (weak excluded by default)
  │  - Ranks deterministically by phrase, domain-specific coverage, name/description/details evidence, quality, stars
  ▼
Ranked Recommendations (or honest no-relevant-match notice) + Source Links
```

---

## 3. Related Documents

- [SkillAtlas Integration](skillatlas-integration.md)
- [Data Flow](data-flow.md)
- [Agent Compatibility](agent-compatibility.md)
- [Security and Permissions](security-and-permissions.md)
- [ADR-001: Documentation-First and Read-Only Boundary](../decisions/ADR-001-documentation-first-and-read-only-boundary.md)
- [ADR-002: Python 3 CLI and SKILL.md Delivery](../decisions/ADR-002-python3-cli-and-skill-delivery.md)
