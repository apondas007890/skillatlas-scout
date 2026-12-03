"""Unit and local-snapshot tests for SkillAtlas Scout CLI scripts."""

from __future__ import annotations

import http.client
import io
import json
import pathlib
import socket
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

    def test_punctuation_only_query_rejected_with_usage(self) -> None:
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = search.main(["search.py", "!!!"])
        self.assertEqual(code, 2)
        self.assertIn("Usage:", stderr.getvalue())

    def test_unicode_accent_folding_in_tokenize(self) -> None:
        self.assertEqual(search.unique_tokens("café 🚀"), ["cafe"])

    def test_offset_beyond_total_reports_page_boundary(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            snap_path = write_test_snapshot(
                tmp,
                [{"id": "s1", "name": "Vitest Helper", "clean_description": "vitest"}],
            )
            out = io.StringIO()
            with redirect_stdout(out):
                code = search.main(
                    ["search.py", "vitest", "--offset", "5", "--snapshot", str(snap_path)]
                )
            self.assertEqual(code, 0)
            self.assertIn("No results on this page", out.getvalue())
            self.assertIn("offset 5 >= total 1", out.getvalue())

    def test_malformed_quality_and_stars_do_not_crash_sorting(self) -> None:
        skills = [
            {"id": "a", "name": "Tool A", "clean_description": "sql", "quality": "bad", "stars": True},
            {"id": "b", "name": "Tool B", "clean_description": "sql", "quality": None, "stars": "100"},
        ]
        for sort_mode in ("relevance", "quality", "stars", "name"):
            items, total = search.search_local_skills(skills, "sql", sort=sort_mode)
            self.assertEqual(total, 2)
            self.assertEqual(len(items), 2)

    def test_name_and_description_hits_beat_stars_tie_breaker(self) -> None:
        skills = [
            {
                "id": "generic-high-stars",
                "name": "Opengap",
                "clean_description": "A git-native agent standard.",
                "what_it_does": "Provides agent workflows.",
                "quality": 9,
                "stars": 50000,
            },
            {
                "id": "exact-name-match",
                "name": "Git Workflow",
                "clean_description": "Trunk-based git workflow.",
                "what_it_does": "Git workflow rules.",
                "quality": 7,
                "stars": 10,
            },
        ]
        items, total = search.search_local_skills(skills, "Git workflows", sort="relevance", include_weak=True)
        self.assertEqual(total, 2)
        self.assertEqual(items[0]["id"], "exact-name-match")

    def test_local_match_reason_and_multitype_details_output(self) -> None:
        skills = [
            {
                "id": "geo-optimizer",
                "name": "GEO Optimizer",
                "source": "https://github.com/example/geo",
                "primary_resource_type": "Agent Skill",
                "resource_types": ["Agent Skill", "MCP Server"],
                "primary_capability": "SEO",
                "clean_description": "SEO skill with MCP integration",
                "best_for": ["SEO audits"],
                "tested": False,
                "verdict": "Repo signals only.",
            }
        ]
        with tempfile.TemporaryDirectory() as tmp:
            snap_path = write_test_snapshot(tmp, skills)
            out_s = io.StringIO()
            with redirect_stdout(out_s):
                code_s = search.main(["search.py", "mcp database", "--include-weak", "--snapshot", str(snap_path)])
            self.assertEqual(code_s, 0)
            self.assertIn("Match Reason: [weak] Matched 1/2 tokens (mcp in description); missing: database", out_s.getvalue())

            out_d = io.StringIO()
            with redirect_stdout(out_d):
                code_d = details.main(["details.py", "geo-optimizer", "--snapshot", str(snap_path)])
            self.assertEqual(code_d, 0)
            self.assertIn("Resource Type: Agent Skill (also: MCP Server)", out_d.getvalue())
            self.assertIn("Capability: SEO", out_d.getvalue())
            self.assertIn("Best For: SEO audits", out_d.getvalue())

    def test_phrase_match_beats_split_words_in_code_review(self) -> None:
        skills = [
            {
                "id": "claude-workflow",
                "name": "Claude Code My Workflow",
                "clean_description": "Template for Python analysis and multi-agent review.",
                "quality": 9,
                "stars": 2000,
            },
            {
                "id": "open-code-review",
                "name": "Alibaba Open Code Review",
                "clean_description": "Enterprise code review system.",
                "quality": 8,
                "stars": 500,
            },
        ]
        items, _ = search.search_local_skills(skills, "Python code review", sort="relevance")
        self.assertEqual(items[0]["id"], "open-code-review")

    def test_react_frontend_prefers_web_react_over_react_native(self) -> None:
        skills = [
            {
                "id": "react-native-bp",
                "name": "React Native Best Practices",
                "clean_description": "React Native mobile optimization.",
                "best_for": ["Supporting Frontend tasks"],
                "quality": 9,
            },
            {
                "id": "anti-slop-ui",
                "name": "AntiSlopUI",
                "clean_description": "Web UI code for HTML, CSS, Tailwind, React.",
                "best_for": ["Frontend web applications"],
                "quality": 8,
            },
        ]
        items, total = search.search_local_skills(
            skills, "React frontend development", sort="relevance", include_weak=True
        )
        self.assertEqual(total, 2)
        self.assertEqual(items[0]["id"], "anti-slop-ui")
        self.assertEqual(items[1]["id"], "react-native-bp")

    def test_apache_license_text_penalized_for_apache_spark_query(self) -> None:
        skills = [
            {
                "id": "pm-skills",
                "name": "Pm Skills",
                "clean_description": "Product management skills. Apache 2.0.",
                "quality": 9,
                "stars": 5000,
            },
            {
                "id": "spark-helper",
                "name": "Spark ETL",
                "clean_description": "PySpark data pipelines.",
                "quality": 7,
                "stars": 10,
            },
        ]
        items, _ = search.search_local_skills(skills, "Apache Spark / PySpark", sort="relevance")
        self.assertEqual(items[0]["id"], "spark-helper")

    def test_all_network_paths_blocked_during_search_and_details(self) -> None:
        def fail_network(*_args, **_kwargs):
            raise AssertionError("Network access is forbidden during local search/details")

        with (
            patch.object(urllib.request, "urlopen", side_effect=fail_network),
            patch.object(socket, "create_connection", side_effect=fail_network),
            patch.object(socket.socket, "connect", side_effect=fail_network),
            patch.object(http.client.HTTPConnection, "request", side_effect=fail_network),
            patch.object(http.client.HTTPSConnection, "request", side_effect=fail_network),
        ):
            out_s = io.StringIO()
            with redirect_stdout(out_s):
                code_s = search.main(["search.py", "React frontend development", "--limit", "3"])
            self.assertEqual(code_s, 0)
            self.assertIn("Local Snapshot:", out_s.getvalue())

            out_d = io.StringIO()
            with redirect_stdout(out_d):
                code_d = details.main(["details.py", "anti-slop-ui"])
            self.assertEqual(code_d, 0)
            self.assertIn("id: anti-slop-ui", out_d.getvalue())

    def test_boilerplate_ignored_for_technical_docs_and_git_workflows(self) -> None:
        skills = [
            {
                "id": "aitoearn",
                "name": "AiToEarn",
                "clean_description": "Agent Skill for agent workflow skills (upstream documentation requires manual review).",
                "what_it_does": "Upstream documentation at https://example.com/README.md is primarily non-English; see the source repository for full technical specifications.",
                "best_for": ["Works with: codex", "Evaluating AiToEarn for agent workflow skills workflows", "Supporting Documentation tasks"],
                "tags": ["agent-skills", "douyin"],
            }
        ]
        items_doc, total_doc = search.search_local_skills(skills, "Technical documentation")
        self.assertEqual(total_doc, 0)
        self.assertEqual(items_doc, [])

        items_git, total_git = search.search_local_skills(skills, "Git workflows")
        self.assertEqual(total_git, 0)
        self.assertEqual(items_git, [])

    def test_false_positive_penalties_and_weak_labels(self) -> None:
        # 1. Apache 2.0 license text is stripped from scoring so Pm Skills does not match Apache Spark.
        pm_skills = {
            "id": "pm-skills",
            "name": "Pm Skills",
            "clean_description": "Product management skills. Apache 2.0.",
            "quality": 9,
        }
        items_sp, total_sp = search.search_local_skills([pm_skills], "Apache Spark / PySpark")
        self.assertEqual(total_sp, 0)
        self.assertEqual(items_sp, [])

        # 2. Match strength consistency: strong vs partial (2+ tokens) vs weak (1-token multi-query).
        strong_skill = {"id": "s", "name": "Security Review", "clean_description": "Security review for PRs."}
        partial_skill = {"id": "p", "name": "Code Review", "clean_description": "Code review for PRs."}
        single_token_skill = {"id": "st", "name": "SQL To ER", "clean_description": "Convert SQL to ER diagrams."}
        weak_skill = {"id": "w", "name": "Notes", "clean_description": "Unrelated.", "what_it_does": "Custom sql helper."}
        self.assertIn("[strong]", search.describe_match(["security", "review"], strong_skill))
        self.assertIn("[partial]", search.describe_match(["python", "code", "review"], partial_skill))
        self.assertIn("[weak]", search.describe_match(["sql", "debugging"], single_token_skill))
        self.assertIn("[weak]", search.describe_match(["sql", "debugging"], weak_skill))

        # 3. Generic-only matches are excluded when specific query tokens exist, and
        # passive reference "Notes" rank below actionable tools.
        video_skill = {
            "id": "video-gen",
            "name": "Video Gen",
            "clean_description": "An automated video generator.",
            "quality": 9,
        }
        testing_skill = {
            "id": "unit-tester",
            "name": "Unit Testing",
            "clean_description": "Testing framework.",
            "quality": 7,
        }
        items_auto, total_auto = search.search_local_skills(
            [video_skill, testing_skill], "Automated testing", include_weak=True
        )
        self.assertEqual(total_auto, 1)
        self.assertEqual([s["id"] for s in items_auto], ["unit-tester"])

        notes_skill = {
            "id": "azure-notes",
            "name": "Azure OpenAI Notes",
            "clean_description": "A curated collection of resources for Azure.",
            "primary_capability": "Scientific & data research",
            "quality": 9,
        }
        deploy_skill = {
            "id": "azure-cli",
            "name": "Azure CLI",
            "clean_description": "Deploy data pipelines to Azure.",
            "quality": 7,
        }
        items_az, _ = search.search_local_skills([notes_skill, deploy_skill], "Azure data engineering")
        self.assertEqual(items_az[0]["id"], "azure-cli")

        # 4. Incidental mention without name or phrase anchor is [weak], not [partial]/[strong].
        incidental = {
            "id": "seo-audit",
            "name": "SEO Audit",
            "clean_description": "Check SEO, security, and performance, and review site health.",
            "primary_capability": "Security auditing & vetting",
        }
        self.assertIn("[weak]", search.describe_match(["security", "review"], incidental))

        # 5. Default search excludes weak matches; --include-weak surfaces them separately.
        with tempfile.TemporaryDirectory() as tmp:
            snap_path = write_test_snapshot(tmp, [weak_skill])
            out_default = io.StringIO()
            with redirect_stdout(out_default):
                code_default = search.main(["search.py", "sql debugging", "--snapshot", str(snap_path)])
            self.assertEqual(code_default, 0)
            self.assertIn("No strong or partial matches found", out_default.getvalue())
            self.assertIn("1 weaker related match excluded by default", out_default.getvalue())

            out_weak = io.StringIO()
            with redirect_stdout(out_weak):
                code_weak = search.main(
                    ["search.py", "sql debugging", "--include-weak", "--snapshot", str(snap_path)]
                )
            self.assertEqual(code_weak, 0)
            self.assertIn("Weaker related matches", out_weak.getvalue())
            self.assertIn("Notes (id: w)", out_weak.getvalue())

        # 6. Non-boilerplate best_for + description evidence qualifies as [partial] (no false negative),
        # while capability-only generic metadata does not (no false positive).
        antislop_like = {
            "id": "ui-guard",
            "name": "UI Guard",
            "clean_description": "Web UI helper for React and Tailwind.",
            "best_for": ["Frontend web applications"],
        }
        football_like = {
            "id": "sports-docs",
            "name": "Sports Docs",
            "clean_description": "Football data analytics docs.",
            "primary_capability": "Software engineering workflows",
        }
        self.assertIn("[partial]", search.describe_match(["react", "frontend", "development"], antislop_like))
        self.assertIn("[weak]", search.describe_match(["azure", "data", "engineering"], football_like))


if __name__ == "__main__":
    unittest.main()
