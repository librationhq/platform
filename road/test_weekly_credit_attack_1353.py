"""The attack of #1353 (the 80% included compute credit alert on the weekly page), verdict 1 of 3.
    python3 road/test_weekly_credit_attack_1353.py

FINDING 1. A run of `weekly.py --compute-credit FILE` with no `--end` picks the page's end from the clock when it
starts, and `compute_credit_tripwire` decides "latest week" from the clock when the GitHub reading ends
(`read_at`). When the reading ends after Monday 00:00 UTC and the run started before it, the two disagree: the page
is judged as an earlier week, its cutoff falls a week before the owner's reading, and a fresh, valid reading at 95%
prints "unknown" and the run exits 0. The same run read a minute earlier fires and exits 1.

The clock and the GitHub reading are injected; no call is made. Every reading is fictional (example-billing)."""
import contextlib, datetime, io, json, os, sys, tempfile, types, unittest
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import weekly  # noqa: E402

UTC = datetime.timezone.utc


def clock_at(instant):
    """A stand-in for the `datetime` module that weekly.py reads, whose clock says `instant`."""
    class Fixed(datetime.datetime):
        @classmethod
        def now(cls, tz=None):
            return instant if tz is None else instant.astimezone(tz)
    module = types.ModuleType("datetime")
    module.__dict__.update(datetime.__dict__)
    module.datetime = Fixed
    return module


class DefaultRunAcrossMondayMidnight(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        # The owner's reading, taken before the run as the page's help asks: 95% of the month's included credit.
        self.credit = os.path.join(folder.name, "credit.json")
        with open(self.credit, "w", encoding="utf-8") as fh:
            json.dump({"kind": "github-included-compute-credit-usd", "billing_account": "example-billing",
                       "billing_month": "2026-06", "as_of": "2026-06-07T23:50:00Z",
                       "used_usd": "95.00", "included_usd": "100.00"}, fh)

    def run_default(self, started, read_at):
        """`weekly.py --compute-credit FILE` with no --end, started at `started`; GitHub's reading ends at `read_at`.
        The daily functional schedule starts after these pages, so the credit alert is the only tripwire that can fire."""
        reading = {"repo": "example/work", "read_at": read_at, "runs_from": "2026-05-18", "runs_through": "2026-06-08",
                   "calls": 0, "prs": [], "runs": [], "commits": {}}
        with (patch.object(weekly, "datetime", clock_at(started)),
              patch.object(weekly, "fetch", return_value=dict(reading)),
              patch.object(weekly, "fetch_expected_failure_counts", return_value={}),
              patch.object(weekly, "gh", side_effect=AssertionError("no call to GitHub in this test")),
              contextlib.redirect_stdout(io.StringIO()) as page):
            code = weekly.main(["--functional-since", "2026-07-01", "--compute-credit", self.credit])
        lines = [line for line in page.getvalue().splitlines() if "monthly included compute credit" in line]
        return code, lines

    def test_a_fresh_reading_over_80_percent_fires_however_the_reading_meets_midnight(self):
        started = datetime.datetime(2026, 6, 7, 23, 58, tzinfo=UTC)          # Sunday, two minutes before Monday
        for label, read_at in (("reading ends before Monday 00:00 UTC", "2026-06-07T23:59:30.250000Z"),
                               ("reading ends after Monday 00:00 UTC", "2026-06-08T00:00:30.250000Z")):
            with self.subTest(label):
                code, lines = self.run_default(started, read_at)
                self.assertEqual(len(lines), 1, lines)
                self.assertTrue(lines[0].endswith("FIRED"), lines[0])
                self.assertIn("$95.00 of $100.00 used", lines[0])
                self.assertEqual(code, 1, lines[0])


if __name__ == "__main__":
    unittest.main()
