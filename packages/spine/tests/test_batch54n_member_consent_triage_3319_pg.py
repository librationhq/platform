"""Batch 54N (#3319 [P0]) — live PG18 regression tests under restricted
`spine_app` (NOSUPERUSER, NOBYPASSRLS) + `FORCE ROW LEVEL SECURITY`.

Verifies against real PostgreSQL 18 with fictional campuses, `@example.edu`
addresses, and concrete dialable fictional numbers (`+12015550161`,
`+12015550162`):
  1. `consent_commands.stop_all`:
     - Canonical `require_canonical_uuid` strictly first (defeating
       `CrossTenantStr`, `UUID` subclasses, and `urn:uuid:` PG `22P02`).
     - `assert_session_tenant` strictly before endpoint validation.
     - Exact `str` / visible single-line endpoint guard, canonical UUID binding,
       and `INERROR`/closed `RuntimeError` hygiene.
  2. `member_sign_in` (`request`, `lane`, `_one`, `_check`, `_settle`, `_done`):
     - Canonical `require_canonical_uuid` strictly first across all DB entry
       points; `assert_session_tenant` before secondary checks/locks/freeze/
       stale/secret; canonical `handle_mac` & `code_mac`.
     - Zero `autocommit=False IDLE -> INTRANS` leaks on `request()` and
       `lane()` (non-fictional, unconfigured, mismatched tenant, success),
       preserving caller `INTRANS` and failing closed on `INERROR`.
  3. `triage.order.triage_order`:
     - Canonical `require_canonical_uuid` first, `assert_session_tenant` before
       `limit` validation, `REPEATABLE READ, READ ONLY` snapshot on
       `autocommit=False IDLE` with zero `INTRANS` leak, preserving caller
       `INTRANS`, and failing closed on `INERROR`.
  4. `triage.ratify` (`ratify`, `dispose_not_campus`):
     - Canonical `tenant_id` first, `assert_session_tenant` before secondary
       validation (`card_id`, `urgency`, `actor_ref`, `reason`, `entity_ref`,
       `issue_class`, `safety_adjacent`), `card_id` canonicalized after
       tenancy (defeating `urn:uuid:` PG `22P02`).
     - Defeats `EvilUrgencyStr("P99_FORGED_URGENCY")` matching `"routine"` via
       `__eq__` and non-exact `str` subclasses / control characters so zero
       forged rows enter immutable `spine.event_staging`.
     - Zero `INTRANS` leaks on `autocommit=False IDLE` and `INERROR` refusal.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import os
import pathlib
import sys
import unittest
from unittest import mock
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine import consent_commands as cc  # noqa: E402
from packages.spine import member_sign_in as ms  # noqa: E402
from packages.spine.notify.budget import SendBudget  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.triage import order as triage_order_mod  # noqa: E402
from packages.spine.triage import ratify as ratify_mod  # noqa: E402

T1_FICT = "00000000-0000-4000-8000-0000000054f1"
T2_OTHER = "00000000-0000-4000-8000-0000000054f2"
T3_REAL = "00000000-0000-4000-8000-0000000054f3"
SECRET = "fictional-batch54n-pg-session-secret-3319"
PHONE_STOP = "+12015550161"
PHONE_SIGNIN = "+12015550162"
NOW = datetime(2026, 12, 16, 1, 0, 0, tzinfo=timezone.utc)
CHALLENGE_HASH = hashlib.sha256(b"fictional-pg-challenge-54n").digest()


class _CrossTenantStr(str):
    def __new__(cls, first: str, second: str):
        obj = super().__new__(cls, second)
        obj._first = first
        obj._second = second
        obj._calls = 0
        return obj

    def __str__(self) -> str:
        self._calls += 1
        return self._first if self._calls == 1 else self._second


class _EvilUuidSub(uuid.UUID):
    pass


class _EvilStrSub(str):
    pass


class _EvilUrgencyStr(str):
    def __eq__(self, other: object) -> bool:
        if other == "routine":
            return True
        return super().__eq__(other)

    def __hash__(self) -> int:
        return hash("routine")


class _VirtualClock:
    def __init__(self) -> None:
        self.t = 1000.0

    def __call__(self) -> float:
        return self.t


class _RecordingAdapter:
    wire = "fake"

    def __init__(self) -> None:
        self.sent: list[tuple[str, str, str]] = []

    def open_send(self, *, endpoint: str, body: str, client_ref: str):
        outer = self

        class _Open:
            def send(self) -> str:
                outer.sent.append((endpoint, body, client_ref))
                return "SM" + "0" * 32

            def close(self) -> None:
                pass

        return _Open()


class Batch54nMemberConsentTriage3319PgTest(unittest.TestCase):
    """Live PG18 witnesses under restricted `spine_app` + `FORCE RLS`."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)

        with cls.su_conn.cursor() as cur:
            for tid, slug, name, synthetic in (
                (T1_FICT, "batch54n-fict", "Batch 54N Fictional Campus", True),
                (T2_OTHER, "batch54n-other", "Batch 54N Other Campus", True),
                (T3_REAL, "batch54n-real", "Batch 54N Non-Fictional Campus", False),
            ):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                    "VALUES (%s, %s, %s, %s) ON CONFLICT (tenant_id) DO NOTHING",
                    (tid, slug, name, synthetic),
                )

    def _app_conn(self, tenant_id: str | None = T1_FICT, *, autocommit: bool = True):
        dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
        conn = psycopg.connect(dsn, autocommit=autocommit)
        self.addCleanup(conn.close)
        if tenant_id is not None:
            if autocommit:
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,)
                    )
            else:
                with conn.transaction(), conn.cursor() as cur:
                    cur.execute(
                        "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,)
                    )
        return conn

    def _enter_inerror(self, conn) -> None:
        with self.assertRaises(psycopg.errors.DivisionByZero):
            with conn.cursor() as cur:
                cur.execute("SELECT 1 / 0")
        self.assertEqual(conn.info.transaction_status, TransactionStatus.INERROR)

    def test_pg_consent_commands_stop_all_tenancy_canonical_and_hygiene(self):
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1_FICT,))
            for channel, ep in (("sms", PHONE_STOP), ("email", "m54n-stop@example.edu")):
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                    "channel, endpoint, source, as_of, mirrored_at) "
                    "VALUES (%s, 'm54n-stop-1', %s, %s, 'sis.contacts', %s, %s)",
                    (T1_FICT, channel, ep, NOW - timedelta(hours=1), NOW),
                )

        app = self._app_conn(T1_FICT, autocommit=False)
        for bad_tid in (
            _CrossTenantStr(T1_FICT, T2_OTHER),
            _EvilUuidSub(T1_FICT),
            f"urn:uuid:{T1_FICT}",
        ):
            with app.cursor() as cur:
                with self.assertRaises(ValueError):
                    cc.stop_all(cur, bad_tid, PHONE_STOP)
        self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)

        # Wrong session tenant refuses BEFORE endpoint validation!
        wrong = self._app_conn(T2_OTHER, autocommit=True)
        with wrong.cursor() as cur:
            with self.assertRaisesRegex(ValueError, "different campus"):
                cc.stop_all(cur, T1_FICT, _EvilStrSub(PHONE_STOP))

        # Valid tenant refuses str subclass & newline endpoint with zero writes
        with app.transaction(), app.cursor() as cur:
            for bad_ep in (_EvilStrSub(PHONE_STOP), f"{PHONE_STOP}\n", ""):
                with self.assertRaises(ValueError):
                    cc.stop_all(cur, T1_FICT, bad_ep)
        self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)

        # INERROR fails closed with RuntimeError
        err_conn = self._app_conn(T1_FICT, autocommit=False)
        self._enter_inerror(err_conn)
        with err_conn.cursor() as cur:
            with self.assertRaises(RuntimeError):
                cc.stop_all(cur, T1_FICT, PHONE_STOP)
        err_conn.rollback()

        # Braced uppercase tenant_id succeeds under spine_app + FORCE RLS
        with app.transaction(), app.cursor() as cur:
            cc.stop_all(cur, f"{{{T1_FICT.upper()}}}", PHONE_STOP)
        self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)

        with app.transaction(), app.cursor() as cur:
            cur.execute(
                "SELECT channel, opted_out, source FROM spine.member_contacts "
                "WHERE tenant_id = %s AND member_ref = 'm54n-stop-1' "
                "AND superseded_at IS NULL ORDER BY channel",
                (T1_FICT,),
            )
            live = cur.fetchall()
            cur.execute(
                "SELECT suppressed, source FROM spine.channel_suppressions "
                "WHERE tenant_id = %s AND channel = 'sms' AND endpoint = %s "
                "AND superseded_at IS NULL",
                (T1_FICT, PHONE_STOP),
            )
            supp = cur.fetchone()
        self.assertEqual(
            live,
            [
                ("email", True, "member_sms_stop_all"),
                ("sms", True, "member_sms_stop_all"),
            ],
        )
        self.assertEqual(supp, (True, "sms_stop_all"))

    def test_pg_member_sign_in_tenancy_canonical_mac_and_zero_intrans_leak(self):
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1_FICT,))
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, "
                "relation, valid_from, source, as_of) "
                "VALUES (%s, 'm54n-signin-1', 'space-54n-hall', 'residence', "
                "now() - interval '7 days', 'sis.housing', now() - interval '1 hour')",
                (T1_FICT,),
            )
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, "
                "endpoint, source, as_of, mirrored_at) "
                "VALUES (%s, 'm54n-signin-1', 'sms', %s, 'sis.contacts', "
                "now() - interval '30 minutes', now())",
                (T1_FICT, PHONE_SIGNIN),
            )

        with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET}):
            app = self._app_conn(T1_FICT, autocommit=False)
            # 1) Adversarial tenant_id refused before any SQL, stays IDLE
            for bad_tid in (
                _CrossTenantStr(T1_FICT, T2_OTHER),
                _EvilUuidSub(T1_FICT),
                f"urn:uuid:{T1_FICT}",
            ):
                with self.assertRaises(ValueError):
                    ms.request(
                        app,
                        tenant_id=bad_tid,
                        challenge_hash=CHALLENGE_HASH,
                        endpoint=PHONE_SIGNIN,
                    )
                self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)

            # 2a) #3686: unset secret refuses pre-tx & stays IDLE
            wrong = self._app_conn(T2_OTHER, autocommit=False)
            with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": ""}):
                with self.assertRaisesRegex(ValueError, "SPINE_SESSION_SECRET"):
                    ms.request(
                        wrong,
                        tenant_id=T1_FICT,
                        challenge_hash=CHALLENGE_HASH,
                        endpoint=PHONE_SIGNIN,
                    )
            self.assertEqual(wrong.info.transaction_status, TransactionStatus.IDLE)

            # 2b) Valid secret + wrong session tenant refuses tenancy & stays IDLE
            with self.assertRaisesRegex(ValueError, "different campus"):
                ms.request(
                    wrong,
                    tenant_id=T1_FICT,
                    challenge_hash=CHALLENGE_HASH,
                    endpoint=PHONE_SIGNIN,
                )
            self.assertEqual(wrong.info.transaction_status, TransactionStatus.IDLE)

            # 3) Uppercase tenant_id in request() commits cleanly, returns IDLE, canonical MAC
            ms.request(
                app,
                tenant_id=T1_FICT.upper(),
                challenge_hash=CHALLENGE_HASH,
                endpoint=PHONE_SIGNIN,
            )
            self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)
            expected_mac = ms.handle_mac(SECRET.encode(), T1_FICT, PHONE_SIGNIN)
            with app.transaction(), app.cursor() as cur:
                cur.execute(
                    "SELECT state FROM spine.member_sign_ins "
                    "WHERE tenant_id = %s AND handle_mac = %s",
                    (T1_FICT, expected_mac),
                )
                self.assertEqual(cur.fetchone(), ("queued",))

            # 4) lane() on non-fictional campus with autocommit=False, IDLE -> zero INTRANS leak
            real_conn = self._app_conn(T3_REAL, autocommit=False)
            out_real = ms.lane(
                real_conn,
                tenant_id=T3_REAL.upper(),
                adapter=_RecordingAdapter(),
                budget=SendBudget(5.0, clock=_VirtualClock()),
            )
            self.assertEqual(out_real, {"enclosure": "not_fictional"})
            self.assertEqual(real_conn.info.transaction_status, TransactionStatus.IDLE)

            # 5) lane() with caller-owned INTRANS preserves INTRANS cleanly
            with real_conn.transaction():
                self.assertEqual(
                    real_conn.info.transaction_status, TransactionStatus.INTRANS
                )
                self.assertEqual(
                    ms.lane(
                        real_conn,
                        tenant_id=T3_REAL,
                        adapter=_RecordingAdapter(),
                        budget=SendBudget(5.0, clock=_VirtualClock()),
                    ),
                    {"enclosure": "not_fictional"},
                )
                self.assertEqual(
                    real_conn.info.transaction_status, TransactionStatus.INTRANS
                )
            self.assertEqual(real_conn.info.transaction_status, TransactionStatus.IDLE)

            # 6) _check() with wrong session tenant refuses BEFORE stale/lock/freeze
            with wrong.transaction(), wrong.cursor() as cur:
                with self.assertRaisesRegex(ValueError, "different campus"):
                    ms._check(
                        cur,
                        T1_FICT,
                        ("queued", CHALLENGE_HASH, expected_mac, [], True),
                    )
            self.assertEqual(wrong.info.transaction_status, TransactionStatus.IDLE)

            # 7) Hostile tried / contact_ids / _settle where / code_mac len != 32 refused
            with self.assertRaises(ValueError):
                ms._one(
                    app,
                    T1_FICT,
                    SECRET.encode(),
                    _RecordingAdapter(),
                    [f"urn:uuid:{T1_FICT}"],
                    [],
                )
            self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)
            with app.transaction(), app.cursor() as cur:
                with self.assertRaises(ValueError):
                    ms._check(
                        cur,
                        T1_FICT,
                        ("queued", CHALLENGE_HASH, expected_mac, [f"urn:uuid:{T1_FICT}"], False),
                    )
                with self.assertRaises(ValueError):
                    ms._settle(cur, T1_FICT, "stale", "OR 1=1")
            self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)
            with self.assertRaisesRegex(ValueError, "32"):
                ms.code_mac(SECRET.encode(), T1_FICT, b"short", "12345678")

            # 8) INERROR fails closed with RuntimeError
            err_conn = self._app_conn(T1_FICT, autocommit=False)
            self._enter_inerror(err_conn)
            with self.assertRaises(RuntimeError):
                ms.lane(
                    err_conn,
                    tenant_id=T1_FICT,
                    adapter=_RecordingAdapter(),
                    budget=SendBudget(5.0, clock=_VirtualClock()),
                )
            err_conn.rollback()

            # 9) End-to-end lane() on fictional campus sends once cleanly and returns IDLE
            adapter = _RecordingAdapter()
            out_sent = ms.lane(
                app,
                tenant_id=f"{{{T1_FICT.upper()}}}",
                adapter=adapter,
                budget=SendBudget(5.0, clock=_VirtualClock()),
            )
            self.assertEqual(out_sent, {"sent": 1})
            self.assertEqual(len(adapter.sent), 1)
            self.assertEqual(adapter.sent[0][0], PHONE_SIGNIN)
            self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)

    def test_pg_triage_order_tenancy_canonical_and_repeatable_read_hygiene(self):
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1_FICT,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triage_review') "
                "RETURNING card_id",
                (T1_FICT,),
            )
            card_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                "reporter_ref, verification_tier, content_text, provenance, "
                "intake_priority) VALUES (%s, %s, 'member_web', "
                "'order54n@example.edu', 'unverified', "
                "'fictional gas smell report', '{}', 'tripwire_lexicon')",
                (T1_FICT, card_id),
            )

        app = self._app_conn(T1_FICT, autocommit=False)
        # 1) Adversarial tenant_id refused cleanly (never PG 22P02) and stays IDLE
        for bad_tid in (
            _CrossTenantStr(T1_FICT, T2_OTHER),
            _EvilUuidSub(T1_FICT),
            f"urn:uuid:{T1_FICT}",
        ):
            with self.assertRaises(ValueError):
                triage_order_mod.triage_order(app, tenant_id=bad_tid)
            self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)

        # 2) Wrong session tenant refuses BEFORE limit validation and stays IDLE
        wrong = self._app_conn(T2_OTHER, autocommit=False)
        with self.assertRaisesRegex(ValueError, "different campus"):
            triage_order_mod.triage_order(wrong, tenant_id=T1_FICT, limit=0)
        self.assertEqual(wrong.info.transaction_status, TransactionStatus.IDLE)

        # 3) Bad limit raises ValueError and stays IDLE
        with self.assertRaises(ValueError):
            triage_order_mod.triage_order(app, tenant_id=T1_FICT, limit=0)
        self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)

        # 4) Braced uppercase tenant_id succeeds on autocommit=False IDLE with zero leak
        ordered = triage_order_mod.triage_order(
            app, tenant_id=f"{{{T1_FICT.upper()}}}", limit=50
        )
        self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)
        ids = [r["card_id"] for r in ordered]
        self.assertIn(card_id, ids)

        # 5) Preserves caller-owned INTRANS cleanly
        with app.transaction():
            self.assertEqual(app.info.transaction_status, TransactionStatus.INTRANS)
            ordered2 = triage_order_mod.triage_order(app, tenant_id=T1_FICT)
            self.assertIn(card_id, [r["card_id"] for r in ordered2])
            self.assertEqual(app.info.transaction_status, TransactionStatus.INTRANS)
        self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)

        # 6) INERROR fails closed with RuntimeError
        err_conn = self._app_conn(T1_FICT, autocommit=False)
        self._enter_inerror(err_conn)
        with self.assertRaises(RuntimeError):
            triage_order_mod.triage_order(err_conn, tenant_id=T1_FICT)
        err_conn.rollback()

    def test_pg_triage_ratify_and_dispose_tenancy_evil_urgency_and_canonical_ids(self):
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1_FICT,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triage_review') "
                "RETURNING card_id",
                (T1_FICT,),
            )
            card_r = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triage_review') "
                "RETURNING card_id",
                (T1_FICT,),
            )
            card_d = str(cur.fetchone()[0])

        app = self._app_conn(T1_FICT, autocommit=False)
        wrong = self._app_conn(T2_OTHER, autocommit=False)

        # 1) Wrong session tenant refuses BEFORE secondary validation (card_id/urgency/etc.)
        with self.assertRaisesRegex(ValueError, "different campus"):
            ratify_mod.ratify(
                wrong,
                tenant_id=T1_FICT,
                card_id=f"urn:uuid:{card_r}",
                issue_class="access.egress_blocked",
                entity_ref="space-54n-east",
                urgency=_EvilUrgencyStr("P99_FORGED_URGENCY"),
                safety_adjacent=False,
                actor_ref="dean-rivera",
                reason="wrong tenant must fail first",
            )
        self.assertEqual(wrong.info.transaction_status, TransactionStatus.IDLE)

        with self.assertRaisesRegex(ValueError, "different campus"):
            ratify_mod.dispose_not_campus(
                wrong,
                tenant_id=T1_FICT,
                card_id=f"urn:uuid:{card_d}",
                actor_ref="",
                reason="",
            )
        self.assertEqual(wrong.info.transaction_status, TransactionStatus.IDLE)

        # 2) EvilUrgencyStr("P99_FORGED_URGENCY"), urn:uuid:, and EvilStrSub refused cleanly
        with self.assertRaises(ValueError):
            ratify_mod.ratify(
                app,
                tenant_id=T1_FICT,
                card_id=card_r,
                issue_class="access.egress_blocked",
                entity_ref="space-54n-east",
                urgency=_EvilUrgencyStr("P99_FORGED_URGENCY"),
                safety_adjacent=False,
                actor_ref="dean-rivera",
                reason="forged urgency must never seal",
            )
        self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)

        with self.assertRaises(ValueError):
            ratify_mod.ratify(
                app,
                tenant_id=T1_FICT,
                card_id=f"urn:uuid:{card_r}",
                issue_class="access.egress_blocked",
                entity_ref="space-54n-east",
                urgency="routine",
                safety_adjacent=False,
                actor_ref="dean-rivera",
                reason="urn card_id must not reach PG 22P02",
            )
        self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)

        with self.assertRaises(ValueError):
            ratify_mod.dispose_not_campus(
                app,
                tenant_id=T1_FICT,
                card_id=f"urn:uuid:{card_d}",
                actor_ref=_EvilStrSub("dean-rivera"),
                reason="urn card_id must not reach PG 22P02",
            )
        self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)

        # Verify ZERO rows were staged into spine.event_staging by refused attempts
        with app.transaction(), app.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = ANY(%s::uuid[])",
                (T1_FICT, [card_r, card_d]),
            )
            self.assertEqual(cur.fetchone()[0], 0)

        # 3) Variant uppercase/braced UUIDs succeed cleanly & seal padded reason verbatim
        padded = "  confirmed by marshal on site  "
        ratify_mod.ratify(
            app,
            tenant_id=T1_FICT.upper(),
            card_id=f"{{{card_r.upper()}}}",
            issue_class="access.egress_blocked",
            entity_ref="space-54n-east",
            urgency="urgent",
            safety_adjacent=True,
            actor_ref="dean-rivera",
            reason=padded,
        )
        self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)

        ratify_mod.dispose_not_campus(
            app,
            tenant_id=uuid.UUID(T1_FICT),
            card_id=card_d.upper(),
            actor_ref="dean-rivera",
            reason="confirmed city sidewalk",
        )
        self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)

        with app.transaction(), app.cursor() as cur:
            cur.execute(
                "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (T1_FICT, card_r),
            )
            self.assertEqual(cur.fetchone(), ("triaged",))
            cur.execute(
                "SELECT literal, payload FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1_FICT, card_r),
            )
            lit, payload = cur.fetchone()
            self.assertEqual(lit, "claim.ratified")
            self.assertEqual(payload["ratification_reason"], padded)
            self.assertEqual(payload["urgency"], "urgent")
            cur.execute(
                "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (T1_FICT, card_d),
            )
            self.assertEqual(cur.fetchone(), ("closed_not_campus",))

        # 4) INERROR fails closed with RuntimeError
        err_conn = self._app_conn(T1_FICT, autocommit=False)
        self._enter_inerror(err_conn)
        with self.assertRaises(RuntimeError):
            ratify_mod.ratify(
                err_conn,
                tenant_id=T1_FICT,
                card_id=card_r,
                issue_class="access.egress_blocked",
                entity_ref="space-54n-east",
                urgency="routine",
                safety_adjacent=False,
                actor_ref="dean-rivera",
                reason="must fail closed on INERROR",
            )
        with self.assertRaises(RuntimeError):
            ratify_mod.dispose_not_campus(
                err_conn,
                tenant_id=T1_FICT,
                card_id=card_d,
                actor_ref="dean-rivera",
                reason="must fail closed on INERROR",
            )
        err_conn.rollback()


if __name__ == "__main__":
    unittest.main()
