# SkillAtlas Scout

**Status:** Phase 4+ — Keyword Relevance, Type Filtering, CI, and Compatibility Docs

**Last Updated:** 2026-12-02

**Repository:** https://github.com/apondas007890/skillatlas-scout

SkillAtlas Scout is an agent-independent AI resource discovery and recommendation assistant that connects to the main SkillAtlas catalogue.

> [!NOTE]
> Scout uses zero-dependency **Python 3** scripts ([scripts/search.py](scripts/search.py), [scripts/details.py](scripts/details.py)), a root [SKILL.md](SKILL.md) skill definition, and mocked `unittest` tests ([tests/test_scripts.py](tests/test_scripts.py)). Search ranking is deterministic keyword-based ranking (not semantic search).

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
2. **Search the SkillAtlas catalogue** (bounded 10-candidate window, deterministic whole-token keyword ranking, top 3 returned):
   ```bash
   python scripts/search.py "testing" --agent "cursor"
   python scripts/search.py "mcp" --type "MCP Server" --primary-type
   ```
   - `--type` filters by associated `resource_types`. Add `--primary-type` to require an exact `primary_resource_type` match (applied client-side to the bounded candidate set).
3. **Fetch full details for a specific resource ID:**
   ```bash
   python scripts/details.py "petrkindlmann-qa-skills"
   ```

### Option B: AI Agent Skill

Copying `SKILL.md` alone is **insufficient** — you must include both `SKILL.md` and the complete `scripts/` directory:

```text
<agent-skills-dir>/skillatlas-scout/
├── SKILL.md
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
| SkillAtlas API Contract | **Confirmed** (`GET /api/skills` & `GET /api/skills/:id` inspected `2026-12-02`) |
| Search Relevance & Type Filtering | **Implemented** (deterministic keyword ranking + `--agent`, `--type`, `--primary-type`) |
| Automated Unit Tests (`tests/test_scripts.py`) | **Implemented** (`27` mocked `unittest` tests) |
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
