# System Overview

**Status:** Pre-Implementation (`Confirmed` boundaries, `Proposed` architecture, `Not yet decided` tech stack)  
**Last Updated:** 2026-12-02

---

## 1. System Identity and Boundaries (Confirmed)

**SkillAtlas Scout** is an agent-independent AI resource discovery and recommendation assistant.

| Aspect | Confirmed Boundary |
| :--- | :--- |
| **Role** | Discovery, clarification, comparison, compatibility evaluation, and ranked recommendation assistant |
| **Relationship to SkillAtlas** | Consumes the central **SkillAtlas** catalogue; does not replace or duplicate it |
| **Catalogue Access** | Read-only via controlled SkillAtlas Worker API (no direct Cloudflare D1 access) |
| **Action Scope** | Discovery and recommendation only — never installs, configures, executes, or modifies files without explicit user permission |

---

## 2. Confirmed Architecture vs. Proposed Architecture

### Confirmed

- **No implemented components exist yet.** The repository contains only documentation.
- **Single source of truth:** The SkillAtlas catalogue remains the sole catalogue of record.
- **Infrastructure constraint:** The main SkillAtlas catalogue runs on **Cloudflare Workers** and **Cloudflare D1 (Free plan)**. Scout must be designed to respect those limits.
- **Security model:** Untrusted external content (GitHub repos, READMEs, skill files) must be isolated from system instructions and permission checks.

### Proposed (Not Yet Approved or Implemented)

The following conceptual architecture is **proposed** and subject to change after inspecting the SkillAtlas API contract:

```
User (in any AI coding environment or client)
  │
  ▼
[Scout Interaction & Clarification Layer]  (Proposed)
  │  - Parses natural-language goal
  │  - Asks targeted follow-up questions if ambiguous
  ▼
[Scout Retrieval & Evidence Layer]         (Proposed)
  │  ├──► [SkillAtlas Read-Only Worker API] (Confirmed target, contract Unknown)
  │  └──► [Selective Upstream GitHub Evidence] (Proposed, rate-limited & cached)
  ▼
[Scout Evaluation & Ranking Engine]        (Proposed)
  │  - Matches capabilities, requirements, limitations
  │  - Verifies environment compatibility from evidence
  ▼
Ranked Recommendations + Explanations + Source Links
```

---

## 3. Not Yet Decided

- **Delivery form factor:** MCP server, CLI tool, library/SDK, web/API service, or multi-surface package.
- **Programming language & runtime:** TypeScript/Node.js, Python, or Cloudflare Worker.
- **LLM / reasoning integration:** Whether Scout runs as an agent skill/prompt workflow, an MCP server used by the host agent, or uses its own LLM calls.
- **Caching layer:** In-memory, local file cache, or Cloudflare KV/Cache API (must not introduce a paid database without explicit approval).

---

## 4. Related Documents

- [SkillAtlas Integration](skillatlas-integration.md)
- [Proposed Data Flow](data-flow.md)
- [Agent Compatibility](agent-compatibility.md)
- [Security and Permissions](security-and-permissions.md)
- [ADR-001: Documentation-First and Read-Only Boundary](../decisions/ADR-001-documentation-first-and-read-only-boundary.md)
