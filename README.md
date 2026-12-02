# SkillAtlas Scout

**Status:** Phase 4 — Filtering, Unit Tests, and Release Polish Implemented

**Last Updated:** 2026-12-02

**Repository:** https://github.com/apondas007890/skillatlas-scout

SkillAtlas Scout is an agent-independent AI resource discovery and recommendation assistant that connects to the main SkillAtlas catalogue.

> [!NOTE]
> Scout uses zero-dependency Python 3 scripts ([scripts/search.py](scripts/search.py), [scripts/details.py](scripts/details.py)), a root [SKILL.md](SKILL.md) skill definition, and `unittest` unit tests ([tests/test_scripts.py](tests/test_scripts.py)). CI/CD workflows are not yet configured.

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

## Target AI Coding Environments (Planned)

Scout is intended to support multiple AI coding environments, with compatibility backed by verified evidence rather than assumptions:

- Claude Code
- Cursor
- Google Antigravity
- OpenAI Codex
- Gemini CLI
- GitHub Copilot
- Windsurf
- Cline
- Roo Code
- OpenCode
- Kiro
- Aider

Current compatibility evidence status for all 12 environments: **Unknown / Pending verification** (see [docs/integrations/supported-environments.md](docs/integrations/supported-environments.md)).

---

## Planned Architecture (High-Level)

- **Catalogue Integration (Planned):** Connects to the existing SkillAtlas catalogue via a controlled, read-only Worker API. No direct Cloudflare D1 database credentials or write access.
- **Resource Efficiency (Planned):** Designed around Cloudflare Workers and D1 Free plan constraints (indexed search, limited candidate sets, selective upstream GitHub evidence retrieval, caching).
- **Implementation Stack:** Python 3 standard library (`urllib.request`, `json`, `argparse`) + [SKILL.md](SKILL.md) (see [ADR-002](docs/decisions/ADR-002-python3-cli-and-skill-delivery.md)).

See [docs/architecture/system-overview.md](docs/architecture/system-overview.md) and [docs/architecture/skillatlas-integration.md](docs/architecture/skillatlas-integration.md).

---

## Quick Start (3-Step Agent Setup)

1. **Clone the repository** (requires Python 3 and Git; no `pip install` needed):
   ```bash
   git clone https://github.com/apondas007890/skillatlas-scout.git
   cd skillatlas-scout
   ```
2. **Verify the search CLI works locally:**
   ```bash
   python scripts/search.py "testing" --agent "cursor"
   ```
3. **Add `SKILL.md` to your AI coding agent:**
   - Point your agent's skill/instruction loader to [SKILL.md](SKILL.md) (or copy this repository into your agent's skills directory, depending on your environment).
   - Once loaded, ask your agent what you want to accomplish; it will use `scripts/search.py` and `scripts/details.py` in read-only discovery mode.

### Example Terminal Output

Captured output from `python scripts/search.py "testing" --agent "cursor"`:

```text
SkillAtlas Scout results for "testing" (showing 3 of 40):

1. Qa Skills (id: petrkindlmann-qa-skills)
   URL: https://github.com/petrkindlmann/qa-skills
   Resource Type: Agent Skill
   Capability: Browser & workflow automation
   Best For: Works with: claude-code, codex, cursor, gemini-cli; Key topics: agent-skills, agentskills, ai-agents, ai-testing, ci-cd
   Trust Level: Repo Signals only (not independently hands-on tested) — Evaluated from upstream repository signals (308 stars, MIT license) and https://raw.githubusercontent.com/petrkindlmann/qa-skills/HEAD/README.md. Not independently hands-on tested.

2. agent-qa run review (id: developersglobal-skills-agent-qa-run-review)
   URL: https://github.com/DevelopersGlobal/ai-agent-skills/tree/main/skills/agent-qa-run-review
   Resource Type: Agent Skill
   Capability: Agent memory & context
   Best For: Evaluating agent-qa run review for agent memory & context workflows; Supporting Frontend and UI/UX Design tasks
   Trust Level: Repo Signals only (not independently hands-on tested) — Evaluated from upstream repository signals (unknown license) and https://raw.githubusercontent.com/DevelopersGlobal/ai-agent-skills/HEAD/skills/agent-qa-run-review/SKILL.md. Not independently hands-on tested.

3. Testdriverai (id: testdriverai-testdriverai)
   URL: https://github.com/testdriverai/testdriverai
   Resource Type: Agent Skill
   Capability: Agent workflow skills
   Best For: Works with: claude-code, codex; Key topics: agent, agent-skills, agentic-coding, ai, ai-agent
   Trust Level: Repo Signals only (not independently hands-on tested) — Evaluated from upstream repository signals (342 stars, Unknown license) and https://raw.githubusercontent.com/testdriverai/testdriverai/HEAD/README.md. Not independently hands-on tested.
```

---

## Current Project Status

| Area | Status |
| :--- | :--- |
| Repository & Documentation Structure | **Confirmed / Active** |
| Core Architecture & Tech Stack | **Confirmed** (Python 3 stdlib + `SKILL.md`; see [ADR-002](docs/decisions/ADR-002-python3-cli-and-skill-delivery.md)) |
| SkillAtlas API Contract | **Confirmed** (`GET /api/skills` & `GET /api/skills/:id` inspected `2026-12-02`) |
| Scout Implementation (`scripts/search.py`, `scripts/details.py`, `SKILL.md`) | **Implemented & Validated** |
| Automated Unit Tests (`tests/test_scripts.py`) | **Implemented (`unittest`)** |
| CI/CD | **Not started** |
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

Contributions are welcome once the foundation and architecture decisions are established. Please read [CONTRIBUTING.md](CONTRIBUTING.md) and [READFIRST.md](READFIRST.md) before opening a pull request.
