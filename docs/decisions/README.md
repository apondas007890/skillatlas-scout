# Architecture Decision Records (ADRs)

**Last Updated:** 2026-12-02

This directory stores Architecture Decision Records (ADRs) capturing significant technical, architectural, and boundary decisions for **SkillAtlas Scout**.

---

## ADR Lifecycle

```
Proposed → Accepted → (Superseded by ADR-XXX | Deprecated)
```

- Do not delete superseded or deprecated ADRs; keep them for historical context.
- Number ADRs sequentially (`ADR-001-...`, `ADR-002-...`).

---

## Index

| ID | Title | Status | Date |
| :--- | :--- | :--- | :--- |
| [ADR-001](ADR-001-documentation-first-and-read-only-boundary.md) | Documentation-First Setup, Read-Only SkillAtlas Boundary, and Discovery-Only Safety Model | Accepted | 2026-12-02 |
| [ADR-002](ADR-002-python3-cli-and-skill-delivery.md) | Python 3 Standard-Library Search Script and SKILL.md Delivery | Accepted | 2026-12-02 |

---

## ADR Template

```markdown
# ADR-XXX: Short Title

## Status
Proposed | Accepted | Superseded by ADR-YYY | Deprecated

## Date
YYYY-MM-DD

## Context
What problem, requirement, or constraint drives this decision?

## Decision
What was decided?

## Alternatives Considered
What alternatives were evaluated and why were they rejected?

## Consequences
What are the trade-offs, requirements, and follow-up impacts?
```
