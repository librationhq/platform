"""Attack on #1405, round one: what `tools/ac5_chronology.py` may say about an earlier receipt on a later page.

A queue GET shows an earlier campaign receipt beside the one being measured. The tool bounds that earlier
receipt's source condition at the GET from the private reads around it. A bracket (one read before the GET,
one after) can bound it. One read cannot: it was taken either before the GET or after it, and in each case
the other side is unknown. Today a single read is copied into both sides of the bracket, so the tool prints a
determined bound that its own transcript does not establish.
"""
from __future__ import annotations

from dataclasses import asdict, replace
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from tools import ac5_chronology as chronology, ac5_qualification as qualification

_LATER_REFUSAL = ("native_refusal", "fictional-attack-1405-later-refusal")


def _run_of_two(run_id: str = "fictional-attack-1405"):
    """Two serial outage receipts. The second one's landing and post-pass pages also show the first."""
    plan = [fixture for fixture in qualification.fixtures() if fixture.group == "first_failure"][:2]
    planned = {fixture.key: fixture for fixture in plan}
    rows = []
    for index, fixture in enumerate(plan):
        start = 10_000 + index * 100
        receipt = f"{run_id}-receipt-{index}"
        outage = ("outage", f"{run_id}-outage-{index}")
        rows.append(chronology.ChronologyObservation(
            fixture_key=fixture.key,
            intake_id=receipt,
            arrival_ns=start,
            visible_ns=start + 20,
            finished_ns=start + 40,
            polling_pages=(chronology.PollPage(start + 10, (), (("pending", None), ("pending", None)), {}),),
            observed_queue=(receipt,),
            landing_evidence=(("pending", None), outage),
            prior_sources={},
            assigned_evidence=outage,
            final_evidence=outage,
            after_pass=((receipt, 3),),
            after_ns=start + 30,
            after_evidence=(outage, outage),
            after_prior_sources={},
        ))
    return chronology.ChronologyRun(run_id, tuple(rows)), planned


def _earlier_on_later_pages(run, landing_read, after_read):
    earlier, later = run.observations
    later = replace(
        later,
        observed_queue=(earlier.intake_id, later.intake_id),
        prior_sources={earlier.intake_id: landing_read},
        after_pass=((earlier.intake_id, 1), (later.intake_id, 3)),
        after_prior_sources={earlier.intake_id: after_read} if after_read is not None else {},
    )
    if after_read is None:
        later = replace(later, after_pass=((later.intake_id, 3),))
    return replace(run, observations=(earlier, later))


def _cli(run, selection):
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "fictional-transcript.json"
        path.write_text(json.dumps({"runs": [asdict(run)]}), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, chronology.__file__, "--observations", str(path), "--source-chronology", selection],
            capture_output=True, text=True,
        )
    return result.returncode, json.loads(result.stdout) if result.stdout.strip() else None


def _earlier_bound_on_later_landing(report, run):
    earlier, later = run.observations
    pages = report["source_chronology"][0]["pages"]
    (page,) = [p for p in pages if p["fixture"] == later.fixture_key and p["phase"] == "landing"]
    return chronology.CONDITIONS.index(page["minimum"]), chronology.CONDITIONS.index(page["maximum"])


class OneReadCannotBracketAGet(unittest.TestCase):
    OUTAGE = chronology.CONDITIONS.index("outage")
    REFUSAL = chronology.CONDITIONS.index("native_refusal")

    def _assert_not_determined(self, run):
        """Refused, or a bound that keeps both conditions the transcript leaves possible."""
        earlier = run.observations[0]
        code, report = _cli(run, earlier.fixture_key)
        if code != 0:
            return
        low, high = _earlier_bound_on_later_landing(report, run)
        self.assertLessEqual(low, self.OUTAGE, (code, report["failures"], low, high))
        self.assertGreaterEqual(high, self.REFUSAL, (code, report["failures"], low, high))

    def test_control_a_bracket_across_the_change_is_accepted_and_left_open(self):
        base, _ = _run_of_two()
        outage = base.observations[0].assigned_evidence
        run = _earlier_on_later_pages(base, (outage, _LATER_REFUSAL), None)
        code, report = _cli(run, run.observations[0].fixture_key)
        self.assertEqual((code, report["failures"]), (0, []))
        self.assertEqual(_earlier_bound_on_later_landing(report, run), (self.OUTAGE, self.REFUSAL))

    def test_one_read_of_the_earlier_outage_does_not_rule_out_the_refusal_read_later(self):
        # The earlier receipt completed as an outage. At the later landing GET there is one read: the outage.
        # The next read, before the post-pass GET, is a native refusal. If the one read preceded the GET,
        # the refusal may already have held at the GET. Today: exit 0, determined [outage, outage].
        base, _ = _run_of_two()
        outage = base.observations[0].assigned_evidence
        self._assert_not_determined(_earlier_on_later_pages(base, outage, (_LATER_REFUSAL, _LATER_REFUSAL)))

    def test_one_read_of_a_refusal_does_not_prove_the_refusal_held_at_the_get(self):
        # The earlier receipt completed as an outage. At the later landing GET there is one read: a refusal.
        # If that read followed the GET, the GET may still have seen the outage.
        # Today: exit 0, determined [native_refusal, native_refusal].
        base, _ = _run_of_two()
        self._assert_not_determined(_earlier_on_later_pages(base, _LATER_REFUSAL, None))


class CampaignInputs(unittest.TestCase):
    @unittest.expectedFailure
    def test_a_one_shot_iterator_of_runs_is_resolved_not_skipped(self):
        """EXPECTED_FAILURE: #1442, a caller passes resolve_campaign a one-shot iterator of runs (the library wiring Split 3/4 names); today only main() calls it, with a non-empty tuple
        EXPECTED_FAILURE_PATH: tools/ac5_chronology.py
        EXPECTED_FAILURE_PATH: tools/ac5_qualification.py
        EXPECTED_FAILURE_PATH: tools/ac5_collector.py
        """
        run, planned = _run_of_two()
        broken = replace(run, observations=(replace(run.observations[0], fixture_key="fictional-unplanned"),
                                            run.observations[1]))
        self.assertTrue(chronology.resolve_campaign((broken,), planned)[1])
        # The same invalid run, handed over once as an iterator: today ([], []), so nothing is resolved.
        self.assertTrue(chronology.resolve_campaign(iter((broken,)), planned)[1])


if __name__ == "__main__":
    unittest.main()
