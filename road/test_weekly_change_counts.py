#!/usr/bin/env python3
"""Drive the weekly report's line and file change counts on fictional GitHub responses and saved readings."""
import contextlib
import csv
import io
import json
import os
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import weekly  # noqa: E402

SHA = "ab01cd23ef45ab67cd89ef01ab23cd45ef67ab89"


def put(folder, rel, text):
    path = os.path.join(folder, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return path


class WeeklyChangeCounts(unittest.TestCase):
    """Drive the weekly report on fictional GitHub responses and saved readings."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = self._tmp.name
        self.addCleanup(self._tmp.cleanup)

    def files(self, statuses, cursor=None):
        return {"nodes": [{"changeType": status} for status in statuses],
                "pageInfo": {"hasNextPage": cursor is not None, "endCursor": cursor}}

    def pr(self, number, additions, deletions, statuses, *, cursor=None, changed_files=None):
        return {"number": number, "title": f"Change {number}", "bodyText": "",
                "createdAt": "2026-01-05T00:00:00Z", "mergedAt": "2026-01-06T00:00:00Z",
                "updatedAt": "2026-01-06T00:00:00Z", "headRefName": f"change-{number}",
                "headRefOid": f"{number:040x}", "mergeCommit": None,
                "commits": {"totalCount": 0, "nodes": []}, "reviews": {"nodes": []},
                "additions": additions, "deletions": deletions,
                "changedFiles": len(statuses) if changed_files is None else changed_files,
                "files": self.files(statuses, cursor)}

    def github(self, prs, *, next_prs=None, next_files=None, runs=()):
        def read(args, what):
            if args[0].startswith("repos/example/work/actions/runs?"):
                return {"total_count": len(runs), "workflow_runs": list(runs)}
            if args[0].startswith("repos/example/work/commits?sha=main&until="):
                return []
            if what == "daily functional schedule on default main":
                return {"data": {"repository": {"defaultBranchRef": {"name": "main", "target": {
                    "oid": SHA, "history": {"nodes": [], "pageInfo": {"hasNextPage": False}}}}, "object": None}}}
            self.assertEqual(args[:2], ["graphql", "-f"])
            query = args[2]
            if "pullRequests(first:50" in query:
                for field in ("additions", "deletions", "changedFiles", "files(first:100)", "changeType"):
                    self.assertIn(field, query)
                nodes = next_prs if 'after:"pr-page"' in query else prs
                cursor = "pr-page" if next_prs is not None and nodes is prs else None
                data = {"pullRequests": {"nodes": nodes, "pageInfo": {
                    "hasNextPage": cursor is not None, "endCursor": cursor}}}
            elif 'pullRequest(number:1)' in query and 'after:"file-page"' in query:
                data = {"pullRequest": {"files": next_files}}
            elif "fragment C on Commit" in query:
                data = {}
            else:
                self.fail(f"unexpected GitHub request: {what}")
            return {"data": {"repository": data}}

        return read

    def report(self, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.assertEqual(weekly.main(["--end", "2026-01-12", "--out", self.dir, *args]), 0)
        with open(os.path.join(self.dir, "weekly-2026-01-05.tsv"), encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh, delimiter="\t"))
        return output.getvalue(), rows

    def test_change_counts_for_two_prs_across_pr_and_file_pages(self):
        first_file_page = ["ADDED", "DELETED", "RENAMED", "COPIED"] + ["MODIFIED"] * 96
        prs = [self.pr(1, 107, 52, first_file_page, cursor="file-page", changed_files=102)]
        next_prs = [self.pr(2, 9, 1, ["DELETED", "DELETED", "MODIFIED"])]
        next_files = self.files(["ADDED", "DELETED"])
        capture = os.path.join(self.dir, "reading.json")
        with patch.multiple(weekly, REPO="example/work", gh=self.github(
                prs, next_prs=next_prs, next_files=next_files)):
            page, rows = self.report("--data", capture)
        with patch.object(weekly, "gh", side_effect=AssertionError("replay made a GitHub call")):
            self.assertEqual(self.report("--from", capture), (page, rows))

        fields = ("number", "lines_added", "lines_removed", "files_added", "files_removed")
        self.assertEqual([tuple(row.get(field) for field in fields) for row in rows],
                         [("1", "107", "52", "2", "2"), ("2", "9", "1", "0", "2")])
        self.assertRegex(page, r"(?m)^lines added / removed +116 / 53$")
        self.assertRegex(page, r"(?m)^files added / removed +2 / 4$")
        landing = next(line.split() for line in page.splitlines() if line.startswith("  #2 "))
        self.assertEqual(landing, ["#2", "24.0", "0", "0", "0", "9", "1", "0", "2", "-"])
        self.assertEqual(page.count("(limit "), 6)

    def test_full_table_keeps_thirteenth_landing_and_page_points_to_it(self):
        prs = [self.pr(n, n, 0, ["ADDED"]) for n in range(1, 14)]
        with patch.multiple(weekly, REPO="example/work", gh=self.github(prs)):
            page, rows = self.report()
        self.assertRegex(page, r"(?m)^lines added / removed +91 / 0$")
        self.assertRegex(page, r"(?m)^files added / removed +13 / 0$")
        self.assertNotRegex(page, r"(?m)^  #13\s")
        self.assertIn("--out DIR writes all 13 landings to weekly-2026-01-05.tsv", page)
        self.assertLess(len(page.rstrip().splitlines()), 60)
        self.assertEqual([(row["number"], row.get("lines_added")) for row in rows],
                         [(str(n), str(n)) for n in range(1, 14)])

    def test_a_busy_week_stays_within_the_page_budget(self):
        prs = [self.pr(n, n, n, ["MODIFIED"]) for n in range(1, 14)]
        runs = [{"id": n, "name": f"fictional-{n}", "event": "pull_request",
                 "head_branch": "change-1", "head_sha": SHA, "conclusion": "success",
                 "created_at": "2026-01-05T00:00:00Z", "updated_at": "2026-01-05T00:05:00Z"}
                for n in range(7)]
        with patch.multiple(weekly, REPO="example/work", gh=self.github(prs, runs=runs)):
            data = weekly.fetch(weekly.T("2026-01-05T00:00:00Z"), weekly.T("2026-01-12T00:00:00Z"))
        data["read_at"] = "2026-01-12T10:00:00Z"
        capture = put(self.dir, "reading.json", json.dumps(data))
        with contextlib.redirect_stdout(io.StringIO()) as output:
            code = weekly.main(["--end", "2026-01-12", "--functional-since", "2026-01-05", "--from", capture])
        page = output.getvalue()
        self.assertEqual(code, 1)
        self.assertIn("and 1 more workflow", page)
        self.assertIn("functional checks overdue", page)
        self.assertIn("2026-01-05 missing", page)
        self.assertRegex(page, r"(?m)^lines added / removed +91 / 91$")
        self.assertLess(len(page.rstrip().splitlines()), 60)

    def test_incomplete_file_inventory_is_a_read_error(self):
        conditions = [
            (self.pr(1, 20, 5, ["ADDED"], changed_files=2), None),
            (self.pr(1, 20, 5, ["ADDED"], cursor="file-page", changed_files=2),
             self.files(["DELETED"], "file-page")),
        ]
        for pr, next_files in conditions:
            with self.subTest(next_files=next_files), patch.multiple(
                    weekly, REPO="example/work", gh=self.github([pr], next_files=next_files)):
                out, err = io.StringIO(), io.StringIO()
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                    code = weekly.main(["--end", "2026-01-12"])
                self.assertEqual(code, 2)
                self.assertIn("complete file list for pull request #1", err.getvalue())
                self.assertEqual(out.getvalue(), "")

    def test_saved_reading_without_change_counts_still_reports_with_unknown_totals(self):
        capture = os.path.join(self.dir, "reading.json")
        prs = [self.pr(1, 0, 0, [])]
        with patch.multiple(weekly, REPO="example/work", gh=self.github(prs)):
            data = weekly.fetch(weekly.T("2026-01-05T00:00:00Z"), weekly.T("2026-01-12T00:00:00Z"))
        for field in ("lines_added", "lines_removed", "files_added", "files_removed"):
            data["prs"][0].pop(field, None)
        put(self.dir, "reading.json", json.dumps(data))
        with patch.object(weekly, "gh", side_effect=AssertionError("saved readings make no call")):
            page, _ = self.report("--from", capture)
        self.assertRegex(page, r"(?m)^lines added / removed +n/a / n/a$")
        self.assertRegex(page, r"(?m)^files added / removed +n/a / n/a$")


if __name__ == "__main__":
    unittest.main()
