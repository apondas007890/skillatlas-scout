# Development Setup

**Status:** Pre-Implementation (Documentation only; runtime stack `Not yet decided`)  
**Last Updated:** 2026-12-02

---

## 1. Current Repository State

The repository currently contains **only Markdown documentation**. There is no `package.json`, `pyproject.toml`, build script, or application source code yet.

---

## 2. Observed Local Environment

The following tools were observed on the local development machine during repository initialization (`2026-12-02`):

| Tool | Observed Version | Status |
| :--- | :--- | :--- |
| `git` | `2.55.0.windows.4` | Installed and active (`main` branch initialized locally) |
| `node` | `v24.21.0` | Installed (not yet used by project) |
| `npm` | `11.19.0` | Installed (not yet used by project) |
| `python` | `3.14.7` | Installed (not yet used by project) |
| `gh` (GitHub CLI) | Not installed / not on `PATH` | Unavailable |

---

## 3. Getting Started Today

1. Clone or open the repository locally (`d:\skillatlas-scout` / `https://github.com/apondas007890/skillatlas-scout`).
2. Read [READFIRST.md](../../READFIRST.md) and [AGENTS.md](../../AGENTS.md).
3. Check current Git state:
   ```bash
   git status
   ```

No build, install, or test commands exist yet. Do not invent or document setup commands until the implementation stack is chosen via an ADR.
