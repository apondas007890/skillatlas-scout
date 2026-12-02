# Changelog

All notable changes to **SkillAtlas Scout** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).  
No historical releases exist; the project is currently in the pre-implementation documentation phase.

---

## [Unreleased]

### Added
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
- Removed tracked Python bytecode cache (`scripts/__pycache__/_client.cpython-314.pyc`) from Git index via `git rm -r --cached scripts/__pycache__`.
- Updated [CONTRIBUTING.md](CONTRIBUTING.md), [docs/development/testing-strategy.md](docs/development/testing-strategy.md), and [docs/development/development-setup.md](docs/development/development-setup.md) to reflect implemented Python 3 scripts, `17` unit tests, and current verification commands.
- Updated [README.md](README.md) with a 3-step agent setup guide, captured terminal output, and Phase 4 status.
- Updated [SKILL.md](SKILL.md) to instruct agents to pass `--agent` and `--type` flags when specified by the user.
- Updated [scripts/search.py](scripts/search.py) to use `scripts/_client.py` and display resource IDs (`id: <id>`) alongside names for detail lookups.
- Updated [SKILL.md](SKILL.md) with multi-turn **Detail Fetching** and **Follow-up** instructions.
- Updated [docs/integrations/skillatlas-api.md](docs/integrations/skillatlas-api.md) with the verified live `GET /api/skills` and `GET /api/skills/:id` contracts, query parameters (`q`, `limit`, `offset`, `category`, `agent`, `resource_type`), `User-Agent` requirement, and JSON schemas.
- Updated [docs/development/tooling-and-skills.md](docs/development/tooling-and-skills.md), [README.md](README.md), and [READFIRST.md](READFIRST.md) to reflect Phase 2, Phase 3, and Phase 4 implementation and API verification.
