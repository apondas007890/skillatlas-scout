# Changelog

All notable changes to **SkillAtlas Scout** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).  
No historical releases exist; the project is currently in the pre-implementation documentation phase.

---

## [Unreleased]

### Added
- Implemented read-only detail-fetching CLI ([scripts/details.py](scripts/details.py)) and shared HTTP/formatting helper ([scripts/_client.py](scripts/_client.py)) for `GET /api/skills/:id` with graceful 404 handling.
- Added MIT [LICENSE](LICENSE).
- Implemented read-only SkillAtlas search CLI (`scripts/search.py`) using Python 3 standard library (`urllib.request`, `json`).
- Created root [SKILL.md](SKILL.md) with agent instructions for clarification, search execution, result formatting, and discovery-only safety.
- Added [ADR-002](docs/decisions/ADR-002-python3-cli-and-skill-delivery.md) recording the Python 3 + `SKILL.md` delivery decision.
- Initialized local Git repository on branch `main`.
- Established root project documentation: `READFIRST.md`, `README.md`, `CONTRIBUTING.md`, `AGENTS.md`, `CHANGELOG.md`, `SECURITY.md`.
- Established structured documentation under `docs/`.

### Changed
- Updated [scripts/search.py](scripts/search.py) to use `scripts/_client.py` and display resource IDs (`id: <id>`) alongside names for detail lookups.
- Updated [SKILL.md](SKILL.md) with multi-turn **Detail Fetching** and **Follow-up** instructions.
- Updated [docs/integrations/skillatlas-api.md](docs/integrations/skillatlas-api.md) with the verified live `GET /api/skills` and `GET /api/skills/:id` contracts, query parameters (`q`, `limit`, `offset`, `category`), `User-Agent` requirement, and JSON schemas.
- Updated [docs/development/tooling-and-skills.md](docs/development/tooling-and-skills.md), [README.md](README.md), and [READFIRST.md](READFIRST.md) to reflect Phase 2 and Phase 3 implementation and API verification.
