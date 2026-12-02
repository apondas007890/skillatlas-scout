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


class TestSearchScript(unittest.TestCase):
    """Tests for `scripts/search.py` and `_client.build_search_url`."""

    def test_build_search_url_includes_filters(self) -> None:
        url = _client.build_search_url(
            "testing",
            limit=3,
            agent="cursor",
            resource_type="MCP Server",
        )
        self.assertIn("q=testing", url)
        self.assertIn("limit=3", url)
        self.assertIn("agent=cursor", url)
        self.assertIn("resource_type=MCP+Server", url)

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
        self.assertIn("Resource Type: Agent Skill", stdout.getvalue())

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
