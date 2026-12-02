# Testing Strategy

**Status:** `Planned` (No tests or test runner implemented yet)  
**Last Updated:** 2026-12-02

---

## 1. Current Testing Status

- **Automated tests:** None (`0` test files, no test runner configured).
- **Documentation validation:** Manual link, path, and status-consistency checks performed during documentation setup.

---

## 2. Planned Test Layers

Once implementation begins, the test suite should cover:

1. **Unit Tests:** Query parsing, clarification triggers, ranking/scoring logic, and caching behaviour.
2. **Contract / Integration Tests:** Read-only SkillAtlas API client behaviour against mocked and/or verified API fixtures (confirming bounded queries and no full-catalogue scans).
3. **Safety & Boundary Tests:**
   - Verify Scout never invokes install/write/configure actions without explicit permission.
   - Verify prompt-injection or malicious instructions in untrusted GitHub/README content cannot override system rules.
4. **Documentation & Link Checks:** Automated verification of Markdown links and required handover files.

---

## 3. Reporting Rules

- Never claim a test passed unless it was run after the final edit and observed passing.
- Record exact test commands, scope, and results (including skipped or mocked tests).
