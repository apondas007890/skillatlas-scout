# Development Tooling and Skills Ledger

**Last Updated:** 2026-12-02

This document tracks **development tooling** used to build and maintain SkillAtlas Scout.

> [!IMPORTANT]
> **Strict Separation Rule:**
> - **Development tooling** = Skills, tools, MCP servers, CLIs, libraries, and agents used by developers/AI agents to *build* SkillAtlas Scout.
> - **Recommended resources** = AI skills, MCP servers, and tools that SkillAtlas Scout *recommends* to its end users.
>
> **Never mix these two lists.** Only record development tools and skills actually used in a development session or evidenced in the repository.

---

## 1. Active / Observed Development Tools and Skills

| Name | Type | Version / Commit | Source URL | Purpose | Development Task Used In | Contribution | Currently Active | Limitations |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Antigravity AI Coding Agent** (Gemini 4 Hydrogen Medium) | Development tool / AI agent | `Unknown` (session runtime) | `Unknown` (IDE built-in) | Repository inspection and documentation authoring | Initial repository foundation & docs (`2026-12-02`) | Inspected workspace, initialized local Git repo, authored root and `docs/` documentation | Yes | No prior session history exists before `2026-12-02` |
| **documentation-and-adrs** | Agent skill | `Unknown` (local plugin skill) | Local: `C:\Users\apondas007890\.gemini\config\plugins\agent-skills\skills\documentation-and-adrs\SKILL.md` | ADR structure, status lifecycle, and documentation drift guidance | Initial documentation & ADR-001 setup (`2026-12-02`) | Informed ADR format (`docs/decisions/`) and documentation standards | Yes | Local plugin path; external source URL not inspected |
| **Git** | CLI tool | `2.55.0.windows.4` | https://git-scm.com/ | Version control | Initial repository setup (`2026-12-02`) | Initialized local `main` branch and configured `origin` remote | Yes | Local repo only; not yet pushed to GitHub |
| **PowerShell (`pwsh`)** | CLI / Shell | `Unknown` (Windows host shell) | `Unknown` | Running local inspection and verification commands | Initial repository inspection & link verification (`2026-12-02`) | Executed directory, git, and tool-version checks | Yes | — |

| **Python** | Runtime / CLI | `3.14.7` | https://www.python.org/ | Core search script runtime (`scripts/search.py`) and doc link validation | Phase 1 link check & Phase 2 `scripts/search.py` (`2026-12-02`) | Zero-dependency HTTP client (`urllib.request`, `json`) and CLI execution | Yes | Requires explicit `User-Agent` header for Cloudflare-fronted SkillAtlas API |
| **SkillAtlas Read-Only Worker API** | External API | `Unknown` (live `GET /api/skills`) | https://skillatlas.apondas007890.workers.dev/api/skills | Live catalogue search endpoint | Phase 2 API inspection & validation (`2026-12-02`) | Provides structured resource metadata (`ok`, `total`, `count`, `skills`) | Yes | Blocks default `Python-urllib/*` `User-Agent` with `HTTP 403` |

---

## 2. Installed on Machine (Not Yet Used by Project)

The following tools were detected on the development machine during inspection (`2026-12-02`), but have **not** been used to build Scout yet:

- **Node.js** (`v24.21.0`) and **npm** (`11.19.0`)

*(Other agent skills exist in the local IDE environment but were not invoked during this task and are intentionally omitted.)*

---

## 3. Prior History

- **Pre-`2026-12-02` tooling history:** `Unknown` / None (the repository was empty prior to `2026-12-02`).
