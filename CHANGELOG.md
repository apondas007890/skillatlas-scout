# Changelog

All notable changes to **SkillAtlas Scout** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).  
No historical releases exist; the project is currently in the pre-implementation documentation phase.

---

## [Unreleased]

### Added
- Added search result quality policy in [scripts/search.py](scripts/search.py): `evaluate_match` separates relevance classification (`strong`/`partial`/`weak`) from ranking, requires at least two distinct matched tokens with `name`/`description` evidence (`core_matched >= 2`, `nd_matched >= 2`, and `specific_nd_matched >= 2` or phrase/name anchor) for `[partial]` on multi-token queries, excludes `[weak]` matches from normal recommendations by default, reports `"No strong or partial matches found..."` when none exist, adds `--include-weak` to inspect weaker related matches separately, and prints a `Match Tiers` summary per page.
- Added domain-specific vs. generic query token weighting (`_GENERIC_QUERY_TOKENS`), passive-reference demotion (`_PASSIVE_REF_TOKENS`), non-boilerplate `what_it_does`/`best_for` confirmation (`body_hits`), generic fallback capability exclusion (`Agent workflow skills`), and stricter `[strong]` anchoring (requiring phrase or name evidence) in [scripts/search.py](scripts/search.py).
- Added phrase bigram matching (`phrase_hits`), core-field coverage (`core_hits`), adjacent-technology penalties (`React Native` on non-native React queries; `Apache 2.0` license-only matches on Spark queries), and `[strong]`/`[partial]`/`[weak]` match-strength tags in [scripts/search.py](scripts/search.py), with `4` new regression & socket-level offline tests (`27` total) in [tests/test_scripts.py](tests/test_scripts.py).
- Added field-weighted relevance tie-breaking (`name` and `description` hits before `quality`/`stars`), simple English plural folding (`_fold_token`), Unicode accent folding (`NFKD`), safe integer coercion (`_safe_int`), and local `Match Reason` explanations (`describe_match`) in [scripts/search.py](scripts/search.py).
- Added `6` focused regression tests (`23` total) in [tests/test_scripts.py](tests/test_scripts.py) covering punctuation-only queries, Unicode accent folding, `--offset >= total` pagination, malformed `quality`/`stars`, name/description tie-breaking, local `Match Reason`, and multi-type `details.py` output.
- Added `normalize_agent` in [scripts/_client.py](scripts/_client.py) to trim, lowercase, and convert spaces/underscores to hyphens for `--agent` (e.g., `"Antigravity"` → `"antigravity"`, `"Claude Code"` → `"claude-code"`), with `2` new unit tests (`29` total) in [tests/test_scripts.py](tests/test_scripts.py).
- Deterministic whole-token keyword ranking over a bounded `10`-candidate window in [scripts/search.py](scripts/search.py), surfacing API `match_reason` and preferring name/description matches over tag-only or substring matches.
- Exact primary resource-type filter (`--primary-type` modifier for `--type`) and multi-type display (`Primary (also: ...)`).
- Expanded [tests/test_scripts.py](tests/test_scripts.py) to `27` offline `unittest` tests covering keyword ranking, substring avoidance, tie-breaking, and `--primary-type` filtering.
- Added GitHub Actions CI workflow ([.github/workflows/ci.yml](.github/workflows/ci.yml)) for Python `3.11`, `3.12`, and `3.13`.
- Added `--agent` and `--type` optional filter flags to [scripts/search.py](scripts/search.py) (`&agent=...&resource_type=...`).
- Added `17`-test unit test suite ([tests/test_scripts.py](tests/test_scripts.py)) using Python's built-in `unittest` with mocked API responses covering filter URL encoding, `URLError`, `TimeoutError`, `404` handling, invalid CLI arguments, and malformed JSON/fields.
- Added [.gitignore](.gitignore) to exclude Python bytecode caches (`__pycache__/`, `*.py[cod]`) and local `.env`/venv files.
- Implemented read-only detail-fetching CLI ([scripts/details.py](scripts/details.py)) and shared HTTP/formatting helper ([scripts/_client.py](scripts/_client.py)) for `GET /api/skills/:id` with graceful 404 handling.
- Added MIT [LICENSE](LICENSE).
- Implemented read-only SkillAtlas search CLI (`scripts/search.py`) using Python 3 standard library (`urllib.request`, `json`).
- Created root [SKILL.md](SKILL.md) with agent instructions for clarification, search execution, result formatting, and discovery-only safety.
- Added [ADR-002](docs/decisions/ADR-002-python3-cli-and-skill-delivery.md) recording the Python 3 + `SKILL.md` delivery decision.
- Initialized local Git repository on branch `main`.
- Established root project documentation: `READFIRST.md`, `README.md`, `CONTRIBUTING.md`, `AGENTS.md`, `CHANGELOG.md`, `SECURITY.md`.
- Established structured documentation under `docs/`.

### Changed
- Shared `format_resource_types` via [scripts/_client.py](scripts/_client.py) and updated [scripts/details.py](scripts/details.py) to display secondary `resource_types`, `Capability`, and `Best For`.
- Rejected punctuation-only queries (`not unique_tokens(query)`) in [scripts/search.py](scripts/search.py) with exit code `2`, and reported `No results on this page` when `--offset >= total > 0`.
- Updated [docs/integrations/skillatlas-api.md](docs/integrations/skillatlas-api.md) to document that the SkillAtlas API `agent` parameter expects lowercase kebab-case slugs.
- Updated [SKILL.md](SKILL.md) to require the complete `scripts/` directory, resolve scripts relative to the installed skill directory, and report partial keyword matches honestly.
- Updated [README.md](README.md) with separate **Option A: Standalone CLI** and **Option B: AI Agent Skill** instructions.
- Updated [docs/integrations/supported-environments.md](docs/integrations/supported-environments.md) with official skill format/path evidence for Antigravity, Claude Code, Cursor, and OpenAI Codex (keeping the other 8 environments as `Pending verification`).
- Removed tracked Python bytecode cache (`scripts/__pycache__/_client.cpython-314.pyc`) from Git index via `git rm -r --cached scripts/__pycache__`.
- Updated [CONTRIBUTING.md](CONTRIBUTING.md), [docs/development/testing-strategy.md](docs/development/testing-strategy.md), and [docs/development/development-setup.md](docs/development/development-setup.md) to reflect implemented Python 3 scripts, `17` unit tests, and current verification commands.
- Updated [README.md](README.md) with a 3-step agent setup guide, captured terminal output, and Phase 4 status.
- Updated [SKILL.md](SKILL.md) to instruct agents to pass `--agent` and `--type` flags when specified by the user.
- Updated [scripts/search.py](scripts/search.py) to use `scripts/_client.py` and display resource IDs (`id: <id>`) alongside names for detail lookups.
- Updated [SKILL.md](SKILL.md) with multi-turn **Detail Fetching** and **Follow-up** instructions.
- Updated [docs/integrations/skillatlas-api.md](docs/integrations/skillatlas-api.md) with the verified live `GET /api/skills` and `GET /api/skills/:id` contracts, query parameters (`q`, `limit`, `offset`, `category`, `agent`, `resource_type`), `User-Agent` requirement, and JSON schemas.
- Updated [docs/development/tooling-and-skills.md](docs/development/tooling-and-skills.md), [README.md](README.md), and [READFIRST.md](READFIRST.md) to reflect Phase 2, Phase 3, and Phase 4 implementation and API verification.
