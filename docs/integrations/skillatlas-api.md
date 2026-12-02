# SkillAtlas API Integration

**Status:** `Unknown` (API contract not yet inspected)  
**Last Updated:** 2026-12-02

---

## 1. Integration Mandate (Confirmed)

- **Source of Truth:** Scout must query the existing SkillAtlas catalogue rather than maintaining a separate catalogue.
- **Access Mode:** Controlled, **read-only** HTTP API served by SkillAtlas (Cloudflare Workers + D1).
- **Forbidden:** Direct production D1 database credentials or write/mutation access.

---

## 2. API Contract Status: Unknown

The SkillAtlas Worker API has **not yet been inspected** from this repository. The following details are currently **Unknown** and must be confirmed before implementing any API client:

- Base URL(s) (production / staging / local dev).
- Available read-only endpoints (e.g., search, filter, get-by-id, categories/tags).
- Query parameters, pagination, and sorting capabilities.
- Response JSON schemas and field definitions.
- Authentication requirements (public read-only vs. API key / bearer token).
- Rate limits, cache headers (`ETag`, `Cache-Control`), and error formats.

> [!IMPORTANT]
> Do not invent or assume SkillAtlas API endpoints, parameters, or response fields. Inspect the actual SkillAtlas API first and document the confirmed contract here.

---

## 3. Cloudflare Free Plan Design Rules

When designing client calls against the confirmed API:

- Never fetch the entire catalogue per user request.
- Use indexed search/filter parameters with small page limits.
- Fetch full item details only for shortlisted candidates.
- Respect HTTP caching headers and cache reusable metadata locally where appropriate.
- Avoid generating unnecessary Worker requests or D1 reads.
