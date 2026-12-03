"""Unit and local-snapshot tests for SkillAtlas Scout CLI scripts."""

from __future__ import annotations

import io
import json
import pathlib
import sys
import tempfile
import unittest
import urllib.request
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timezone
from unittest.mock import patch

SCRIPTS_DIR = pathlib.Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import _client  # noqa: E402
import details  # noqa: E402
import search  # noqa: E402


def write_test_snapshot(tmp_dir: str, skills: list[dict], *, schema_version: str = "skillatlas.catalogue.v1") -> pathlib.Path:
    """Create a temporary catalogue snapshot JSON file for offline testing."""
    path = pathlib.Path(tmp_dir) / "skills.json"
    payload = {
        "schema_version": schema_version,
        "generated_at": "2026-12-03T00:00:00Z",
        "source": "cloudflare-d1:skillatlas-db",
        "catalogue_version": "2026-12-03.1",
        "source_revision": "d1-export:test",
        "total_skills": len(skills),
        "skills": skills,
    }
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


class TestSearchRankingAndFiltering(unittest.TestCase):
    """Tests for deterministic keyword ranking, filtering, sorting, and pagination."""

    def test_react_testing_prefers_both_tokens_over_single_token(self) -> None:
        candidates = [
            {
                "id": "android-testing",
                "name": "Android Testing Skills",
                "clean_description": "Mobile testing workflows.",
                "tags": ["testing"],
            },
            {
                "id": "react-vitest",
                "name": "React Testing Helper",
                "clean_description": "Component testing for React apps.",
                "tags": ["react", "testing"],
            },
        ]
        ranked = search.rank_candidates("React testing", candidates)
        self.assertEqual([c["id"] for c in ranked], ["react-vitest", "android-testing"])

    def test_python_api_testing_avoids_asyncapi_substring_match(self) -> None:
        candidates = [
            {
                "id": "drawio",
                "name": "Drawio Skill",
                "clean_description": "Diagrams for workflows.",
                "tags": ["asyncapi"],
            },
            {
                "id": "pytest-api",
                "name": "Python API Testing",
                "clean_description": "Test Python REST APIs with pytest.",
                "tags": ["python", "api", "testing"],
            },
        ]
        self.assertEqual(search.score_candidate(["python", "api", "testing"], candidates[0]), (0, 0))
        ranked = search.rank_candidates("Python API testing", candidates)
        self.assertEqual([c["id"] for c in ranked], ["pytest-api", "drawio"])

    def test_azure_data_engineering_prefers_name_description_over_tags(self) -> None:
        candidates = [
            {
                "id": "tag-only",
                "name": "Generic Notes",
                "clean_description": "General notes.",
                "tags": ["azure", "data", "engineering"],
            },
            {
                "id": "azure-de",
                "name": "Azure Data Engineering",
                "clean_description": "Pipelines for Azure data engineering.",
                "tags": [],
            },
        ]
        ranked = search.rank_candidates("Azure data engineering", candidates)
        self.assertEqual([c["id"] for c in ranked], ["azure-de", "tag-only"])

    def test_case_and_punctuation_normalization(self) -> None:
        tokens = search.unique_tokens("React, TESTING!! (v2)")
        self.assertEqual(tokens, ["react", "testing", "v2"])

    def test_repeated_tokens_counted_once(self) -> None:
        candidate = {
            "id": "one",
            "name": "Testing Guide",
            "clean_description": "Testing testing testing.",
            "tags": ["testing"],
        }
        score = search.score_candidate(search.unique_tokens("testing testing react"), candidate)
        self.assertEqual(score, (1, 0))

    def test_stable_tie_breaking_preserves_order(self) -> None:
        candidates = [
            {"id": "first", "name": "Testing A", "clean_description": ""},
            {"id": "second", "name": "Testing B", "clean_description": ""},
            {"id": "third", "name": "Testing C", "clean_description": ""},
        ]
        ranked = search.rank_candidates("testing", candidates)
        self.assertEqual([c["id"] for c in ranked], ["first", "second", "third"])

    def test_empty_and_one_token_queries(self) -> None:
        self.assertEqual(search.unique_tokens("   !!! "), [])
        candidates = [{"id": "a", "name": "Alpha"}, {"id": "b", "name": "Beta"}]
        self.assertEqual([c["id"] for c in search.rank_candidates("", candidates)], ["a", "b"])
        self.assertEqual([c["id"] for c in search.rank_candidates("beta", candidates)], ["b", "a"])

    def test_multitype_formatting_and_primary_type_filtering(self) -> None:
        multi = {
            "id": "geo-optimizer",
            "primary_resource_type": "Agent Skill",
            "resource_types": ["Agent Skill", "MCP Server"],
        }
        mcp = {
            "id": "magic-mcp",
            "primary_resource_type": "MCP Server",
            "resource_types": ["MCP Server"],
        }
        missing = {"id": "missing-fields"}

        self.assertEqual(search.format_resource_types(multi), "Agent Skill (also: MCP Server)")
        self.assertEqual(search.format_resource_types(mcp), "MCP Server")
        self.assertEqual(search.format_resource_types(missing), "Unknown")

        filtered = search.filter_primary_type([multi, mcp, missing], "mcp server")
        self.assertEqual([c["id"] for c in filtered], ["magic-mcp"])

    def test_sorting_and_pagination_locally(self) -> None:
        skills = [
            {"id": "a", "name": "Zeta Tool", "clean_description": "testing", "quality": 7, "stars": 50},
            {"id": "b", "name": "Alpha Tool", "clean_description": "testing", "quality": 9, "stars": None},
            {"id": "c", "name": "Beta Tool", "clean_description": "testing", "quality": 8, "stars": 500},
        ]
        by_stars, total = search.search_local_skills(skills, "testing", sort="stars", limit=2, offset=0)
        self.assertEqual(total, 3)
        self.assertEqual([s["id"] for s in by_stars], ["c", "a"])

        page2, _ = search.search_local_skills(skills, "testing", sort="stars", limit=2, offset=2)
        self.assertEqual([s["id"] for s in page2], ["b"])

        by_name, _ = search.search_local_skills(skills, "testing", sort="name", limit=3, offset=0)
        self.assertEqual([s["id"] for s in by_name], ["b", "c", "a"])

        by_quality, _ = search.search_local_skills(skills, "testing", sort="quality", limit=3, offset=0)
        self.assertEqual([s["id"] for s in by_quality], ["b", "c", "a"])

    def test_agent_filtering_excludes_not_applicable(self) -> None:
        skills = [
            {
                "id": "valid-cursor",
                "name": "Cursor Skill",
                "clean_description": "testing",
                "agent_compatibility": [
                    {"agent": "cursor", "evidence": "verified_config", "relation": "runs_inside"}
                ],
            },
            {
                "id": "na-cursor",
                "name": "Not Applicable Skill",
                "clean_description": "testing",
                "agent_compatibility": [
                    {"agent": "cursor", "evidence": "not_applicable", "relation": "not_applicable"}
                ],
            },
        ]
        items, total = search.search_local_skills(skills, "testing", agent="Cursor")
        self.assertEqual(total, 1)
        self.assertEqual(items[0]["id"], "valid-cursor")


class TestLocalSnapshotClientAndFreshness(unittest.TestCase):
    """Tests for local snapshot loading, agent normalization, and freshness display."""

    def test_normalize_agent_identifiers(self) -> None:
        self.assertEqual(_client.normalize_agent("Antigravity"), "antigravity")
        self.assertEqual(_client.normalize_agent(" Claude Code "), "claude-code")
        self.assertEqual(_client.normalize_agent("Cursor"), "cursor")
        self.assertEqual(_client.normalize_agent("Gemini CLI"), "gemini-cli")
        self.assertEqual(_client.normalize_agent("OpenAI_Codex"), "openai-codex")
        self.assertEqual(_client.normalize_agent("   "), "")

    def test_format_snapshot_freshness(self) -> None:
        meta = {
            "generated_at": "2026-12-03T00:00:00Z",
            "catalogue_version": "2026-12-03.1",
            "total_skills": 4541,
        }
        now = datetime(2026, 12, 3, 2, 0, 0, tzinfo=timezone.utc)
        line = _client.format_snapshot_freshness(meta, now=now)
        self.assertIn("2026-12-03T00:00:00Z", line)
        self.assertIn("2h ago", line)
        self.assertIn("2026-12-03.1", line)
        self.assertIn("4541 skills", line)

    def test_missing_and_invalid_snapshots_fail_cleanly(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            missing = pathlib.Path(tmp) / "missing.json"
            with self.assertRaises(FileNotFoundError):
                _client.load_catalogue_snapshot(missing)

            bad_schema = write_test_snapshot(tmp, [], schema_version="wrong.v0")
            with self.assertRaises(ValueError):
                _client.load_catalogue_snapshot(bad_schema)


class TestSearchAndDetailsOfflineCLI(unittest.TestCase):
    """Verify Scout CLI runs strictly offline against the local JSON snapshot."""

    def test_search_and_details_never_call_network(self) -> None:
        skills = [
            {
                "id": "magic-mcp",
                "name": "Magic MCP",
                "source": "https://github.com/example/magic-mcp",
                "stars": None,
                "license": "unknown",
                "clean_description": "UI generation MCP server",
                "what_it_does": "Generates UI components via MCP",
                "best_for": ["MCP workflows"],
                "primary_resource_type": "MCP Server",
                "resource_types": ["MCP Server"],
                "primary_capability": "UI generation",
                "primary_category": "mcp",
                "categories": ["mcp"],
                "tags": ["mcp", "ui"],
                "compatible_agents": ["cursor"],
                "agent_compatibility": [
                    {"agent": "cursor", "evidence": "declared_by_author", "relation": "connects_via_mcp"}
                ],
                "quality": 8,
                "tested": False,
                "verdict": "Repo signals only.",
                "limitations": [],
                "model_compatibility": "Unknown",
            },
            {
                "id": "geo-optimizer",
                "name": "GEO Optimizer",
                "source": "https://github.com/example/geo",
                "stars": 42,
                "license": "MIT",
                "clean_description": "SEO skill with MCP integration",
                "primary_resource_type": "Agent Skill",
                "resource_types": ["Agent Skill", "MCP Server"],
                "primary_capability": "SEO",
                "primary_category": "marketing",
                "categories": ["marketing"],
                "tags": ["mcp", "seo"],
                "compatible_agents": ["claude-code"],
                "quality": 7,
                "tested": False,
                "verdict": "Repo signals only.",
            },
        ]

        with tempfile.TemporaryDirectory() as tmp:
            snap_path = write_test_snapshot(tmp, skills)

            def fail_network(*_args, **_kwargs):
                raise AssertionError("Scout must not perform network requests during search/details")

            with patch.object(urllib.request, "urlopen", side_effect=fail_network):
                out_search = io.StringIO()
                with redirect_stdout(out_search):
                    code_search = search.main(
                        [
                            "search.py",
                            "mcp",
                            "--type",
                            "MCP Server",
                            "--primary-type",
                            "--snapshot",
                            str(snap_path),
                        ]
                    )
                self.assertEqual(code_search, 0)
                search_text = out_search.getvalue()
                self.assertIn("Magic MCP (id: magic-mcp)", search_text)
                self.assertNotIn("geo-optimizer", search_text)
                self.assertIn("Local Snapshot: 2026-12-03T00:00:00Z", search_text)

                out_details = io.StringIO()
                with redirect_stdout(out_details):
                    code_details = details.main(
                        ["details.py", "magic-mcp", "--snapshot", str(snap_path)]
                    )
                self.assertEqual(code_details, 0)
                details_text = out_details.getvalue()
                self.assertIn("Name: Magic MCP (id: magic-mcp)", details_text)
                self.assertIn("Stars: Unknown | License: unknown", details_text)
                self.assertIn("Limitations: Not specified", details_text)
                self.assertIn("Local Snapshot: 2026-12-03T00:00:00Z", details_text)

    def test_search_argument_validation(self) -> None:
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            self.assertEqual(search.main(["search.py", "   "]), 2)
            self.assertEqual(search.main(["search.py", "mcp", "--primary-type"]), 2)
            self.assertEqual(search.main(["search.py", "mcp", "--limit", "0"]), 2)
            self.assertEqual(search.main(["search.py", "mcp", "--offset", "-1"]), 2)

    def test_details_missing_skill_and_bad_args(self) -> None:
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            self.assertEqual(details.main(["details.py"]), 2)
            self.assertEqual(details.main(["details.py", "   "]), 2)

        with tempfile.TemporaryDirectory() as tmp:
            snap_path = write_test_snapshot(tmp, [{"id": "only-one", "name": "Only One"}])
            err = io.StringIO()
            with redirect_stderr(err):
                code = details.main(["details.py", "missing-id", "--snapshot", str(snap_path)])
            self.assertEqual(code, 1)
            self.assertIn("not found in the local SkillAtlas snapshot", err.getvalue())

    def test_real_bundled_snapshot_search_and_details(self) -> None:
        if not _client.DEFAULT_SNAPSHOT_PATH.is_file():
            self.skipTest("Bundled snapshot not present")

        def fail_network(*_args, **_kwargs):
            raise AssertionError("Bundled snapshot test must not touch network")

        with patch.object(urllib.request, "urlopen", side_effect=fail_network):
            out = io.StringIO()
            with redirect_stdout(out):
                code = search.main(["search.py", "vitest", "--limit", "3"])
            self.assertEqual(code, 0)
            self.assertIn("Local Snapshot:", out.getvalue())

            out_det = io.StringIO()
            with redirect_stdout(out_det):
                code_det = details.main(["details.py", "anthropic-skills"])
            self.assertEqual(code_det, 0)
            self.assertIn("id: anthropic-skills", out_det.getvalue())


if __name__ == "__main__":
    unittest.main()
