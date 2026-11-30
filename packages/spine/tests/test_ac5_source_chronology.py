"""Enumerate small source histories independently of the transcript solver."""
import itertools
import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tools import ac5_qualification as grader


class SourceChronology(unittest.TestCase):
    def test_public_cli_distinguishes_an_assigned_event_from_an_unrelated_outage(self):
        from packages.spine.tests import test_ac5_collector as routes
        from tools import ac5_collector as collector

        site = routes.CollectorRoutes()
        try:
            site.setUp()
            runs = [collector.collect_run(site.client, f"fictional-chronology-{i}", site.drive, poll_seconds=.001)
                    for i in range(3)]
        finally:
            site.doCleanups()
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "fictional.json"
            collector.write_transcript(path, runs)
            source = json.loads(path.read_text())
            row = source["runs"][0]["observations"][0]
            row["assigned_evidence"] = ["outage", "fictional-separate-assigned-u1"]
            path.write_text(json.dumps(source))
            def cli():
                result = subprocess.run([sys.executable, grader.__file__, "--observations", str(path),
                                         "--source-chronology", row["fixture_key"]], capture_output=True, text=True)
                return result, json.loads(result.stdout)
            result, report = cli()
            self.assertEqual(result.returncode, 0, report["failures"][:1])
            self.assertEqual(report["queue_order"], "unevaluated")
            self.assertEqual(report["approved_host_performance"], "unevaluated")
            landing = next(p for p in report["source_chronology"][0]["pages"]
                           if p["fixture"] == row["fixture_key"] and p["phase"] == "landing")
            self.assertEqual(landing["maximum"], "outage")
            self.assertFalse(landing["assigned_proven"])
            row["assigned_evidence"] = None
            path.write_text(json.dumps(source))
            result, report = cli()
            self.assertNotEqual(result.returncode, 0)
            self.assertTrue(any("missing assigned committed outage" in f for f in report["failures"]))

    def test_matches_enumerated_monotone_histories_for_two_public_gets(self):
        from tools import ac5_chronology as chronology

        facts = (("pending", None), ("outage", "fictional-a"), ("outage", "fictional-b"),
                 ("native_refusal", "fictional-refusal"))
        levels = (0, 1, 1, 2)
        # Enumerate complete winners at before/GET/after twice. The effective source
        # only strengthens; a displaced immutable winner cannot return.
        histories = []
        for states in itertools.product(range(4), repeat=6):
            winners = [key for key, _ in itertools.groupby(states)]
            severity = [levels[key] for key in winners]
            if len(winners) == len(set(winners)) and severity == sorted(severity):
                histories.append(states)
        for reads in itertools.product((None, 0, 1, 2, 3), repeat=4):
            matching = [h for h in histories if all(v is None or h[p] == v
                                                    for v, p in zip(reads, (0, 2, 3, 5)))]
            brackets = [(i, *(facts[v] if v is not None else None for v in reads[i*2:i*2+2]))
                        for i in range(2)]
            pages, issues = chronology.receipt_bounds(brackets, facts[3], completed_after=2)
            with self.subTest(reads=reads):
                self.assertEqual(bool(issues), not matching)
                if matching:
                    for i, position in enumerate((1, 4)):
                        expected = {levels[h[position]] for h in matching}
                        self.assertEqual(set(range(pages[i].minimum, pages[i].maximum + 1)), expected)
                        self.assertEqual(pages[i].assigned_proven, 3 in reads[:i*2+1])

    def test_an_immutable_source_identity_cannot_return_after_being_displaced(self):
        from tools import ac5_chronology as chronology

        a, b = ("outage", "fictional-a"), ("outage", "fictional-b")
        _, problems = chronology.receipt_bounds([(0, a, b), (1, None, a)], b, completed_after=2)
        self.assertTrue(any("independent source records disagree" in f for f in problems))
