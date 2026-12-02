# Development Setup

**Status:** `Confirmed` (Python 3 standard-library CLI + `SKILL.md`; zero external package dependencies)

**Last Updated:** 2026-12-02

---

## 1. Current Repository State

The repository contains:

- **Core scripts (`scripts/`):**
  - [scripts/_client.py](../../scripts/_client.py) — Shared HTTP client (`urllib.request`, `json`, explicit `User-Agent: SkillAtlas-Scout/0.1`) and URL/trust-level helpers.
  - [scripts/search.py](../../scripts/search.py) — Search CLI supporting `query`, `--agent`, and `--type` filters.
  - [scripts/details.py](../../scripts/details.py) — Detail-fetching CLI for `GET /api/skills/:id`.
- **Agent skill:** [SKILL.md](../../SKILL.md).
- **Unit tests:** [tests/test_scripts.py](../../tests/test_scripts.py) (`unittest`, zero external dependencies).
- **Documentation & governance:** Root docs (`README.md`, `READFIRST.md`, `AGENTS.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `SECURITY.md`, `LICENSE`) and `docs/`.

---

## 2. Observed Local Environment

| Tool | Observed Version | Status |
| :--- | :--- | :--- |
| `git` | `2.55.0.windows.4` | Installed and active (`main` branch) |
| `python` | `3.14.7` | **Active runtime** for `scripts/` and `tests/` (uses stdlib only) |
| `node` / `npm` | `v24.21.0` / `11.19.0` | Installed on machine (not used by project) |
| `gh` (GitHub CLI) | Not installed / not on `PATH` | Unavailable |

---

## 3. Getting Started Locally

1. Clone the repository and enter the directory:
   ```bash
   git clone https://github.com/apondas007890/skillatlas-scout.git
   cd skillatlas-scout
   ```
2. Run the unit test suite (works offline):
   ```bash
   python -m unittest discover -s tests -v
   ```
3. Run a live search or detail lookup (requires outbound HTTPS access):
   ```bash
   python scripts/search.py "testing" --agent "cursor"
   python scripts/details.py "petrkindlmann-qa-skills"
   ```
4. Check Git status:
   ```bash
   git status --short
   ```
