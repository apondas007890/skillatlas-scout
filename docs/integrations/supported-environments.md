# Supported AI Coding Environments

**Status:** `4` priority environments have documented official skill formats (`Live agent workflow not yet tested`); `8` environments remain `Unknown / Pending verification`.

**Last Updated:** 2026-12-02

---

## 1. Policy

SkillAtlas Scout is designed to be agent-independent, but **official skill format support does not prove that Scout has been live-tested in an environment**. Each environment below tracks four distinct evidence stages:

1. **Official format & discovery path documented**
2. **Scout skill installed & discovered**
3. **Scout scripts executed successfully** (from an external project directory)
4. **Full workflow tested** (end-to-end conversation in that agent)

---

## 2. Priority Environments (Official Docs Verified `2026-12-02`)

| Environment | Official Format & Discovery Paths | 1. Docs Verified | 2. Skill Discovered | 3. Scripts Executed | 4. Full Workflow Tested | Official Source & Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Google Antigravity** | `<skill-name>/SKILL.md` + `scripts/` in `.agents/skills/` (or `.agent/`, `_agents/`, `_agent/`) or `~/.gemini/config/` | **Yes** | Not tested | Tested via nested skill folder in temp project dir (CLI execution) | Not tested | Verified via Antigravity `agy-customizations` skill guide; `SKILL.md` requires resolving `scripts/` relative to the skill directory |
| **Claude Code** | `<skill-name>/SKILL.md` + `scripts/` in `.claude/skills/` or `~/.claude/skills/` | **Yes** | Not tested | Not tested | Not tested | [Anthropic Claude Code Docs](https://docs.anthropic.com) |
| **Cursor** | `<skill-name>/SKILL.md` + `scripts/` in `.cursor/skills/`, `.agents/skills/`, `~/.cursor/skills/`, or `~/.agents/skills/` | **Yes** | Not tested | Not tested | Not tested | [Cursor Docs](https://docs.cursor.com) |
| **OpenAI Codex** | `<skill-name>/SKILL.md` + `scripts/` in `.agents/skills/`, `.codex/skills/`, or `~/.codex/skills/` | **Yes** | Not tested | Not tested | Not tested | [OpenAI Codex Docs](https://developers.openai.com) |

---

## 3. Remaining Target Environments (`Pending Verification`)

| Environment | Status | Skills (`SKILL.md`) | MCP Servers | Custom Rules / Instructions | CLI / Extensions | Evidence / Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Gemini CLI** | `Pending verification` | `Pending verification` | `Pending verification` | `Pending verification` | `Pending verification` | Not yet researched |
| **GitHub Copilot** | `Pending verification` | `Pending verification` | `Pending verification` | `Pending verification` | `Pending verification` | Not yet researched |
| **Windsurf** | `Pending verification` | `Pending verification` | `Pending verification` | `Pending verification` | `Pending verification` | Not yet researched |
| **Cline** | `Pending verification` | `Pending verification` | `Pending verification` | `Pending verification` | `Pending verification` | Not yet researched |
| **Roo Code** | `Pending verification` | `Pending verification` | `Pending verification` | `Pending verification` | `Pending verification` | Not yet researched |
| **OpenCode** | `Pending verification` | `Pending verification` | `Pending verification` | `Pending verification` | `Pending verification` | Not yet researched |
| **Kiro** | `Pending verification` | `Pending verification` | `Pending verification` | `Pending verification` | `Pending verification` | Not yet researched |
| **Aider** | `Pending verification` | `Pending verification` | `Pending verification` | `Pending verification` | `Pending verification` | Not yet researched |
