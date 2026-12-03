# Recommendation Behaviour, Ranking, and Evaluation Criteria

**Status:** `Implemented` (Deterministic local keyword ranking + quality-tier classification in [scripts/search.py](../../scripts/search.py))
**Last Updated:** 2026-12-03

---

## 1. Recommendation Principles (Confirmed & Implemented)

Every recommendation produced by SkillAtlas Scout is:

- **Evidence-backed:** Grounded in the local SkillAtlas snapshot (`data/catalogue/skills.json`).
- **Honest about uncertainty:** Explicitly preserves `Unknown` / `unknown` fields and states when matches are `partial` or when no relevant matches exist.
- **Transparent about match strength:** Classifies results into `[strong]`, `[partial]`, and `[weak]` with `Match Reason` explanations. Weak matches are excluded from normal recommendations by default and can be inspected separately with `--include-weak`.
- **Source-linked:** Always provides links to the original resource source.

---

## 2. Implemented Evaluation & Ranking Pipeline

- **Relevance classification (`evaluate_match`):** Multi-token queries require at least `2` matched core tokens, `2` tokens in `name`/`clean_description`/non-boilerplate `details`, and a domain-specific anchor (`2+` specific tokens, phrase match, or `name` hit) for `[partial]`/`[strong]`. Generic filler words alone do not qualify.
- **Deterministic ranking (`score_relevance`):** Prioritizes actionable skills over passive reference collections/adjacent variants, phrase bigrams, domain-specific coverage, `name`/`clean_description`/non-boilerplate `details` hits, `quality`, and `stars`.
- **Sorting & filtering:** Supports `--sort relevance|quality|stars|name`, `--agent`, `--type`, `--primary-type`, `--category`, `--limit`, `--offset`, and `--include-weak`.

---

## 3. Output Expectations (Proposed)

For each recommended resource, Scout should present:

1. **Name & Resource Type**
2. **Rank & Rationale** (why it fits the user's goal)
3. **Compatibility Status** (with evidence or explicit `Unknown` marker)
4. **Requirements & Limitations**
5. **Original Source Link**

Scout must **not** auto-install or run setup commands for any recommended resource without explicit user permission.
