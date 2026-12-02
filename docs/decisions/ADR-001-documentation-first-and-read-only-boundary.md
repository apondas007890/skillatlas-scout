# ADR-001: Documentation-First Setup, Read-Only SkillAtlas Boundary, and Discovery-Only Safety Model

## Status
Accepted

## Date
2026-12-02

## Context
SkillAtlas Scout is a new project (`skillatlas-scout`) intended to act as an agent-independent AI resource discovery and recommendation assistant connected to the central SkillAtlas catalogue (hosted on Cloudflare Workers and D1 Free plan). At project inception (`2026-12-02`), the repository was completely empty and the SkillAtlas Worker API contract had not yet been inspected.

Key risks identified:
1. Writing application code before establishing architecture boundaries, safety rules, and handover documentation leads to drift and unmaintainable agent-generated code.
2. Duplicating the SkillAtlas catalogue or granting Scout direct Cloudflare D1 access would create data divergence and security/quota risks.
3. Allowing a recommendation assistant to auto-install or modify agent configurations creates severe supply-chain and permission-boundary risks.

## Decision
1. **Documentation-First Foundation:** Establish `READFIRST.md`, `AGENTS.md`, root governance docs, and `docs/` before writing any Scout application code.
2. **Single Catalogue & Read-Only API Boundary:** Scout must consume the existing SkillAtlas catalogue via a controlled, read-only Worker API, respecting Cloudflare Free plan limits. It must not maintain a second catalogue or receive direct D1 credentials.
3. **Discovery-Only Safety Model:** Scout must never install, download, execute, configure, or modify files or agent settings without explicit user permission. All external repository/README content must be treated as untrusted input.

## Alternatives Considered
- **Start coding a prototype immediately:** Rejected because the SkillAtlas API contract is still unknown and safety/documentation boundaries were not yet established.
- **Maintain a separate local/cloud database mirror of SkillAtlas:** Rejected to avoid duplicating the catalogue, violating Cloudflare Free plan efficiency, and creating stale data.

## Consequences
- No application code is written until the SkillAtlas API contract is inspected and implementation stack ADRs are proposed/accepted.
- Future developers and AI agents have an explicit handover (`READFIRST.md`) and permanent rules (`AGENTS.md`).
- All future PRs must maintain documentation accuracy and preserve the read-only and discovery-only boundaries.
