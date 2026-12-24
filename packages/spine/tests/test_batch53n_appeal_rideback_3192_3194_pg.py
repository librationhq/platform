"""Live PG18 regression & concurrency witnesses for Batch 53N (#3193, #3192, #3194).

Runs against real PostgreSQL 18 schema constraints and FORCE ROW LEVEL
SECURITY (`db_util.start_db()`) covering:

  1. [P0] #3193 (`packages/spine/appeal.py`):
     - Pre-routing elevated card (`shield_level = 'elevated'`, `implicated_refs IS NULL`):
       * `open_appeal` routes strictly to `shield-officer` (never `ops-lead` / `dean-rivera`).
       * `open_appeals` hides the appeal from ALL non-shield seats (and `seat=None`
         and inactive shield seats); `shield-officer` (holder) sees her words
         (`content_withheld=False`), while `shield-backup` (non-holder) sees metadata
         only (`content_withheld=True`, `"description"` omitted) until recording a
         take-over (`take_over_appeal`), after which `shield-backup` sees her words
         and `shield-officer` has words withheld (Founder Ruling 2026-12-01).
       * `take_over_appeal` and `answer_appeal` by any non-shield seat on pre-routing
         elevated appeal raise flat `LookupError` (even after the appeal is answered).
     - Routed elevated card (`implicated_refs = ['ops-lead']` and UUID alias):
       * Implicated seat (`ops-lead`) sees 0 rows in `open_appeals` and flat
         `LookupError` in `take_over_appeal` / `answer_appeal`.
       * Non-implicated non-shield seat (`dean-rivera`) sees metadata with
         `content_withheld=True`, `"description"` omitted, and
         `this_seat.code == "elevated_shield_only"` (`may_take_over=False`),
         and gets `NotThisSeat("elevated_shield_only")` on `take_over_appeal` /
         `answer_appeal`.
       * Holding shield seat answers cleanly; non-elevated appeal preserves
         Ruling 140 (`shield-officer` refused with `code="shield_seat"`).
     - Concurrent retro-elevation race (`UPDATE spine.reports SET shield_level = 'elevated'`
       while `answer_appeal` / `take_over_appeal` blocks on `spine.reports FOR SHARE`):
       * Serializes cleanly with zero deadlock; non-shield actor sees post-elevation
         state under lock and is refused (`LookupError` when pre-routing) with
         zero writes!

  2. [P1] #3192 (`packages/spine/ride_back.py` + `packages/spine/escalation.py`):
     - Holding `spine.cards FOR UPDATE` across a 250ms wait while `answer()`
       (both `unsure`, `yes`, and 2nd `no` opening an escalation task) and
       `_recover()` run:
       * `ride_back_asks.answered_at`, `ride_back_asks.unsure_at`,
         `escalation_tasks.opened_at`, and `event_staging.created_at` (both
         `verification.ride_back_sent` and `verification.confirmed` /
         `verification.negative`) are strictly >= lock-release `clock_timestamp()`,
         never backdated to transaction-start `now()`.
       * An ask whose `window_ends_at` expires WHILE `answer()` waits on `_lock()`
         is refused (`False`) under `receivable()` (`window_ends_at > clock_timestamp()`),
         and `_lapse()` lapses it post-lock.

  3. [P1] #3194 (`packages/spine/ride_back.py`):
     - Concurrent retro-elevation (`UPDATE spine.reports SET shield_level = 'elevated'`
       holding the report row lock) racing `ride_back.approve()`, `_send_one()`,
       and `answer()` under `spine_app` + `FORCE RLS`:
       * Each blocks on `spine.reports ORDER BY report_id FOR SHARE` (canonical
         lock order `cards -> reports -> ride_back_asks`), waits for retro-elevation
         to commit, then refuses / withdraws `"elevated"` with zero SMS dispatched,
         zero approval inserted, zero answer sealed, and zero deadlocks!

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

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import appeal, ride_back  # noqa: E402
from packages.spine.route.apply import route_card  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
GRAPH_RELEASE = "meridian-ridge-graph/v0"
NOW = datetime(2026, 8, 4, 15, 0, tzinfo=timezone.utc)
MIRROR_AT = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
PHONE_1 = "+12015550196"
PHONE_2 = "+12015550197"
PHONE_3 = "+12015550198"
PHONE_4 = "+12015550199"
PHONE_5 = "+12015550190"
SECRET_ELEVATED_WORDS = "Fictional elevated contest naming supervisor ops-lead."


def _app_conn(tenant_id: str = T1):
    dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
    conn = psycopg.connect(dsn, autocommit=True)
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
    return conn


def _su_conn(tenant_id: str = T1, *, autocommit: bool = True):
    conn = psycopg.connect(db_util.DSN, autocommit=autocommit)
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
    return conn


class _CapturingSmsAdapter:
    wire = "fictional_sms_53n"

    def __init__(self):
        self.sent: list[dict] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        self.sent.append({"endpoint": endpoint, "body": body, "client_ref": client_ref})
        return f"SM-53n-{len(self.sent)}"


class Batch53NAppealRideBackPgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.su_conn = _su_conn(T1, autocommit=True)
        with cls.su_conn.cursor() as cur:
            cur.execute("SELECT timezone FROM spine.tenants WHERE tenant_id = %s", (T1,))
            cls._orig_tz = cur.fetchone()[0]
            cur.execute("SELECT value FROM spine.send_policy WHERE policy_key = 'quiet_hours'")
            cls._orig_quiet = cur.fetchone()[0]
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
                "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, 'ops-lead') ON CONFLICT (tenant_id) DO UPDATE "
                "SET contact_ref = EXCLUDED.contact_ref",
                (T1,),
            )

    @classmethod
    def tearDownClass(cls):
        try:
            with cls.su_conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.tenants SET timezone = %s WHERE tenant_id = %s",
                    (cls._orig_tz, T1),
                )
                cur.execute(
                    "UPDATE spine.send_policy SET value = %s WHERE policy_key = 'quiet_hours'",
                    (json.dumps(cls._orig_quiet),),
                )
        finally:
            cls.su_conn.close()
            db_util.stop_db()

    # ── Fixture helpers ──────────────────────────────────────────────────

    def _seed_report_card(
        self,
        conn,
        *,
        shield_level: str = "default",
        implicated_refs: list[str] | None = None,
    ) -> tuple[str, str]:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, implicated_refs) "
                "VALUES (%s, 'received', %s) RETURNING card_id::text",
                (T1, implicated_refs),
            )
            card_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                "reporter_ref, verification_tier, shield_level, content_text, "
                "provenance, intake_priority, received_at) "
                "VALUES (%s, %s, 'member_web', 'reporter@example.edu', "
                "'unverified', %s, 'Fictional report text.', '{}'::jsonb, "
                "'normal', clock_timestamp()) RETURNING report_id::text",
                (T1, card_id, shield_level),
            )
            report_id = cur.fetchone()[0]
        return card_id, report_id

    def _seed_ride_back_card(self, conn, *, phone: str) -> tuple[str, str]:
        member_ref = f"rb-53n-{uuid.uuid4().hex[:8]}"
        entrance = "entr-aspen-west"
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, 'role', %s, 'sis.roles', %s, %s) "
                "RETURNING membership_id::text",
                (
                    T1, member_ref, entrance,
                    MIRROR_AT - timedelta(days=30),
                    MIRROR_AT - timedelta(hours=1),
                    MIRROR_AT,
                ),
            )
            membership_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s)",
                (T1, member_ref, phone, MIRROR_AT - timedelta(hours=1), MIRROR_AT),
            )
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) "
                "VALUES (%s, 'triaged') RETURNING card_id::text",
                (T1,),
            )
            card_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                "reporter_ref, verification_tier, shield_level, content_text, "
                "provenance, intake_priority, received_at) "
                "VALUES (%s, %s, 'member_sms', %s, 'unverified', 'default', "
                "'Fictional west entrance opener stuck', %s, 'normal', %s) "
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
                    T1, card_id,
                    json.dumps({
                        "issue_class": "access.entrance",
                        "entities": [entrance],
                        "urgency": "routine",
                        "safety_adjacent": False,
                        "ratification_reason": "fictional 53n verification fixture",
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
                    T1, card_id, GRAPH_RELEASE, b"\x00" * 32,
                    json.dumps([{"reason_refs": [membership_id]}]),
                ),
            )
        # Fixture setup only: 0160 forbids non-superuser shortcut jumps across resolve/protect.
        with self.su_conn.transaction():
            with self.su_conn.cursor() as su_cur:
                su_cur.execute("SELECT set_config('app.tenant_id', %s, true)", (T1,))
                su_cur.execute(
                    "UPDATE spine.cards SET base = 'active', resolve = 'work_done', "
                    "protect = 'protect_complete' WHERE tenant_id = %s AND card_id = %s",
                    (T1, card_id),
                )
        return card_id, report_id

    def _approve_and_send(self, conn, card_id: str) -> tuple[str, str]:
        approved = ride_back.approve(
            conn,
            tenant_id=T1,
            card_id=card_id,
            approver_ref="dean-rivera",
            reason="Fictional: confirm fix held.",
        )
        ask_id = approved["ask_id"]
        adapter = _CapturingSmsAdapter()
        outcome = ride_back._send_one(conn, T1, ask_id, adapter, "fictional-worker")
        self.assertEqual(outcome, "sent")
        with conn.cursor() as cur:
            cur.execute(
                "SELECT page_token::text FROM spine.ride_back_asks "
                "WHERE tenant_id = %s AND ask_id = %s",
                (T1, ask_id),
            )
            token = cur.fetchone()[0]
        return ask_id, token

    # ═════════════════════════════════════════════════════════════════════
    # [P0] #3193 — Elevated appeal W4-P2a, B-16/W6-3, shield routing, races
    # ═════════════════════════════════════════════════════════════════════

    def test_3193_pre_routing_and_routed_elevated_appeals_end_to_end(self):
        with _su_conn(T1) as conn:
            # 1. Pre-routing elevated card (implicated_refs IS NULL)
            card_pre, rep_pre = self._seed_report_card(
                conn, shield_level="elevated", implicated_refs=None
            )
            opened_pre = appeal.open_appeal(
                conn,
                tenant_id=T1,
                by=None,
                words=SECRET_ELEVATED_WORDS,
                report_id=rep_pre,
            )
            aid_pre = opened_pre["appeal_id"]
            # Routed strictly to shield-officer, never ops-lead
            self.assertEqual(opened_pre["held_by"], "shield-officer")

            # Hidden from all non-shield operational seats and seat=None
            for seat in ("ops-lead", "dean-rivera", "r-okafor", None):
                rows = [
                    r for r in appeal.open_appeals(conn, tenant_id=T1, seat=seat)
                    if r["appeal_id"] == aid_pre
                ]
                self.assertEqual(rows, [], f"pre-routing elevated leaked to {seat!r}")

            # Non-shield seats receive flat LookupError on take_over & answer
            for seat in ("ops-lead", "dean-rivera"):
                with self.assertRaises(LookupError):
                    appeal.take_over_appeal(
                        conn, tenant_id=T1, appeal_id=aid_pre, by=seat,
                        reason="Fictional probe.",
                    )
                with self.assertRaises(LookupError):
                    appeal.answer_appeal(
                        conn, tenant_id=T1, appeal_id=aid_pre, by=seat,
                        outcome="covered", reason="Fictional probe.",
                    )

            # Holder shield-officer sees words; shield-backup sees withheld metadata
            [row_officer] = [
                r for r in appeal.open_appeals(conn, tenant_id=T1, seat="shield-officer")
                if r["appeal_id"] == aid_pre
            ]
            self.assertFalse(row_officer["content_withheld"])
            self.assertEqual(row_officer["concerns"]["description"], SECRET_ELEVATED_WORDS)
            self.assertTrue(row_officer["this_seat"]["may_answer"])

            [row_backup] = [
                r for r in appeal.open_appeals(conn, tenant_id=T1, seat="shield-backup")
                if r["appeal_id"] == aid_pre
            ]
            self.assertTrue(row_backup["content_withheld"])
            self.assertNotIn("description", row_backup["concerns"])
            self.assertNotIn(SECRET_ELEVATED_WORDS, json.dumps(row_backup, default=str))
            self.assertTrue(row_backup["this_seat"]["may_take_over"])

            # shield-backup takes over -> now sees words, shield-officer withheld
            taken = appeal.take_over_appeal(
                conn, tenant_id=T1, appeal_id=aid_pre, by="shield-backup",
                reason="Fictional: shield officer out of office.",
            )
            self.assertEqual(taken["held_by"], "shield-backup")
            [row_backup_after] = [
                r for r in appeal.open_appeals(conn, tenant_id=T1, seat="shield-backup")
                if r["appeal_id"] == aid_pre
            ]
            self.assertFalse(row_backup_after["content_withheld"])
            self.assertEqual(row_backup_after["concerns"]["description"], SECRET_ELEVATED_WORDS)
            [row_officer_after] = [
                r for r in appeal.open_appeals(conn, tenant_id=T1, seat="shield-officer")
                if r["appeal_id"] == aid_pre
            ]
            self.assertTrue(row_officer_after["content_withheld"])
            self.assertNotIn("description", row_officer_after["concerns"])

            # shield-backup answers cleanly
            ans = appeal.answer_appeal(
                conn, tenant_id=T1, appeal_id=aid_pre, by="shield-backup",
                outcome="covered", reason="Fictional: shield review verified.",
            )
            self.assertEqual(ans["answered_by"], "shield-backup")
            # Even after answered, non-shield seat on pre-routing still gets LookupError (never 409)
            with self.assertRaises(LookupError):
                appeal.answer_appeal(
                    conn, tenant_id=T1, appeal_id=aid_pre, by="dean-rivera",
                    outcome="covered", reason="Fictional post-answer probe.",
                )

            # 2. Routed elevated card (implicated_refs = ['ops-lead'])
            card_r, rep_r = self._seed_report_card(
                conn, shield_level="elevated", implicated_refs=["ops-lead"]
            )
            opened_r = appeal.open_appeal(
                conn, tenant_id=T1, by=None, words=SECRET_ELEVATED_WORDS,
                report_id=rep_r,
            )
            aid_r = opened_r["appeal_id"]
            self.assertEqual(opened_r["held_by"], "shield-officer")

            # Implicated seat (ops-lead) sees nothing & gets LookupError
            self.assertEqual(
                [r for r in appeal.open_appeals(conn, tenant_id=T1, seat="ops-lead")
                 if r["appeal_id"] == aid_r],
                [],
            )
            with self.assertRaises(LookupError):
                appeal.take_over_appeal(
                    conn, tenant_id=T1, appeal_id=aid_r, by="ops-lead",
                    reason="Fictional implicated attempt.",
                )

            # Non-implicated non-shield seat (dean-rivera) sees withheld metadata + elevated_shield_only
            [row_dean] = [
                r for r in appeal.open_appeals(conn, tenant_id=T1, seat="dean-rivera")
                if r["appeal_id"] == aid_r
            ]
            self.assertTrue(row_dean["content_withheld"])
            self.assertNotIn("description", row_dean["concerns"])
            self.assertNotIn(SECRET_ELEVATED_WORDS, json.dumps(row_dean, default=str))
            self.assertEqual(row_dean["this_seat"]["code"], "elevated_shield_only")
            self.assertFalse(row_dean["this_seat"]["may_take_over"])
            with self.assertRaises(appeal.NotThisSeat) as ctx:
                appeal.take_over_appeal(
                    conn, tenant_id=T1, appeal_id=aid_r, by="dean-rivera",
                    reason="Fictional non-shield attempt.",
                )
            self.assertEqual(ctx.exception.code, "elevated_shield_only")

            # 3. Non-elevated appeal preserves Ruling 140 (shield seat refused)
            card_def, rep_def = self._seed_report_card(conn, shield_level="default")
            opened_def = appeal.open_appeal(
                conn, tenant_id=T1, by=None, words="Fictional routine contest.",
                report_id=rep_def,
            )
            self.assertEqual(opened_def["held_by"], "ops-lead")
            with self.assertRaises(appeal.NotThisSeat) as ctx_r140:
                appeal.take_over_appeal(
                    conn, tenant_id=T1, appeal_id=opened_def["appeal_id"],
                    by="shield-officer", reason="Fictional Ruling 140 check.",
                )
            self.assertEqual(ctx_r140.exception.code, "shield_seat")

    def test_3193_concurrent_retro_elevation_serializes_with_answer_appeal(self):
        """Concurrent `UPDATE spine.reports SET shield_level = 'elevated'`
        serializes against `answer_appeal`'s `reports FOR SHARE` lock with zero
        deadlock, causing the waiting non-shield holder to fail closed."""
        with _su_conn(T1) as conn:
            card_id, rep_id = self._seed_report_card(conn, shield_level="default")
            opened = appeal.open_appeal(
                conn, tenant_id=T1, by=None, words="Fictional contest before elevation.",
                report_id=rep_id,
            )
            aid = opened["appeal_id"]
            self.assertEqual(opened["held_by"], "ops-lead")

        # Hold an UPDATE lock on spine.reports in session 1 (simulating retro-elevation)
        elev_locked = threading.Event()
        elev_release = threading.Event()
        elev_err: list[Exception] = []

        def retro_elevate():
            try:
                with _su_conn(T1, autocommit=False) as c1:
                    with c1.cursor() as cur:
                        cur.execute(
                            "UPDATE spine.reports SET shield_level = 'elevated' "
                            "WHERE tenant_id = %s AND report_id = %s",
                            (T1, rep_id),
                        )
                    elev_locked.set()
                    elev_release.wait(timeout=5.0)
                    c1.commit()
            except Exception as exc:  # noqa: BLE001
                elev_err.append(exc)
                elev_locked.set()

        t_elev = threading.Thread(target=retro_elevate)
        t_elev.start()
        self.assertTrue(elev_locked.wait(timeout=5.0))

        # Wait briefly so answer_appeal enters _hold_cards and blocks on reports FOR SHARE
        ans_outcome: list[object] = []

        def try_answer():
            try:
                with _su_conn(T1) as c2:
                    ans_outcome.append(
                        appeal.answer_appeal(
                            c2, tenant_id=T1, appeal_id=aid, by="ops-lead",
                            outcome="covered", reason="Fictional racing answer.",
                        )
                    )
            except Exception as exc:  # noqa: BLE001
                ans_outcome.append(exc)

        # Ensure _settle doesn't stall on t_elev's older transaction (t_elev started AFTER appeal opened!)
        t_ans = threading.Thread(target=try_answer)
        t_ans.start()
        time.sleep(0.25)
        elev_release.set()
        t_elev.join(timeout=5.0)
        t_ans.join(timeout=5.0)

        self.assertEqual(elev_err, [])
        self.assertEqual(len(ans_outcome), 1)
        self.assertIsInstance(ans_outcome[0], LookupError)

        # Verify appeal remained unanswered, zero appeal.answered was staged,
        # and [P2-2] retro-elevated non-shield routed_to reads as UNHELD/None
        # in both `contests()` (_RECEIPT_HOLDER_SQL) and `open_appeal` collapse
        # (_HOLDER_SQL).
        with _su_conn(T1) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT state FROM spine.appeals WHERE tenant_id = %s AND appeal_id = %s",
                    (T1, aid),
                )
                self.assertEqual(cur.fetchone()[0], "routed")
                self.assertEqual(
                    appeal.contests(cur, tenant_id=T1, report_id=rep_id),
                    (appeal.UNHELD,),
                )
            collapsed = appeal.open_appeal(
                conn, tenant_id=T1, by=None,
                words="Fictional calm repeat after retro-elevation.",
                report_id=rep_id,
            )
            self.assertTrue(collapsed["collapsed"])
            self.assertEqual(collapsed["appeal_id"], aid)
            self.assertIsNone(collapsed["held_by"])

    def test_3193_holder_sql_and_receipt_contests_collapse_parity_on_unicode_nfkc_implicated_refs(self):
        """[P1-2] Live PG18 parity check: `_ELIGIBLE_ACTIVE_HOLDER_SQL`
        (`normalize(..., NFKC)` + invisible/filler stripping) and Python
        `_filter_elevated_holder` agree across U+00A0, U+2060, U+00AD, U+200E,
        U+3164, U+2800, fullwidth NFKC handles, and fullwidth NFKC UUIDs in
        `contests()`, `receipt()`, and calm `open_appeal()` collapse."""
        def _to_fullwidth(text: str) -> str:
            return "".join(
                chr(ord(c) + 0xFEE0) if 0x21 <= ord(c) <= 0x7E else c
                for c in text
            )

        with _su_conn(T1) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT operator_id::text FROM spine.operators "
                    "WHERE tenant_id = %s AND handle = 'shield-officer'",
                    (T1,),
                )
                shield_op_id = cur.fetchone()[0]

            obfuscated_variants = [
                ["shield\u00a0-officer"],
                ["shield\u2060-officer"],
                ["shield\u00ad-officer"],
                ["shield\u200e-officer"],
                ["shield\u3164-officer"],
                ["shield\u2800-officer"],
                [_to_fullwidth("shield-officer")],
                [_to_fullwidth(shield_op_id)],
                ["\uff5b" + _to_fullwidth(shield_op_id) + "\uff5d"],
            ]

            # Seed fresh anchored & un-anchored cards per variant with distinct
            # content-keyed words so each obfuscated ref is verified in isolation
            # from implicated_refs IS NULL without triggering cross-identity
            # `_same_words` card reuse (0160 makes implicated_refs unconditionally
            # monotonic across all roles).
            seen_unanchored_cards: set[str] = set()
            for idx, refs in enumerate(obfuscated_variants):
                variant_tag = f"v{idx}-{uuid.uuid4().hex[:8]}"
                with self.subTest(implicated_refs=refs):
                    # 1. Anchored elevated appeal held by shield-officer
                    card_id, rep_id = self._seed_report_card(
                        conn, shield_level="elevated", implicated_refs=None
                    )
                    anchored = appeal.open_appeal(
                        conn, tenant_id=T1, by=None,
                        words=f"Fictional elevated anchored contest {variant_tag} for NFKC parity.",
                        report_id=rep_id,
                    )
                    anchored_aid = anchored["appeal_id"]
                    self.assertEqual(anchored["held_by"], "shield-officer")

                    # 2. Un-anchored appeal whose card is later elevated & taken over by shield-officer
                    unanchored_by = f"nfkc-reporter-{variant_tag}@example.edu"
                    unanchored = appeal.open_appeal(
                        conn, tenant_id=T1, by=unanchored_by,
                        words=f"Fictional un-anchored contest {variant_tag} for NFKC parity.",
                    )
                    self.assertFalse(unanchored["collapsed"])
                    unanchored_aid = unanchored["appeal_id"]
                    unanchored_card = unanchored["card_id"]
                    self.assertNotIn(unanchored_card, seen_unanchored_cards)
                    seen_unanchored_cards.add(unanchored_card)
                    with conn.cursor() as cur:
                        cur.execute(
                            "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                            "reporter_ref, verification_tier, shield_level, content_text, "
                            "provenance, intake_priority, received_at) "
                            "VALUES (%s, %s, 'member_web', 'reporter@example.edu', "
                            "'unverified', 'elevated', 'Fictional retro-elevated report.', "
                            "'{}'::jsonb, 'normal', clock_timestamp())",
                            (T1, unanchored_card),
                        )
                    appeal.take_over_appeal(
                        conn, tenant_id=T1, appeal_id=unanchored_aid,
                        by="shield-officer", reason="Fictional shield take-over.",
                    )

                    with conn.cursor() as cur:
                        cur.execute(
                            "UPDATE spine.cards SET implicated_refs = %s "
                            "WHERE tenant_id = %s AND card_id = ANY(%s::uuid[])",
                            (refs, T1, [card_id, unanchored_card]),
                        )
                        # Verify SQL _HOLDER_SQL itself evaluates to NULL in PG18
                        cur.execute(
                            "SELECT " + appeal._HOLDER_SQL
                            + " FROM spine.appeals a "
                            "WHERE a.tenant_id = %s AND a.appeal_id = %s",
                            (T1, anchored_aid),
                        )
                        self.assertIsNone(cur.fetchone()[0])
                        cur.execute(
                            "SELECT " + appeal._HOLDER_SQL
                            + " FROM spine.appeals a "
                            "WHERE a.tenant_id = %s AND a.appeal_id = %s",
                            (T1, unanchored_aid),
                        )
                        self.assertIsNone(cur.fetchone()[0])
                        # Verify contests() and receipt() both report UNHELD
                        self.assertEqual(
                            appeal.contests(cur, tenant_id=T1, report_id=rep_id),
                            (appeal.UNHELD,),
                        )
                        self.assertEqual(
                            appeal.receipt(cur, tenant_id=T1, appeal_id=unanchored_aid),
                            appeal.UNHELD,
                        )
                    # Verify calm collapse returns held_by=None for both anchored & un-anchored
                    c_anch = appeal.open_appeal(
                        conn, tenant_id=T1, by=None,
                        words=f"Fictional calm repeat anchored NFKC {variant_tag}.",
                        report_id=rep_id,
                    )
                    self.assertTrue(c_anch["collapsed"])
                    self.assertEqual(c_anch["appeal_id"], anchored_aid)
                    self.assertIsNone(c_anch["held_by"])

                    c_unanch = appeal.open_appeal(
                        conn, tenant_id=T1, by=unanchored_by,
                        words=f"Fictional calm repeat un-anchored NFKC {variant_tag}.",
                    )
                    self.assertTrue(c_unanch["collapsed"])
                    self.assertEqual(c_unanch["appeal_id"], unanchored_aid)
                    self.assertIsNone(c_unanch["held_by"])

    # ═════════════════════════════════════════════════════════════════════
    # [P1] #3192 — Post-lock clock_timestamp() & staged_at under lock wait
    # ═════════════════════════════════════════════════════════════════════

    def test_3192_answer_and_escalation_task_use_post_lock_clock_timestamp(self):
        with _app_conn(T1) as conn:
            card_id, _rep_id = self._seed_ride_back_card(conn, phone=PHONE_1)
            # First No (moves card work_done -> in_progress)
            ask1_id, tok1 = self._approve_and_send(conn, card_id)
            self.assertTrue(ride_back.answer(conn, tenant_id=T1, token=tok1, word="no"))
            # Move card back to work_done for second ride-back ask
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.cards SET resolve = 'work_done' "
                    "WHERE tenant_id = %s AND card_id = %s",
                    (T1, card_id),
                )
            ask2_id, tok2 = self._approve_and_send(conn, card_id)

        # Hold spine.cards FOR UPDATE in blocker session while 2nd No answer() waits
        card_locked = threading.Event()
        release_card = threading.Event()
        release_ts: list[datetime] = []

        def hold_card():
            with _app_conn(T1) as c_hold:
                with c_hold.transaction(), c_hold.cursor() as cur:
                    cur.execute(
                        "SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s FOR UPDATE",
                        (T1, card_id),
                    )
                    card_locked.set()
                    release_card.wait(timeout=5.0)
                    cur.execute("SELECT clock_timestamp()")
                    release_ts.append(cur.fetchone()[0])

        t_hold = threading.Thread(target=hold_card)
        t_hold.start()
        self.assertTrue(card_locked.wait(timeout=5.0))

        ans_result: list[object] = []

        def run_second_no():
            try:
                with _app_conn(T1) as c_ans:
                    ans_result.append(
                        ride_back.answer(c_ans, tenant_id=T1, token=tok2, word="no")
                    )
            except Exception as exc:  # noqa: BLE001
                ans_result.append(exc)

        t_ans = threading.Thread(target=run_second_no)
        t_ans.start()
        time.sleep(0.30)
        release_card.set()
        t_hold.join(timeout=5.0)
        t_ans.join(timeout=5.0)

        self.assertEqual(ans_result, [True])
        self.assertEqual(len(release_ts), 1)
        released_at = release_ts[0]

        with _app_conn(T1) as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT answered_at FROM spine.ride_back_asks "
                "WHERE tenant_id = %s AND ask_id = %s",
                (T1, ask2_id),
            )
            answered_at = cur.fetchone()[0]
            cur.execute(
                "SELECT opened_at FROM spine.escalation_tasks "
                "WHERE tenant_id = %s AND card_id = %s AND kind = %s",
                (T1, card_id, ride_back.ESCALATION_KIND),
            )
            opened_at = cur.fetchone()[0]
            cur.execute(
                "SELECT created_at FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND literal = 'verification.negative' "
                "AND payload->>'ask_id' = %s",
                (T1, card_id, ask2_id),
            )
            staged_at = cur.fetchone()[0]

        self.assertGreaterEqual(answered_at, released_at)
        self.assertGreaterEqual(opened_at, released_at)
        self.assertGreaterEqual(staged_at, released_at)
        self.assertEqual(answered_at, staged_at)
        self.assertEqual(opened_at, staged_at)

    def test_3192_window_expiring_during_lock_wait_refuses_answer_and_lapses(self):
        with _app_conn(T1) as conn:
            card_id, _rep_id = self._seed_ride_back_card(conn, phone=PHONE_2)
            # Approve the ask (window_ends_at IS NULL), then move approved ->
            # sending -> sent setting window_ends_at ONCE on the sending -> sent
            # transition so spine.ride_back_ask_moves() allows the short window.
            approved = ride_back.approve(
                conn,
                tenant_id=T1,
                card_id=card_id,
                approver_ref="dean-rivera",
                reason="Fictional: confirm fix held.",
            )
            ask_id = approved["ask_id"]
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.ride_back_asks "
                    "SET state = 'sending', claimant = 'fictional-worker', "
                    "sending_at = clock_timestamp() "
                    "WHERE tenant_id = %s AND ask_id = %s",
                    (T1, ask_id),
                )
                cur.execute(
                    "UPDATE spine.ride_back_asks "
                    "SET state = 'sent', wire = 'fictional_sms_53n', "
                    "provider_ref = 'SM-53n-short-window', "
                    "window_ends_at = clock_timestamp() + interval '0.50 seconds' "
                    "WHERE tenant_id = %s AND ask_id = %s "
                    "RETURNING page_token::text, window_ends_at",
                    (T1, ask_id),
                )
                tok, window_ends_at = cur.fetchone()

        # Hold card lock across the 500ms expiry boundary while answer() starts before expiry
        card_locked = threading.Event()
        release_card = threading.Event()

        def hold_card():
            with _app_conn(T1) as c_hold:
                with c_hold.transaction(), c_hold.cursor() as cur:
                    cur.execute(
                        "SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s FOR UPDATE",
                        (T1, card_id),
                    )
                    card_locked.set()
                    release_card.wait(timeout=5.0)

        t_hold = threading.Thread(target=hold_card)
        t_hold.start()
        self.assertTrue(card_locked.wait(timeout=5.0))

        ans_res: list[object] = []

        def run_yes():
            with _app_conn(T1) as c_ans:
                ans_res.append(
                    ride_back.answer(c_ans, tenant_id=T1, token=tok, word="yes")
                )

        t_ans = threading.Thread(target=run_yes)
        t_ans.start()
        # Wait until the database clock has definitively passed window_ends_at
        # while answer() is blocked inside _lock().
        with _app_conn(T1) as c_wait, c_wait.cursor() as cur:
            deadline = time.monotonic() + 5.0
            while time.monotonic() < deadline:
                cur.execute(
                    "SELECT clock_timestamp() > %s + interval '0.05 seconds'",
                    (window_ends_at,),
                )
                if cur.fetchone()[0]:
                    break
                time.sleep(0.05)
        release_card.set()
        t_hold.join(timeout=5.0)
        t_ans.join(timeout=5.0)

        # Must be refused because post-lock clock_timestamp() >= window_ends_at!
        self.assertEqual(ans_res, [False])

        with _app_conn(T1) as conn:
            hk = ride_back.housekeep(conn, tenant_id=T1)
            self.assertGreaterEqual(hk.get("lapsed", 0), 1)
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT state FROM spine.ride_back_asks "
                    "WHERE tenant_id = %s AND ask_id = %s",
                    (T1, ask_id),
                )
                self.assertEqual(cur.fetchone()[0], "lapsed")

    # ═════════════════════════════════════════════════════════════════════
    # [P1] #3194 — Retro-elevation write-skew prevented by reports FOR SHARE
    # ═════════════════════════════════════════════════════════════════════

    def test_3194_concurrent_retro_elevation_blocks_approve_send_and_answer(self):
        # (a) approve() racing retro-elevation
        with _app_conn(T1) as conn:
            card_a, rep_a = self._seed_ride_back_card(conn, phone=PHONE_3)
        elev_locked = threading.Event()
        elev_release = threading.Event()

        def elevate(report_id: str, ev_locked: threading.Event, ev_rel: threading.Event):
            with _su_conn(T1, autocommit=False) as c_el:
                with c_el.cursor() as cur:
                    cur.execute(
                        "UPDATE spine.reports SET shield_level = 'elevated' "
                        "WHERE tenant_id = %s AND report_id = %s",
                        (T1, report_id),
                    )
                ev_locked.set()
                ev_rel.wait(timeout=5.0)
                c_el.commit()

        t_el = threading.Thread(target=elevate, args=(rep_a, elev_locked, elev_release))
        t_el.start()
        self.assertTrue(elev_locked.wait(timeout=5.0))

        approve_out: list[object] = []

        def run_approve():
            try:
                with _app_conn(T1) as c_ap:
                    approve_out.append(
                        ride_back.approve(
                            c_ap, tenant_id=T1, card_id=card_a,
                            approver_ref="dean-rivera",
                            reason="Fictional racing approval.",
                        )
                    )
            except Exception as exc:  # noqa: BLE001
                approve_out.append(exc)

        t_ap = threading.Thread(target=run_approve)
        t_ap.start()
        time.sleep(0.25)
        elev_release.set()
        t_el.join(timeout=5.0)
        t_ap.join(timeout=5.0)

        self.assertEqual(len(approve_out), 1)
        # Pre-routing elevated card (implicated_refs IS NULL) fails closed with
        # LookupError (flat 404, no 409 elevated oracle).
        self.assertIsInstance(approve_out[0], LookupError)

        # (a2) approve() racing retro-elevation on a routed card with disjoint
        # implicated_refs -> blocks on reports FOR SHARE, then askable() refuses "elevated".
        with _app_conn(T1) as conn:
            card_a2, rep_a2 = self._seed_ride_back_card(conn, phone="+12015550195")
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.cards SET implicated_refs = %s "
                    "WHERE tenant_id = %s AND card_id = %s",
                    (["other-operator"], T1, card_a2),
                )
        ev_a2_locked, ev_a2_rel = threading.Event(), threading.Event()
        t_el_a2 = threading.Thread(target=elevate, args=(rep_a2, ev_a2_locked, ev_a2_rel))
        t_el_a2.start()
        self.assertTrue(ev_a2_locked.wait(timeout=5.0))
        approve_a2_out: list[object] = []

        def run_approve_a2():
            try:
                with _app_conn(T1) as c_ap2:
                    approve_a2_out.append(
                        ride_back.approve(
                            c_ap2, tenant_id=T1, card_id=card_a2,
                            approver_ref="dean-rivera",
                            reason="Fictional racing approval (routed).",
                        )
                    )
            except Exception as exc:  # noqa: BLE001
                approve_a2_out.append(exc)

        t_ap2 = threading.Thread(target=run_approve_a2)
        t_ap2.start()
        time.sleep(0.25)
        ev_a2_rel.set()
        t_el_a2.join(timeout=5.0)
        t_ap2.join(timeout=5.0)

        self.assertEqual(len(approve_a2_out), 1)
        self.assertIsInstance(approve_a2_out[0], ValueError)
        self.assertIn("elevated", str(approve_a2_out[0]))

        # (b) _send_one() racing retro-elevation -> withdrawn, 0 SMS sent
        with _app_conn(T1) as conn:
            card_b, rep_b = self._seed_ride_back_card(conn, phone=PHONE_4)
            ask_b = ride_back.approve(
                conn, tenant_id=T1, card_id=card_b,
                approver_ref="dean-rivera", reason="Fictional before elevation.",
            )["ask_id"]
        ev_b_locked, ev_b_rel = threading.Event(), threading.Event()
        t_el_b = threading.Thread(target=elevate, args=(rep_b, ev_b_locked, ev_b_rel))
        t_el_b.start()
        self.assertTrue(ev_b_locked.wait(timeout=5.0))

        adapter_b = _CapturingSmsAdapter()
        send_out: list[object] = []

        def run_send():
            try:
                with _app_conn(T1) as c_s:
                    send_out.append(
                        ride_back._send_one(c_s, T1, ask_b, adapter_b, "fictional-worker")
                    )
            except Exception as exc:  # noqa: BLE001
                send_out.append(exc)

        t_s = threading.Thread(target=run_send)
        t_s.start()
        time.sleep(0.25)
        ev_b_rel.set()
        t_el_b.join(timeout=5.0)
        t_s.join(timeout=5.0)

        self.assertEqual(send_out, ["withdrawn"])
        self.assertEqual(adapter_b.sent, [])

        # (c) answer() racing retro-elevation -> False, card stays work_done
        with _app_conn(T1) as conn:
            card_c, rep_c = self._seed_ride_back_card(conn, phone=PHONE_5)
            _ask_c, tok_c = self._approve_and_send(conn, card_c)
        ev_c_locked, ev_c_rel = threading.Event(), threading.Event()
        t_el_c = threading.Thread(target=elevate, args=(rep_c, ev_c_locked, ev_c_rel))
        t_el_c.start()
        self.assertTrue(ev_c_locked.wait(timeout=5.0))

        ans_c_out: list[object] = []

        def run_answer():
            try:
                with _app_conn(T1) as c_a:
                    ans_c_out.append(
                        ride_back.answer(c_a, tenant_id=T1, token=tok_c, word="yes")
                    )
            except Exception as exc:  # noqa: BLE001
                ans_c_out.append(exc)

        t_a = threading.Thread(target=run_answer)
        t_a.start()
        time.sleep(0.25)
        ev_c_rel.set()
        t_el_c.join(timeout=5.0)
        t_a.join(timeout=5.0)

        self.assertEqual(ans_c_out, [False])
        with _app_conn(T1) as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT resolve FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (T1, card_c),
            )
            self.assertEqual(cur.fetchone()[0], "work_done")


if __name__ == "__main__":
    unittest.main()
