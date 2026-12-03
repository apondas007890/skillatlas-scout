# SkillAtlas API Integration

**Status:** `Superseded for Scout CLI` (Scout now reads local `data/catalogue/skills.json`; Worker API remains active for the SkillAtlas website and external HTTP consumers)  
**Last Updated:** 2026-12-03

---

## 1. Integration Mandate (Updated)

- **Source of Truth:** SkillAtlas D1 (`skillatlas-db`) is the canonical catalogue.
- **Scout Data Access:** Scout reads its local JSON snapshot (`data/catalogue/skills.json`, schema `skillatlas.catalogue.v1`) synced via `sync-scout-snapshot.mjs` in SkillAtlas. Ordinary Scout search and detail requests **do not query** the Worker API.
- **Worker API (`worker.js`):** Serves the SkillAtlas website and external HTTP consumers using edge caching and two-phase D1 reads.
- **Forbidden:** Direct production D1 database credentials or write/mutation access in Scout.

---

## 2. Confirmed API Contract

### Base URL & Endpoint

- **Base URL:** `https://skillatlas.apondas007890.workers.dev`
- **Search / List Endpoint:** `GET /api/skills`
- **Authentication:** None observed for public read-only `GET /api/skills` queries.
- **Required Client Header Note:** Requests using Python's default `Python-urllib/*` `User-Agent` returned `HTTP 403 Forbidden` from Cloudflare during inspection (`2026-12-02`). Clients **must** send an explicit `User-Agent` header (e.g., `SkillAtlas-Scout/0.1`).
- **Response Headers Observed:**
  - `Content-Type: application/json`
  - `Access-Control-Allow-Origin: *`
  - `Access-Control-Allow-Methods: GET, POST, OPTIONS`
  - `Server: cloudflare`
  - *(No `Cache-Control` or `ETag` header was returned in the inspected response.)*

### Query Parameters (`GET /api/skills`)

| Parameter | Type | Observed Behaviour | Example |
| :--- | :--- | :--- | :--- |
| `q` | `string` | Full-text / keyword search across resource fields (returns `match_reason`) | `q=database` |
| `limit` | `integer` | Maximum number of items returned in `skills` | `limit=3` |
| `offset` | `integer` | Pagination offset into matching results | `offset=1` |
| `category` | `string` | Filters by category slug (e.g., `research`, `devops`) | `category=research` |
| `agent` | `string` | Filters by compatible agent/IDE slug. **Case-sensitive lowercase kebab-case** (e.g., `antigravity`, `claude-code`, `cursor`, `gemini-cli`). `scripts/_client.py` (`normalize_agent`) trims, lowercases, and converts spaces/underscores to hyphens without inventing aliases. | `agent=cursor` |
| `resource_type` | `string` | Filters by associated `resource_types` array (e.g., `MCP Server` also matches `Agent Skill` items that include `MCP Server` in `resource_types`). Note: `primary_resource_type` is ignored by the API; `scripts/search.py --primary-type` filters the bounded 10-candidate window client-side. | `resource_type=MCP%20Server` |

*(Other endpoints, max `limit` caps, and rate-limit thresholds remain `Unknown` until inspected.)*

---

## 3. Response JSON Schema (`GET /api/skills`)

### Top-Level Envelope

| Field | Type | Description |
| :--- | :--- | :--- |
| `ok` | `boolean` | `true` when the request succeeded |
| `total` | `integer` | Total matching records in the catalogue |
| `count` | `integer` | Number of records returned in this page (`skills.length`) |
| `skills` | `array<object>` | List of matching resource objects |

### Skill / Resource Object Fields (Observed)

| Field | Type | Notes |
| :--- | :--- | :--- |
| `id` | `string` | Unique slug identifier |
| `name` | `string` | Display name |
| `source` | `string` | Upstream source URL (e.g., GitHub repo URL) |
| `author` | `string` | Author or organization |
| `stars` | `integer \| null` | Upstream star count (may be `null`) |
| `license` | `string` | License name or `"unknown"` |
| `source_type` | `string` | e.g., `"github"` |
| `last_pushed` | `string` | Last upstream push date/string |
| `description` | `string` | Resource description |
| `clean_description` | `string` | Normalized description |
| `what_it_does` | `string` | Capability summary |
| `best_for` | `array<string>` | Recommended use cases |
| `verdict` | `string` | Evaluation summary (e.g., upstream signals vs. hands-on testing) |
| `limitations` | `array<string>` | Documented limitations |
| `risk` | `string` | Risk notes (may be `""`) |
| `installation` | `string` | Installation notes (may be `""`) |
| `notes` | `string` | Additional notes (may be `""`) |
| `primary_category` | `string` | Primary category slug |
| `categories` | `array<string>` | Category slugs |
| `tags` | `array<string>` | Keyword tags |
| `compatible_agents` | `array<string>` | Agent slugs (may be empty `[]`) |
| `agent_compatibility` | `array<object>` | Structured compatibility entries (`{ agent, evidence, relation }`) |
| `primary_resource_type` | `string` | e.g., `"Agent Skill"` |
| `resource_types` | `array<string>` | All applicable resource types |
| `primary_capability` | `string` | High-level capability label |
| `work_areas` | `array<string>` | Work areas (e.g., `"Backend"`, `"Research"`) |
| `environments` | `array<string>` | Target environments |
| `access_methods` | `array<string>` | How the resource is accessed |
| `usage_model` | `string` | Usage model description |
| `model_compatibility` | `string` | Model compatibility or `"Unknown"` |
| `related_skills` | `array<string>` | Related skill IDs |
| `quality` | `integer` | Numeric quality score |
| `status` | `string` | Quality status (e.g., `"excellent"`, `"good"`) |
| `tested` | `boolean` | Whether independently hands-on tested (`true` / `false`) |
| `featured` | `boolean` | Whether featured |
| `security` / `security_status` | `string` | Security verification status (e.g., `"unverified"`) |
| `skill_path` | `string` | Catalogue file path |
| `added` / `last_reviewed` | `string` | ISO dates (`YYYY-MM-DD`) |
| `match_reason` | `string` | Search match snippet (present on `q` searches) |

---

## 4. Detail Endpoint: `GET /api/skills/:id` (Confirmed `2026-12-02`)

- **Endpoint:** `GET /api/skills/<id>` (e.g., `GET /api/skills/pramoddutta-qaskills`)
- **Required Header:** Explicit `User-Agent` (same Cloudflare requirement as `/api/skills`).

### `200 OK` Response Schema

| Field | Type | Description |
| :--- | :--- | :--- |
| `ok` | `boolean` | `true` when the resource exists |
| `skill` | `object` | Full resource object (same fields as `/api/skills` items, without `match_reason`) |
| `related` | `array<object>` | Related resource objects, each including a `related_reason` string |

### `404 Not Found` Response Schema

```json
{
  "ok": false,
  "error": "Skill not found."
}
```

---

## 5. Example Request and Response (Observed `2026-12-02`)

Request:
```text
GET https://skillatlas.apondas007890.workers.dev/api/skills?q=database&limit=3
User-Agent: SkillAtlas-Scout/0.1
```

Truncated example response:
```json
{
  "ok": true,
  "total": 12,
  "count": 3,
  "skills": [
    {
      "id": "scientific-agent-skills",
      "name": "Scientific Agent Skills",
      "source": "https://github.com/K-Dense-AI/scientific-agent-skills",
      "primary_resource_type": "Agent Skill",
      "primary_capability": "Scientific & data research",
      "best_for": [
        "Bioinformatics, chemistry, genomics, and medical literature workflows"
      ],
      "tested": false,
      "verdict": "Evaluated from upstream repository signals (58,579 stars, MIT license) and https://raw.githubusercontent.com/K-Dense-AI/scientific-agent-skills/HEAD/README.md. Not independently hands-on tested."
    }
  ]
}
```

---

## 6. Cloudflare Free Plan Design Rules

- Never fetch the entire catalogue per user request.
- Use indexed search/filter parameters (`q`, `category`) with small `limit` values (e.g., `limit=3`).
- Avoid generating unnecessary Worker requests or D1 reads.
