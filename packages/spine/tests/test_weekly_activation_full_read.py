"""One fictional main landing, in both of the weekly command's GitHub reads."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from road import weekly


class ActivationFullRead(unittest.TestCase):
    def test_whole_second_landing_read_in_both_github_queries(self):
        self.check_landing("2026-01-06T03:37:01Z")

    def test_fractional_landing_read_in_both_github_queries(self):
        self.check_landing("2026-01-06T03:37:00.125Z")

    def test_saved_landing_with_equivalent_zero_fraction(self):
        self.check_landing("2026-01-06T03:37:01Z", replay_merged="2026-01-06T03:37:01.000Z")

    def check_landing(self, merged, *, replay_merged=None):
        head = "a" * 40
        merge = "b" * 40
        end = {"hasNextPage": False, "endCursor": None}
        pr = {
            "number": 42, "title": "Fictional schedule", "bodyText": "",
            "createdAt": "2026-01-05T12:00:00Z", "mergedAt": merged,
            "updatedAt": "2026-01-06T03:38:00Z", "headRefName": "fixture/schedule",
            "headRefOid": head, "mergeCommit": {"oid": merge},
            "commits": {"totalCount": 0, "nodes": []}, "reviews": {"nodes": []},
            "additions": 0, "deletions": 0, "changedFiles": 0,
            "files": {"nodes": [], "pageInfo": end},
        }

        def read(args, _description):
            if args[0] == "graphql":
                query = args[-1]
                if "pullRequests(first:50" in query:
                    result = {"pullRequests": {"nodes": [pr], "pageInfo": end}}
                elif "defaultBranchRef" in query:
                    result = {
                        "defaultBranchRef": {"name": "main", "target": {
                            "oid": merge,
                            "history": {"nodes": [{
                                "oid": merge, "associatedPullRequests": {"nodes": [{
                                    "number": 42, "baseRefName": "main", "mergedAt": merged,
                                    "mergeCommit": {"oid": merge},
                                }], "pageInfo": end},
                            }], "pageInfo": end},
                        }},
                        "object": {"__typename": "Blob", "oid": "c" * 40},
                    }
                elif "fragment C on Commit" in query:
                    result = {}
                else:
                    self.fail("unexpected GraphQL read")
                return {"data": {"repository": result}}
            if "/actions/runs?" in args[0]:
                return {"total_count": 0, "workflow_runs": []}
            if "/commits?sha=main" in args[0]:
                return []
            if args[0].endswith("/actions/workflows/daily-functional.yml"):
                return {"id": 7, "path": weekly.FUNCTIONAL_WORKFLOW, "state": "active",
                        "created_at": "2026-01-06T09:07:00.000+05:30"}
            self.fail("unexpected REST read")

        with tempfile.TemporaryDirectory() as folder:
            saved = Path(folder, "reading.json")
            args = ["--days", "2", "--end", "2026-01-08"]
            output, errors = io.StringIO(), io.StringIO()
            with (patch.object(weekly, "gh", side_effect=read),
                  contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors)):
                status = weekly.main([*args, "--data", str(saved)])
            self.assertEqual(status, 0, errors.getvalue())
            self.assertIn("0 scheduled", output.getvalue())
            self.assertEqual(json.loads(saved.read_text())["functional_activation"]["active_from"], merged)
            if replay_merged is not None:
                capture = json.loads(saved.read_text())
                capture["prs"][0]["merged"] = replay_merged
                capture["functional_activation"]["landing_merged_at"] = replay_merged
                saved.write_text(json.dumps(capture))
            with (patch.object(weekly, "gh", side_effect=AssertionError("offline")),
                  contextlib.redirect_stdout(io.StringIO()) as replay):
                self.assertEqual(weekly.main([*args, "--from", str(saved)]), status)
            self.assertEqual(replay.getvalue(), output.getvalue())
