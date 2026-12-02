# Testing Strategy

**Status:** `Implemented` (`27` unit tests via `unittest`; GitHub Actions workflow `.github/workflows/ci.yml` added, pending first GitHub run)

**Last Updated:** 2026-12-02

---

## 1. Current Testing Status

- **Automated unit tests:** `27` tests in [tests/test_scripts.py](../../tests/test_scripts.py) using Python's built-in `unittest` and `unittest.mock.patch` (no network required).
  - Run command:
    ```bash
    python -m unittest discover -s tests -v
    ```
  - Covered areas:
    - Deterministic keyword ranking (multi-token preference, name/description preference over tags, case/punctuation normalization, repeated tokens, avoiding substring false positives like `api` in `asyncapi`, stable API tie-breaking, empty/one-token queries).
    - Resource-type filtering (`--type` associated `resource_types` vs. `--primary-type` exact `primary_resource_type`, multi-type formatting, missing fields, case normalization).
    - URL construction for `q`, `limit`, `agent`, and `resource_type` filters.
    - Error handling for `HTTPError` (404), `URLError`, `TimeoutError`, `JSONDecodeError`, `ValueError`, and `ok: false`.
    - Invalid/empty CLI argument handling for `scripts/search.py` and `scripts/details.py`.
    - Malformed/missing skill fields in API responses.
- **Live API CLI checks:** Manual smoke checks against `https://skillatlas.apondas007890.workers.dev/api/skills` for search, `--agent`, `--type`, `--primary-type`, detail fetching, and 404 handling.
- **CI/CD:** [.github/workflows/ci.yml](../../.github/workflows/ci.yml) runs `unittest` on Python `3.11`, `3.12`, and `3.13` on pushes/PRs to `main` (not yet executed on GitHub until pushed).

---

## 2. Planned / Remaining Test Layers

1. **Contract / Fixture Tests:** Validate against recorded snapshots of live SkillAtlas `/api/skills` and `/api/skills/:id` payloads.
2. **Safety & Boundary Tests:** Automated checks verifying prompt-injection resilience and that no install/write actions are triggered.
3. **CI Automation:** Run `unittest` and Markdown link checks on pull requests via GitHub Actions.

---

## 3. Reporting Rules

- Never claim a test passed unless it was run after the final edit and observed passing.
- Record exact test commands, scope, and results (including mocked vs. live checks).
