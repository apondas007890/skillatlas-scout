# Testing Strategy

**Status:** `Implemented` (Unit test suite via `unittest`; CI/CD not yet configured)

**Last Updated:** 2026-12-02

---

## 1. Current Testing Status

- **Automated unit tests:** `17` tests in [tests/test_scripts.py](../../tests/test_scripts.py) using Python's built-in `unittest` and `unittest.mock.patch` (no network required).
  - Run command:
    ```bash
    python -m unittest discover -s tests -v
    ```
  - Covered areas:
    - URL construction for `q`, `limit`, `agent`, and `resource_type` filters.
    - `--type` filtering with non-empty mocked results.
    - Error handling for `HTTPError` (404), `URLError`, `TimeoutError`, `JSONDecodeError`, `ValueError`, and `ok: false`.
    - Invalid/empty CLI argument handling for `scripts/search.py` and `scripts/details.py`.
    - Malformed/missing skill fields in API responses.
- **Live API CLI checks:** Manual smoke checks against `https://skillatlas.apondas007890.workers.dev/api/skills` for search, `--agent`, `--type`, detail fetching, and 404 handling.
- **CI/CD:** Not yet configured (no `.github/workflows/`).

---

## 2. Planned / Remaining Test Layers

1. **Contract / Fixture Tests:** Validate against recorded snapshots of live SkillAtlas `/api/skills` and `/api/skills/:id` payloads.
2. **Safety & Boundary Tests:** Automated checks verifying prompt-injection resilience and that no install/write actions are triggered.
3. **CI Automation:** Run `unittest` and Markdown link checks on pull requests via GitHub Actions.

---

## 3. Reporting Rules

- Never claim a test passed unless it was run after the final edit and observed passing.
- Record exact test commands, scope, and results (including mocked vs. live checks).
