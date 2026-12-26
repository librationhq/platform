"""THE MATRIX: D6 and D7 run whole with a delay at each seam (issue #482,
slice W, part two of #893's split; pull request #975, round two of review).

A time-bound witness may fail honestly on a slow run; it may never name a
correct product broken. D6 and D7 judge by regime: each reads its beats'
starts and ends on the database's clock, with her first deadline and the
authority's expiry, and asserts only what a correct product could not have
done otherwise in that regime. This module drives that claim, cell by cell.

A cell is a witness (D6 or D7), a product (as it is, or broken in-process),
a seam, and a delay long enough to cross her callback's moment or,
separately, her first deadline (her moment + 60 s):
  before beat 1; inside beat 1 before and after its handoff organ; between
  beats 1 and 2; inside beat 2 before pass 1e, between pass 1e's re-read and
  its write, and after pass 1e; between beats 2 and 3 and between 3 and 4; in
  the deciding beat's fold; in the deciding beat's page lane (the handoff
  organ's pass 5).
The delay is injected here, in this harness: the product's own functions are
wrapped (`mock.patch`), never edited, and the database's clock, which D6 and
D7 hold still, is moved on by the delay (`db_util.step_clock`). Every decision
of theirs reads that clock, so nothing sleeps. A cell's verdict:
  - the product as it is: the witness passes, or fails saying it decided or
    proved nothing; it never names the product;
  - a broken product (D6: pass 1e moving her in the beat that discovered
    her; D7: pass 1e moving nothing): the witness names the product or says
    it decided nothing; it never passes.

The whole matrix builds one database per cell, 70 of them, so the suite runs
the two cells below, which hold the regime gate the round found missing
(beats that run past her first deadline). The whole matrix runs under an
explicit switch, one witness run per cell, on its own class's database:

    python -m packages.spine.tests.test_fold_seals_what_is_due_matrix --whole

D9 needs no matrix: its organ's clock is stepped back a day and her callback
is dated two days ahead, so no delay a run can take crosses either margin;
the whole run adds two D9 cells to show it. Every identity, campus and seat
is fictional (`example.edu`, `555-01xx`).
"""
import importlib
import sys
import time
import unittest
from unittest import mock

from packages.spine import worker
# imported by name, not only loaded by a string, so the road's fast checks
# see that this module reaches the database (through the witnesses' own
# `db_util`) and leave it to the suite
from packages.spine.tests import db_util
from packages.spine.tests import test_fold_seals_what_is_due as due

_D = "packages.spine.tests.test_fold_seals_what_is_due.FoldSealsWhatIsDue."
WITNESS = {
    "D6": _D + "test_D6_a_callback_ahead_by_less_than_one_beat_is_never_manual",
    "D7": _D + "test_D7_once_the_clock_passes_her_callback_seals_and_the_human_keeps_it",
    "D9": _D + "test_D9_a_beat_on_a_clock_stepped_back_behind_her_discovery_hands_her_over",
}
#: 0127's first deadline: her callback's moment + 60 s.
DEADLINE = 60
#: (seam, beat): the places a delay is put. `before_beat` with beat k is the
#: gap between beats k-1 and k; `fold` and `page_lane` act in the beat given.
SEAMS = [("before_beat", 1), ("before_organ", 1), ("after_organ", 1),
         ("before_beat", 2), ("before_pass_1e", 2), ("re_read_to_write", 2),
         ("after_pass_1e", 2), ("before_beat", 3), ("before_beat", 4),
         ("fold", None), ("page_lane", None)]
#: The beat whose fold and page lane a delay is put in: the beat that decides.
DECIDING = {"D6": 1, "D7": 2}
UNDECIDED = ("decided nothing", "proved nothing")


def _handoff():
    return importlib.import_module("packages.spine.triage.handoff")


def _lead(witness):
    return {"D6": due.D6_AHEAD, "D7": due.D7_AHEAD, "D9": due.D9_AHEAD}[witness]


def _past_first_deadline(conn):
    """Whether every episode of the witness's own campus is past its first
    deadline, on the clock the beat reads."""
    return conn.execute(
        "SELECT bool_and(clock_timestamp() > first_due_at) FROM spine.emergency_handoffs "
        "WHERE tenant_id = %s", (db_util.TENANT,)).fetchone()[0]


class _Delay:
    """One delay of `seconds` at one seam, once, by wrapping the product's
    own functions in this process."""

    def __init__(self, seam, beat, seconds):
        self.seam, self.beat, self.seconds = seam, beat, seconds
        self.state = {"beat": 0, "slept": False, "past_first_deadline": None}

    def _sleep(self, conn=None):
        """`conn`: the beat's own connection, given where it is idle, so a
        witness that has not stepped the clock itself (D9) reads it too."""
        if not self.state["slept"]:
            self.state["slept"] = True
            db_util.step_clock(self.seconds, *([conn] if conn is not None else []))
            if conn is not None:
                self.state["past_first_deadline"] = _past_first_deadline(conn)

    def patches(self):
        H, st = _handoff(), self.state
        real_beat, real_sweep = worker.beat, worker.sweep
        real_fold, real_nominate, real_manual = worker.fold_staging, H._nominate, H._manual

        def beat(*a, **k):
            st["beat"] += 1
            if self.seam == "before_beat" and st["beat"] == self.beat:
                self._sleep(a[0])
            return real_beat(*a, **k)

        def sweep(*a, **k):
            here = st["beat"] == self.beat
            if self.seam == "before_organ" and here:
                self._sleep()
            out = real_sweep(*a, **k)
            if self.seam == "after_organ" and here:
                self._sleep()
            return out

        def fold(*a, **k):
            if self.seam == "fold" and st["beat"] == self.beat:
                self._sleep()
            return real_fold(*a, **k)

        def nominate(conn, t, sql, params):
            # before pass 1e: at its nomination; after pass 1e: at the next
            # pass's nomination (pass 2a); the page lane: at pass 5's
            if st["beat"] == self.beat and (
                    (self.seam == "before_pass_1e" and sql == H._AHEAD)
                    or (self.seam == "after_pass_1e" and sql == H._MOVABLE)
                    or (self.seam == "page_lane" and sql == H._UNPAGED)):
                self._sleep()
            return real_nominate(conn, t, sql, params)

        def manual(cur, t, ep, reason, out):
            if self.seam == "re_read_to_write" and reason == "clock_uncertain":
                self._sleep()
            return real_manual(cur, t, ep, reason, out)
        return [mock.patch.object(worker, "beat", beat),
                mock.patch.object(worker, "sweep", sweep),
                mock.patch.object(worker, "fold_staging", fold),
                mock.patch.object(H, "_nominate", nominate),
                mock.patch.object(H, "_manual", manual)]


def _broken(witness):
    """The broken product for each witness, built in-process. D6: pass 1e
    moves her in the beat that discovered her (its "an earlier beat saw her"
    condition dropped at the nomination and the re-read). D7: pass 1e moves
    nothing."""
    H = _handoff()
    if witness == "D7":
        return [mock.patch.object(H, "_ahead", lambda *_a, **_k: None)]
    nominate = H._AHEAD.replace(" AND h.last_observed_at<%s",
                                " AND (h.last_observed_at<%s OR true)")
    assert nominate != H._AHEAD, "the pass's text this break edits moved"

    def early(conn, t, ep, began, out):
        with conn.transaction(), conn.cursor() as cur:
            H._pre(cur, t)
            H._rows(cur, t, ep)
            if cur.execute(
                    "SELECT 1 FROM spine.emergency_handoffs h WHERE "
                    "h.tenant_id=%s AND h.episode_id=%s AND h.phase IN "
                    "('waiting_proof','queued') AND "
                    "h.origin_basis='callback_stage' AND "
                    "h.origin_at>clock_timestamp()", (t, ep)).fetchone():
                H._manual(cur, t, ep, "clock_uncertain", out)
    return [mock.patch.object(H, "_AHEAD", nominate),
            mock.patch.object(H, "_ahead", early)]


def cell(witness, broken, seam, beat, seconds, state=None):
    """Run `witness` whole under one delay; returns (outcome, first line):
    outcome is "passed", "undecided" (it said it decided or proved
    nothing) or "named" (any other failure: it named the product). `state`,
    a dict, receives what the delay saw."""
    if beat is None:
        beat = DECIDING.get(witness, 1)
    delay = _Delay(seam, beat, seconds)
    patches = delay.patches()
    if broken:
        patches += _broken(witness)
    for p in patches:
        p.start()
    try:
        suite = unittest.defaultTestLoader.loadTestsFromName(WITNESS[witness])
        result = unittest.TestResult()
        suite.run(result)
    finally:
        for p in reversed(patches):
            p.stop()
    if state is not None:
        state.update(delay.state)
    caught = result.failures + result.errors
    if result.testsRun != 1:
        return "not run", f"ran {result.testsRun}"
    if not caught:
        return "passed", ""
    said = caught[0][1].split("AssertionError", 1)[-1].strip(" :\n")
    first = said.splitlines()[0] if said else ""
    if any(u in said for u in UNDECIDED):
        return "undecided", said[:300]
    return "named", first[:300]


def verdict(broken, outcome):
    """True when a cell's outcome is one a sound witness may give."""
    if broken:
        return outcome in ("named", "undecided")
    return outcome in ("passed", "undecided")


class TheMatrixInTheSuite(unittest.TestCase):
    """Two cells of the matrix, run in the suite: the product as it is, with
    beats run past her first deadline after the beat that decides. Round
    two of review found D6's and D7's checks of those beats ungated."""

    def _cell(self, witness, seam, beat, seconds):
        state = {}
        outcome, said = cell(witness, False, seam, beat, seconds, state)
        print(f"matrix {witness} as it is, {seam} {beat}, {seconds} s: "
              f"{outcome}: {said}", flush=True)
        self.assertTrue(verdict(False, outcome),
                        f"{witness} named a correct product broken on a run "
                        f"delayed {seconds} s at {seam} of beat {beat}: {said}")
        return outcome, state

    def test_M1_d6_with_its_beats_after_the_moment_run_past_her_first_deadline(self):  # noqa: E501
        """D6, the product as it is, delayed between beats 2 and 3 past her
        first deadline: beats 3 and 4 may rightly page the on-call or bring
        her ladder to a human. PROPERTY: D6 passes or says it proved
        nothing; it never names the product."""
        self._cell("D6", "before_beat", 3, _lead("D6") + DEADLINE + 1)

    def test_M2_d7_with_its_last_beat_run_past_her_first_deadline(self):
        """D7, the product as it is, delayed between beats 3 and 4 past her
        first deadline. PROPERTY: D7 passes; it never names the product. The
        clock is held, so the beats before the delay always decide."""
        outcome, state = self._cell("D7", "before_beat", 4, _lead("D7") + DEADLINE + 1)
        self.assertIs(state["past_first_deadline"], True,
                      f"beat 4 did not start past her first deadline: {state}")
        self.assertEqual(outcome, "passed")


def whole():
    """Every cell, one after another; prints one line per cell and a count."""
    cells = []
    for witness in ("D6", "D7"):
        lead = _lead(witness)
        for seam, beat in SEAMS:
            for seconds in (lead + 1, lead + DEADLINE + 1):
                cells.append((witness, False, seam, beat, seconds))
            cells.append((witness, True, seam, beat, lead + 1))
        cells.append((witness, True, "before_beat", 1, lead + DEADLINE + 1))
    cells += [("D9", False, "before_beat", 2, 21), ("D9", False, "before_beat", 1, 81)]
    wrong = 0
    for n, (witness, broken, seam, beat, seconds) in enumerate(cells, start=1):
        started = time.monotonic()
        outcome, said = cell(witness, broken, seam, beat, seconds)
        ok = verdict(broken, outcome)
        wrong += not ok
        print(f"CELL {n}/{len(cells)} {witness} "
              f"{'broken' if broken else 'as-is'} {seam} "
              f"{beat if beat is not None else DECIDING.get(witness, 1)} "
              f"{seconds}s -> {outcome} {'ok' if ok else 'WRONG'} "
              f"({time.monotonic() - started:.0f}s): {said}", flush=True)
    print(f"MATRIX {len(cells)} cells, {wrong} wrong", flush=True)
    return wrong


if __name__ == "__main__":
    if "--whole" in sys.argv:
        sys.exit(1 if whole() else 0)
    unittest.main()
