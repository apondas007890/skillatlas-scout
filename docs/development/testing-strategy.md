# Testing Strategy

**Status:** `Implemented` (`29` offline `unittest` tests via `unittest`; GitHub Actions workflow `.github/workflows/ci.yml`)
**Last Updated:** 2026-12-03

---

## 1. Current Testing Status

- **Automated offline unit & snapshot tests:** `29` tests in [tests/test_scripts.py](../../tests/test_scripts.py) using Python's built-in `unittest` (zero network access required).
  - Run command:
    ```bash
    python -m unittest discover -s tests -v
    ```
  - Covered areas:
    - Deterministic keyword ranking, whole-token matching, plural/accent folding, phrase bigrams, boilerplate stripping, and tie-breaking.
    - Relevance quality-tier classification (`[strong]`, `[partial]`, `[weak]`), default weak-match exclusion, and `--include-weak` opt-in inspection.
    - Local filtering (`--agent` including `not_applicable` exclusion, `--type`, `--primary-type`, `--category`).
    - Local sorting (`relevance`, `quality`, `stars`, `name`) and pagination (`--limit`, `--offset`).
    - Local detail lookup (`details.py`), missing/unknown/null field preservation (`Stars: Unknown`, `License: unknown`).
    - Snapshot schema validation, missing/invalid snapshot error handling, and freshness formatting (`format_snapshot_freshness`).
    - Explicit no-network verification (`urllib.request.urlopen`, `socket.create_connection`, `socket.socket.connect`, `http.client.HTTPConnection.request`, and `HTTPSConnection.request` patched to fail if called) on both temporary fixtures and the bundled `4,541`-skill `data/catalogue/skills.json`.
- **CI/CD:** [.github/workflows/ci.yml](../../.github/workflows/ci.yml) runs `unittest` on Python `3.11`, `3.12`, and `3.13` on pushes/PRs to `main`.

---

## 2. Reporting Rules

- Never claim a test passed unless it was run after the final edit and observed passing.
- Record exact test commands, scope, and results.
