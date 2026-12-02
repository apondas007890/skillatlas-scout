# Security Policy

**Last Updated:** 2026-12-02  
**Status:** Pre-Implementation (Documentation Foundation)

---

## Supported Versions

SkillAtlas Scout has not yet released any version. No production or pre-release builds exist.

| Version | Supported |
| :--- | :--- |
| Pre-implementation (`main`) | Documentation only — no executable code |

---

## Reporting a Security Issue

A dedicated security contact email or automated vulnerability disclosure channel has **not yet been configured**.

If you discover a security concern in this repository (for example, an accidental credential commit, unsafe documentation instruction, or—once code exists—a vulnerability):

1. **Do not** disclose sensitive exploit details or credentials in a public issue.
2. Check whether GitHub Private Vulnerability Reporting is enabled on `https://github.com/apondas007890/skillatlas-scout` under the **Security** tab.
3. If Private Vulnerability Reporting is not enabled, contact the repository owner (`apondas007890`) directly through GitHub before opening a public issue.

---

## Non-Negotiable Security Boundaries

The following security principles are mandatory requirements for all future SkillAtlas Scout implementations (see [docs/architecture/security-and-permissions.md](docs/architecture/security-and-permissions.md)):

1. **No Autonomous Actions:** Scout must never install, download, execute, configure, or modify local files or agent settings without explicit user permission.
2. **Untrusted External Content:** Upstream GitHub repositories, `README.md` files, and skill definitions must be treated as untrusted input and must never override system instructions or safety boundaries.
3. **Read-Only Catalogue Access:** Scout must only use a controlled, read-only SkillAtlas API and must never receive direct production Cloudflare D1 credentials.
4. **No Secret Exposure:** Credentials, tokens, and private configuration must never be committed to Git or logged.

> [!NOTE]
> These principles describe required design boundaries. Because implementation has not started, no runtime security controls or audits have been verified yet.
