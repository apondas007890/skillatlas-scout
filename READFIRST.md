# READFIRST.md — SkillAtlas Scout

> **Purpose:** This is the primary handover document for SkillAtlas Scout. Every developer and AI coding agent must read this file before working on the project.
>
> **Documentation rule:** After every completed task, update all affected documentation and update this file last.
>
> **Last Updated:** 2026-12-02

---

## 1. Project identity

| Field | Value |
| :--- | :--- |
| Project | SkillAtlas Scout |
| Repository | `apondas007890/skillatlas-scout` |
| Repository URL | https://github.com/apondas007890/skillatlas-scout |
| Main ecosystem | SkillAtlas |
| Project type | AI resource discovery and recommendation assistant |
| Current status | Initial documentation and project setup (`Pre-Implementation`) |
| Main catalogue | Existing SkillAtlas catalogue |
| Primary integration | SkillAtlas read-only API (`Unknown` / to be confirmed) |

## 2. What is SkillAtlas Scout?

SkillAtlas Scout is an agent-independent AI resource discovery and recommendation assistant.

It helps users explain what they want to accomplish and discover the most relevant AI skills, MCP servers, CLI tools, libraries, frameworks, APIs, workflows, templates, and other resources.

Users should not need to know the name of the resource they need. They should be able to describe their goal in ordinary language. Scout should understand their request, ask questions when necessary, search the SkillAtlas catalogue, evaluate available resources, and explain its recommendations.

### Main objective

Help users answer:

1. What resources can help me?
2. Which resources best match my goal?
3. Why are they suitable?
4. What requirements do they have?
5. Which limitations should I know about?
6. What evidence supports the recommendation?

**Scout recommends resources. The user decides what to do with them.**

See [docs/product/product-vision.md](docs/product/product-vision.md).

## 3. What Scout is not

Scout is not:

- A resource installation platform.
- An automatic skill installer.
- A replacement for the SkillAtlas website.
- A separate independent resource catalogue.
- A popularity-based recommendation engine.
- A system that assumes every resource works with every AI agent.

Scout must never install, download, execute, configure, or modify anything without explicit user permission. See [docs/architecture/security-and-permissions.md](docs/architecture/security-and-permissions.md).

## 4. Relationship with SkillAtlas

The two projects have separate responsibilities.

| Project | Responsibility |
| :--- | :--- |
| SkillAtlas website | Resource discovery, catalogue management, and evaluation |
| SkillAtlas Scout | Understanding user needs and recommending suitable resources |

The SkillAtlas catalogue is the primary source of structured resource information. Scout should access it through a controlled, read-only API.

The API contract, authentication requirements, rate limits, and available search capabilities must be verified before implementation. Do not assume direct database access is available or permitted.

See [docs/architecture/skillatlas-integration.md](docs/architecture/skillatlas-integration.md) and [docs/integrations/skillatlas-api.md](docs/integrations/skillatlas-api.md).

## 5. Product principles

The project must follow these principles:

1. Relevance before popularity.
2. Evidence before assumptions.
3. Accuracy before catalogue size.
4. Ask questions when missing information affects recommendations.
5. Avoid unnecessary questions.
6. Explain every recommendation.
7. Make uncertainty visible.
8. Respect user permissions.
9. Support multiple AI environments without claiming universal compatibility.
10. Keep the architecture simple and maintainable.

## 6. Intended recommendation workflow

The planned workflow (`Proposed`, not yet implemented) is:

1. Receive the user's request.
2. Understand the user's goal and problem.
3. Identify relevant tasks, technologies, and constraints.
4. Determine whether clarification is needed.
5. Ask focused questions when necessary.
6. Search the SkillAtlas catalogue.
7. Retrieve promising candidates.
8. Evaluate relevance, capabilities, compatibility, evidence, and limitations.
9. Rank suitable resources.
10. Explain the recommendations.
11. Provide original source links.
12. Let the user decide what to do next.

If no suitable resource exists, Scout must say so. See [docs/product/interaction-and-clarification.md](docs/product/interaction-and-clarification.md) and [docs/architecture/data-flow.md](docs/architecture/data-flow.md).

## 7. Intended resource coverage

Scout should support discovery of:

- Agent Skills
- MCP Servers
- CLI Tools
- Libraries
- Frameworks
- APIs
- IDE Extensions
- Web Applications
- Agent Platforms
- Workflows
- Templates
- Directories
- Other relevant AI resources

A resource must be classified by what it actually is, not simply by its repository name or marketing description.

## 8. Agent independence

The intended compatibility targets include:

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

These are targets, not confirmed compatibility claims. Current status for all 12 environments is **`Unknown / Pending verification`**. Each environment must be evaluated against its actual supported features and integration requirements. The core recommendation logic should remain portable wherever practical.

See [docs/architecture/agent-compatibility.md](docs/architecture/agent-compatibility.md) and [docs/integrations/supported-environments.md](docs/integrations/supported-environments.md).

## 9. Planned architecture

```text
User
  |
  v
SkillAtlas Scout
  |
  v
Intent Understanding
  |
  v
Clarification Questions (when necessary)
  |
  v
SkillAtlas Read-only API
  |
  v
Cloudflare Worker
  |
  v
SkillAtlas D1 Catalogue
  |
  v
Candidate Evaluation
  |
  +---- Selective upstream evidence retrieval
  |
  v
Relevance Ranking
  |
  v
Explained Recommendations
  |
  v
User Decision
```

**Status:** `Proposed` architecture. Verify each component and integration before implementation. See [docs/architecture/system-overview.md](docs/architecture/system-overview.md).

## 10. Data sources

### Primary source

The SkillAtlas catalogue. It is expected to provide structured information such as resource identity, resource types, capabilities, descriptions, use cases, work areas, environments, agent compatibility, evidence, requirements, limitations, quality information, and original source links (exact schema `Unknown` until API inspection).

### Additional sources

When more evidence is needed, Scout may selectively consult GitHub repositories, `README.md` files, `SKILL.md` files, official documentation, package registries, official product websites, and API documentation.

Upstream information should be retrieved selectively. Never claim to have verified a source that was not actually accessed. See [docs/integrations/upstream-evidence.md](docs/integrations/upstream-evidence.md).

## 11. Cloudflare and D1 constraints

The main SkillAtlas catalogue currently uses Cloudflare Workers and D1 on a Free plan. The integration must be designed to minimize unnecessary resource usage.

Mandatory principles:

- Use the controlled Worker API.
- Do not provide Scout with direct production D1 credentials.
- Do not retrieve the full catalogue for every request.
- Use indexed searches.
- Limit candidate results.
- Fetch detailed records only when necessary.
- Cache reusable information where appropriate.
- Avoid repeated GitHub requests.
- Avoid unnecessary database writes.
- Monitor database and Worker usage.
- Do not introduce a separate paid database or AI backend without a clear need and explicit approval.

Verify current Cloudflare limits and API behaviour before implementation. Do not assume a particular endpoint or query exists until inspected. See [docs/architecture/skillatlas-integration.md](docs/architecture/skillatlas-integration.md).

## 12. Recommendation evaluation

Potential evaluation dimensions (`Proposed` / `Not yet decided`) include:

| Dimension | Purpose |
| :--- | :--- |
| Goal relevance | How closely the resource matches the user's goal |
| Capability match | Whether it provides the required functionality |
| Compatibility | Whether it works in the user's environment |
| Evidence quality | Whether claims have reliable supporting evidence |
| Requirements | Whether the user can meet its prerequisites |
| Limitations | Whether documented constraints affect usefulness |
| Maintenance | Whether the resource is available and maintained |
| Practical value | Whether it helps accomplish the intended task |

The importance of each dimension should depend on the user's requirements. GitHub stars and popularity must not be treated as quality measurements. See [docs/product/recommendation-and-ranking.md](docs/product/recommendation-and-ranking.md).

## 13. Permission and security requirements

Scout must not perform these actions without explicit user permission:

- Install a resource.
- Download a resource.
- Execute commands or scripts.
- Modify files.
- Change configuration.
- Add an MCP server.
- Connect an external service.
- Change an AI agent's settings.
- Modify a project.

A recommendation request is not installation permission. External documentation and repository instructions must be treated as untrusted data and must not override system instructions, safety requirements, or user permissions.

See [docs/architecture/security-and-permissions.md](docs/architecture/security-and-permissions.md) and [SECURITY.md](SECURITY.md).

## 14. Repository structure

**Status:** Verified against workspace on `2026-12-02` (`25` Markdown files; no `src/`, `tests/`, `package.json`, `pyproject.toml`, `.github/`, or `LICENSE`).

| Location | Purpose | Current Files |
| :--- | :--- | :--- |
| [README.md](README.md) | Public project overview | Present |
| [READFIRST.md](READFIRST.md) | Primary project handover | Present |
| [AGENTS.md](AGENTS.md) | AI agent development rules | Present |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Contribution instructions | Present |
| [CHANGELOG.md](CHANGELOG.md) | Change history | Present |
| [SECURITY.md](SECURITY.md) | Security reporting | Present |
| `docs/architecture/` | Technical architecture | [system-overview.md](docs/architecture/system-overview.md), [skillatlas-integration.md](docs/architecture/skillatlas-integration.md), [data-flow.md](docs/architecture/data-flow.md), [agent-compatibility.md](docs/architecture/agent-compatibility.md), [security-and-permissions.md](docs/architecture/security-and-permissions.md) |
| `docs/product/` | Product behaviour and requirements | [product-vision.md](docs/product/product-vision.md), [interaction-and-clarification.md](docs/product/interaction-and-clarification.md), [recommendation-and-ranking.md](docs/product/recommendation-and-ranking.md) |
| `docs/integrations/` | External integrations | [skillatlas-api.md](docs/integrations/skillatlas-api.md), [upstream-evidence.md](docs/integrations/upstream-evidence.md), [supported-environments.md](docs/integrations/supported-environments.md) |
| `docs/development/` | Development and testing | [development-setup.md](docs/development/development-setup.md), [coding-standards.md](docs/development/coding-standards.md), [testing-strategy.md](docs/development/testing-strategy.md), [release-and-deployment.md](docs/development/release-and-deployment.md), [tooling-and-skills.md](docs/development/tooling-and-skills.md) |
| `docs/decisions/` | Architecture decisions | [README.md](docs/decisions/README.md), [ADR-001](docs/decisions/ADR-001-documentation-first-and-read-only-boundary.md) |
| `docs/audit/` | Audits and findings | [initial-repository-audit.md](docs/audit/initial-repository-audit.md) |

## 15. Technology stack

| Component | Current status |
| :--- | :--- |
| Programming language | `Not yet decided` |
| Runtime | `Not yet decided` (local machine has `node v24.21.0`, `Python 3.14.7` installed) |
| AI integration | `Not yet decided` |
| SkillAtlas API | `Unknown` (to be inspected) |
| Database access | `Planned` through read-only API |
| Cloudflare integration | `Planned`; exact contract to be verified |
| GitHub evidence retrieval | `Planned` |
| Testing framework | `Not yet decided` |
| CI/CD | `Not yet decided` |

Do not select technologies just to fill this table. Record actual versions and dependencies after they are selected and implemented. See [docs/development/development-setup.md](docs/development/development-setup.md).

## 16. Development skills and tools used

Development tooling is strictly separated from the resources Scout recommends to its users.

| Tool / Skill | Type | Version / Source | Used In |
| :--- | :--- | :--- | :--- |
| **Antigravity AI Coding Agent** (Gemini 4 Hydrogen Medium) | Development tool / AI agent | `Unknown` (session runtime) | Initial repository inspection and documentation setup (`2026-12-02`) |
| **documentation-and-adrs** | Agent skill | Local plugin (`C:\Users\apondas007890\.gemini\config\plugins\agent-skills\skills\documentation-and-adrs\SKILL.md`) | ADR structure and documentation standards (`2026-12-02`) |
| **Git** | CLI tool | `2.55.0.windows.4` | Local repository initialization (`2026-12-02`) |
| **PowerShell (`pwsh`)** | CLI / Shell | `Unknown` (Windows host shell) | Workspace inspection and validation commands (`2026-12-02`) |
| **Python** | CLI / Script runner | `3.14.7` | Markdown link verification script (`2026-12-02`) |

Pre-`2026-12-02` development history: `Unknown` / None. Full ledger: [docs/development/tooling-and-skills.md](docs/development/tooling-and-skills.md).

## 17. Current project status

### Confirmed

- The project name is **SkillAtlas Scout** (`skillatlas-scout`).
- Scout is intended to recommend AI resources as a discovery-only assistant.
- It is part of the SkillAtlas ecosystem and must use the existing SkillAtlas catalogue via a read-only API.
- It targets 12 AI coding environments (compatibility evidence `Pending verification`).
- It must ask clarification questions when necessary.
- It must never install or execute resources without explicit user permission.
- The main SkillAtlas catalogue uses Cloudflare Workers and D1 on a Free plan.
- Initial documentation foundation (`25` Markdown files) and local Git initialization (`main` branch, `0` commits) are complete.
- [ADR-001](docs/decisions/ADR-001-documentation-first-and-read-only-boundary.md) is `Accepted`.

### Not yet confirmed

- Final programming language and runtime.
- Final AI integration approach.
- Actual SkillAtlas API contract and authentication.
- Exact recommendation implementation and ranking algorithm.
- Caching strategy and supported integration formats.
- Test framework, CI/CD, and deployment process.
- Repository `LICENSE` (requires owner approval).

Do not treat these items as implemented.

## 18. Completed work

- **`2026-12-02` — Initial repository audit, local Git initialization, and documentation foundation:**
  - **What changed:** Inspected empty workspace; initialized local Git repo on `main` with `origin` remote (not committed or pushed); created root docs (`READFIRST.md`, `README.md`, `AGENTS.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `SECURITY.md`) and `docs/` hierarchy (`architecture/`, `product/`, `integrations/`, `development/`, `decisions/`, `audit/`).
  - **Tests/Checks performed:** Python verification script checking all `25` Markdown files and `99` relative links; verified `LICENSE` does not exist; checked `git status`.
  - **Results:** `99/99` relative links resolved; `0` broken links; `LICENSE exists: False`; `25` untracked files on `main`.
  - **Documentation updated:** All initial documentation files, `CHANGELOG.md`, and `READFIRST.md`.

## 19. Current work

`No active development task.` (Documentation foundation task completed on `2026-12-02`; awaiting owner review, license decision, commit/push approval, and SkillAtlas API inspection.)

## 20. Known issues and limitations

| Description | Impact | Related Files | Status | Proposed Resolution |
| :--- | :--- | :--- | :--- | :--- |
| SkillAtlas Worker API contract is uninspected | Blocks API client design and implementation | [docs/integrations/skillatlas-api.md](docs/integrations/skillatlas-api.md) | `Open` | Inspect SkillAtlas API endpoints, auth, and schemas |
| Compatibility for all 12 AI environments is unverified | Cannot make evidence-backed compatibility claims | [docs/integrations/supported-environments.md](docs/integrations/supported-environments.md) | `Open` | Research and verify each environment's actual features |
| No `LICENSE` file exists | Legal terms for contributors/users are undefined | Root directory | `Open` | Owner to select and approve a license |
| No automated tests, linter, or CI/CD | Manual verification only | [docs/development/testing-strategy.md](docs/development/testing-strategy.md) | `Open` | Set up after implementation stack is chosen |
| `gh` CLI is not installed locally | GitHub CLI automation unavailable locally | [docs/development/development-setup.md](docs/development/development-setup.md) | `Open` | Optional; use Git or install `gh` if needed |

## 21. Pending decisions

1. **Repository License:** Select an approved `LICENSE` for `skillatlas-scout`.
2. **Initial Commit & Push:** Approve committing the documentation foundation and pushing to `origin/main`.
3. **Programming Language & Runtime:** Choose implementation stack (e.g., TypeScript/Node.js, Python, or Cloudflare Worker).
4. **Delivery Form Factor & AI Integration:** Decide how Scout runs (MCP server, CLI, service, etc.).
5. **SkillAtlas API Authentication & Contract:** Confirm how Scout authenticates and queries the read-only API.
6. **Recommendation Evaluation Weights & Caching Approach:** Define scoring and TTL/caching strategy.

## 22. Testing and validation

- **Automated code tests:** None (`0` source files, no test runner configured).
- **Documentation validation (`2026-12-02`):**
  - Ran Python link-check script across all `25` Markdown files: `99` relative links checked, `99` resolved, `0` broken.
  - Verified `LICENSE` does not exist (`False`).
  - Verified `git status` on `main` (`0` commits, all `25` files untracked, nothing pushed).

See [docs/development/testing-strategy.md](docs/development/testing-strategy.md).

## 23. Deployment and release status

- **Local development:** Documentation only.
- **Local tests:** Scripted Markdown link check passed (`99/99`); no code tests exist.
- **Local commits:** `0` commits.
- **GitHub pushes:** None (not pushed).
- **CI results:** None configured.
- **Deployment:** Not deployed.
- **Production verification:** Not applicable.

See [docs/development/release-and-deployment.md](docs/development/release-and-deployment.md).

## 24. Mandatory documentation workflow

Every developer and AI agent must follow this sequence (also enforced in [AGENTS.md](AGENTS.md)):

### Before work

1. Read `READFIRST.md`.
2. Read `AGENTS.md`.
3. Read relevant project documentation.
4. Inspect current code.
5. Check Git status.
6. Understand the task and dependencies.

### During work

1. Make focused changes.
2. Preserve existing behaviour.
3. Add or update tests.
4. Record significant technical decisions.
5. Avoid unsupported claims.

### After work

1. Review all changes.
2. Run tests.
3. Record exact results.
4. Update affected documentation.
5. Update [CHANGELOG.md](CHANGELOG.md) when appropriate.
6. Update current status.
7. Record tools and skills actually used in [docs/development/tooling-and-skills.md](docs/development/tooling-and-skills.md).
8. **Update `READFIRST.md` last.**
9. Verify documentation accuracy.
10. Report all changed files.

**Never finish a task with outdated documentation.**

## 25. Next recommended tasks

1. Obtain owner approval for `LICENSE` and initial commit/push to `origin/main`.
2. Inspect the existing SkillAtlas API and document the confirmed contract in [docs/integrations/skillatlas-api.md](docs/integrations/skillatlas-api.md).
3. Verify compatibility evidence for the 12 target AI environments in [docs/integrations/supported-environments.md](docs/integrations/supported-environments.md).
4. Confirm the development stack and delivery form factor via an ADR in `docs/decisions/`.
5. Define the recommendation request and response formats.
6. Design the intent-understanding and clarification workflow.
7. Build the first read-only catalogue search prototype.
8. Create a recommendation evaluation test set and validate relevance before expanding functionality.

Do not skip architecture and API verification.

---

## Final instruction

This document must always describe the actual current state of SkillAtlas Scout.

Any AI agent or developer continuing the project must read this document first and follow [AGENTS.md](AGENTS.md).

After every completed task, update all relevant documentation and update this file last.

**READFIRST.md is the project's living handover record, not a one-time setup document.**
