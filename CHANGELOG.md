# Changelog

All notable changes to **SkillAtlas Scout** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).  
No historical releases exist; the project is currently in the pre-implementation documentation phase.

---

## [Unreleased]

### Added
- Added MIT [LICENSE](LICENSE).
- Implemented read-only SkillAtlas search CLI (`scripts/search.py`) using Python 3 standard library (`urllib.request`, `json`).
- Created root [SKILL.md](SKILL.md) with agent instructions for clarification, search execution, result formatting, and discovery-only safety.
- Added [ADR-002](docs/decisions/ADR-002-python3-cli-and-skill-delivery.md) recording the Python 3 + `SKILL.md` delivery decision.
- Initialized local Git repository on branch `main`.
- Established root project documentation: `READFIRST.md`, `README.md`, `CONTRIBUTING.md`, `AGENTS.md`, `CHANGELOG.md`, `SECURITY.md`.
- Established structured documentation under `docs/`.

### Changed
- Updated [docs/integrations/skillatlas-api.md](docs/integrations/skillatlas-api.md) with the verified live `GET /api/skills` contract, query parameters (`q`, `limit`, `offset`, `category`), `User-Agent` requirement, and JSON schema.
- Updated [docs/development/tooling-and-skills.md](docs/development/tooling-and-skills.md), [README.md](README.md), and [READFIRST.md](READFIRST.md) to reflect Phase 2 implementation and API verification.
