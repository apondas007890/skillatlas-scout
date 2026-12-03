# SkillAtlas Scout

**Status:** Local Catalogue Snapshot (`skillatlas.catalogue.v1`, `4,541` skills) — Offline Search, Filtering, Sorting & Pagination

**Last Updated:** 2026-12-03

**Repository:** https://github.com/apondas007890/skillatlas-scout

SkillAtlas Scout is an agent-independent AI resource discovery and recommendation assistant backed by a **local JSON snapshot** (`data/catalogue/skills.json`) synced from the canonical **SkillAtlas** catalogue.

> [!NOTE]
> Scout uses zero-dependency **Python 3** scripts ([scripts/search.py](scripts/search.py), [scripts/details.py](scripts/details.py)), a bundled local catalogue snapshot ([data/catalogue/skills.json](data/catalogue/skills.json)), a root [SKILL.md](SKILL.md) skill definition, and offline `unittest` tests ([tests/test_scripts.py](tests/test_scripts.py)). Ordinary search and detail lookups run **100% locally** without querying the SkillAtlas Worker API. Search ranking is deterministic keyword-based ranking (not semantic search).

---

## Why SkillAtlas Scout Exists

Developers using AI coding environments often know *what* they want to accomplish, but do not know which AI skills, MCP servers, rules, or resources exist, whether they are compatible with their specific tool, or what evidence supports their usefulness.

SkillAtlas Scout bridges this gap by helping users:

- Describe goals in natural language.
- Answer targeted follow-up questions when requirements are unclear.
- Search the central **SkillAtlas** catalogue (without duplicating it).
- Compare candidate resources based on capabilities, evidence, compatibility, requirements, and limitations.
- Receive ranked recommendations with clear explanations and links to original sources.

---

## What Scout Is (and Is Not)

- **Scout is** a discovery, evaluation, and recommendation assistant.
- **Scout is not** the SkillAtlas catalogue itself (SkillAtlas is the central website and catalogue).
- **Scout is not** an automatic installer or configuration manager. It never installs, downloads, executes, or modifies files or agent settings without explicit user permission.

---

## Usage & Installation

### Option A: Standalone CLI

Requires **Git** and **Python 3** (uses standard library only; no `pip install` required).

1. **Clone the repository:**
   ```bash
   git clone https://github.com/apondas007890/skillatlas-scout.git
   cd skillatlas-scout
   ```
2. **Search the local SkillAtlas snapshot** (deterministic whole-token ranking, local filtering/sorting/pagination, and snapshot freshness indicator):
   ```bash
   python scripts/search.py "testing" --agent "cursor"
   python scripts/search.py "mcp" --type "MCP Server" --primary-type --sort stars --limit 5 --offset 0
   ```
   - `--type` filters by associated `resource_types`. Add `--primary-type` to require an exact `primary_resource_type` match.
   - `--category`, `--sort` (`relevance|quality|stars|name`), `--limit`, `--offset`, and `--include-weak` (optional; weaker matches are excluded by default) operate locally on `data/catalogue/skills.json`.
3. **Look up full details for a specific resource ID (offline):**
   ```bash
   python scripts/details.py "petrkindlmann-qa-skills"
   ```
4. **Refresh Scout's local snapshot from SkillAtlas:**
   Run the canonical sync script from the `ai-skills-index` repository:
   ```bash
   node ../ai-skills-index/scripts/sync-scout-snapshot.mjs --export-remote
   ```
   Or sync from an existing SQL export (`--from-sql`) and verify matching SHA-256 hashes on both copies.

### Option B: AI Agent Skill

Copying `SKILL.md` alone is **insufficient** — you must include `SKILL.md`, `scripts/`, and `data/catalogue/skills.json`:

```text
<agent-skills-dir>/skillatlas-scout/
├── SKILL.md
├── data/
│   └── catalogue/
│       └── skills.json
└── scripts/
    ├── _client.py
    ├── search.py
    └── details.py
```

Documented project-level / user-level skill paths (from official environment docs; see [docs/integrations/supported-environments.md](docs/integrations/supported-environments.md)):

- **Google Antigravity:** `.agents/skills/skillatlas-scout/` (workspace) or `~/.gemini/config/` (global)
- **Claude Code:** `.claude/skills/skillatlas-scout/` (project) or `~/.claude/skills/skillatlas-scout/` (personal)
- **Cursor:** `.cursor/skills/skillatlas-scout/` or `.agents/skills/skillatlas-scout/` (project); `~/.cursor/skills/skillatlas-scout/` (global)
- **OpenAI Codex:** `.agents/skills/skillatlas-scout/` or `.codex/skills/skillatlas-scout/` (repo); `~/.codex/skills/skillatlas-scout/` (user)

> [!IMPORTANT]
> Official format support does **not** prove Scout has been live-tested end-to-end inside each agent. The remaining 8 target environments (Gemini CLI, GitHub Copilot, Windsurf, Cline, Roo Code, OpenCode, Kiro, Aider) are currently **Pending verification**.

Once installed, ask your agent to discover tools or skills for a task (e.g., *"Use skillatlas-scout to find Playwright browser automation skills for Cursor"*). `SKILL.md` instructs the agent to resolve `scripts/` relative to the installed skill directory and operate in read-only discovery mode.

---

## Current Project Status

| Area | Status |
| :--- | :--- |
| Repository & Documentation Structure | **Confirmed / Active** |
| Core Architecture & Tech Stack | **Confirmed** (Python 3 stdlib + `SKILL.md`; see [ADR-002](docs/decisions/ADR-002-python3-cli-and-skill-delivery.md)) |
| SkillAtlas Data Source | **Local JSON Snapshot** (`data/catalogue/skills.json`, `skillatlas.catalogue.v1`, `4,541` skills; synced from SkillAtlas) |
| Search Relevance, Sorting & Pagination | **Implemented** (deterministic keyword ranking, quality-tier filtering, `--agent`, `--type`, `--primary-type`, `--category`, `--sort`, `--limit`, `--offset`, `--include-weak`, freshness indicator) |
| Automated Unit Tests (`tests/test_scripts.py`) | **Implemented** (`29` offline `unittest` tests, including no-network verification) |
| CI/CD (`.github/workflows/ci.yml`) | **Added** (pending GitHub Actions run) |
| Agent Compatibility Evidence | **4** official docs verified (live agent workflows not yet tested); **8** pending verification |
| License | **Confirmed (MIT)** — [LICENSE](LICENSE) |

For the full internal handover and status report, see [READFIRST.md](READFIRST.md).

---

## Documentation Map

- [READFIRST.md](READFIRST.md) — Mandatory internal handover for developers and AI agents.
- [AGENTS.md](AGENTS.md) — Permanent rules for AI coding agents.
- [CONTRIBUTING.md](CONTRIBUTING.md) — Contribution workflow and standards.
- [SECURITY.md](SECURITY.md) — Security reporting and non-negotiable safety boundaries.
- [CHANGELOG.md](CHANGELOG.md) — Chronological record of changes.
- [docs/architecture/](docs/architecture/system-overview.md) — System overview, integration, data flow, compatibility, security.
- [docs/product/](docs/product/product-vision.md) — Product vision, clarification flow, ranking criteria.
- [docs/integrations/](docs/integrations/skillatlas-api.md) — SkillAtlas API, upstream evidence, supported environments.
- [docs/development/](docs/development/development-setup.md) — Setup, coding standards, testing, release, tooling/skills ledger.
- [docs/decisions/](docs/decisions/README.md) — Architecture Decision Records (ADRs).
- [docs/audit/](docs/audit/initial-repository-audit.md) — Repository audits and findings.

---

## Contributing

Contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) and [READFIRST.md](READFIRST.md) before opening a pull request.
