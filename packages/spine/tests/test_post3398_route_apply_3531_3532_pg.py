"""Live PG18 ``spine_app`` + ``FORCE RLS`` witnesses for Post-#3398 `route/apply.py` (#3531, #3532, #3641).

Proves end-to-end against real PostgreSQL 18 + ``spine_app`` (``FORCE RLS``):
  1. #3531 lock matrix & exact guards:
       - ``"FOR KEY SHARE"`` is rejected with ``ValueError`` (both ``lock=True``
         and ``lock=False``), and non-bool ``lock``/``check_door`` are rejected
         before SQL, leaving connections ``IDLE``.
       - ``_intake_distress_engaged(..., lock=True, lock_mode="FOR SHARE",
         check_door=True)`` holds a real PostgreSQL ``FOR SHARE`` row lock on
         ``spine.cards`` that blocks a concurrent ``UPDATE spine.cards SET
         overlay = 'engaged'`` (``LockNotAvailable`` under ``lock_timeout``),
         closing the #2581 3-statement drain tear.
       - Under both ``lock_mode="FOR SHARE"`` and ``lock_mode="FOR NO KEY UPDATE"``
         with ``check_door=True``, a concurrent ``INSERT INTO spine.reports
         (..., intake_priority='tripwire_lexicon')`` (which succeeds under both
         lock modes because PostgreSQL's FK check only takes ``FOR KEY SHARE``)
         landing between Stmt 2 and ``_an_alarm_waits()`` is caught by the
         post-``member_web`` ``spine.reports`` re-check and returns ``True``.
  2. #3532 pre-tx callbacks, 0107/0109 ``_actor.ref``, and zero raw reflection:
       - ``route_card(..., on_distress=True)`` on a distressed ``triaged`` card
         raises ``TypeError`` BEFORE committing, leaving ``spine.cards.base ==
         'triaged'``, 0 rows in ``spine.event_staging``, and connection ``IDLE``.
       - ``commit_action(..., belt=True)`` raises ``TypeError`` BEFORE acquiring
         row locks or updating ``spine.cards``, leaving connection ``IDLE``.
       - ``commit_action()`` with newline, ANSI escape, or RLO bidi override in
         ``_actor.ref`` raises ``ValueError`` before writing ``spine.cards`` or
         ``spine.event_staging``.
       - ``commit_action()`` with a secret string in ``_actor.type`` raises
         ``ValueError`` without echoing the secret and with 0 writes.
       - Positive control: lawful ``route_card(..., on_distress=cb)`` commits
         ``active`` + ``route.resolved`` with ``intake_distress: true`` and runs
         ``cb()`` exactly once post-commit.

Fictional data only (``@example.edu``, synthetic UUIDs, fixed UTC timestamps).
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import pathlib
import sys
from types import SimpleNamespace
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine.route import apply as apply_mod  # noqa: E402
from packages.spine.statespec.model import Base, CardState  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402


T1 = db_util.TENANT
NOW = datetime(2026, 12, 19, 4, 30, tzinfo=timezone.utc)


def _open_app_conn(tenant_id: str = T1, *, autocommit: bool = False):
    dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
    conn = psycopg.connect(dsn, autocommit=True)
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
    if not autocommit:
        conn.autocommit = False
    return conn


class Post3398RouteApply3531And3532PgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)

    def _seed_card(
        self,
        *,
        base: str = "triaged",
        intake_priority: str = "normal",
        waiting_alarm: bool = False,
    ) -> str:
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            card_id = str(
                cur.execute(
                    "INSERT INTO spine.cards (tenant_id, base, resolve, protect, overlay) "
                    "VALUES (%s, %s, 'none', 'none', 'none') RETURNING card_id",
                    (T1, base),
                ).fetchone()[0]
            )
            report_id = str(
                cur.execute(
                    "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                    "verification_tier, intake_priority, shield_level, content_text, provenance) "
                    "VALUES (%s, %s, 'member_web', 'unverified', %s, 'default', "
                    "'Fictional accessibility report at aspen west door.', "
                    "'{\"source\":\"member_web\"}'::jsonb) RETURNING report_id",
                    (T1, card_id, intake_priority),
                ).fetchone()[0]
            )
            if waiting_alarm:
                cur.execute(
                    "INSERT INTO spine.intake_overflow (tenant_id, payload, priority) "
                    "VALUES (%s, %s::jsonb, 'tripwire_lexicon')",
                    (
                        T1,
                        json.dumps(
                            {
                                "source_channel": "member_web",
                                "appeal": {"report_id": report_id},
                                "note": "fictional waiting alarm 3531",
                            }
                        ),
                    ),
                )
        return card_id

    def test_3531_for_key_share_refused_and_for_share_blocks_concurrent_overlay_update(self):
        card_id = self._seed_card(base="triaged", intake_priority="normal")
        conn1 = _open_app_conn(T1, autocommit=False)
        self.addCleanup(conn1.close)
        conn2 = _open_app_conn(T1, autocommit=False)
        self.addCleanup(conn2.close)

        # Refused pre-SQL on both lock=True and lock=False, leaving conn1 IDLE
        with conn1.cursor() as cur1:
            for kw in (
                dict(lock=True, lock_mode="FOR KEY SHARE", check_door=True),
                dict(lock=False, lock_mode="FOR KEY SHARE", check_door=True),
                dict(lock=0, lock_mode="FOR SHARE", check_door=True),
                dict(lock=True, lock_mode="FOR SHARE", check_door=0),
            ):
                with self.subTest(kwargs=kw):
                    with self.assertRaises(ValueError):
                        apply_mod._intake_distress_engaged(cur1, T1, card_id, **kw)
        self.assertEqual(conn1.info.transaction_status, TransactionStatus.IDLE)

        # Real PG18 lock matrix proof: FOR SHARE held by conn1 blocks concurrent
        # UPDATE spine.cards SET overlay = 'engaged' on conn2 (no #2581 tear).
        with conn1.transaction(), conn1.cursor() as cur1:
            self.assertIs(
                apply_mod._intake_distress_engaged(
                    cur1, T1, card_id, lock=True, lock_mode="FOR SHARE", check_door=True
                ),
                False,
            )
            with self.assertRaises(psycopg.errors.LockNotAvailable):
                with conn2.transaction(), conn2.cursor() as cur2:
                    cur2.execute("SET LOCAL lock_timeout = '250ms'")
                    cur2.execute(
                        "UPDATE spine.cards SET overlay = 'engaged' "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (T1, card_id),
                    )
        self.assertEqual(conn1.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(conn2.info.transaction_status, TransactionStatus.IDLE)

    def test_3531_post_member_web_reports_recheck_catches_concurrent_tripwire_insert(self):
        for mode in ("FOR SHARE", "FOR NO KEY UPDATE"):
            with self.subTest(lock_mode=mode):
                card_id = self._seed_card(base="triaged", intake_priority="normal")
                conn1 = _open_app_conn(T1, autocommit=False)
                self.addCleanup(conn1.close)
                conn2 = _open_app_conn(T1, autocommit=True)
                self.addCleanup(conn2.close)

                real_alarm_waits = apply_mod._an_alarm_waits
                inserted_concurrently: list[bool] = []

                def inject_tripwire_before_door(cur, tid, cid):
                    # Runs AFTER Stmt 1 (card locked FOR SHARE / FOR NO KEY UPDATE)
                    # and AFTER Stmt 2 (reports saw only 'normal'), BEFORE door lock.
                    with conn2.cursor() as cur2:
                        cur2.execute("SET lock_timeout = '3s'")
                        cur2.execute(
                            "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                            "verification_tier, intake_priority, shield_level, content_text, "
                            "provenance) VALUES (%s, %s, 'member_web', 'unverified', "
                            "'tripwire_lexicon', 'default', "
                            "'Fictional concurrent emergency smoke report.', "
                            "'{\"source\":\"member_web\"}'::jsonb)",
                            (T1, card_id),
                        )
                    inserted_concurrently.append(True)
                    return real_alarm_waits(cur, tid, cid)

                with mock.patch.object(
                    apply_mod, "_an_alarm_waits", side_effect=inject_tripwire_before_door
                ):
                    with conn1.transaction(), conn1.cursor() as cur1:
                        got = apply_mod._intake_distress_engaged(
                            cur1, T1, card_id, lock=True, lock_mode=mode, check_door=True
                        )
                self.assertEqual(inserted_concurrently, [True])
                self.assertIs(got, True)
                self.assertEqual(conn1.info.transaction_status, TransactionStatus.IDLE)

    def test_3532_pre_tx_callbacks_and_actor_guards_leave_card_unmodified(self):
        distressed_card_id = self._seed_card(base="triaged", waiting_alarm=True)
        calm_card_id = self._seed_card(base="triaged", waiting_alarm=False)
        app = _open_app_conn(T1, autocommit=False)
        self.addCleanup(app.close)

        def card_and_staging(cid: str):
            with self.su_conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                base = cur.execute(
                    "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                    (T1, cid),
                ).fetchone()[0]
                staged = cur.execute(
                    "SELECT count(*) FROM spine.event_staging "
                    "WHERE tenant_id = %s AND card_id = %s",
                    (T1, cid),
                ).fetchone()[0]
                return base, staged

        # 1. Non-callable on_distress rejected pre-tx: distressed card NOT stranded
        with self.assertRaises(TypeError):
            apply_mod.route_card(
                app,
                tenant_id=T1,
                card_id=distressed_card_id,
                issue_class="access.entrance",
                entities=["asset-opener-aspen-w"],
                urgency="low",
                calendar_window="business_hours",
                now=NOW,
                on_distress=True,
            )
        self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(card_and_staging(distressed_card_id), ("triaged", 0))

        # 2. Non-callable belt rejected pre-lock
        with self.assertRaises(TypeError):
            apply_mod.commit_action(
                app,
                T1,
                distressed_card_id,
                "routing_success",
                {"_actor": {"type": "system_job", "ref": "route.resolve"}},
                expect_base="triaged",
                belt=True,
            )
        self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(card_and_staging(distressed_card_id), ("triaged", 0))

        # 3. 0107/0109 controls in _actor.ref refused pre-write (on a calm card
        #    so early_not_campus passes #690 hold and reaches _prepare_staged_payload)
        for bad_ref in ("dean-rivera\nforged", "dean-\x1b[31m-ansi", "dean-\u202e-rlo"):
            with self.subTest(bad_ref=repr(bad_ref)):
                with self.assertRaises(ValueError) as ctx_ref:
                    apply_mod.commit_action(
                        app,
                        T1,
                        calm_card_id,
                        "early_not_campus",
                        {"_actor": {"type": "human", "ref": bad_ref}},
                        expect_base="triaged",
                    )
                self.assertNotIsInstance(ctx_ref.exception, apply_mod.ActionRefused)
                self.assertNotIn(bad_ref, str(ctx_ref.exception))
                self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)
                self.assertEqual(card_and_staging(calm_card_id), ("triaged", 0))

        # 4. Raw _actor.type secret NOT reflected into ValueError, 0 writes
        secret = "SECRET_PG_ACTOR_TYPE_3532"
        with self.assertRaises(ValueError) as ctx:
            apply_mod.commit_action(
                app,
                T1,
                calm_card_id,
                "routing_success",
                {"_actor": {"type": secret, "ref": "dean-rivera"}},
                expect_base="triaged",
            )
        self.assertNotIsInstance(ctx.exception, apply_mod.ActionRefused)
        self.assertNotIn(secret, str(ctx.exception))
        self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(card_and_staging(calm_card_id), ("triaged", 0))

        # 5. Positive control: lawful route_card with callable on_distress commits cleanly
        called: list[bool] = []
        apply_mod.route_card(
            app,
            tenant_id=T1,
            card_id=distressed_card_id,
            issue_class="access.entrance",
            entities=["asset-opener-aspen-w"],
            urgency="low",
            calendar_window="business_hours",
            now=NOW,
            on_distress=lambda: called.append(True),
        )
        self.assertEqual(called, [True])
        self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(card_and_staging(distressed_card_id), ("active", 1))

    def test_3641_write_and_read_entry_points_fail_closed_on_inerror_and_closed_live_pg(self):
        card_id = self._seed_card(base="triaged", waiting_alarm=False)
        exc_card_id = self._seed_card(base="routing_exception", waiting_alarm=False)

        # 1. Aborted INERROR connection fails closed across commit_action, route_card, override, _card_is_elevated
        app = _open_app_conn(T1, autocommit=False)
        self.addCleanup(app.close)
        try:
            with app.cursor() as cur:
                cur.execute("SELECT 1 / 0")
        except psycopg.errors.DivisionByZero:
            pass
        self.assertEqual(app.info.transaction_status, TransactionStatus.INERROR)

        with self.assertRaises(RuntimeError):
            apply_mod._card_is_elevated(app, T1, card_id)
        with self.assertRaises(RuntimeError):
            apply_mod.commit_action(
                app,
                T1,
                card_id,
                "routing_success",
                {"_actor": {"type": "system_job", "ref": "route.resolve"}},
                expect_base="triaged",
            )
        with self.assertRaises(RuntimeError):
            apply_mod.route_card(
                app,
                tenant_id=T1,
                card_id=card_id,
                issue_class="access.entrance",
                entities=["asset-opener-aspen-w"],
                urgency="low",
                calendar_window="business_hours",
                now=NOW,
            )
        with self.assertRaises(RuntimeError):
            apply_mod.override(
                app,
                tenant_id=T1,
                card_id=exc_card_id,
                owner_ref="seat-aspen-ops",
                actor_ref="dean-rivera",
                reason="manual desk placement",
            )
        app.rollback()
        self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)

        # 2. Closed connection fails closed with RuntimeError across all four entry points
        closed_app = _open_app_conn(T1, autocommit=False)
        closed_app.close()
        with self.assertRaises(RuntimeError):
            apply_mod._card_is_elevated(closed_app, T1, card_id)
        with self.assertRaises(RuntimeError):
            apply_mod.commit_action(
                closed_app,
                T1,
                card_id,
                "routing_success",
                {"_actor": {"type": "system_job", "ref": "route.resolve"}},
                expect_base="triaged",
            )
        with self.assertRaises(RuntimeError):
            apply_mod.route_card(
                closed_app,
                tenant_id=T1,
                card_id=card_id,
                issue_class="access.entrance",
                entities=["asset-opener-aspen-w"],
                urgency="low",
                calendar_window="business_hours",
                now=NOW,
            )
        with self.assertRaises(RuntimeError):
            apply_mod.override(
                closed_app,
                tenant_id=T1,
                card_id=exc_card_id,
                owner_ref="seat-aspen-ops",
                actor_ref="dean-rivera",
                reason="manual desk placement",
            )

    def test_3641_payload_before_the_try_and_commit_action_fail_closed_on_unhealthy_live_pg(self):
        waiting_card_id = self._seed_card(base="triaged", waiting_alarm=True)
        before = CardState(base=Base.TRIAGED)

        def card_and_staging(cid: str):
            with self.su_conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                base = cur.execute(
                    "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                    (T1, cid),
                ).fetchone()[0]
                staged = cur.execute(
                    "SELECT count(*) FROM spine.event_staging "
                    "WHERE tenant_id = %s AND card_id = %s",
                    (T1, cid),
                ).fetchone()[0]
                return base, staged

        # 1. Direct _payload_before_the_try with unhealthy connections raises RuntimeError
        #    immediately (never swallowed into _Early.error) and never calls payload(before).
        inerror_app = _open_app_conn(T1, autocommit=False)
        self.addCleanup(inerror_app.close)
        try:
            with inerror_app.cursor() as cur:
                cur.execute("SELECT 1 / 0")
        except psycopg.errors.DivisionByZero:
            pass
        self.assertEqual(inerror_app.info.transaction_status, TransactionStatus.INERROR)

        closed_app = _open_app_conn(T1, autocommit=False)
        closed_app.close()

        healthy_for_stub = _open_app_conn(T1, autocommit=False)
        self.addCleanup(healthy_for_stub.close)
        missing_tx_conn = SimpleNamespace(
            closed=healthy_for_stub.closed,
            broken=healthy_for_stub.broken,
            autocommit=healthy_for_stub.autocommit,
            info=healthy_for_stub.info,
            cursor=healthy_for_stub.cursor,
        )

        for label, bad_conn in (
            ("conn_none", None),
            ("closed_pg", closed_app),
            ("inerror_pg", inerror_app),
            ("missing_transaction", missing_tx_conn),
        ):
            payload_called: list[bool] = []

            def _payload(_state):
                payload_called.append(True)
                return {"_actor": {"type": "human", "ref": "dean-rivera"}}

            with self.subTest(direct=label):
                with self.assertRaises(RuntimeError):
                    apply_mod._payload_before_the_try(
                        bad_conn, "early_not_campus", None, None, _payload, before
                    )
                self.assertEqual(payload_called, [])
        inerror_app.rollback()

        # 2. Through commit_action() when _an_alarm_waits() would return True (live waiting
        #    alarm or patched True) or None (door busy), an INERROR or closed connection at
        #    _payload_before_the_try propagates RuntimeError instead of being suppressed by
        #    ActionRefused.
        for alarm_label, alarm_mode in (
            ("live_waiting_alarm", "LIVE"),
            ("alarm_waits_true", True),
            ("door_busy_none", None),
        ):
            for deg_label in ("inerror", "closed"):
                with self.subTest(alarm=alarm_label, degradation=deg_label):
                    app = _open_app_conn(T1, autocommit=False)
                    self.addCleanup(app.close)
                    payload_called: list[bool] = []

                    def _payload(_state):
                        payload_called.append(True)
                        return {"_actor": {"type": "human", "ref": "dean-rivera"}}

                    def _degrade_belt(_state):
                        if deg_label == "inerror":
                            try:
                                with app.cursor() as bcur:
                                    bcur.execute("SELECT 1 / 0")
                            except psycopg.errors.DivisionByZero:
                                pass
                            self.assertEqual(
                                app.info.transaction_status, TransactionStatus.INERROR
                            )
                        else:
                            app.close()
                        return True

                    if alarm_mode == "LIVE":
                        with self.assertRaises(RuntimeError):
                            apply_mod.commit_action(
                                app,
                                T1,
                                waiting_card_id,
                                "early_not_campus",
                                _payload,
                                expect_base="triaged",
                                belt=_degrade_belt,
                            )
                    else:
                        with mock.patch.object(
                            apply_mod, "_an_alarm_waits", return_value=alarm_mode
                        ) as alarm_spy:
                            with self.assertRaises(RuntimeError):
                                apply_mod.commit_action(
                                    app,
                                    T1,
                                    waiting_card_id,
                                    "early_not_campus",
                                    _payload,
                                    expect_base="triaged",
                                    belt=_degrade_belt,
                                )
                            alarm_spy.assert_not_called()

                    self.assertEqual(payload_called, [])
                    if deg_label == "inerror":
                        self.assertEqual(
                            app.info.transaction_status, TransactionStatus.IDLE
                        )
                    self.assertEqual(card_and_staging(waiting_card_id), ("triaged", 0))


if __name__ == "__main__":
    unittest.main()
