# ADR-002: Python 3 Standard-Library Search Script and SKILL.md Delivery

## Status
Accepted

## Date
2026-12-02

## Context
SkillAtlas Scout needs an initial implementation that works across multiple AI coding environments (Claude Code, Cursor, Google Antigravity, Codex, Gemini CLI, etc.) without introducing heavy runtime dependencies or violating the read-only, discovery-only boundaries established in ADR-001.

## Decision
1. **Python 3 Standard-Library Script (`scripts/search.py`):** Use Python 3 with built-in `urllib.request` and `json` (zero third-party dependencies) to query `GET https://skillatlas.apondas007890.workers.dev/api/skills` with bounded `limit=3` and an explicit `User-Agent` header (`SkillAtlas-Scout/0.1`).
2. **Agent Skill Interface (`SKILL.md`):** Provide a root `SKILL.md` with YAML frontmatter and explicit workflow/safety instructions (1 clarifying question when vague, execute `scripts/search.py`, present top 3 results with rationale, never install/execute recommended tools).

## Alternatives Considered
- **Node.js / TypeScript CLI with external HTTP packages:** Rejected for Phase 2 to avoid `package.json`/install steps and keep cross-agent execution zero-dependency.
- **Full MCP Server:** Deferred; may be evaluated in a future phase if needed.

## Consequences
- Zero external Python dependencies (`pip install` not required).
- Works wherever Python 3 is available.
- Requires sending an explicit `User-Agent` header because Cloudflare blocks Python's default `Python-urllib/*` `User-Agent` with `HTTP 403`.
