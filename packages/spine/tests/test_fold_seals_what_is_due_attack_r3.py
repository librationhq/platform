"""THE ATTACK ON THE FOLD THAT SEALS ONLY WHAT IS DUE (issue #482, slice W;
pull request #893), round three, by a reviewer who built none of the change.
(This reviewer's own modules, `..._attack_r1.py` and `..._attack_r2.py`, are
not judged here.)

Round three attacks the third maker's answers: D6 and D7's new "this run did
not hold its lead" branch, and pass 1e's second arm (`_AHEAD_STEPPED`, her
last observation itself ahead of the database's clock).

  F3  D6 run under a product whose pass 1e moves her episode in the beat
      that discovered it AND is slow: its failure must name the product's
      move, never "a slower runner".
  F4  D7 run under a product whose pass 1e moves nothing AND is slow: its
      failure must never blame "a slower runner".
  R1  the road whole for the guards: her discovery stamped by 0127's own
      guards on a clock five minutes ahead (one session's clock moved
      by a fixture schema on its search path, so the guards read it too),
      then ordinary beats on the database's clock: the first hands her to
      the on-call, once, and the next does nothing more (passing).
  R2  the same step back with her callback no longer ahead (the maker's
      M10): the fold seals it and 0127's own `_clock` path hands her over
      (passing).
  T2  T1 (the migration's guard is 0127's text but one arm, and no third
      migration defines it) run on a copy of the migrations folder holding a
      third migration that redefines the guard in lowercase keywords: T1
      must fail (OPEN: no migration of the corpus is written so).
  H1  on a clock that never goes back, under concurrent writers to her
      episode (beats, a seat's claim), no reader ever sees the second arm's
      condition true, and no healthy episode is handed over (passing).

The clock fixture of R1 and R2 is a schema of this class's own database
whose `clock_timestamp()`, `now()`, `statement_timestamp()` and
`transaction_timestamp()` read the server's clock shifted, placed before
`pg_catalog` on ONE session's search path: every unqualified call in that
session, the guards' plpgsql included, reads the shifted clock. Column
defaults (bound to `pg_catalog.now()` when the table was made) do not. No
product file or object is touched. Every identity, campus, seat and endpoint
is fictional (`example.edu`, `555-01xx`).
"""
import importlib
import pathlib
import shutil
import tempfile
import threading
import time
import unittest
from unittest import mock
from uuid import uuid4

import psycopg

from packages.spine.tests import db_util
from packages.spine.tests import test_fold_seals_what_is_due as due
from packages.spine.tests import test_governed_handoff as gh

BOUND = 60
#: R1 and R2: how far ahead the clock ran while her episode was discovered.
AHEAD_BY = 300
_D6 = ("packages.spine.tests.test_fold_seals_what_is_due.FoldSealsWhatIsDue."
       "test_D6_a_callback_ahead_by_less_than_one_beat_is_never_manual")
_D7 = ("packages.spine.tests.test_fold_seals_what_is_due.FoldSealsWhatIsDue."
       "test_D7_once_the_clock_passes_her_callback_seals_and_the_human_keeps_it")
_CLOCK_FIXTURE = """
CREATE SCHEMA IF NOT EXISTS fixture_clock;
CREATE OR REPLACE FUNCTION fixture_clock.clock_timestamp() RETURNS timestamptz
  LANGUAGE sql VOLATILE AS $$ SELECT pg_catalog.clock_timestamp() + make_interval(secs => {s}) $$;
CREATE OR REPLACE FUNCTION fixture_clock.now() RETURNS timestamptz
  LANGUAGE sql STABLE AS $$ SELECT pg_catalog.now() + make_interval(secs => {s}) $$;
CREATE OR REPLACE FUNCTION fixture_clock.statement_timestamp() RETURNS timestamptz
  LANGUAGE sql STABLE AS $$ SELECT pg_catalog.statement_timestamp() + make_interval(secs => {s}) $$;
CREATE OR REPLACE FUNCTION fixture_clock.transaction_timestamp() RETURNS timestamptz
  LANGUAGE sql STABLE AS $$ SELECT pg_catalog.transaction_timestamp() + make_interval(secs => {s}) $$;
"""


def _handoff():
    return importlib.import_module("packages.spine.triage.handoff")


class TheRoadForTheGuards(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    _q = due.FoldSealsWhatIsDue._q
    _emergency_report = due.FoldSealsWhatIsDue._emergency_report
    _render_ahead = due.FoldSealsWhatIsDue._render_ahead
    _campus_with_her_callback_ahead = (
        due.FoldSealsWhatIsDue._campus_with_her_callback_ahead)
    _state = due.FoldSealsWhatIsDue._state

    def _ahead_session(self, seconds):
        """One session whose every unqualified clock call, the guards'
        included, reads the server's clock `seconds` ahead."""
        self.conn.execute(_CLOCK_FIXTURE.format(s=int(seconds)))
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        [(path,)] = conn.execute("SHOW search_path").fetchall()
        conn.execute(f"SET search_path TO fixture_clock, pg_catalog, {path}")
        conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                     (db_util.TENANT,))
        [(shift,)] = conn.execute(
            "SELECT extract(epoch FROM clock_timestamp() - "
            "pg_catalog.clock_timestamp())").fetchall()
        self.assertAlmostEqual(float(shift), seconds, delta=5,
                               msg="the clock fixture did not move this "
                               f"session's clock: {shift}")
        return conn

    def _discover_ahead(self, fake, card):
        """Her episode discovered by the handoff organ alone, on the session
        whose clock (the guards' too) runs `AHEAD_BY` ahead."""
        out = _handoff().sweep(self._ahead_session(AHEAD_BY),
                               tenant_id=db_util.TENANT, fake=fake,
                               claimant="fictional-due-r3-ahead")
        [(phase, ahead_of_db)] = self._q(
            "SELECT phase, extract(epoch FROM last_observed_at - "
            "clock_timestamp()) FROM spine.emergency_handoffs WHERE "
            "tenant_id = %s AND card_id = %s", db_util.TENANT, card)
        self.assertEqual(out["discovered"], 1, f"her episode was not discovered: {out}")
        self.assertGreater(float(ahead_of_db), AHEAD_BY - 60,
                           "her discovery was not stamped by the guard on the "
                           f"clock running ahead: {ahead_of_db}")
        return phase

    # ── R1 ────────────────────────────────────────────────────────────────
    def test_R1_her_discovery_stamped_on_a_clock_ahead_then_the_clock_back_reaches_the_on_call(self):  # noqa: E501
        """Her callback ten minutes ahead (the change's own fixture); her
        episode discovered by the handoff organ on a session whose clock,
        and 0127's guards in it, run five minutes ahead, so her last
        observation is stamped five minutes ahead by the guard itself; then
        ordinary beats on the database's clock, which is to her episode a
        clock that stepped back. PROPERTY: the first ordinary beat hands
        her to the on-call (`manual_required / clock_uncertain`), once, with
        the guard reading the same clock as the organ; the next does nothing
        more, and nothing is sealed early."""
        fake, card, _at = self._campus_with_her_callback_ahead(600)
        self.assertEqual(self._discover_ahead(fake, card), "waiting_proof")
        s2 = self._state(card, gh.cutc_beat(self, fake, "fictional-due-r3-r1-2"))
        s3 = self._state(card, gh.cutc_beat(self, fake, "fictional-due-r3-r1-3"))
        print(f"R1: beat 2 {s2}; beat 3 {s3}", flush=True)
        keys = ("phase", "reason", "page_status", "pages", "page_sent",
                "attempts", "callback_folded", "organ_manual", "organ_failures")
        self.assertEqual({k: s2[k] for k in keys},
                         {"phase": "manual_required", "reason": "clock_uncertain",
                          "page_status": "recorded_seam", "pages": 1,
                          "page_sent": 1, "attempts": 0, "callback_folded": False,
                          "organ_manual": {"clock_uncertain": 1},
                          "organ_failures": []},
                         "the first beat after the clock stepped back behind her "
                         f"discovery did not hand her to the on-call: {s2}")
        self.assertEqual({k: s3[k] for k in keys},
                         {**{k: s2[k] for k in keys}, "organ_manual": {}},
                         f"the next beat moved, paged or contacted again: {s3}")

    # ── R2 ────────────────────────────────────────────────────────────────
    def test_R2_the_same_step_back_with_her_callback_no_longer_ahead_reaches_the_on_call(self):  # noqa: E501
        """Her report and her render through her door (her callback dated by
        the database's clock); her episode discovered on the session whose
        clock runs five minutes ahead; then ordinary beats. Her callback is
        not ahead of the database's clock, so the second arm does not take
        her: the fold seals it, and the first write the organ attempts on
        her episode is refused as a clock regression and goes to 0127's
        `_clock`. PROPERTY: within three ordinary beats she is handed to
        the on-call, once, and never contacted automatically."""
        gh.cutc_ratify(self)
        _path, fake = gh.cutc_fake(self)
        self._q("INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, %s)", db_util.TENANT, due.ONCALL)
        _report, card = gh.handoff_web(self)
        self.assertEqual(self._discover_ahead(fake, card), "waiting_proof")
        states = [self._state(card, gh.cutc_beat(self, fake, f"fictional-due-r3-r2-{n}"))
                  for n in (2, 3, 4)]
        print(f"R2: {states}", flush=True)
        last = states[-1]
        self.assertEqual((last["phase"], last["reason"], last["pages"],
                          last["page_sent"], last["attempts"], last["callback_folded"]),
                         ("manual_required", "clock_uncertain", 1, 1, 0, True),
                         f"a clock stepped back behind her discovery: {states}")


class TheSecondArmOnAHealthyClock(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    _q = due.FoldSealsWhatIsDue._q
    _emergency_report = due.FoldSealsWhatIsDue._emergency_report
    _render_ahead = due.FoldSealsWhatIsDue._render_ahead

    # ── H1 ────────────────────────────────────────────────────────────────
    def test_H1_no_reader_sees_a_last_observation_ahead_of_its_clock_under_concurrent_writers(self):  # noqa: E501
        """Three callbacks through her door and one dated ten minutes ahead
        (the change's own fixture). Three threads, each its own connection:
        six beats of the worker; a seat claiming every episode it finds,
        through the console's route; a reader that, in a loop, counts the
        episodes the second arm's condition takes (`_AHEAD_STEPPED`'s, and
        `last_observed_at > clock_timestamp()` alone). PROPERTY: on a clock
        that never goes back no reader ever sees one, and no callback through
        her door is handed to a human as a doubted clock."""
        gh.cutc_ratify(self)
        _path, fake = gh.cutc_fake(self)
        self._q("INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, %s)", db_util.TENANT, due.ONCALL)
        healthy = [gh.handoff_web(self)[1] for _ in range(3)]
        mine = self._emergency_report()
        self._render_ahead(mine["report_id"], mine["card_id"], 600)
        H = _handoff()
        cond = H._AHEAD_STEPPED.split(" WHERE ", 1)[1].split(" ORDER BY ")[0]
        done, box = threading.Event(), {"seen": 0, "alone": 0, "reads": 0,
                                        "claims": [], "beats": []}

        def connection():
            c = psycopg.connect(db_util.DSN, autocommit=True)
            c.execute("SELECT set_config('app.tenant_id', %s, false)",
                      (db_util.TENANT,))
            return c

        def beats():
            from packages.spine.worker import beat
            with connection() as c:
                try:
                    for n in range(6):
                        box["beats"].append(beat(c, tenant_id=db_util.TENANT,
                                                 adapter=fake,
                                                 claimant=f"fictional-due-r3-h1-{n}"))
                finally:
                    done.set()

        def claims():
            from fastapi.testclient import TestClient
            with TestClient(self.api.app, raise_server_exceptions=False) as client:
                client.post("/api/console/session/login", json={
                    "handle": "dean-rivera", "password": "meridian-sandbox"})
                tried = set()
                while not done.is_set():
                    with connection() as c:
                        eps = [str(e) for (e,) in c.execute(
                            "SELECT episode_id FROM spine.emergency_handoffs "
                            "WHERE tenant_id = %s", (db_util.TENANT,)).fetchall()]
                    for ep in set(eps) - tried:
                        tried.add(ep)
                        r = client.post(f"/api/console/emergency-handoffs/{ep}/claim",
                                        json={"request_id": str(uuid4()),
                                              "reason": "Fictional seat takes this task."})
                        box["claims"].append(r.status_code)
                    time.sleep(0.01)

        def reads():
            with connection() as c:
                while not done.is_set():
                    [(seen, alone)] = c.execute(
                        "SELECT (SELECT count(*) FROM spine.emergency_handoffs h "
                        f"WHERE {cond}), (SELECT count(*) FROM "
                        "spine.emergency_handoffs h WHERE h.tenant_id = %s AND "
                        "h.last_observed_at > clock_timestamp())",
                        (db_util.TENANT, db_util.TENANT)).fetchall()
                    box["seen"] += seen
                    box["alone"] += alone
                    box["reads"] += 1
        threads = [threading.Thread(target=f, daemon=True)
                   for f in (beats, claims, reads)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(BOUND * 4)
        self.assertFalse(any(t.is_alive() for t in threads),
                         "a thread of the run did not end")
        reasons = dict(self._q(
            "SELECT card_id::text, coalesce(manual_reason, phase) FROM "
            "spine.emergency_handoffs WHERE tenant_id = %s", db_util.TENANT))
        print(f"H1: reads {box['reads']}; second arm seen {box['seen']}; ahead "
              f"alone {box['alone']}; claims {box['claims']}; episodes "
              f"{reasons}; beats' handoff manual "
              f"{[gh.cutc_organ(b).get('manual') for b in box['beats']]}",
              flush=True)
        self.assertEqual(len(box["beats"]), 6, "the six beats did not run")
        self.assertGreater(box["reads"], 50, "the reader did not read under the run")
        self.assertEqual((box["seen"], box["alone"]), (0, 0),
                         "a reader saw a last observation ahead of its clock "
                         "on a clock that never goes back")
        self.assertEqual([reasons.get(str(c)) for c in healthy].count(
            "clock_uncertain"), 0,
            f"a callback through her door was handed over as a doubted clock: {reasons}")


class TheLeadIsNeverTheProductsExcuse(unittest.TestCase):
    """F3, F4: a witness of a promise may fail honestly on a slow runner; it
    may not tell its reader that a broken product is a slow runner. Each
    runs one of the change's witnesses whole, in its own class's database,
    under a broken product built here in-process (the handoff module's own
    pass replaced; no product file is touched)."""

    def _run(self, test_id):
        suite = unittest.defaultTestLoader.loadTestsFromName(test_id)
        result = unittest.TestResult()
        suite.run(result)
        caught = result.failures + result.errors
        said = [tb.split("AssertionError", 1)[-1].strip() for _t, tb in caught]
        return result, said

    def test_F3_d6_calls_a_slow_pass_that_moves_before_a_beat_a_slower_runner(self):  # noqa: E501
        """The broken product: pass 1e moves her episode in the beat that
        discovered it (the change's own break `pass_before_beat` has the
        same effect) and then takes ten seconds, so the beat that discovered
        her ends after her callback's moment (eight seconds ahead). D6
        checks that lead first and says "a slower runner than an 8 s lead
        allows", so the move, which no lead excuses (a correct pass never
        moves an episode in the beat that discovered it), is never named.
        PROPERTY (the property this rests on: the change's witnesses name
        the runner as a cause by the words "a slower runner"): the failure
        never names the runner as the cause."""
        H = _handoff()
        nominate = H._AHEAD.replace(" AND h.last_observed_at<%s",
                                    " AND (h.last_observed_at<%s OR true)")
        self.assertNotEqual(nominate, H._AHEAD, "the pass's text moved")

        def early_and_slow(conn, t, ep, began, out):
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
            time.sleep(10)
        with mock.patch.object(H, "_AHEAD", nominate), \
                mock.patch.object(H, "_ahead", early_and_slow):
            result, said = self._run(_D6)
        print(f"F3: D6 ran {result.testsRun}; caught {len(said)}; said "
              f"{[s[:300] for s in said]}", flush=True)
        self.assertEqual((result.testsRun, len(said)), (1, 1),
                         "D6 did not catch a pass that moves before a beat")
        self.assertNotIn("a slower runner", said[0],
                         "D6 told its reader a broken product (a pass that moves "
                         "her before a beat has passed, and is slow) is a slower "
                         "runner: " + said[0][:500])

    def test_F4_d7_calls_a_slow_pass_that_moves_nothing_a_slower_runner(self):  # noqa: E501
        """The broken product: pass 1e moves nothing and takes twenty-two
        seconds when it is asked to (the beat after the one that discovered
        her), so that beat ends after her callback's moment (twenty seconds
        ahead). D7 checks the lead first and says "a slower runner than a
        20 s lead allows"; that pass 1e handed nobody over is never named.
        PROPERTY (as F3's): the failure never names the runner as the
        cause."""
        H = _handoff()
        with mock.patch.object(H, "_ahead", lambda *_a, **_k: time.sleep(22)):
            result, said = self._run(_D7)
        print(f"F4: D7 ran {result.testsRun}; caught {len(said)}; said "
              f"{[s[:300] for s in said]}", flush=True)
        self.assertEqual((result.testsRun, len(said)), (1, 1),
                         "D7 did not catch a pass that moves nothing")
        self.assertNotIn("a slower runner", said[0],
                         "D7 told its reader a broken product (a pass that hands "
                         "nobody over, and is slow) is a slower runner: "
                         + said[0][:500])


class TheRestatedGuardsCheck(unittest.TestCase):
    """T2: the change's T1, run on a copy of the migrations folder."""

    @unittest.expectedFailure
    def test_T2_t1_sees_a_third_migration_that_redefines_the_guard_in_lowercase(self):  # noqa: E501
        """OPEN (under a condition no writer of the corpus meets today: a
        migration whose keywords are lowercase, which SQL reads as the same
        statement; quoted identifiers and a spaced qualifier pass T1 the same
        way). The copy holds one more migration, after this change's, that
        restates 0127's guard as `create or replace function
        spine.eh_episode_guard()`. T1 exists so that this change's
        restatement cannot undo another migration's change to the guard at
        its renumbering unseen; it reads only `CREATE ... FUNCTION` in
        uppercase (`_DEFINES_GUARD`, no `re.I`). PROPERTY: T1 fails when a
        third migration defines the guard, in any spelling SQL accepts.
        EXPECTED_FAILURE: #TBD-t1-reads-one-spelling, T1 finds every migration that defines spine.eh_episode_guard whatever its keywords' case, quoting or spacing
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_fold_seals_what_is_due.py
        """
        source = due.MIGRATIONS
        theirs = sorted(source.glob(f"[0-9][0-9][0-9][0-9]_{due.RESTATED}.sql"))
        self.assertEqual(len(theirs), 1, "0127's file is not found by its stem")
        text = theirs[0].read_text(encoding="utf-8")
        start = text.index("CREATE FUNCTION spine.eh_episode_guard()")
        guard = text[start:text.index("\nEND $$;\n", start) + len("\nEND $$;\n")]
        def t1(third):
            """T1 on a copy of the folder, with `third` added when given."""
            with tempfile.TemporaryDirectory() as t:
                folder = pathlib.Path(t) / "migrations"
                shutil.copytree(source, folder)
                if third is not None:
                    (folder / "9998_a_later_unit_restates_the_guard.sql").write_text(
                        third, encoding="utf-8")
                with mock.patch.object(due, "MIGRATIONS", folder):
                    result = unittest.TestResult()
                    unittest.defaultTestLoader.loadTestsFromName(
                        "packages.spine.tests.test_fold_seals_what_is_due."
                        "TheRestatedGuard.test_T1_the_migration_s_guard_is_0127_s_"
                        "text_but_one_arm").run(result)
            return result.testsRun, len(result.failures) + len(result.errors)
        plain = t1(None)
        lowercase = t1("begin;\n" + guard.replace(
            "CREATE FUNCTION", "create or replace function", 1) + "commit;\n")
        print(f"T2: T1 on the folder as it is (run, red) {plain}; with a third "
              f"migration in lowercase keywords {lowercase}", flush=True)
        self.assertEqual(plain, (1, 0), "T1 is not green on a copy of the folder "
                         "as it is, so this run says nothing of the third file")
        self.assertEqual(lowercase, (1, 1),
                         "T1 stayed green with a third migration that redefines "
                         "spine.eh_episode_guard() in lowercase keywords")

if __name__ == "__main__":
    unittest.main()
