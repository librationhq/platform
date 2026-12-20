"""Live PG18 (`spine_app` + `FORCE ROW LEVEL SECURITY`) regression witnesses
for Post-#3551 ride_back.py + verification.py Hardening (Batch 54E + 55G-2).

Closes #3301, #3304, #3445, #3446, #3448, #3450, #3662; Refs #3300, #3302, #3303:
  1. #3301 [P1]: Global acyclic lock order (`operators FOR SHARE ->
     operator_roles SHARE -> cards FOR UPDATE -> reports ORDER BY report_id
     FOR SHARE`) across `verification.attest_verification()` and
     `ride_back.approve()`, deadlock-free alongside `operator_roles ROW
     EXCLUSIVE` writes, plus concurrent retro-elevation serialization on
     `spine.reports FOR SHARE` strictly before `ride_back.attestation_refusal()`.
  2. #3304 [P1]: Superseded or rotated `spine.member_contacts` refuses
     `askable(at="approve"|"send")` (`no_endpoint`) and suppresses via
     `_checked()`/`send_due()` without transmitting to superseded contact (#488).
  3. #3445 [P1]: Lawful approved asks render on `page()` and seal
     `verification.confirmed` on `answer()`; drifted `{place}` or non-`ride_back`
     approval refuses BOTH `page()` (`None`) and `answer()` (`False`, zero writes)
     for `yes`, `no`, and `unsure`.
  4. #3446 [P1]: Lock-wait timestamp witnesses proving post-lock
     `clock_timestamp()` on `ride_back.approve()` (`approvals.approved_at`,
     `ride_back_asks.created_at`), `verification.stage_class_selection()`
     (`event_staging.created_at`), and `ride_back.answer()` (strict
     `post_lock_now < window_ends_at` check + consistent stamping).
  5. #3448 [P1]: `terminal_close_belt()` rejects `IDLE` with `RuntimeError`,
     succeeds inside `INTRANS`, and raises `TerminalCloseRefused` on
     `synthetic=false`.
  6. #3450 [P2]: Terminated backend / closed connection propagates immediately
     out of `_each()`, `housekeep()`, and `send_due()` instead of swallowing
     into `report["errors"]`.
  7. Refs #3300: `send_due()` enforces tenancy before `adapter.wire`, reads
     `adapter.wire` once, and seals the frozen wire name cleanly.
  8. Refs #3302 [P0]: Canonical exact-`str` UUID handling under `spine_app` +
     `FORCE RLS` (uppercase/32-hex/braced/`uuid.UUID` accepted; forged
     `object.__new__(uuid.UUID)`, `CrossTenantStr`, `HostileRepr`, `urn:uuid:`
     refused cleanly with `ValueError` and zero PG `22P02`); `ride_back.approve()`
     enforces tenancy strictly before `approver_ref` validation.
  9. Refs #3303 [P1]: `ride_back.page()` and `ride_back.words()` wrap `IDLE`
     connections (both `autocommit=False` and `autocommit=True`) in ONE
     `REPEATABLE READ, READ ONLY` transaction returning cleanly to `IDLE`
     (no `IDLE -> INTRANS` leak, no cross-statement tearing), while preserving
     caller-owned `INTRANS`.
  10. Closes #3662 [P1]: `ride_back._waiting_alarm_state()` wraps `IDLE`
      connections (both `autocommit=False` and `autocommit=True`) in a clean
      transaction returning to `IDLE` with zero leaked `INTRANS` or
      `{tenant_id}:member_web` shared advisory xact lock, while preserving
      caller-owned `INTRANS`.

Fictional data only (`example.edu`, `555-01xx`, synthetic UUIDs/handles).
"""
from __future__ import annotations

import json
import pathlib
import sys
import threading
import time
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine import ride_back, verification  # noqa: E402
from packages.spine.route.apply import route_card  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-0000000054e9"
GRAPH_RELEASE = "meridian-ridge-graph/v0"
NOW = datetime(2026, 8, 4, 15, 0, tzinfo=timezone.utc)
MIRROR_AT = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
VALID_CODE = "affected_people_unreachable"
EVIDENCE = "Fictional regulated functional test at aspen west entrance (54E)."
WEAKENING = "Fictional: reporter unreachable after contact rotation (54E)."


def _app_conn(tenant_id: str | None = T1, *, autocommit: bool = True):
    """Open a non-superuser `spine_app` connection (FORCE RLS bound)."""
    dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
    conn = psycopg.connect(dsn, autocommit=autocommit)
    if tenant_id is not None:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        if not autocommit:
            conn.commit()
    return conn


def _su_conn(tenant_id: str = T1, *, autocommit: bool = True):
    conn = psycopg.connect(db_util.DSN, autocommit=autocommit)
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
    if not autocommit:
        conn.commit()
    return conn


class _CrossTenantStr(str):
    def __new__(cls, raw: str, spoof: str):
        obj = super().__new__(cls, raw)
        obj._spoof = spoof
        return obj

    def __str__(self) -> str:
        return self._spoof


class _HostileRepr:
    def __repr__(self) -> str:
        raise RuntimeError("HostileRepr.__repr__ must never run")

    def __str__(self) -> str:
        raise RuntimeError("HostileRepr.__str__ must never run")


class _CapturingSmsAdapter:
    def __init__(self, wire: str = "fictional_sms_54e_pg"):
        self.wire = wire
        self.sent: list[dict] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        self.sent.append({"endpoint": endpoint, "body": body, "client_ref": client_ref})
        return f"SM-54e-pg-{len(self.sent)}"


class Post3551RideBackVerificationPgTest(unittest.TestCase):
    """Live PG18 `spine_app` + `FORCE RLS` witnesses for Batch 54E + 55G-2."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.su_conn = _su_conn(T1, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)
        with cls.su_conn.cursor() as cur:
            cur.execute("SELECT timezone FROM spine.tenants WHERE tenant_id = %s", (T1,))
            cls._orig_tz = cur.fetchone()[0]
            cur.execute("SELECT value FROM spine.send_policy WHERE policy_key = 'quiet_hours'")
            cls._orig_quiet = cur.fetchone()[0]

        def _restore_tenant_policy():
            with cls.su_conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.tenants SET synthetic = true, timezone = %s "
                    "WHERE tenant_id = %s",
                    (cls._orig_tz, T1),
                )
                cur.execute(
                    "UPDATE spine.send_policy SET value = %s WHERE policy_key = 'quiet_hours'",
                    (json.dumps(cls._orig_quiet),),
                )

        cls.addClassCleanup(_restore_tenant_policy)
        with cls.su_conn.cursor() as cur:
            cur.execute("SELECT now() AT TIME ZONE 'UTC'")
            db_now = cur.fetchone()[0]
            q_start = (db_now + timedelta(hours=3)).strftime("%H:%M")
            q_end = (db_now + timedelta(hours=4)).strftime("%H:%M")
            cur.execute("UPDATE spine.tenants SET timezone = 'UTC' WHERE tenant_id = %s", (T1,))
            cur.execute(
                "UPDATE spine.send_policy SET value = %s WHERE policy_key = 'quiet_hours'",
                (json.dumps({"start": q_start, "end": q_end}),),
            )
            cur.execute(
                "SELECT node_id FROM spine.graph_nodes "
                "WHERE tenant_id = %s AND release_id = %s AND node_id = 'bldg-cedar'",
                (T1, GRAPH_RELEASE),
            )
            alt = cur.fetchone()
            assert alt is not None, "expected bldg-cedar graph node"
            cls.alt_node = alt[0]
        with _app_conn(T1) as app_c, app_c.cursor() as cur:
            cur.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = current_user"
            )
            role_row = cur.fetchone()
            assert role_row == ("spine_app", False, False), f"expected spine_app, got {role_row}"

    def _seed_ride_back_card(self, conn, *, phone: str) -> tuple[str, str, str]:
        """Seed one askable SMS ride-back card; returns `(card_id, report_id, member_ref)`."""
        member_ref = f"rb-54e-{uuid.uuid4().hex[:8]}"
        entrance = "entr-aspen-west"
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, "
                "relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, 'role', %s, 'sis.roles', %s, %s) "
                "RETURNING membership_id::text",
                (
                    T1,
                    member_ref,
                    entrance,
                    MIRROR_AT - timedelta(days=30),
                    MIRROR_AT - timedelta(hours=1),
                    MIRROR_AT,
                ),
            )
            membership_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, "
                "endpoint, source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s)",
                (T1, member_ref, phone, MIRROR_AT - timedelta(hours=1), MIRROR_AT),
            )
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
                "RETURNING card_id::text",
                (T1,),
            )
            card_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                "reporter_ref, verification_tier, shield_level, content_text, "
                "provenance, intake_priority, received_at) "
                "VALUES (%s, %s, 'member_sms', %s, 'unverified', 'default', "
                "'west entrance opener stuck', %s, 'normal', %s) "
                "RETURNING report_id::text",
                (T1, card_id, phone, json.dumps({"endpoint_matched": True}), NOW),
            )
            report_id = cur.fetchone()[0]
        route_card(
            conn,
            tenant_id=T1,
            card_id=card_id,
            issue_class="access.entrance",
            entities=[entrance],
            urgency="routine",
            calendar_window="business_hours",
            now=NOW,
        )
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'claim.ratified', %s)",
                (
                    T1,
                    card_id,
                    json.dumps({
                        "issue_class": "access.entrance",
                        "entities": [entrance],
                        "urgency": "routine",
                        "safety_adjacent": False,
                        "ratification_reason": "fictional 54E verification fixture",
                        "_actor": {"type": "human", "ref": "dean-rivera"},
                    }),
                ),
            )
            cur.execute(
                "INSERT INTO spine.impact_snapshots (tenant_id, card_id, "
                "criteria_version, graph_release_ref, memberships_digest, "
                "threshold_versions, recipient_count, inclusion_traces, "
                "harm_correction) VALUES (%s, %s, 'criteria/v1', %s, %s, '{}', "
                "1, %s, false)",
                (
                    T1,
                    card_id,
                    GRAPH_RELEASE,
                    b"\x00" * 32,
                    json.dumps([{"reason_refs": [membership_id]}]),
                ),
            )
        # Fixture transition only (0160): all runtime operations run as spine_app.
        with self.su_conn.cursor() as su_cur:
            su_cur.execute(
                "UPDATE spine.cards SET base = 'active', resolve = 'work_done', "
                "protect = 'protect_complete' WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            )
        return card_id, report_id, member_ref

    def _wait_for_lock(self, pid: int, timeout: float = 5.0) -> bool:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            row = self.su_conn.execute(
                "SELECT wait_event_type FROM pg_stat_activity WHERE pid = %s",
                (pid,),
            ).fetchone()
            if row is not None and row[0] == "Lock":
                return True
            time.sleep(0.02)
        return False

    # ── 1. #3301: global acyclic lock order + reports FOR SHARE ──────────────
    def test_pg_3301_lock_order_deadlock_free_and_reports_for_share_serializes_elevation(self):
        with _app_conn(T1) as conn:
            card_id, report_id, _ = self._seed_ride_back_card(conn, phone="+12015550111")
            card_dl, _, _ = self._seed_ride_back_card(conn, phone="+12015550123")

        # (a) 3-way deadlock-freedom check aligned with notify/send.py::run_send (#3252):
        #     T2 holds operators FOR SHARE -> operator_roles SHARE;
        #     T3 queues operator_roles ROW EXCLUSIVE;
        #     T1 runs ride_back.approve() -> blocks on operator_roles WITHOUT holding cards;
        #     T2 acquires cards FOR UPDATE on card_dl -> succeeds with zero 40P01 deadlock!
        conn_t1 = _app_conn(T1, autocommit=True)
        conn_t2 = _app_conn(T1, autocommit=False)
        conn_t3 = _su_conn(T1, autocommit=False)
        th3 = None
        th1 = None
        try:
            pid_t1 = int(conn_t1.execute("SELECT pg_backend_pid()").fetchone()[0])
            pid_t3 = int(conn_t3.execute("SELECT pg_backend_pid()").fetchone()[0])
            t1_out: dict = {}
            t3_out: dict = {}
            with conn_t2.cursor() as cur:
                cur.execute(
                    "SELECT operator_id FROM spine.operators "
                    "WHERE tenant_id = %s AND handle = 'dean-rivera' FOR SHARE",
                    (T1,),
                )
                cur.execute("LOCK TABLE spine.operator_roles IN SHARE MODE")

            def run_t3():
                try:
                    with conn_t3.cursor() as cur:
                        cur.execute("LOCK TABLE spine.operator_roles IN ROW EXCLUSIVE MODE")
                    conn_t3.rollback()
                except BaseException as exc:  # noqa: BLE001
                    t3_out["err"] = exc

            th3 = threading.Thread(target=run_t3)
            th3.start()
            self.assertTrue(self._wait_for_lock(pid_t3), "T3 did not queue on operator_roles")

            def run_t1():
                try:
                    t1_out["res"] = ride_back.approve(
                        conn_t1,
                        tenant_id=T1,
                        card_id=card_dl,
                        approver_ref="dean-rivera",
                        reason="fictional 3301 3-way lock order witness",
                    )
                except BaseException as exc:  # noqa: BLE001
                    t1_out["err"] = exc

            th1 = threading.Thread(target=run_t1)
            th1.start()
            self.assertTrue(self._wait_for_lock(pid_t1), "T1 did not queue on operator_roles")

            with conn_t2.cursor() as cur:
                cur.execute("SET LOCAL lock_timeout = '3s'")
                cur.execute(
                    "SELECT 1 FROM spine.cards WHERE tenant_id = %s AND card_id = %s FOR UPDATE",
                    (T1, card_dl),
                )
                self.assertEqual(cur.fetchone(), (1,))
            conn_t2.commit()
            th3.join(10)
            th1.join(10)
            self.assertNotIn("err", t3_out, f"T3 failed: {t3_out}")
            self.assertNotIn("err", t1_out, f"T1 deadlocked or failed: {t1_out}")
            self.assertEqual(t1_out["res"]["state"], "approved")
        finally:
            try:
                try:
                    if not conn_t2.closed:
                        conn_t2.rollback()
                finally:
                    conn_t2.close()
            finally:
                if th3 is not None:
                    th3.join(5)
                if th1 is not None:
                    th1.join(5)
                try:
                    conn_t3.close()
                finally:
                    conn_t1.close()

        # (b) Hold FOR UPDATE on spine.reports in a retro-elevation writer; attest_verification
        #     MUST block on reports FOR SHARE, then after commit observe shield_level='elevated'
        #     (so askable() returns 'elevated', attestation_refusal returns None, and weakening succeeds).
        elev_conn = _su_conn(T1, autocommit=False)
        attest_conn = _app_conn(T1, autocommit=True)
        th = None
        try:
            attest_pid = int(attest_conn.execute("SELECT pg_backend_pid()").fetchone()[0])
            out: dict = {}

            with elev_conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.reports SET shield_level = 'elevated' "
                    "WHERE tenant_id = %s AND report_id = %s",
                    (T1, report_id),
                )

            def run_attest():
                try:
                    out["res"] = verification.attest_verification(
                        attest_conn,
                        tenant_id=T1,
                        card_id=card_id,
                        actor_ref="dean-rivera",
                        reason_code=VALID_CODE,
                        evidence=EVIDENCE,
                        override_reason=WEAKENING,
                    )
                except BaseException as exc:  # noqa: BLE001
                    out["err"] = exc

            th = threading.Thread(target=run_attest)
            th.start()
            self.assertTrue(
                self._wait_for_lock(attest_pid),
                "attest_verification did not block on spine.reports FOR SHARE",
            )
            elev_conn.commit()
            th.join(10)
            self.assertNotIn("err", out, f"attest_verification failed: {out}")
            self.assertEqual(out["res"]["resolve"], "verified_resolved")
        finally:
            try:
                try:
                    if not elev_conn.closed:
                        elev_conn.rollback()
                finally:
                    elev_conn.close()
            finally:
                if th is not None:
                    th.join(5)
                attest_conn.close()

    # ── 2. #3304: superseded & rotated member_contacts refused (#488) ────────
    def test_pg_3304_superseded_and_rotated_contacts_refused_and_suppressed(self):
        with _app_conn(T1) as conn:
            card_sup, _, member_sup = self._seed_ride_back_card(conn, phone="+12015550112")
            card_rot, _, member_rot = self._seed_ride_back_card(conn, phone="+12015550113")

            # Approve both while contacts are live and matching.
            a1 = ride_back.approve(
                conn, tenant_id=T1, card_id=card_sup,
                approver_ref="dean-rivera", reason="fictional 3304 superseded witness",
            )
            a2 = ride_back.approve(
                conn, tenant_id=T1, card_id=card_rot,
                approver_ref="dean-rivera", reason="fictional 3304 rotated witness",
            )

            # Case A: contact superseded with NO replacement -> askable() returns no_endpoint
            # even when _the_one_person is raced past via concurrent read-committed supersession.
            with conn.cursor() as cur:
                # Simulate race where _the_one_person returned member_sup before contact vanished:
                with self.su_conn.cursor() as su_cur:
                    su_cur.execute(
                        "UPDATE spine.member_contacts SET superseded_at = now() "
                        "WHERE tenant_id = %s AND member_ref = %s AND channel = 'sms'",
                        (T1, member_sup),
                    )
                with mock.patch.object(ride_back, "_the_one_person", return_value=member_sup):
                    self.assertEqual(
                        ride_back.askable(cur, T1, card_sup, at="send"),
                        (False, "no_endpoint"),
                    )
                    self.assertEqual(
                        ride_back.askable(cur, T1, card_sup, at="approve"),
                        (False, "no_endpoint"),
                    )

            # Case B: contact superseded AND replaced with a DIFFERENT live SMS number
            # -> even if _the_one_person raced, _consent_why(..., at_drive=True) resolves
            # the new live endpoint != reporter and refuses with no_endpoint!
            with self.su_conn.cursor() as su_cur:
                su_cur.execute(
                    "UPDATE spine.member_contacts SET superseded_at = now() "
                    "WHERE tenant_id = %s AND member_ref = %s AND channel = 'sms'",
                    (T1, member_rot),
                )
                su_cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, "
                    "endpoint, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, 'sms', '+12015550199', 'sis.contacts', %s, %s)",
                    (T1, member_rot, MIRROR_AT, MIRROR_AT),
                )
            with conn.cursor() as cur:
                with mock.patch.object(ride_back, "_the_one_person", return_value=member_rot):
                    self.assertEqual(
                        ride_back.askable(cur, T1, card_rot, at="send"),
                        (False, "no_endpoint"),
                    )

            # send_due() must NEVER transmit to either superseded/rotated contact!
            adapter = _CapturingSmsAdapter()
            ride_back.send_due(conn, tenant_id=T1, adapter=adapter, claimant="w-3304", limit=20)
            sent_refs = {m["client_ref"] for m in adapter.sent}
            self.assertNotIn(a1["ask_id"], sent_refs)
            self.assertNotIn(a2["ask_id"], sent_refs)

    # ── 3. #3445: rendering_hash & ap.artifact ? 'ride_back' in page()/answer() ──
    def test_pg_3445_drifted_place_and_non_ride_back_approval_refused_by_page_and_answer(self):
        with _app_conn(T1) as conn:
            # (a) Lawful approved ask renders on page() and confirms on answer(yes)
            card_ok, _, _ = self._seed_ride_back_card(conn, phone="+12015550114")
            appr_ok = ride_back.approve(
                conn, tenant_id=T1, card_id=card_ok,
                approver_ref="dean-rivera", reason="fictional 3445 lawful control",
            )
            adapter = _CapturingSmsAdapter()
            ride_back.send_due(conn, tenant_id=T1, adapter=adapter, claimant="w-3445", limit=20)
            tok_ok = conn.execute(
                "SELECT page_token::text FROM spine.ride_back_asks "
                "WHERE tenant_id = %s AND ask_id = %s",
                (T1, appr_ok["ask_id"]),
            ).fetchone()[0]
            self.assertIsNotNone(ride_back.page(conn, tenant_id=T1, token=tok_ok))
            self.assertTrue(ride_back.answer(conn, tenant_id=T1, token=tok_ok, word="yes"))
            self.assertEqual(
                conn.execute(
                    "SELECT resolve FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                    (T1, card_ok),
                ).fetchone()[0],
                "verified_resolved",
            )

            # (b) Drifted {place}: newer route.resolved changes reached entity after send
            card_drift, _, _ = self._seed_ride_back_card(conn, phone="+12015550115")
            appr_d = ride_back.approve(
                conn, tenant_id=T1, card_id=card_drift,
                approver_ref="dean-rivera", reason="fictional 3445 drift witness",
            )
            ride_back.send_due(conn, tenant_id=T1, adapter=_CapturingSmsAdapter(), claimant="w-3445", limit=20)
            tok_drift = conn.execute(
                "SELECT page_token::text FROM spine.ride_back_asks "
                "WHERE tenant_id = %s AND ask_id = %s",
                (T1, appr_d["ask_id"]),
            ).fetchone()[0]
            # Confirm live before drift
            self.assertIsNotNone(ride_back.page(conn, tenant_id=T1, token=tok_drift))
            # Drift {place} by staging a newer walk seal pointing to cls.alt_node
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload, created_at) "
                    "VALUES (%s, %s, 'route.resolved', %s, clock_timestamp())",
                    (
                        T1,
                        card_drift,
                        json.dumps({
                            "reached": [self.alt_node],
                            "unknown_entities": [],
                            "graph_release": GRAPH_RELEASE,
                            "_actor": {"type": "system_job", "ref": "route.apply"},
                        }),
                    ),
                )
            self.assertIsNone(ride_back.page(conn, tenant_id=T1, token=tok_drift))
            for word in ("yes", "no", "unsure"):
                self.assertFalse(
                    ride_back.answer(conn, tenant_id=T1, token=tok_drift, word=word),
                    f"drifted place must refuse answer({word!r})",
                )
            self.assertEqual(
                conn.execute(
                    "SELECT resolve FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                    (T1, card_drift),
                ).fetchone()[0],
                "work_done",
            )

            # (c) Notice approval (lacking artifact ? 'ride_back') even with matching rendering_hash -> refused!
            card_na, report_na, _ = self._seed_ride_back_card(conn, phone="+12015550116")
            words_na = ride_back.words(conn, tenant_id=T1, card_id=card_na)
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                    "reason, rendering_hash, artifact) VALUES (%s, %s, 'dean-rivera', "
                    "'fictional notice approval', %s, %s) RETURNING approval_id::text",
                    (T1, card_na, ride_back._hash(words_na), json.dumps({"snapshot_id": str(uuid.uuid4())})),
                )
                notice_appr_id = cur.fetchone()[0]
                cur.execute(
                    "INSERT INTO spine.ride_back_asks (tenant_id, card_id, report_id, "
                    "approval_id, leaf, channel, state, wire, window_ends_at) VALUES "
                    "(%s, %s, %s, %s, 'access.entrance', 'sms', 'sent', 'fictional_sms', "
                    "clock_timestamp() + interval '72 hours') RETURNING page_token::text",
                    (T1, card_na, report_na, notice_appr_id),
                )
                tok_na = cur.fetchone()[0]
            self.assertIsNone(ride_back.page(conn, tenant_id=T1, token=tok_na))
            self.assertFalse(ride_back.answer(conn, tenant_id=T1, token=tok_na, word="yes"))

    # ── 4. #3446: post-lock clock_timestamp() across approve / stage / answer ──
    def test_pg_3446_post_lock_clock_timestamp_in_approve_stage_and_answer(self):
        with _app_conn(T1) as conn:
            card_ap, _, _ = self._seed_ride_back_card(conn, phone="+12015550117")
            card_att, _, _ = self._seed_ride_back_card(conn, phone="+12015550118")
            card_exp, _, _ = self._seed_ride_back_card(conn, phone="+12015550119")

        # (a) ride_back.approve() blocked on spine.cards FOR UPDATE for 250ms:
        #     approvals.approved_at, ride_back_asks.created_at, and event_staging.created_at
        #     must all be >= lock-release clock_timestamp() (never backdated to tx start!).
        blocker = _app_conn(T1, autocommit=False)
        approver = _app_conn(T1, autocommit=True)
        th = None
        try:
            ap_pid = int(approver.execute("SELECT pg_backend_pid()").fetchone()[0])
            ap_out: dict = {}
            with blocker.cursor() as cur:
                cur.execute(
                    "SELECT 1 FROM spine.cards WHERE tenant_id = %s AND card_id = %s FOR UPDATE",
                    (T1, card_ap),
                )

            def run_approve():
                try:
                    ap_out["res"] = ride_back.approve(
                        approver,
                        tenant_id=T1,
                        card_id=card_ap,
                        approver_ref="dean-rivera",
                        reason="fictional 3446 lock-wait approve witness",
                    )
                except BaseException as exc:  # noqa: BLE001
                    ap_out["err"] = exc

            th = threading.Thread(target=run_approve)
            th.start()
            self.assertTrue(self._wait_for_lock(ap_pid))
            time.sleep(0.25)
            release_ts = self.su_conn.execute("SELECT clock_timestamp()").fetchone()[0]
            blocker.commit()
            th.join(10)
            self.assertNotIn("err", ap_out, f"approve failed: {ap_out}")
            res = ap_out["res"]
            with approver.cursor() as cur:
                approved_at = cur.execute(
                    "SELECT approved_at FROM spine.approvals WHERE tenant_id = %s AND approval_id = %s",
                    (T1, res["approval_id"]),
                ).fetchone()[0]
                ask_created_at = cur.execute(
                    "SELECT created_at FROM spine.ride_back_asks WHERE tenant_id = %s AND ask_id = %s",
                    (T1, res["ask_id"]),
                ).fetchone()[0]
                staged_at = cur.execute(
                    "SELECT created_at FROM spine.event_staging "
                    "WHERE tenant_id = %s AND card_id = %s AND literal = 'verification.class_selected'",
                    (T1, card_ap),
                ).fetchone()[0]
            self.assertEqual(approved_at, ask_created_at)
            self.assertGreaterEqual(approved_at, release_ts)
            self.assertGreaterEqual(staged_at, release_ts)
        finally:
            try:
                try:
                    if not blocker.closed:
                        blocker.rollback()
                finally:
                    blocker.close()
            finally:
                if th is not None:
                    th.join(5)
                approver.close()

        # (b) verification.stage_class_selection() inside attest_verification() blocked on card lock:
        #     verification.class_selected.created_at >= release_ts!
        with self.su_conn.cursor() as su_cur:
            su_cur.execute(
                "UPDATE spine.reports SET shield_level = 'elevated' "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, card_att),
            )
        blocker2 = _app_conn(T1, autocommit=False)
        attester = _app_conn(T1, autocommit=True)
        th2 = None
        try:
            att_pid = int(attester.execute("SELECT pg_backend_pid()").fetchone()[0])
            att_out: dict = {}
            with blocker2.cursor() as cur:
                cur.execute(
                    "SELECT 1 FROM spine.cards WHERE tenant_id = %s AND card_id = %s FOR UPDATE",
                    (T1, card_att),
                )

            def run_att():
                try:
                    att_out["res"] = verification.attest_verification(
                        attester,
                        tenant_id=T1,
                        card_id=card_att,
                        actor_ref="dean-rivera",
                        reason_code=VALID_CODE,
                        evidence=EVIDENCE,
                        override_reason=WEAKENING,
                    )
                except BaseException as exc:  # noqa: BLE001
                    att_out["err"] = exc

            th2 = threading.Thread(target=run_att)
            th2.start()
            self.assertTrue(self._wait_for_lock(att_pid))
            time.sleep(0.25)
            release_ts2 = self.su_conn.execute("SELECT clock_timestamp()").fetchone()[0]
            blocker2.commit()
            th2.join(10)
            self.assertNotIn("err", att_out, f"attest failed: {att_out}")
            sel_at = attester.execute(
                "SELECT created_at FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'verification.class_selected'",
                (T1, card_att),
            ).fetchone()[0]
            self.assertGreaterEqual(sel_at, release_ts2)
        finally:
            try:
                try:
                    if not blocker2.closed:
                        blocker2.rollback()
                finally:
                    blocker2.close()
            finally:
                if th2 is not None:
                    th2.join(5)
                attester.close()

        # (c) ride_back.answer() verifies post_lock_now < window_ends_at under lock
        #     and stamps unsure_at < window_ends_at cleanly when live.
        with _app_conn(T1) as conn:
            appr_e = ride_back.approve(
                conn, tenant_id=T1, card_id=card_exp,
                approver_ref="dean-rivera", reason="fictional 3446 answer window witness",
            )
            ride_back.send_due(conn, tenant_id=T1, adapter=_CapturingSmsAdapter(), claimant="w-3446", limit=20)
            tok_e, win_end = conn.execute(
                "SELECT page_token::text, window_ends_at FROM spine.ride_back_asks "
                "WHERE tenant_id = %s AND ask_id = %s",
                (T1, appr_e["ask_id"]),
            ).fetchone()
            self.assertTrue(ride_back.answer(conn, tenant_id=T1, token=tok_e, word="unsure"))
            unsure_at = conn.execute(
                "SELECT unsure_at FROM spine.ride_back_asks WHERE tenant_id = %s AND ask_id = %s",
                (T1, appr_e["ask_id"]),
            ).fetchone()[0]
            self.assertIsNotNone(unsure_at)
            self.assertLess(unsure_at, win_end)

            # (d) Post-lock window expiry guard: even if receivable() passed,
            #     post_lock_now >= window_ends_at refuses answer() cleanly!
            card_race, report_race, _ = self._seed_ride_back_card(conn, phone="+12015550124")
            words_r = ride_back.words(conn, tenant_id=T1, card_id=card_race)
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                    "reason, rendering_hash, artifact) VALUES (%s, %s, 'dean-rivera', "
                    "'fictional 3446 window race', %s, %s) RETURNING approval_id::text",
                    (T1, card_race, ride_back._hash(words_r), json.dumps({"ride_back": {"leaf": "access.entrance"}})),
                )
                appr_r = cur.fetchone()[0]
            blk_r = _app_conn(T1, autocommit=False)
            ans_r = _app_conn(T1, autocommit=True)
            th_r = None
            try:
                ans_pid = int(ans_r.execute("SELECT pg_backend_pid()").fetchone()[0])
                ans_out: dict = {}
                with conn.cursor() as cur:
                    cur.execute(
                        "INSERT INTO spine.ride_back_asks (tenant_id, card_id, report_id, "
                        "approval_id, leaf, channel, state, wire, window_ends_at) VALUES "
                        "(%s, %s, %s, %s, 'access.entrance', 'sms', 'sent', 'fictional_sms', "
                        "clock_timestamp() + interval '1500 milliseconds') "
                        "RETURNING page_token::text, window_ends_at",
                        (T1, card_race, report_race, appr_r),
                    )
                    tok_r, win_r = cur.fetchone()
                with blk_r.cursor() as cur:
                    cur.execute(
                        "SELECT 1 FROM spine.cards WHERE tenant_id = %s AND card_id = %s FOR UPDATE",
                        (T1, card_race),
                    )

                def run_ans_r():
                    try:
                        ans_out["res"] = ride_back.answer(
                            ans_r, tenant_id=T1, token=tok_r, word="yes"
                        )
                    except BaseException as exc:  # noqa: BLE001
                        ans_out["err"] = exc

                th_r = threading.Thread(target=run_ans_r)
                th_r.start()
                self.assertTrue(self._wait_for_lock(ans_pid))
                deadline = time.monotonic() + 5.0
                while time.monotonic() < deadline:
                    if conn.execute("SELECT clock_timestamp() > %s", (win_r,)).fetchone()[0]:
                        break
                    time.sleep(0.05)
                self.assertTrue(
                    conn.execute("SELECT clock_timestamp() > %s", (win_r,)).fetchone()[0]
                )
                blk_r.commit()
                th_r.join(10)
                self.assertNotIn("err", ans_out, f"answer failed: {ans_out}")
                self.assertFalse(ans_out["res"], "expired post-lock window must refuse answer()")
                # Also prove the explicit post_lock_now < window_ends_at guard
                # directly against PG18 clock_timestamp() on live tok_e even if
                # receivable() returned (True, None) right before expiry.
                orig_lock = ride_back._lock

                def expired_after_lock(cur_arg, t_arg, a_arg):
                    got = orig_lock(cur_arg, t_arg, a_arg)
                    if got is not None:
                        got["window_ends_at"] = NOW
                    return got

                with (
                    mock.patch.object(ride_back, "_lock", side_effect=expired_after_lock),
                    mock.patch.object(ride_back, "receivable", return_value=(True, None)),
                ):
                    self.assertFalse(
                        ride_back.answer(ans_r, tenant_id=T1, token=tok_e, word="yes")
                    )
            finally:
                try:
                    try:
                        if not blk_r.closed:
                            blk_r.rollback()
                    finally:
                        blk_r.close()
                finally:
                    if th_r is not None:
                        th_r.join(5)
                    ans_r.close()

    # ── 5. #3448: terminal_close_belt() live PG18 status checks ──────────────
    def test_pg_3448_terminal_close_belt_requires_intrans_and_enforces_fictional(self):
        with _app_conn(T1, autocommit=True) as conn:
            with self.assertRaises(RuntimeError):
                ride_back.terminal_close_belt(conn, T1, None)
            with conn.transaction():
                self.assertTrue(ride_back.terminal_close_belt(conn, T1.upper(), None))
            with self.su_conn.cursor() as su_cur:
                su_cur.execute(
                    "UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s",
                    (T1,),
                )
            try:
                with conn.transaction():
                    with self.assertRaises(ride_back.TerminalCloseRefused):
                        ride_back.terminal_close_belt(conn, T1, None)
            finally:
                with self.su_conn.cursor() as su_cur:
                    su_cur.execute(
                        "UPDATE spine.tenants SET synthetic = true WHERE tenant_id = %s",
                        (T1,),
                    )

    # ── 6. #3450: terminated backend propagates immediately ──────────────────
    def test_pg_3450_terminated_backend_propagates_from_send_due_and_housekeep(self):
        with _app_conn(T1) as conn:
            card_id, _, _ = self._seed_ride_back_card(conn, phone="+12015550120")
            ride_back.approve(
                conn, tenant_id=T1, card_id=card_id,
                approver_ref="dean-rivera", reason="fictional 3450 dead-conn witness",
            )

        # Terminate backend inside send_due -> must re-raise psycopg.Error, never swallow!
        c1 = _app_conn(T1, autocommit=True)
        try:
            pid1 = int(c1.execute("SELECT pg_backend_pid()").fetchone()[0])

            class _KillOnOpenAdapter:
                wire = "fictional_sms_3450"

                def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
                    self.su_kill()
                    return "SM-unused"

                def su_kill(self):
                    with _su_conn(T1) as su:
                        su.execute("SELECT pg_terminate_backend(%s, 5000)", (pid1,))

            with self.assertRaises(psycopg.Error):
                ride_back.send_due(
                    c1, tenant_id=T1, adapter=_KillOnOpenAdapter(),
                    claimant="w-3450", limit=10,
                )
        finally:
            if not c1.closed:
                c1.close()

        # Mid-flight backend termination in housekeep -> immediately propagates psycopg.Error!
        c2 = _app_conn(T1, autocommit=True)
        try:
            pid2 = int(c2.execute("SELECT pg_backend_pid()").fetchone()[0])
            orig_asks_in = ride_back._asks_in
            killed = {"done": False}

            def kill_then_return(conn_arg, tid, states, extra=""):
                ids = orig_asks_in(conn_arg, tid, states, extra)
                if not killed["done"]:
                    killed["done"] = True
                    with _su_conn(T1) as su:
                        su.execute("SELECT pg_terminate_backend(%s, 5000)", (pid2,))
                    return ids or [str(uuid.uuid4())]
                return ids

            with mock.patch.object(ride_back, "_asks_in", side_effect=kill_then_return):
                with self.assertRaises(psycopg.Error):
                    ride_back.housekeep(c2, tenant_id=T1)
        finally:
            if not c2.closed:
                c2.close()

        # Pre-closed connection in housekeep -> immediately raises RuntimeError / psycopg.Error
        c3 = _app_conn(T1, autocommit=True)
        c3.close()
        with self.assertRaises((RuntimeError, psycopg.Error)):
            ride_back.housekeep(c3, tenant_id=T1)

    # ── 7 & 8. Refs #3300 & #3302: wire freeze, canonical UUIDs, approve order ─
    def test_pg_3300_and_3302_canonical_uuids_forged_uuids_and_tenancy_first_under_rls(self):
        with _app_conn(T1) as conn:
            card_id, _, _ = self._seed_ride_back_card(conn, phone="+12015550121")

            # Forged object.__new__(uuid.UUID), HostileRepr, CrossTenantStr, urn:uuid -> ValueError (zero 22P02!)
            for bad_t in (
                object.__new__(uuid.UUID),
                _HostileRepr(),
                _CrossTenantStr(T2, T1),
                f"urn:uuid:{T1}",
            ):
                with self.subTest(bad_tenant=type(bad_t).__name__):
                    with self.assertRaises(ValueError):
                        ride_back.approve(
                            conn, tenant_id=bad_t, card_id=card_id,
                            approver_ref="dean-rivera", reason="fictional",
                        )
                    with self.assertRaises(ValueError):
                        verification.attest_verification(
                            conn, tenant_id=bad_t, card_id=card_id,
                            actor_ref="dean-rivera", reason_code=VALID_CODE,
                            evidence=EVIDENCE, override_reason=WEAKENING,
                        )

            # Valid non-canonical forms (UPPERCASE, 32-hex, braced, uuid.UUID) succeed cleanly!
            out = ride_back.approve(
                conn,
                tenant_id=uuid.UUID(T1),
                card_id="{" + card_id.upper() + "}",
                approver_ref="dean-rivera",
                reason="fictional 3302 canonical uuid witness",
            )
            self.assertEqual(out["state"], "approved")

            # #3300: Flipping wire property read ONCE in send_due() and frozen into DB & seal
            wire_reads = {"n": 0}

            class _OnceWireAdapter:
                @property
                def wire(self):
                    wire_reads["n"] += 1
                    if wire_reads["n"] == 1:
                        return "fictional_sms_3300_once"
                    raise AssertionError("adapter.wire read more than once")

                def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
                    return "SM-3300-pg"

            rep = ride_back.send_due(
                conn, tenant_id=T1.upper(), adapter=_OnceWireAdapter(),
                claimant="w-3300", limit=50,
            )
            self.assertGreaterEqual(rep.get("sent", 0), 1)
            self.assertEqual(wire_reads["n"], 1)
            stored_wire = conn.execute(
                "SELECT wire FROM spine.ride_back_asks WHERE tenant_id = %s AND ask_id = %s",
                (T1, out["ask_id"]),
            ).fetchone()[0]
            self.assertEqual(stored_wire, "fictional_sms_3300_once")

            # Unset-tenant session fails tenancy BEFORE approver_ref / adapter.wire validation!
            with _app_conn(None) as unset_conn:
                with self.assertRaises(ValueError) as ctx_ap:
                    ride_back.approve(
                        unset_conn, tenant_id=T1, card_id=card_id,
                        approver_ref="   ", reason="fictional",
                    )
                self.assertIn("app.tenant_id", str(ctx_ap.exception))

                class _NoReadWire:
                    @property
                    def wire(self):
                        raise AssertionError("wire read before tenancy")

                with self.assertRaises(ValueError) as ctx_sd:
                    ride_back.send_due(
                        unset_conn, tenant_id=T1, adapter=_NoReadWire(),
                        claimant="w", limit=1,
                    )
                self.assertIn("app.tenant_id", str(ctx_sd.exception))

    # ── 9. Refs #3303: _read_snapshot single REPEATABLE READ READ ONLY tx ────
    def test_pg_3303_page_and_words_leave_idle_clean_and_avoid_snapshot_tearing(self):
        with _app_conn(T1) as setup_conn:
            card_id, _, _ = self._seed_ride_back_card(setup_conn, phone="+12015550122")
            appr = ride_back.approve(
                setup_conn, tenant_id=T1, card_id=card_id,
                approver_ref="dean-rivera", reason="fictional 3303 snapshot witness",
            )
            ride_back.send_due(
                setup_conn, tenant_id=T1, adapter=_CapturingSmsAdapter(),
                claimant="w-3303", limit=20,
            )
            tok = setup_conn.execute(
                "SELECT page_token::text FROM spine.ride_back_asks "
                "WHERE tenant_id = %s AND ask_id = %s",
                (T1, appr["ask_id"]),
            ).fetchone()[0]

        # (a) autocommit=False IDLE and autocommit=True IDLE return cleanly to IDLE
        #     on hit, miss, and words(), with zero IDLE -> INTRANS leak!
        for ac in (False, True):
            with self.subTest(autocommit=ac):
                with _app_conn(T1, autocommit=ac) as c:
                    self.assertIs(c.info.transaction_status, TransactionStatus.IDLE)
                    html_ok = ride_back.page(c, tenant_id=T1, token=tok)
                    self.assertIsNotNone(html_ok)
                    self.assertIs(c.info.transaction_status, TransactionStatus.IDLE)
                    # Miss also returns cleanly to IDLE
                    self.assertIsNone(ride_back.page(c, tenant_id=T1, token=str(uuid.uuid4())))
                    self.assertIs(c.info.transaction_status, TransactionStatus.IDLE)
                    # words() also returns cleanly to IDLE
                    self.assertIn("Aspen", ride_back.words(c, tenant_id=T1, card_id=card_id))
                    self.assertIs(c.info.transaction_status, TransactionStatus.IDLE)

        # (b) Caller-owned INTRANS is preserved without nesting BEGIN/SET TRANSACTION
        with _app_conn(T1, autocommit=False) as c_in:
            with c_in.transaction():
                self.assertIs(c_in.info.transaction_status, TransactionStatus.INTRANS)
                self.assertIsNotNone(ride_back.page(c_in, tenant_id=T1, token=tok))
                self.assertIs(c_in.info.transaction_status, TransactionStatus.INTRANS)
                self.assertIn("Aspen", ride_back.words(c_in, tenant_id=T1, card_id=card_id))
                self.assertIs(c_in.info.transaction_status, TransactionStatus.INTRANS)
            self.assertIs(c_in.info.transaction_status, TransactionStatus.IDLE)

        # (c) Real REPEATABLE READ snapshot isolation proof: a concurrent writer
        #     staging a new route.resolved BETWEEN receivable() and _place_of()
        #     is invisible inside page()'s single REPEATABLE READ READ ONLY snapshot!
        with _app_conn(T1, autocommit=True) as c_rr, _app_conn(T1, autocommit=True) as c_writer:
            orig_receivable = ride_back.receivable
            drifted = {"done": False}

            def racing_receivable(cur, t_id, ask_id):
                res = orig_receivable(cur, t_id, ask_id)
                if not drifted["done"]:
                    drifted["done"] = True
                    # Commit a newer routing seal on a second connection mid-page()
                    with c_writer.cursor() as wcur:
                        wcur.execute(
                            "INSERT INTO spine.event_staging "
                            "(tenant_id, card_id, literal, payload, created_at) "
                            "VALUES (%s, %s, 'route.resolved', %s, clock_timestamp())",
                            (
                                T1,
                                card_id,
                                json.dumps({
                                    "reached": [self.alt_node],
                                    "unknown_entities": [],
                                    "graph_release": GRAPH_RELEASE,
                                    "_actor": {"type": "system_job", "ref": "route.apply"},
                                }),
                            ),
                        )
                return res

            with mock.patch.object(ride_back, "receivable", side_effect=racing_receivable):
                # Inside the REPEATABLE READ snapshot, page() sees the consistent
                # pre-drift snapshot and renders cleanly (no cross-statement tearing!).
                html_snap = ride_back.page(c_rr, tenant_id=T1, token=tok)
            self.assertIsNotNone(html_snap)
            self.assertIs(c_rr.info.transaction_status, TransactionStatus.IDLE)
            # Subsequent fresh call sees the committed drift and refuses cleanly (#3445)!
            self.assertIsNone(ride_back.page(c_rr, tenant_id=T1, token=tok))

        # Final hygiene: fold_staging produces zero quarantined rows on T1
        fold_staging(self.su_conn, tenant_id=T1)
        quarantined = self.su_conn.execute(
            "SELECT count(*) FROM spine.staging_quarantine "
            "WHERE tenant_id = %s AND reconciled_at IS NULL",
            (T1,),
        ).fetchone()[0]
        self.assertEqual(quarantined, 0)

    # ── 10. Closes #3662: _waiting_alarm_state IDLE wrap & zero lock leak ────
    def test_pg_3662_waiting_alarm_state_leaves_idle_and_releases_advisory_lock(self):
        with _app_conn(T1) as setup_conn:
            card_id, _, _ = self._seed_ride_back_card(setup_conn, phone="+12015550125")

        # (a) Both autocommit=False and autocommit=True on IDLE wrap both statements
        #     in a clean transaction, returning to IDLE and releasing the shared
        #     {tenant_id}:member_web advisory xact lock!
        for ac in (False, True):
            with self.subTest(autocommit=ac):
                with _app_conn(T1, autocommit=ac) as c:
                    self.assertIs(c.info.transaction_status, TransactionStatus.IDLE)
                    with c.cursor() as cur:
                        self.assertIs(
                            ride_back._waiting_alarm_state(cur, T1, card_id),
                            False,
                        )
                    self.assertIs(c.info.transaction_status, TransactionStatus.IDLE)
                    # Verify zero leaked {tenant_id}:member_web shared advisory xact lock:
                    # a second connection must immediately acquire the exclusive xact lock.
                    with _app_conn(T1, autocommit=False) as probe:
                        with probe.transaction(), probe.cursor() as pcur:
                            pcur.execute(
                                "SELECT pg_try_advisory_xact_lock(hashtext(%s))",
                                (f"{T1}:member_web",),
                            )
                            self.assertIs(pcur.fetchone()[0], True)

        # (b) Caller-owned INTRANS is preserved cleanly without nesting BEGIN.
        with _app_conn(T1, autocommit=False) as c_in:
            with c_in.transaction():
                self.assertIs(c_in.info.transaction_status, TransactionStatus.INTRANS)
                with c_in.cursor() as cur:
                    self.assertIs(
                        ride_back._waiting_alarm_state(cur, T1, card_id),
                        False,
                    )
                self.assertIs(c_in.info.transaction_status, TransactionStatus.INTRANS)
            self.assertIs(c_in.info.transaction_status, TransactionStatus.IDLE)


if __name__ == "__main__":
    unittest.main()
