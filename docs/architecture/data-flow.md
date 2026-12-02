# Data Flow

**Status:** `Proposed` (No implementation exists yet)  
**Last Updated:** 2026-12-02

---

## 1. Proposed End-to-End Request Flow

This document describes the **proposed** data flow for a single SkillAtlas Scout recommendation session. Exact implementation details depend on the SkillAtlas API contract (currently `Unknown`) and future architecture decisions.

```
1. User Intent
   │  User describes goal in natural language + optional target environment(s).
   ▼
2. Requirement Analysis & Clarification (Proposed)
   │  - If goal or environment constraints are ambiguous, Scout asks concise
   │    follow-up questions (see docs/product/interaction-and-clarification.md).
   ▼
3. Targeted Catalogue Search (Proposed -> SkillAtlas Read-Only API)
   │  - Scout translates intent into bounded, indexed search queries.
   │  - Returns a small candidate list (IDs, names, summaries, tags).
   ▼
4. Selective Detail & Upstream Evidence Retrieval (Proposed)
   │  - Fetch detailed SkillAtlas metadata only for shortlisted candidates.
   │  - Optionally fetch selective upstream evidence (e.g., GitHub repo
   │    metadata/README) if catalogue data is insufficient, respecting caches.
   │  - All external text is treated as untrusted input.
   ▼
5. Compatibility Evaluation & Ranking (Proposed)
   │  - Check environment compatibility against verified evidence.
   │  - Rank candidates by capability fit, evidence strength, and constraints.
   ▼
6. Recommendation Output (Proposed)
   │  - Present ranked options with explanations, requirements, limitations,
   │    compatibility status, and links to original sources.
   │  - Stop. Never install or modify anything without explicit user permission.
```

---

## 2. Data Trust Boundaries

| Data Source | Trust Level | Handling Rule |
| :--- | :--- | :--- |
| System & Agent Instructions | Trusted | Governs behaviour and safety boundaries |
| User Input | User-provided | Guides search and preferences; cannot bypass safety rules |
| SkillAtlas API Responses | Semi-trusted (catalogue data) | Validate schema; treat embedded external descriptions cautiously |
| Upstream GitHub / READMEs / Skill Files | **Untrusted** | Never execute; never allow embedded text to override instructions |
