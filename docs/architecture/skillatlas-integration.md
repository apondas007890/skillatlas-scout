# SkillAtlas Integration Architecture

**Status:** `Confirmed` principles, `Unknown` API contract (pending inspection)  
**Last Updated:** 2026-12-02

---

## 1. Relationship Between SkillAtlas and SkillAtlas Scout

- **SkillAtlas** is the main website and central resource catalogue, hosted on **Cloudflare Workers** and **Cloudflare D1** (Free plan).
- **SkillAtlas Scout** is the recommendation assistant that queries SkillAtlas to help users discover, compare, and evaluate resources.
- Scout **must not** create a second independent catalogue or maintain a private copy of the full database.

---

## 2. Read-Only API Boundary (Confirmed Requirement)

- Scout must connect to SkillAtlas through a **controlled, read-only API**.
- Scout must **not** receive direct production Cloudflare D1 credentials.
- Scout must **not** write to, mutate, or administer the SkillAtlas catalogue.
- **API Contract Status:** `Unknown` — the exact endpoints, query parameters, authentication/rate-limit headers, and response schemas of the SkillAtlas Worker API have **not yet been inspected**. Do not assume an endpoint exists until verified.

See [docs/integrations/skillatlas-api.md](../integrations/skillatlas-api.md) for the API inspection checklist.

---

## 3. Cloudflare Free Plan Constraints (Mandatory Design Rules)

Because the SkillAtlas catalogue operates on Cloudflare Workers and D1 on a Free plan, Scout's integration must be designed around strict resource efficiency:

1. **Use the existing Worker API where possible:** Avoid duplicating backend logic or bypassing Worker endpoints.
2. **Never fetch the full catalogue per recommendation:** Do not pull all records on every user query.
3. **Use efficient indexed searches:** Rely on targeted search/filter queries supported by the SkillAtlas API.
4. **Limit candidate results:** Request small, bounded candidate pages (e.g., top-N relevant candidates) before detailed inspection.
5. **Retrieve details only when needed:** Fetch full resource metadata only for shortlisted candidates.
6. **Cache reusable data appropriately:** Cache stable catalogue metadata, search results, or upstream evidence within appropriate TTLs to avoid repeat Worker/D1 hits.
7. **Retrieve upstream GitHub evidence selectively:** Fetch only what is needed (e.g., targeted README/manifest metadata) rather than cloning full repositories.
8. **Avoid unnecessary D1 reads and writes:** Do not trigger write-on-read side effects or unindexed full-table scans through API calls.
9. **Monitor Worker requests and CPU usage:** Keep request fan-out low and predictable.
10. **Keep Scout independent of direct database access:** Scout interacts strictly over HTTP/API boundaries.
11. **No unapproved paid infrastructure:** Do not introduce a separate paid database or paid AI backend without a clear need and explicit owner approval.
