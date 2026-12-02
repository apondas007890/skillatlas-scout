# SkillAtlas Scout

**Status:** Phase 2 Core Search Script & `SKILL.md` Implemented  
**Last Updated:** 2026-12-02  
**Repository:** https://github.com/apondas007890/skillatlas-scout

SkillAtlas Scout is an agent-independent AI resource discovery and recommendation assistant that connects to the main SkillAtlas catalogue.

> [!NOTE]
> Phase 2 implements the zero-dependency Python 3 search script ([scripts/search.py](scripts/search.py)), the agent skill definition ([SKILL.md](SKILL.md)), and the verified read-only SkillAtlas API contract. Automated unit test suites and CI/CD are not yet configured.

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
- **Implementation Stack:** **Not yet decided** (pending SkillAtlas API contract inspection and architecture decisions).

See [docs/architecture/system-overview.md](docs/architecture/system-overview.md) and [docs/architecture/skillatlas-integration.md](docs/architecture/skillatlas-integration.md).

---

## Current Project Status

| Area | Status |
| :--- | :--- |
| Repository & Documentation Structure | **Confirmed / Active** |
| Core Architecture & Tech Stack | **Confirmed for Phase 2** (Python 3 stdlib + `SKILL.md`; see [ADR-002](docs/decisions/ADR-002-python3-cli-and-skill-delivery.md)) |
| SkillAtlas API Contract | **Confirmed** (`GET /api/skills` inspected `2026-12-02`) |
| Scout Implementation (`scripts/search.py`, `SKILL.md`) | **Implemented & Validated** |
| Automated Tests & CI/CD | **Not started** |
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
