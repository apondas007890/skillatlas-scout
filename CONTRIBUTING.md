# Contributing to SkillAtlas Scout

Thank you for your interest in contributing to **SkillAtlas Scout**.

> [!NOTE]
> SkillAtlas Scout uses zero-dependency **Python 3** CLI scripts (`scripts/search.py`, `scripts/details.py`, `scripts/_client.py`), a root [SKILL.md](SKILL.md) agent skill definition, and built-in `unittest` tests (`tests/test_scripts.py`).

---

## 1. Before You Start

1. Read [READFIRST.md](READFIRST.md) to understand the current state, implemented scripts, and pending work.
2. Read [AGENTS.md](AGENTS.md) if you are using an AI coding agent (or reviewing AI-assisted contributions).
3. Review [docs/architecture/security-and-permissions.md](docs/architecture/security-and-permissions.md) to ensure your change respects all read-only and discovery-only safety boundaries.

---

## 2. Environment Preparation

- **Required:** `git` and **Python 3** (developed and verified on Python `3.14.7`; uses only the Python standard library — no `pip install` or virtual environment dependencies required).
- **SkillAtlas API:** Read-only public `GET /api/skills` and `GET /api/skills/:id` endpoints (`https://skillatlas.apondas007890.workers.dev/api/skills`). No D1 credentials or API keys are required.

See [docs/development/development-setup.md](docs/development/development-setup.md) for full environment details.

---

## 3. Branching and Making Changes

1. Ensure your local `main` branch is up to date:
   ```bash
   git status
   git checkout main
   ```
2. Create a descriptive branch:
   ```bash
   git checkout -b docs/your-topic
   git checkout -b feat/your-feature
   git checkout -b fix/your-bugfix
   ```
3. Make focused, well-scoped changes. Follow [docs/development/coding-standards.md](docs/development/coding-standards.md).

---

## 4. Running Checks

- **Unit tests (mocked API responses, no network required):**
  ```bash
  python -m unittest discover -s tests -v
  ```
- **Live CLI checks (requires network access):**
  ```bash
  python scripts/search.py "testing" --agent "cursor"
  python scripts/details.py "petrkindlmann-qa-skills"
  ```
- **Git hygiene & whitespace checks:**
  ```bash
  git diff --check
  git status --short
  ```
  *(Ensure `.gitignore` excludes `__pycache__/` and `*.pyc` files; never commit bytecode caches.)*

---

## 5. Documenting Your Changes

Every meaningful change must include:

1. Updates to any affected files under `docs/` or root documentation.
2. An entry under `[Unreleased]` in [CHANGELOG.md](CHANGELOG.md) when the change is meaningful.
3. An Architecture Decision Record (ADR) in [docs/decisions/](docs/decisions/README.md) if you introduce or change a significant technical decision.
4. A final update to [READFIRST.md](READFIRST.md) so the handover document reflects the new repository state.

---

## 6. Submitting a Pull Request

1. Review `git diff` and `git status` to ensure no unintended files (or `__pycache__` artifacts) are included.
2. Write a clear PR description explaining:
   - What changed and why.
   - Exact test commands run and their results (and what remains untested).
   - Any documentation or ADR updates included.
3. Do not push directly to `main` or publish releases without repository owner approval.
