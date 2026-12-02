# User Interaction and Clarification Strategy

**Status:** `Proposed` (Design not yet finalized; implementation `Not started`)  
**Last Updated:** 2026-12-02

---

## 1. Interaction Flow (Proposed)

1. **Goal Intake:** The user describes what they want to accomplish (e.g., *"I want to audit my React app for accessibility"* or *"I need a database workflow for Cursor"*).
2. **Ambiguity Check:** Scout checks whether key decision factors are missing:
   - Target AI coding environment(s) (if compatibility matters).
   - Scope or constraints (e.g., local-only vs. cloud service, free vs. paid, language/framework).
   - Desired resource type (skill, MCP server, CLI tool, ruleset) if relevant.
3. **Targeted Follow-Up Questions:** When requirements are unclear, Scout asks concise, high-signal questions rather than guessing or dumping dozens of irrelevant results.
4. **Search & Evaluation:** Once requirements are clear enough to narrow candidates, Scout queries SkillAtlas and evaluates options.
5. **Recommendation Delivery:** Scout presents ranked recommendations with explanations, compatibility status, requirements, limitations, and source links.

---

## 2. Clarification Principles (Proposed)

- **Ask only when it changes the ranking:** Avoid unnecessary questionnaires when the user's intent is already specific.
- **Keep questions short and actionable:** Prefer 1–3 focused questions over long forms.
- **Never invent user constraints:** If the user has not specified an environment or preference, either ask or clearly state the assumption.
