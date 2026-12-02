# Coding Standards

**Status:** `Confirmed` general principles; language-specific conventions `Not yet decided`  
**Last Updated:** 2026-12-02

---

## 1. General Engineering Standards

- **Simplicity first:** Prefer clear, maintainable code over premature abstractions.
- **No duplicated logic:** Extract shared helpers rather than copying blocks.
- **Small, single-purpose functions:** Keep nesting shallow and use early returns.
- **Strict boundary enforcement:** Keep SkillAtlas API access read-only, isolate untrusted upstream content, and never perform autonomous installs or file modifications.
- **Minimal dependencies:** Justify every new dependency and avoid heavy frameworks unless needed.

---

## 2. Documentation Standards

- Use clear, professional English written for both human developers and AI coding agents.
- Use explicit status labels (`Confirmed`, `Implemented`, `Planned`, `Proposed`, `Not yet decided`, `Unknown`, `Blocked`).
- Never document planned features as implemented.
- Use ISO 8601 dates (`YYYY-MM-DD`).
- Link to detailed documents instead of duplicating content.
- Keep [READFIRST.md](../../READFIRST.md) updated as the final step of every task.

---

## 3. Language-Specific Standards

Formatting, linting, type-checking, and directory conventions will be defined once the implementation language and runtime are selected in an ADR.
