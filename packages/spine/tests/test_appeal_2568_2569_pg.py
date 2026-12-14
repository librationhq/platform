"""Issues #2568 & #2569 · Live PG18 (`spine_app` + `FORCE RLS`) 2-connection
barrier concurrency and terminal bare-card integrity witnesses for
`packages/spine/appeal.py`.

Runs against real PostgreSQL 18 with all migrations applied, executing
`appeal.open_appeal()` as restricted `spine_app` (0116: `NOSUPERUSER
NOBYPASSRLS`) under `FORCE ROW LEVEL SECURITY` and `appeal.answer_appeal()`
on a second connection, verifying:

1. #2568 (identity leg — anchored calm repeat):
   Concurrent `open_appeal()` blocks on PostgreSQL's row lock (`FOR SHARE OF a`,
   observed via `pg_stat_activity.wait_event_type = 'Lock'`) behind an
   uncommitted `answer_appeal()` (`FOR UPDATE`), wakes on commit, drops the
   newly answered appeal via READ COMMITTED EvalPlanQual, and opens a fresh
   appeal (`collapsed=False`) with zero deadlocks.
2. #2568 (identity leg — un-anchored calm repeat):
   Same barrier witness for an un-anchored calm repeat -> waits for commit and
   births a fresh `received` bare card instead of collapsing into the answered
   appeal.
3. #2568 (content leg — calm `_same_words()`):
   Person 2 submits matching calm un-anchored words while `answer_appeal()` on
   Person 1's appeal is uncommitted -> blocks on `FOR SHARE OF a`, waits for
   commit, and births a fresh `received` bare card instead of attaching onto
   Person 1's answered appeal's card.
4. #2568 (rollback witness):
   When the racing `answer_appeal()` rolls back after the barrier, the waiting
   `open_appeal()` wakes up, EPQ sees `state <> 'answered'` still true, and
   identity collapse / content join proceeds normally.
5. #2569 (`closed_not_campus` via real `ratify.dispose_not_campus()` AND all
   other `statespec.model.TERMINALS` bases: `resolved`, `closed_unverified`,
   `merged`):
   Person 2's matching calm un-anchored appeal inside the burst window births
   a fresh `received` bare card and stages zero new events onto the terminal
   bare card; Person 3 then joins Person 2's live `received` card; Person 1's
   same-identity calm repeat also births a fresh `received` card rather than
   collapsing into the stranded appeal on the terminal bare card.
6. #2569 non-regression controls:
   (a) Live `received` bare card still joins (Person 2) and collapses (Person 1).
   (b) Anchored report card closed `closed_not_campus` still collapses calm
       repeats (`folds_her_next_contest() == True`) and folds emergency repeats
       (`#669`/`#1063`, zero duplicate emergency report cards).
   (c) `fold_staging()` seals all staged appeal events with `0` quarantined.

Fictional campus identities only (`example.edu`).
"""
from __future__ import annotations

import contextlib
import os
import pathlib
import sys
import threading
import time
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import appeal  # noqa: E402
from packages.spine.intake import damper  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.triage import ratify  # noqa: E402

PROBE = "appeal_2568_2569_app_probe"
PROBE_PASSWORD = "appeal-2568-2569-probe"
TEST_SECRET = "test-session-secret-appeal-2568-2569-pg"
HOLDER = "ops-lead"
HOLDER_2 = "fictional-ops-2"
BOUND = 30.0


class _SimulatedRollback(Exception):
    """Sentinel exception forcing a real PostgreSQL ROLLBACK after barrier."""


class _PausedCommitConn:
    """Thin proxy around a real psycopg connection that pauses inside
    `transaction()` right before COMMIT so a second connection can race the
    uncommitted `UPDATE spine.appeals SET state = 'answered'`."""

    def __init__(self, inner, *, before_commit: threading.Event,
                 release: threading.Event, rollback: bool = False):
        self._inner = inner
        self._before_commit = before_commit
        self._release = release
        self._rollback = rollback

    def cursor(self, *args, **kwargs):
        return self._inner.cursor(*args, **kwargs)

    @contextlib.contextmanager
    def transaction(self):
        with self._inner.transaction():
            yield
            self._before_commit.set()
            if not self._release.wait(BOUND):
                raise TimeoutError("fixture: barrier release never fired")
            if self._rollback:
                raise _SimulatedRollback("forced rollback after barrier")


def _fresh_synthetic_tenant_id(suffix_hex: str) -> str:
    return f"00000000-0000-4000-8000-{uuid.uuid4().hex[:11]}{suffix_hex}"


class Appeal2568And2569PgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)
        cls.answer_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.answer_conn.close)
        with cls.owner.cursor() as cur:
            cur.execute("DROP ROLE IF EXISTS " + PROBE)
            cur.execute(
                "CREATE ROLE " + PROBE + " LOGIN PASSWORD '" + PROBE_PASSWORD
                + "' NOSUPERUSER NOBYPASSRLS NOINHERIT NOCREATEDB "
                "NOCREATEROLE NOREPLICATION"
            )
            cur.execute("GRANT spine_app TO " + PROBE)
        cls.addClassCleanup(cls._drop_probe)
        cls.app_dsn = make_conninfo(
            db_util.DSN,
            user=PROBE,
            password=PROBE_PASSWORD,
            options="-c role=spine_app",
        )
        cls.app = psycopg.connect(cls.app_dsn, autocommit=True)
        cls.addClassCleanup(cls.app.close)

    @classmethod
    def _drop_probe(cls):
        db_util.stop_db()
        admin = db_util.DSN.rsplit("/", 1)[0] + "/template1"
        with psycopg.connect(admin, autocommit=True) as conn:
            conn.execute("DROP ROLE IF EXISTS " + PROBE)

    def _provision_campus(self, suffix_hex: str) -> str:
        tid = _fresh_synthetic_tenant_id(suffix_hex)
        tag = tid[-12:]
        with self.owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, %s, %s, true)",
                (tid, f"appeal-2568-{tag}", f"Appeal 2568 College {tag} (synthetic)"),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash) VALUES (%s, %s, %s, crypt(%s, gen_salt('bf'))), "
                "(%s, %s, %s, crypt(%s, gen_salt('bf')))",
                (tid, HOLDER, "Fictional Ops Lead", "meridian-sandbox",
                 tid, HOLDER_2, "Fictional Ops Backup", "meridian-sandbox"),
            )
            cur.execute(
                "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, %s)",
                (tid, HOLDER),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, "
                "zone, granted_by) VALUES (%s, %s, 'on_call', NULL, %s)",
                (tid, HOLDER_2, HOLDER),
            )
        return tid

    def setUp(self):
        self.enterContext(mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": TEST_SECRET}))
        self.tenant_id = self._provision_campus("a")
        for conn in (self.owner, self.answer_conn, self.app):
            conn.execute(
                "SELECT set_config('app.tenant_id', %s, false)",
                (self.tenant_id,),
            )

    def _deadlocks(self) -> int:
        return self.owner.execute(
            "SELECT deadlocks FROM pg_stat_database "
            "WHERE datname = current_database()"
        ).fetchone()[0]

    def _wait_until_pid_blocked_on_lock(self, pid: int,
                                        done_event: threading.Event) -> None:
        deadline = time.monotonic() + BOUND
        while time.monotonic() < deadline:
            if done_event.is_set():
                raise AssertionError(
                    "concurrent open_appeal() completed BEFORE answer_appeal() "
                    "committed — FOR SHARE OF a did not block on the uncommitted answer"
                )
            row = self.owner.execute(
                "SELECT wait_event_type, wait_event FROM pg_stat_activity "
                "WHERE pid = %s",
                (pid,),
            ).fetchone()
            if row is not None and row[0] == "Lock":
                return
            time.sleep(0.02)
        raise AssertionError("fixture: concurrent open_appeal() never entered Lock wait")

    def _seed_report(self, text: str = "Loop Hall corridor lamp is out.") -> dict:
        out = damper.submit_report(
            self.app,
            tenant_id=self.tenant_id,
            source_channel="member_web",
            reporter_ref="seed-reporter@example.edu",
            verification_tier="unverified",
            content_text=text,
            provenance={"source": "member_web", "chain": "direct"},
        )
        self.assertEqual(out["disposition"], "admitted")
        return out

    def _card_base_overlay(self, card_id: str) -> tuple[str, str]:
        return self.app.execute(
            "SELECT base, overlay FROM spine.cards "
            "WHERE tenant_id = %s AND card_id = %s",
            (self.tenant_id, card_id),
        ).fetchone()

    def _staged_literals_on_card(self, card_id: str) -> list[str]:
        return [
            row[0] for row in self.app.execute(
                "SELECT literal FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s "
                "ORDER BY staging_seq",
                (self.tenant_id, card_id),
            ).fetchall()
        ]

    def _appeal_state(self, appeal_id: str) -> str:
        return self.app.execute(
            "SELECT state FROM spine.appeals "
            "WHERE tenant_id = %s AND appeal_id = %s",
            (self.tenant_id, appeal_id),
        ).fetchone()[0]

    def _run_answer_race(self, *, appeal_id: str, anchored: bool,
                         open_fn, rollback: bool = False):
        """Hold `answer_appeal()` uncommitted after its `UPDATE spine.appeals
        SET state = 'answered'`, run `open_fn()` on `self.app`, confirm `self.app`
        blocks on PG's row lock, release `answer_appeal()` to commit/rollback,
        and return `(answer_outcome, open_result)`."""
        deadlocks_before = self._deadlocks()
        before_commit = threading.Event()
        release = threading.Event()
        t2_done = threading.Event()
        ans_box: dict = {}
        open_box: dict = {}

        proxy = _PausedCommitConn(
            self.answer_conn,
            before_commit=before_commit,
            release=release,
            rollback=rollback,
        )

        def run_answer():
            try:
                ans_box["result"] = appeal.answer_appeal(
                    proxy,
                    tenant_id=self.tenant_id,
                    appeal_id=appeal_id,
                    by=HOLDER,
                    outcome="covered",
                    reason="Fictional review completed.",
                    checked_cards=None if anchored else [],
                )
            except BaseException as exc:  # noqa: BLE001
                ans_box["error"] = exc

        def run_open():
            try:
                open_box["result"] = open_fn()
            except BaseException as exc:  # noqa: BLE001
                open_box["error"] = exc
            finally:
                t2_done.set()

        t1 = threading.Thread(target=run_answer, daemon=True)
        t1.start()
        t2 = None
        try:
            self.assertTrue(
                before_commit.wait(BOUND),
                f"fixture: answer_appeal never reached commit barrier: {ans_box}",
            )
            app_pid = self.app.info.backend_pid
            t2 = threading.Thread(target=run_open, daemon=True)
            t2.start()
            self._wait_until_pid_blocked_on_lock(app_pid, t2_done)
        finally:
            release.set()

        t1.join(BOUND)
        if t2 is not None:
            t2.join(BOUND)
        self.assertFalse(t1.is_alive(), "answer_appeal thread hung")
        self.assertIsNotNone(t2)
        self.assertFalse(t2.is_alive(), "open_appeal thread hung")
        if rollback:
            self.assertIsInstance(ans_box.get("error"), _SimulatedRollback)
        elif "error" in ans_box:
            raise ans_box["error"]
        if "error" in open_box:
            raise open_box["error"]
        self.assertEqual(self._deadlocks(), deadlocks_before, "PostgreSQL deadlock occurred")
        return ans_box.get("result"), open_box["result"]

    # ── #2568 live PG18 concurrency witnesses ────────────────────────────────

    def test_2568_anchored_calm_identity_leg_waits_for_uncommitted_answer(self):
        rep = self._seed_report()
        first = appeal.open_appeal(
            self.app,
            tenant_id=self.tenant_id,
            by=None,
            report_id=rep["report_id"],
            words="The corridor lamp is still out.",
        )
        self.assertFalse(first["collapsed"])

        _, second = self._run_answer_race(
            appeal_id=first["appeal_id"],
            anchored=True,
            open_fn=lambda: appeal.open_appeal(
                self.app,
                tenant_id=self.tenant_id,
                by=None,
                report_id=rep["report_id"],
                words="The corridor lamp is still out after review.",
            ),
        )

        self.assertEqual(self._appeal_state(first["appeal_id"]), "answered")
        self.assertFalse(second["collapsed"],
                         "calm anchored repeat collapsed into answered appeal")
        self.assertNotEqual(second["appeal_id"], first["appeal_id"])
        self.assertEqual(self._appeal_state(second["appeal_id"]), "routed")
        self.assertEqual(first["held_by"], HOLDER)
        self.assertEqual(second["held_by"], HOLDER_2)
        self.assertNotEqual(second["held_by"], first["held_by"])
        folded = fold_staging(self.app, tenant_id=self.tenant_id)
        self.assertEqual(folded["quarantined"], 0)

    def test_2568_unanchored_calm_identity_leg_waits_for_uncommitted_answer(self):
        first = appeal.open_appeal(
            self.app,
            tenant_id=self.tenant_id,
            by="alice.race@example.edu",
            words="North stairwell access notice was missing.",
            where="North Stairwell",
            when="Monday",
        )
        self.assertFalse(first["collapsed"])

        _, second = self._run_answer_race(
            appeal_id=first["appeal_id"],
            anchored=False,
            open_fn=lambda: appeal.open_appeal(
                self.app,
                tenant_id=self.tenant_id,
                by="alice.race@example.edu",
                words="North stairwell access notice is still missing.",
                where="North Stairwell",
                when="Monday afternoon",
            ),
        )

        self.assertEqual(self._appeal_state(first["appeal_id"]), "answered")
        self.assertFalse(second["collapsed"])
        self.assertNotEqual(second["appeal_id"], first["appeal_id"])
        self.assertNotEqual(second["card_id"], first["card_id"])
        self.assertEqual(self._card_base_overlay(second["card_id"]), ("received", "none"))

    def test_2568_calm_content_leg_waits_for_uncommitted_answer_and_births_fresh_card(self):
        words = "West Annex heating outage was not covered in notices."
        first = appeal.open_appeal(
            self.app,
            tenant_id=self.tenant_id,
            by="person1.race@example.edu",
            words=words,
            where="West Annex",
            when="Tuesday",
        )
        self.assertFalse(first["collapsed"])

        # Person 2 submits identical calm words -> misses identity leg, enters `_same_words()`.
        _, second = self._run_answer_race(
            appeal_id=first["appeal_id"],
            anchored=False,
            open_fn=lambda: appeal.open_appeal(
                self.app,
                tenant_id=self.tenant_id,
                by="person2.race@example.edu",
                words=words,
                where="West Annex",
                when="Tuesday",
            ),
        )

        self.assertEqual(self._appeal_state(first["appeal_id"]), "answered")
        self.assertFalse(second["collapsed"])
        self.assertNotEqual(second["appeal_id"], first["appeal_id"])
        self.assertNotEqual(
            second["card_id"], first["card_id"],
            "Person 2's calm repeat attached onto Person 1's answered appeal card",
        )
        self.assertEqual(self._card_base_overlay(second["card_id"]), ("received", "none"))
        self.assertEqual(self._appeal_state(second["appeal_id"]), "routed")

    def test_2568_rollback_of_racing_answer_preserves_collapse_and_content_join(self):
        words = "South courtyard gate lock closure had no notice."
        first = appeal.open_appeal(
            self.app,
            tenant_id=self.tenant_id,
            by="carol.race@example.edu",
            words=words,
            where="South Courtyard",
            when="Wednesday",
        )

        # Identity leg wakes after rollback -> collapses into still-open appeal.
        _, collapsed = self._run_answer_race(
            appeal_id=first["appeal_id"],
            anchored=False,
            rollback=True,
            open_fn=lambda: appeal.open_appeal(
                self.app,
                tenant_id=self.tenant_id,
                by="carol.race@example.edu",
                words="Second message during rolled-back answer.",
            ),
        )
        self.assertTrue(collapsed["collapsed"])
        self.assertEqual(collapsed["appeal_id"], first["appeal_id"])

        # Content leg wakes after rollback -> joins still-open live bare card.
        _, joined = self._run_answer_race(
            appeal_id=first["appeal_id"],
            anchored=False,
            rollback=True,
            open_fn=lambda: appeal.open_appeal(
                self.app,
                tenant_id=self.tenant_id,
                by="dave.race@example.edu",
                words=words,
                where="South Courtyard",
                when="Wednesday",
            ),
        )
        self.assertFalse(joined["collapsed"])
        self.assertEqual(joined["card_id"], first["card_id"])
        self.assertNotEqual(joined["appeal_id"], first["appeal_id"])

    # ── #2569 live PG18 terminal-card integrity witnesses ────────────────────

    def test_2569_not_campus_exit_on_bare_card_forces_fresh_card_for_calm_repeats(self):
        words = "East quad sidewalk closure should have been covered."
        p1 = appeal.open_appeal(
            self.app,
            tenant_id=self.tenant_id,
            by="p1.notcampus@example.edu",
            words=words,
            where="East Quad",
            when="Thursday",
        )
        c1 = p1["card_id"]
        self.assertEqual(self._card_base_overlay(c1), ("received", "none"))

        # Real `not-campus` exit (exact engine behind POST /cards/{id}/not-campus),
        # leaving Person 1's appeal unanswered (`state='routed'`).
        ratify.dispose_not_campus(
            self.app,
            tenant_id=self.tenant_id,
            card_id=c1,
            actor_ref=HOLDER,
            reason="Outside fictional campus property line.",
        )
        self.assertEqual(self._card_base_overlay(c1), ("closed_not_campus", "none"))
        self.assertEqual(self._appeal_state(p1["appeal_id"]), "routed")
        c1_staged_before = self._staged_literals_on_card(c1)

        # Person 2 with identical calm words -> must NOT attach to terminal C1!
        p2 = appeal.open_appeal(
            self.app,
            tenant_id=self.tenant_id,
            by="p2.notcampus@example.edu",
            words=words,
            where="East Quad",
            when="Thursday",
        )
        self.assertFalse(p2["collapsed"])
        self.assertNotEqual(p2["card_id"], c1,
                            "Person 2 attached onto closed_not_campus bare card")
        self.assertEqual(self._card_base_overlay(p2["card_id"]), ("received", "none"))
        self.assertEqual(self._staged_literals_on_card(c1), c1_staged_before)
        self.assertEqual(
            self._staged_literals_on_card(p2["card_id"]),
            ["appeal.opened", "appeal.routed"],
        )

        # Person 3 with identical calm words joins Person 2's live `received` card.
        p3 = appeal.open_appeal(
            self.app,
            tenant_id=self.tenant_id,
            by="p3.notcampus@example.edu",
            words=words,
            where="East Quad",
            when="Thursday",
        )
        self.assertFalse(p3["collapsed"])
        self.assertEqual(p3["card_id"], p2["card_id"])
        self.assertEqual(self._staged_literals_on_card(c1), c1_staged_before)

        # Person 1 same-identity calm repeat must NOT collapse into stranded appeal on C1.
        p1_again = appeal.open_appeal(
            self.app,
            tenant_id=self.tenant_id,
            by="p1.notcampus@example.edu",
            words="Follow-up calm appeal after bare card closed not-campus.",
            where="East Quad",
            when="Thursday evening",
        )
        self.assertFalse(p1_again["collapsed"])
        self.assertNotEqual(p1_again["appeal_id"], p1["appeal_id"])
        self.assertNotEqual(p1_again["card_id"], c1)
        self.assertEqual(self._card_base_overlay(p1_again["card_id"]), ("received", "none"))
        self.assertEqual(self._staged_literals_on_card(c1), c1_staged_before)

        folded = fold_staging(self.app, tenant_id=self.tenant_id)
        self.assertEqual(folded["quarantined"], 0)

    def test_2569_all_other_terminal_bases_also_birth_fresh_cards_while_anchored_still_folds(self):
        # Satisfy 0003 CHECK constraints (I3 resolved_requires_verified,
        # I4 closed_unverified_honest) for every remaining terminal base.
        terminal_updates = (
            ("resolved", "resolve = 'verified_resolved', protect = 'protect_complete'"),
            ("closed_unverified", "resolve = 'closed_unverified'"),
            ("merged", "resolve = 'none'"),
        )
        for terminal, extra_set in terminal_updates:
            with self.subTest(terminal=terminal):
                words = f"Calm un-anchored report before {terminal} terminal."
                p1 = appeal.open_appeal(
                    self.app,
                    tenant_id=self.tenant_id,
                    by=f"p1.{terminal}@example.edu",
                    words=words,
                    where="Library Annex",
                    when="Friday",
                )
                c1 = p1["card_id"]
                self.owner.execute(
                    f"UPDATE spine.cards SET base = %s, {extra_set} "
                    "WHERE tenant_id = %s AND card_id = %s",
                    (terminal, self.tenant_id, c1),
                )
                c1_staged_before = self._staged_literals_on_card(c1)

                p2 = appeal.open_appeal(
                    self.app,
                    tenant_id=self.tenant_id,
                    by=f"p2.{terminal}@example.edu",
                    words=words,
                    where="Library Annex",
                    when="Friday",
                )
                self.assertNotEqual(p2["card_id"], c1)
                self.assertEqual(self._card_base_overlay(p2["card_id"]), ("received", "none"))
                self.assertEqual(self._staged_literals_on_card(c1), c1_staged_before)

        # Positive control: anchored report closed `closed_not_campus` STILL collapses
        # calm repeats and STILL folds emergency repeats (#669 / #1063).
        rep = self._seed_report("South quad bench lighting is out.")
        ratify.dispose_not_campus(
            self.app,
            tenant_id=self.tenant_id,
            card_id=rep["card_id"],
            actor_ref=HOLDER,
            reason="Outside fictional campus.",
        )
        a1 = appeal.open_appeal(
            self.app,
            tenant_id=self.tenant_id,
            by=None,
            report_id=rep["report_id"],
            words="That bench is on campus.",
        )
        with self.app.cursor() as cur:
            self.assertTrue(appeal.folds_her_next_contest(
                cur, tenant_id=self.tenant_id, report_id=rep["report_id"],
            ))
        a2 = appeal.open_appeal(
            self.app,
            tenant_id=self.tenant_id,
            by=None,
            report_id=rep["report_id"],
            words="Still on campus.",
        )
        self.assertTrue(a2["collapsed"])
        self.assertEqual(a2["appeal_id"], a1["appeal_id"])

        alarm = "There is smoke in the south quad tunnel right now."
        e1 = appeal.open_appeal(
            self.app,
            tenant_id=self.tenant_id,
            by=None,
            report_id=rep["report_id"],
            words=alarm,
        )
        self.assertFalse(e1["collapsed"])
        self.assertIsNotNone(e1["emergency"])
        e2 = appeal.open_appeal(
            self.app,
            tenant_id=self.tenant_id,
            by=None,
            report_id=rep["report_id"],
            words=alarm,
        )
        self.assertTrue(e2["collapsed"])
        self.assertEqual(e2["appeal_id"], e1["appeal_id"])
        self.assertEqual(e2["emergency"], e1["emergency"])


if __name__ == "__main__":
    unittest.main()
