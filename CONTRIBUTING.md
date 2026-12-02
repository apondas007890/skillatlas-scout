# Contributing to SkillAtlas Scout

Thank you for your interest in contributing to **SkillAtlas Scout**.

> [!IMPORTANT]
> This repository is currently in the **documentation foundation phase**. No application code or test runner exists yet. Do not invent build or test commands that are not yet implemented.

---

## 1. Before You Start

1. Read [READFIRST.md](READFIRST.md) to understand the current state, boundaries, and pending decisions.
2. Read [AGENTS.md](AGENTS.md) if you are using an AI coding agent (or reviewing AI-assisted contributions).
3. Review [docs/architecture/security-and-permissions.md](docs/architecture/security-and-permissions.md) to ensure your change respects all safety boundaries.

---

## 2. Environment Preparation

Currently, the repository contains only Markdown documentation.

- **Required today:** `git` and a text/Markdown editor.
- **Observed local tools in development environment:** `git`, `node`, `npm`, `python` (specific project runtime is **Not yet decided**).

See [docs/development/development-setup.md](docs/development/development-setup.md) for current setup details.

---

## 3. Branching and Making Changes

1. Ensure your local `main` branch is up to date:
   ```bash
   git status
   git checkout main
   ```
2. Create a descriptive feature or documentation branch:
   ```bash
   git checkout -b docs/your-topic
   # or, once code exists:
   git checkout -b feat/your-feature
   git checkout -b fix/your-bugfix
   ```
3. Make focused, well-scoped changes. Follow [docs/development/coding-standards.md](docs/development/coding-standards.md).

---

## 4. Running Checks

- **Automated code/test checks:** None exist yet (`Not started`).
- **Documentation checks (manual):**
  - Verify all relative Markdown links resolve to real files.
  - Verify status labels (`Confirmed`, `Planned`, `Proposed`, `Not yet decided`, `Unknown`, `Blocked`) are accurate.
  - Ensure no secrets, credentials, or unverified claims are introduced.

---

## 5. Documenting Your Changes

Every meaningful change must include:

1. Updates to any affected files under `docs/` or root documentation.
2. An entry under `[Unreleased]` in [CHANGELOG.md](CHANGELOG.md) when the change is meaningful.
3. An Architecture Decision Record (ADR) in [docs/decisions/](docs/decisions/README.md) if you introduce or change a significant technical decision.
4. A final update to [READFIRST.md](READFIRST.md) so the handover document reflects the new repository state.

---

## 6. Submitting a Pull Request

1. Review `git diff` and `git status` to ensure no unintended files are included.
2. Write a clear PR description explaining:
   - What changed and why.
   - What was tested or verified (and what remains untested).
   - Any documentation or ADR updates included.
3. Do not push directly to `main` or publish releases without repository owner approval.
