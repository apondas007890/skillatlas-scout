"""Unit tests for SkillAtlas Scout CLI scripts using mocked API responses."""

from __future__ import annotations

import io
import json
import pathlib
import sys
import unittest
import urllib.error
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

SCRIPTS_DIR = pathlib.Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import _client  # noqa: E402
import details  # noqa: E402
import search  # noqa: E402


class TestSearchRankingAndFiltering(unittest.TestCase):
    """Tests for deterministic keyword ranking and resource-type filtering."""

    def test_react_testing_prefers_both_tokens_over_single_token(self) -> None:
        candidates = [
            {
                "id": "android-testing",
                "name": "Android Testing Skills",
                "description": "Mobile testing workflows.",
                "tags": ["testing"],
            },
            {
                "id": "react-vitest",
                "name": "React Testing Helper",
                "description": "Component testing for React apps.",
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
                "description": "Diagrams for workflows.",
                "tags": ["asyncapi"],
            },
            {
                "id": "pytest-api",
                "name": "Python API Testing",
                "description": "Test Python REST APIs with pytest.",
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
                "description": "General notes.",
                "tags": ["azure", "data", "engineering"],
            },
            {
                "id": "azure-de",
                "name": "Azure Data Engineering",
                "description": "Pipelines for Azure data engineering.",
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
            "description": "Testing testing testing.",
            "tags": ["testing"],
        }
        score = search.score_candidate(search.unique_tokens("testing testing react"), candidate)
        self.assertEqual(score, (1, 0))

    def test_stable_tie_breaking_preserves_api_order(self) -> None:
        candidates = [
            {"id": "first", "name": "Testing A", "description": ""},
            {"id": "second", "name": "Testing B", "description": ""},
            {"id": "third", "name": "Testing C", "description": ""},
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


class TestSearchScript(unittest.TestCase):
    """Tests for `scripts/search.py` CLI and `_client.build_search_url`."""

    def test_build_search_url_includes_filters(self) -> None:
        url = _client.build_search_url(
            "testing",
            limit=10,
            agent="cursor",
            resource_type="MCP Server",
        )
        self.assertIn("q=testing", url)
        self.assertIn("limit=10", url)
        self.assertIn("agent=cursor", url)
        self.assertIn("resource_type=MCP+Server", url)

    def test_normalize_agent_identifiers(self) -> None:
        self.assertEqual(_client.normalize_agent("Antigravity"), "antigravity")
        self.assertEqual(_client.normalize_agent(" Claude Code "), "claude-code")
        self.assertEqual(_client.normalize_agent("Cursor"), "cursor")
        self.assertEqual(_client.normalize_agent("Gemini CLI"), "gemini-cli")
        self.assertEqual(_client.normalize_agent("OpenAI_Codex"), "openai-codex")
        self.assertEqual(_client.normalize_agent("gemini-cli"), "gemini-cli")
        self.assertEqual(_client.normalize_agent("   "), "")

    def test_build_search_url_normalizes_agent_and_omits_empty(self) -> None:
        url_cc = _client.build_search_url("testing", limit=10, agent=" Claude Code ")
        self.assertIn("agent=claude-code", url_cc)
        url_empty = _client.build_search_url("testing", limit=10, agent="   ")
        self.assertNotIn("agent=", url_empty)

    def test_search_requests_bounded_window_and_displays_match_reason(self) -> None:
        stdout = io.StringIO()
        payload = {
            "ok": True,
            "total": 41,
            "skills": [
                {
                    "id": "geo-optimizer",
                    "name": "GEO Optimizer",
                    "source": "https://github.com/example/geo",
                    "primary_resource_type": "Agent Skill",
                    "resource_types": ["Agent Skill", "MCP Server"],
                    "primary_capability": "Developer workflow support",
                    "best_for": ["SEO"],
                    "match_reason": "Matched in description",
                    "tested": False,
                    "verdict": "Repo signals only.",
                },
                {
                    "id": "magic-mcp",
                    "name": "Magic MCP",
                    "source": "https://github.com/example/magic-mcp",
                    "primary_resource_type": "MCP Server",
                    "resource_types": ["MCP Server"],
                    "primary_capability": "UI generation",
                    "best_for": ["MCP workflows"],
                    "match_reason": "Matched in name",
                    "tested": False,
                    "verdict": "Repo signals only.",
                },
            ],
        }
        with patch.object(search, "fetch_json", return_value=payload) as mock_fetch:
            with redirect_stdout(stdout):
                code = search.main(["search.py", "mcp", "--type", "MCP Server", "--primary-type"])
        self.assertEqual(code, 0)
        called_url = mock_fetch.call_args[0][0]
        self.assertIn("limit=10", called_url)
        self.assertIn("resource_type=MCP+Server", called_url)
        out = stdout.getvalue()
        self.assertIn("Magic MCP (id: magic-mcp)", out)
        self.assertNotIn("geo-optimizer", out)
        self.assertIn("Match Reason: Matched in name", out)
        self.assertIn("keyword-ranked", out)

    def test_primary_type_flag_requires_type(self) -> None:
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = search.main(["search.py", "mcp", "--primary-type"])
        self.assertEqual(code, 2)
        self.assertIn("--primary-type requires --type", stderr.getvalue())

    def test_search_type_filter_returns_results(self) -> None:
        stdout = io.StringIO()
        payload = {
            "ok": True,
            "total": 1,
            "skills": [
                {
                    "id": "qa-skills-sample",
                    "name": "QA Skills Sample",
                    "source": "https://github.com/example/qa-skills",
                    "primary_resource_type": "Agent Skill",
                    "resource_types": ["Agent Skill", "MCP Server"],
                    "primary_capability": "Testing workflows",
                    "best_for": ["Automated QA"],
                    "tested": False,
                    "verdict": "Repo signals only.",
                }
            ],
        }
        with patch.object(search, "fetch_json", return_value=payload) as mock_fetch:
            with redirect_stdout(stdout):
                code = search.main(["search.py", "testing", "--type", "Agent Skill"])
        self.assertEqual(code, 0)
        called_url = mock_fetch.call_args[0][0]
        self.assertIn("resource_type=Agent+Skill", called_url)
        self.assertIn("QA Skills Sample (id: qa-skills-sample)", stdout.getvalue())
        self.assertIn("Resource Type: Agent Skill (also: MCP Server)", stdout.getvalue())

    def test_search_handles_empty_query_argument(self) -> None:
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = search.main(["search.py", "   "])
        self.assertEqual(code, 2)
        self.assertIn("Usage:", stderr.getvalue())

    def test_search_handles_missing_or_invalid_cli_arguments(self) -> None:
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code_missing = search.main(["search.py"])
            code_bad_flag = search.main(["search.py", "testing", "--unknown-flag", "x"])
        self.assertEqual(code_missing, 2)
        self.assertEqual(code_bad_flag, 2)

    def test_search_handles_url_error(self) -> None:
        stderr = io.StringIO()
        with patch.object(search, "fetch_json", side_effect=urllib.error.URLError("DNS failure")):
            with redirect_stderr(stderr):
                code = search.main(["search.py", "testing"])
        self.assertEqual(code, 1)
        self.assertIn("Could not reach SkillAtlas API", stderr.getvalue())

    def test_search_handles_timeout_error(self) -> None:
        stderr = io.StringIO()
        with patch.object(search, "fetch_json", side_effect=TimeoutError("timed out")):
            with redirect_stderr(stderr):
                code = search.main(["search.py", "testing"])
        self.assertEqual(code, 1)
        self.assertIn("timed out", stderr.getvalue())

    def test_search_handles_bad_json(self) -> None:
        stderr = io.StringIO()
        with patch.object(search, "fetch_json", side_effect=json.JSONDecodeError("bad", "", 0)):
            with redirect_stderr(stderr):
                code = search.main(["search.py", "testing"])
        self.assertEqual(code, 1)
        self.assertIn("Invalid response", stderr.getvalue())

    def test_search_handles_non_object_response_value_error(self) -> None:
        stderr = io.StringIO()
        with patch.object(search, "fetch_json", side_effect=ValueError("expected JSON object")):
            with redirect_stderr(stderr):
                code = search.main(["search.py", "testing"])
        self.assertEqual(code, 1)
        self.assertIn("Invalid response", stderr.getvalue())

    def test_search_handles_unsuccessful_ok_false(self) -> None:
        stderr = io.StringIO()
        with patch.object(search, "fetch_json", return_value={"ok": False}):
            with redirect_stderr(stderr):
                code = search.main(["search.py", "testing"])
        self.assertEqual(code, 1)
        self.assertIn("unsuccessful response", stderr.getvalue())

    def test_search_handles_malformed_skill_fields(self) -> None:
        stdout = io.StringIO()
        payload = {
            "ok": True,
            "total": 1,
            "skills": [{"id": None, "name": None, "best_for": "not-a-list"}],
        }
        with patch.object(search, "fetch_json", return_value=payload):
            with redirect_stdout(stdout):
                code = search.main(["search.py", "testing", "--agent", "cursor"])
        self.assertEqual(code, 0)
        self.assertIn("Unknown (id: unknown)", stdout.getvalue())
        self.assertIn("Best For: Not specified", stdout.getvalue())


class TestDetailsScript(unittest.TestCase):
    """Tests for `scripts/details.py`."""

    def test_details_handles_missing_or_empty_arguments(self) -> None:
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code_missing = details.main(["details.py"])
            code_empty = details.main(["details.py", "   "])
            code_extra = details.main(["details.py", "id-one", "id-two"])
        self.assertEqual(code_missing, 2)
        self.assertEqual(code_empty, 2)
        self.assertEqual(code_extra, 2)
        self.assertIn("Usage:", stderr.getvalue())

    def test_details_handles_url_error(self) -> None:
        stderr = io.StringIO()
        with patch.object(details, "fetch_json", side_effect=urllib.error.URLError("connection refused")):
            with redirect_stderr(stderr):
                code = details.main(["details.py", "some-id"])
        self.assertEqual(code, 1)
        self.assertIn("Could not reach SkillAtlas API", stderr.getvalue())

    def test_details_handles_timeout_error(self) -> None:
        stderr = io.StringIO()
        with patch.object(details, "fetch_json", side_effect=TimeoutError("timed out")):
            with redirect_stderr(stderr):
                code = details.main(["details.py", "some-id"])
        self.assertEqual(code, 1)
        self.assertIn("timed out", stderr.getvalue())

    def test_details_handles_404(self) -> None:
        stderr = io.StringIO()
        err = urllib.error.HTTPError(
            url="https://example.com",
            code=404,
            msg="Not Found",
            hdrs=None,  # type: ignore[arg-type]
            fp=None,
        )
        try:
            with patch.object(details, "fetch_json", side_effect=err):
                with redirect_stderr(stderr):
                    code = details.main(["details.py", "missing-id"])
        finally:
            err.close()
        self.assertEqual(code, 1)
        self.assertIn("not found", stderr.getvalue().lower())

    def test_details_handles_bad_json(self) -> None:
        stderr = io.StringIO()
        with patch.object(details, "fetch_json", side_effect=json.JSONDecodeError("bad", "", 0)):
            with redirect_stderr(stderr):
                code = details.main(["details.py", "some-id"])
        self.assertEqual(code, 1)
        self.assertIn("Invalid response", stderr.getvalue())

    def test_details_handles_invalid_skill_payload(self) -> None:
        stderr = io.StringIO()
        with patch.object(details, "fetch_json", return_value={"ok": True, "skill": "not-a-dict"}):
            with redirect_stderr(stderr):
                code = details.main(["details.py", "some-id"])
        self.assertEqual(code, 1)
        self.assertIn("valid skill record", stderr.getvalue())

    def test_details_handles_malformed_fields_gracefully(self) -> None:
        stdout = io.StringIO()
        payload = {
            "ok": True,
            "skill": {
                "id": "sample",
                "name": "Sample Skill",
                "limitations": None,
                "agent_compatibility": ["invalid-entry"],
                "tested": None,
            },
        }
        with patch.object(details, "fetch_json", return_value=payload):
            with redirect_stdout(stdout):
                code = details.main(["details.py", "sample"])
        self.assertEqual(code, 0)
        self.assertIn("Name: Sample Skill (id: sample)", stdout.getvalue())
        self.assertIn("Limitations: Not specified", stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
