# SkillAtlas Integration Architecture

**Status:** `Implemented` (Local JSON Snapshot Sync — Zero Worker/D1 Queries per Scout Request)  
**Last Updated:** 2026-12-03

---

## 1. Relationship Between SkillAtlas and SkillAtlas Scout

- **SkillAtlas (`D:\ai-skills-index`)** is the canonical website, catalogue, and Cloudflare D1 (`skillatlas-db`) owner.
- **SkillAtlas Scout (`D:\skillatlas-scout`)** is the read-only discovery assistant.
- Scout receives an identical, SHA-256-verified copy of `data/catalogue/skills.json` (`skillatlas.catalogue.v1`) synced from SkillAtlas rather than maintaining an independent database or querying the Worker/D1 on every user request.

---

## 2. Why Local Snapshot Sync Replaces Per-Query Worker Calls

Cloudflare's free-tier D1 daily read quota is a hard constraint. The SkillAtlas website continues to use D1 with two-phase FTS queries and edge caching (`worker.js`), while Scout reads `data/catalogue/skills.json` locally so:

1. Ordinary `search.py` and `details.py` invocations make **zero** Worker/D1 requests.
2. Scout works offline and prints the snapshot's `generated_at` freshness timestamp on every run.
3. Scout never receives D1 credentials and never writes to the catalogue.
4. Refreshing Scout's data is a single repeatable command run from SkillAtlas:
   ```bash
   node ../ai-skills-index/scripts/sync-scout-snapshot.mjs --export-remote
   ```
5. Upstream GitHub inspection (outside the snapshot) is optional and requires explicit user permission and network access.

See [docs/integrations/skillatlas-api.md](../integrations/skillatlas-api.md) for the SkillAtlas Worker API reference (used by the website and external HTTP consumers).
