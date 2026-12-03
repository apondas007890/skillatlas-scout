# Release and Deployment Process

**Status:** `Active` (CI configured via `.github/workflows/ci.yml`; `v0.1.0` tagged on GitHub)
**Last Updated:** 2026-12-03

---

## 1. Current Status

- **Deployed to Cloudflare:** No (Scout runs locally/offline via Python 3 CLI and `SKILL.md`).
- **Releases:** `v0.1.0` pre-release published on GitHub.
- **CI/CD:** [.github/workflows/ci.yml](../../.github/workflows/ci.yml) runs `python -m unittest discover -s tests -v` on Python `3.11`, `3.12`, and `3.13`.
- **Remote Push Policy:** Do not push to GitHub or publish a release without explicit owner approval.

---

## 2. Planned Considerations

- **Cloudflare Free Plan Alignment:** Any deployment or integration with SkillAtlas must respect Cloudflare Workers and D1 Free plan limits (requests, CPU time, D1 reads/writes).
- **No Unapproved Paid Infrastructure:** Do not introduce paid databases or paid AI backends without explicit owner approval.
- **Release Checklist (Future):**
  1. All tests passing and exact results recorded.
  2. Documentation and `CHANGELOG.md` updated.
  3. `READFIRST.md` updated as the final documentation step.
  4. Confirmed `LICENSE` in place before public distribution.
