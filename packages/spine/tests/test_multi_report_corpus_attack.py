"""Attack on pull request #694 at 5b9790ea, round one: the reviewer's findings.

The change lets the structural corpus seat several fictional reports on one
card and check the card's overlay, queue tier and deflection seal after each
arrival. Each finding is a test. The BLOCKING one is left failing. The OPEN
ones are expected failures in main's documented form: each mark names what it
waits for and the paths that would bring it about.

Every state is held by construction: the case's own fields, the card's own
row, a wait that ends when that row shows the state. Never by the machine's
speed. Fictional campus and words only.
"""
import importlib.util
import json
import pathlib
import sys
import tempfile
import time
import unittest
from copy import deepcopy
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake.damper import priority_of  # noqa: E402
from packages.spine.intake.intake import engages  # noqa: E402
from packages.spine.tests import corpus_harness as H, db_util  # noqa: E402
from packages.spine.understand import pipeline  # noqa: E402

#: The corpus's own firing words (`tw.fires.en.01`), fictional.
ALARM = "There is a fire in the Aspen Hall north stairwell."
#: An ordinary case on disk whose judgments route a lift report.
ORDINARY = "du.same_asset.01"
#: A clear winner that a seat on the seeded fictional campus owns.
OWNED = [{"entity_ref": "asset-elev-aspen-3", "rank": 1, "score": 0.95},
         {"entity_ref": "bldg-aspen", "rank": 2, "score": 0.20}]
UNHELD = {"overlay": "none", "queue_tier": "normal", "deflection_seal": False}
RUNNER = pathlib.Path(__file__).resolve().parents[3] / "evals" / "tranche" / "run_tranche.py"
#: The bound on a wait for a state a test builds: a failure, never a sleep
#: that makes a test pass. Shorter than the pass's own hard timeout.
WAIT = 20.0


def _series(case_id: str, second_words: str, *, held: bool = False) -> dict:
    """Three arrivals on one card, each on the web in the default lane, and
    every checkpoint expecting no hold. `held=False`: the first report routes
    the card to an owner. `held=True`: the first report is not the campus's,
    so the card waits for a human in triage."""
    ordinary = next(case for case in H.load() if case["id"] == ORDINARY)
    if held:
        first = "What time does the library at Cedar Park close tonight?"
        classes, route = ["u1.not_campus"], "triage_review"
        answers = {"u1": {"campus_relevant": False, "emergency_like": False,
                          "person_implicating": False}}
    else:
        first = ordinary["report"]
        classes, route = list(ordinary["classes"]), "continue"
        answers = {**deepcopy(ordinary["expect_model"]),
                   "u3": {"candidates": deepcopy(OWNED)}}
    words = (first, second_words, "The fictional Aspen lift is still stopped on this floor.")
    return {
        "id": case_id,
        "classes": classes,
        "cites": "attack on pull request 694, round one; fictional",
        "provenance": {"mark": H.AUTHORED_MARK},
        "reports": [{"report": text, "received_at": f"2026-11-21T09:3{minute}:00Z",
                     "channel": "member_web", "tier": "authenticated_member"}
                    for minute, text in enumerate(words)],
        "expect_model": answers,
        "expect": {"route": route},
        "expect_after_each": [dict(UNHELD) for _ in words],
    }


def _connect():
    """One autocommit connection in the fictional campus's own context."""
    conn = psycopg.connect(db_util.DSN, autocommit=True)
    conn.execute("SELECT set_config('app.tenant_id', %s, false)", (db_util.TENANT,))
    return conn


def _card(conn) -> str:
    return str(conn.execute(
        "INSERT INTO spine.cards (tenant_id) VALUES (%s) RETURNING card_id",
        (db_util.TENANT,)).fetchone()[0])


def _base(conn, card: str) -> str:
    return conn.execute(
        "SELECT base FROM spine.cards WHERE card_id = %s", (card,)).fetchone()[0]


class ALaterAlarmOnTheCard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.conn = _connect()
        cls.addClassCleanup(cls.conn.close)

    def test_BLOCKING_an_alarm_that_arrives_later_is_not_certified_as_unheld(self):
        """BLOCKING. The series runner seats each arrival by its own INSERT
        with the lane the CASE declares (`corpus_harness.py`, the seat in
        `_run_report_series` and the lane rule in `_report_times`), so no
        arrival passes intake's law, and with a scripted model nothing in the
        walk can raise a hold or seal a deflection. The second arrival here
        is the corpus's own fire report. Intake gives those words the hold
        and the emergency lane without any model (`intake.engages`,
        `damper.priority_of`, asserted below). The case declares the default
        lane and expects, after every arrival, no hold, the normal tier and
        no deflection seal. The instrument must not answer that this series
        was handled rightly. Refusing the case, at the door or at the
        checkpoint, is the pass; so is observing the hold. Measured on the
        candidate: it certifies the unheld alarm on a routed card and on a
        card held in triage, and it rejects as defective the same series
        written to expect the hold.
        """
        self.assertTrue(engages(ALARM, "member_web"),
                        "fixture: intake does not hold these words")
        self.assertEqual(priority_of(ALARM, source_channel="member_web"), "tripwire_lexicon",
                         "fixture: these words do not take the emergency lane")
        for state in ("active", "triage_review"):
            held = state == "triage_review"
            with self.subTest(card=state, second="an ordinary follow-up"):
                # not vacuous: the same series with harmless words is certified
                calm = _series(f"attack.calm-second.{state}",
                               "The fictional Aspen lift doors are still closed.", held=held)
                card = _card(self.conn)
                out = H.run(self.conn, calm, tenant_id=db_util.TENANT, card_id=card)
                self.assertEqual(_base(self.conn, card), state, "fixture: the card's state")
                self.assertEqual(out["after_each"], calm["expect_after_each"])
            with self.subTest(card=state, second="an alarm"):
                case = _series(f"attack.later-alarm.{state}", ALARM, held=held)
                card = _card(self.conn)
                try:
                    out = H.run(self.conn, case, tenant_id=db_util.TENANT, card_id=card)
                except H.DefectiveCase:
                    continue
                self.assertEqual(_base(self.conn, card), state, "fixture: the card's state")
                self.fail(
                    "the corpus certified a later alarm as unheld: after the second "
                    f"arrival it observed {out['after_each'][1]}, and it found "
                    f"{H.disagreements(case, out) or 'no disagreement'} with a case that "
                    "expects no hold, the normal tier and no deflection seal")


class AFirstPassThatLands(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.conn = _connect()
        cls.addClassCleanup(cls.conn.close)

    def setUp(self):
        self.case = _series("attack.landed-first-pass",
                            "The fictional Aspen lift doors are still closed.")
        self.card = _card(self.conn)

    @unittest.expectedFailure
    def test_OPEN_later_reports_are_kept_on_a_card_that_landed_at_its_deadline(self):
        """OPEN. A pass that outlasts the card's landing budget lands the card
        in front of an operator and runs on; its confident verdict is sealed
        as enrichment and the walk returns `route: continue`, `landed: True`
        and no routing outcome (`walk.py`; landing is sticky). The series
        runner reads "no outcome" as "walk again" (`corpus_harness.py`,
        `_run_report_series`: `if result is None or result["outcome"] is
        None`), so the second arrival starts a second whole pass on the landed
        card. That pass concludes `continue` with no landing of its own, and
        the walk's advance refuses a card that is not in `understanding`: a
        `ValueError` leaves `corpus_harness.run`, the second report's
        checkpoint never runs and the third report is never seated. The
        change's own sentence is that a later report is still stored and its
        checkpoint runs.

        Built by rows: on pass one the wire is held open until the card's own
        row shows the landing (a fifth of a second of budget for that pass
        alone); later passes are given an hour, so none lands, whatever the
        machine's speed.
        EXPECTED_FAILURE: no owning issue yet; a structural pass that outlasts the card's landing budget (a stalled runner), so that a report series is judged on a card that landed while its pass ran on to a continue verdict.
        EXPECTED_FAILURE_PATH: packages/spine/tests/corpus_harness.py
        EXPECTED_FAILURE_PATH: packages/spine/walk.py
        EXPECTED_FAILURE_PATH: packages/spine/understand/pipeline.py
        """
        card = self.card
        real_walk, real_scripted = H.understand_and_route, H.scripted
        passes, saw_the_landing = [], []

        def scripted(case):
            answer = real_scripted(case)

            def call(step, prompt, on_progress):
                if len(passes) == 1 and step == "u1" and not saw_the_landing:
                    on_progress()
                    with psycopg.connect(db_util.DSN, autocommit=True) as watcher:
                        until = time.monotonic() + WAIT
                        while time.monotonic() < until:
                            base, = watcher.execute(
                                "SELECT base FROM spine.cards WHERE card_id = %s",
                                (card,)).fetchone()
                            if base == "triage_review":
                                saw_the_landing.append(True)
                                break
                            time.sleep(0.02)
                return answer(step, prompt, on_progress)
            return call

        def walk(*args, **kwargs):
            passes.append(len(passes) + 1)
            budget = 0.2 if len(passes) == 1 else 3600.0
            with mock.patch.dict(pipeline.BUDGETS, {"card_landing_seconds": budget}):
                return real_walk(*args, **kwargs)

        raised = out = None
        with mock.patch.object(H, "understand_and_route", walk), \
                mock.patch.object(H, "scripted", scripted):
            try:
                out = H.run(self.conn, self.case, tenant_id=db_util.TENANT, card_id=card)
            except Exception as exc:  # noqa: BLE001 — raised again below, once the fixture is proven
                raised = exc
        if not saw_the_landing:
            # The state was never built. Returning makes this an UNEXPECTED
            # success, which fails the run: the mark forgives only the defect.
            print("FIXTURE: the first pass did not land the card; nothing was shown",
                  file=sys.stderr)
            return
        if raised is not None:
            raise raised
        stored, = self.conn.execute(
            "SELECT count(*) FROM spine.reports WHERE card_id = %s", (card,)).fetchone()
        self.assertEqual(stored, 3, "a later report was not stored")
        self.assertEqual(out["after_each"], self.case["expect_after_each"],
                         "a later report's checkpoint did not run")


class _SeatOnly:
    """Stands where the paid runner's connection stands, for its seat alone.
    It stores nothing and answers the one row the seat reads back."""

    def cursor(self):
        return self

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, *args):
        return None

    def fetchone(self):
        return ("00000000-0000-4000-8000-00000000f694",)


class TheOtherReaderOfTheCaseFile(unittest.TestCase):
    """`evals/tranche/run_tranche.py` reads the same case files and pays a
    provider for each case it walks. No database and no socket here."""

    def setUp(self):
        spec = importlib.util.spec_from_file_location("tranche_runner_under_attack", RUNNER)
        self.runner = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.runner)
        ordinary = [case for case in H.load()
                    if not case.get("needs_his_ruling") and not case.get("ac14_reference")][:2]
        for case in ordinary:
            case.pop("_file", None)
        series = _series("attack.series-in-a-tranche",
                         "The fictional Aspen lift doors are still closed.")
        self.order = [ordinary[0]["id"], series["id"], ordinary[1]["id"]]
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name)
        (self.root / "mixed.json").write_text(
            json.dumps({"cases": [ordinary[0], series, ordinary[1]]}), encoding="utf-8")
        # the change's own claim: the loader and the estimate take a mixed file
        self.assertEqual([case["id"] for case in H.load(self.root)], self.order)

    @unittest.expectedFailure
    def test_OPEN_the_paid_runner_walks_no_case_its_own_seat_refuses(self):
        """OPEN. The estimate names a report series as excluded and prices the
        ordinary cases around it. The paid runner reads the same file with its
        own `load_cases`, which leaves out only cases awaiting a ruling and
        AC-14 references (`run_tranche.py`), so it keeps the series, pays for
        every case ahead of it, makes a card for it, and then its seat (this
        change's `seat_the_case` guard, outside the loop's only handler)
        raises: the run ends there, and each resume ends at the same case.
        Refusing the file before the first paid call is a pass, and so is
        leaving the series out as the estimate does.
        EXPECTED_FAILURE: no owning issue yet; a tranche file that carries a report series beside ordinary cases is given to the paid runner.
        EXPECTED_FAILURE_PATH: evals/tranche/run_tranche.py
        EXPECTED_FAILURE_PATH: packages/spine/tests/corpus_harness.py
        """
        with mock.patch.object(self.runner, "CORPUS", self.root):
            try:
                walked = self.runner.load_cases(["mixed.json"])
            except Exception:  # noqa: BLE001 — refused whole, before any paid call
                return
        ended_at = []
        for case in walked:
            try:
                self.runner.seat_the_case(_SeatOnly(), case, tenant_id="fictional",
                                          card_id="fictional")
            except Exception as exc:  # noqa: BLE001 — the loop has no handler here
                ended_at.append((case["id"], type(exc).__name__))
                break
        self.assertEqual(ended_at, [],
                         "the paid run pays for the cases ahead of this one and ends here")


class ACaseThatWritesAKeyTwice(unittest.TestCase):
    """The loader's own reading of a case file. No database."""

    def setUp(self):
        series = _series("attack.key-written-twice",
                         "The fictional Aspen lift doors are still closed.")
        # the checkpoints a reader meets first, then a second list under the same key
        self.first = series["expect_after_each"]
        self.last = [{"overlay": "engaged", "queue_tier": None, "deflection_seal": True}
                     for _ in self.first]
        text = json.dumps(series)[:-1] + ', "expect_after_each": ' + json.dumps(self.last) + "}"
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name)
        (self.root / "twice.json").write_text('{"cases": [' + text + "]}", encoding="utf-8")
        self.assertEqual(text.count('"expect_after_each"'), 2, "fixture: the key is not there twice")

    @unittest.expectedFailure
    def test_OPEN_a_key_written_twice_is_refused_not_dropped_in_silence(self):
        """OPEN, and older than this change: `corpus_harness.load` reads a
        file with `json.loads`, which keeps the LAST value of a key written
        twice and says nothing, for every key of every case. This change adds
        keys whose whole meaning is what is checked after each arrival, so a
        series that carries two checkpoint lists (a merge that kept both
        hands' blocks) is judged against the last one, and the list a reader
        meets first is checked by no run. A corpus file is refused for a
        defect, never read around it.
        EXPECTED_FAILURE: no owning issue yet; a corpus file in which one case writes the same key twice, as a merge that keeps both sides' blocks does.
        EXPECTED_FAILURE_PATH: packages/spine/tests/corpus_harness.py
        """
        try:
            loaded = H.load(self.root)
        except ValueError:      # `DefectiveCase` is one: the file was refused
            return
        self.assertNotEqual(
            loaded[0]["expect_after_each"], self.last,
            "the first checkpoint list in the file was dropped in silence; the case is "
            "judged against the last one")
        self.fail("a case that writes a key twice was loaded as though it were sound")


if __name__ == "__main__":
    unittest.main()
