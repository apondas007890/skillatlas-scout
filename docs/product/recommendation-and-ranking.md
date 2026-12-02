# Recommendation Behaviour, Ranking, and Evaluation Criteria

**Status:** `Proposed` / `Not yet decided` (Exact scoring weights and API-backed filters depend on SkillAtlas API inspection)  
**Last Updated:** 2026-12-02

---

## 1. Recommendation Principles (Confirmed Direction)

Every recommendation produced by SkillAtlas Scout should be:

- **Evidence-backed:** Grounded in SkillAtlas catalogue metadata and, where needed, selective upstream evidence.
- **Honest about uncertainty:** Explicitly state when compatibility, maintenance status, or requirements are `Unknown` or `Unverified`.
- **Transparent about trade-offs:** Explain *why* a resource is ranked where it is, including prerequisites and limitations.
- **Source-linked:** Always provide links to the original resource source and/or SkillAtlas entry.

---

## 2. Proposed Evaluation Dimensions

Exact scoring formulas are **Not yet decided**, but candidate evaluation is proposed to consider:

| Dimension | What It Evaluates |
| :--- | :--- |
| **Capability Fit** | How directly the resource addresses the user's stated goal |
| **Environment Compatibility** | Verified support for the user's target AI coding environment(s) |
| **Evidence & Maintenance** | Presence of clear documentation, active maintenance signals, and verifiable claims |
| **Prerequisites & Friction** | Required accounts, API keys, paid services, runtime dependencies, or setup complexity |
| **Known Limitations** | Documented gaps, platform restrictions, or security considerations |

---

## 3. Output Expectations (Proposed)

For each recommended resource, Scout should present:

1. **Name & Resource Type**
2. **Rank & Rationale** (why it fits the user's goal)
3. **Compatibility Status** (with evidence or explicit `Unknown` marker)
4. **Requirements & Limitations**
5. **Original Source Link**

Scout must **not** auto-install or run setup commands for any recommended resource without explicit user permission.
