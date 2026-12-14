"""Live PG18 (`spine_app` + `FORCE ROW LEVEL SECURITY` + `ride_back_ask_moves`
trigger) regression witnesses for [P1] #2704: complete cross-card binding
across all four sibling lifecycle paths in `packages/spine/ride_back.py`.

All fixtures use fictional data only (`@example.edu`, `555-01xx`).
"""
from __future__ import annotations

import json
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import ride_back  # noqa: E402
from packages.spine.route.apply import route_card  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402


T1 = db_util.TENANT
NOW = datetime(2026, 8, 4, 15, 0, tzinfo=timezone.utc)
MIRROR_AT = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
GRAPH_RELEASE = "meridian-ridge-graph/v0"
FICTIONAL_PHONES = (
    "+12015550111",
    "+12015550112",
    "+12015550113",
    "+12015550114",
    "+12015550115",
    "+12015550116",
    "+12015550117",
    "+12015550118",
    "+12015550119",
    "+12015550120",
    "+12015550121",
    "+12015550122",
    "+12015550123",
    "+12015550124",
    "+12015550125",
    "+12015550126",
    "+12015550127",
    "+12015550128",
    "+12015550129",
    "+12015550130",
)


def _app_conn(tenant_id: str | None = T1):
    """Open an autocommit connection running as non-superuser `spine_app`."""
    dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
    conn = psycopg.connect(dsn, autocommit=True)
    if tenant_id is not None:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,)
            )
    return conn


class RideBack2704PgTest(unittest.TestCase):
    """Live PG18 witnesses proving all 4 mechanisms of [P1] #2704 end-to-end."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls._phone_seq = 0
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT timezone FROM spine.tenants WHERE tenant_id = %s", (T1,)
            )
            cls._orig_tz = cur.fetchone()[0]
            cur.execute(
                "SELECT value FROM spine.send_policy "
                "WHERE policy_key = 'quiet_hours'"
            )
            cls._orig_quiet = cur.fetchone()[0]
            cur.execute("SELECT now() AT TIME ZONE 'UTC'")
            db_now = cur.fetchone()[0]
            q_start = (db_now + timedelta(hours=3)).strftime("%H:%M")
            q_end = (db_now + timedelta(hours=4)).strftime("%H:%M")
            cur.execute(
                "UPDATE spine.tenants SET timezone = 'UTC' WHERE tenant_id = %s",
                (T1,),
            )
            cur.execute(
                "UPDATE spine.send_policy SET value = %s "
                "WHERE policy_key = 'quiet_hours'",
                (json.dumps({"start": q_start, "end": q_end}),),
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
                    "UPDATE spine.send_policy SET value = %s "
                    "WHERE policy_key = 'quiet_hours'",
                    (json.dumps(cls._orig_quiet),),
                )
        finally:
            cls.su_conn.close()
            db_util.stop_db()

    def _next_phone(self) -> str:
        phone = FICTIONAL_PHONES[type(self)._phone_seq]
        type(self)._phone_seq += 1
        return phone

    def _seed_ride_back_card(self, conn) -> tuple[str, str]:
        """Seed one askable SMS ride-back card; returns `(card_id, report_id)`."""
        phone = self._next_phone()
        member_ref = f"rb-2704-{uuid.uuid4().hex[:8]}"
        entrance = "entr-aspen-west"
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, mirrored_at) "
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
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s)",
                (
                    T1,
                    member_ref,
                    phone,
                    MIRROR_AT - timedelta(hours=1),
                    MIRROR_AT,
                ),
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
                    json.dumps(
                        {
                            "issue_class": "access.entrance",
                            "entities": [entrance],
                            "urgency": "routine",
                            "safety_adjacent": False,
                            "ratification_reason": "fictional 2704 verification fixture",
                            "_actor": {"type": "human", "ref": "dean-rivera"},
                        }
                    ),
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
            cur.execute(
                "UPDATE spine.cards SET base = 'active', resolve = 'work_done', "
                "protect = 'protect_complete' WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            )
        return card_id, report_id

    def _insert_approval(self, conn, *, card_id: str, text: str) -> str:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                "reason, rendering_hash, artifact) VALUES (%s, %s, %s, %s, %s, %s) "
                "RETURNING approval_id::text",
                (
                    T1,
                    card_id,
                    "dean-rivera",
                    "fictional 2704 approval",
                    ride_back._hash(text),
                    json.dumps({"fixture": "2704"}),
                ),
            )
            return cur.fetchone()[0]

    def test_pg_recover_withdraws_stale_sending_mismatched_asks_without_sealing(self):
        with _app_conn() as conn:
            card_a1, report_a1 = self._seed_ride_back_card(conn)
            card_a2, report_a2 = self._seed_ride_back_card(conn)
            card_b, report_b = self._seed_ride_back_card(conn)
            card_ok, report_ok = self._seed_ride_back_card(conn)
            words_a = ride_back.words(conn, tenant_id=T1, card_id=card_a1)
            appr_b1 = self._insert_approval(conn, card_id=card_b, text=words_a)
            appr_a2 = self._insert_approval(conn, card_id=card_a2, text=words_a)
            appr_ok = self._insert_approval(conn, card_id=card_ok, text=words_a)

            with conn.cursor() as cur:
                # 1. Stale sending ask on card_a1 with card_b's approval_id
                cur.execute(
                    "INSERT INTO spine.ride_back_asks (tenant_id, card_id, "
                    "report_id, approval_id, leaf, channel, state, claimant, "
                    "sending_at, wire) VALUES (%s, %s, %s, %s, 'access.entrance', "
                    "'sms', 'sending', 'w-2704', now() - interval '10 minutes', "
                    "'fictional_sms_2704') RETURNING ask_id::text",
                    (T1, card_a1, report_a1, appr_b1),
                )
                ask_bad_appr = cur.fetchone()[0]
                # 2. Stale sending ask on card_a2 with card_b's report_id
                cur.execute(
                    "INSERT INTO spine.ride_back_asks (tenant_id, card_id, "
                    "report_id, approval_id, leaf, channel, state, claimant, "
                    "sending_at, wire) VALUES (%s, %s, %s, %s, 'access.entrance', "
                    "'sms', 'sending', 'w-2704', now() - interval '10 minutes', "
                    "'fictional_sms_2704') RETURNING ask_id::text",
                    (T1, card_a2, report_b, appr_a2),
                )
                ask_bad_rep = cur.fetchone()[0]
                # 3. Lawful stale sending ask on card_ok
                cur.execute(
                    "INSERT INTO spine.ride_back_asks (tenant_id, card_id, "
                    "report_id, approval_id, leaf, channel, state, claimant, "
                    "sending_at, wire) VALUES (%s, %s, %s, %s, 'access.entrance', "
                    "'sms', 'sending', 'w-2704', now() - interval '10 minutes', "
                    "'fictional_sms_2704') RETURNING ask_id::text",
                    (T1, card_ok, report_ok, appr_ok),
                )
                ask_ok = cur.fetchone()[0]

            out = ride_back.housekeep(conn, tenant_id=T1)
            self.assertNotIn("errors", out)
            self.assertGreaterEqual(out.get("withdrawn", 0), 2)
            self.assertGreaterEqual(out.get("recovered", 0), 1)

            with conn.cursor() as cur:
                cur.execute(
                    "SELECT state, why FROM spine.ride_back_asks "
                    "WHERE tenant_id = %s AND ask_id = %s",
                    (T1, ask_bad_appr),
                )
                self.assertEqual(cur.fetchone(), ("withdrawn", "approval_card_mismatch"))
                cur.execute(
                    "SELECT state, why FROM spine.ride_back_asks "
                    "WHERE tenant_id = %s AND ask_id = %s",
                    (T1, ask_bad_rep),
                )
                self.assertEqual(cur.fetchone(), ("withdrawn", "report_card_mismatch"))
                cur.execute(
                    "SELECT state FROM spine.ride_back_asks "
                    "WHERE tenant_id = %s AND ask_id = %s",
                    (T1, ask_ok),
                )
                self.assertEqual(cur.fetchone(), ("outcome_ambiguous",))
                # Zero verification.ride_back_sent staged on either victim card
                for victim in (card_a1, card_a2):
                    cur.execute(
                        "SELECT count(*) FROM spine.event_staging "
                        "WHERE tenant_id = %s AND card_id = %s "
                        "AND literal = 'verification.ride_back_sent'",
                        (T1, victim),
                    )
                    self.assertEqual(cur.fetchone()[0], 0)
                # Lawful card_ok DID seal verification.ride_back_sent with recovered=True
                cur.execute(
                    "SELECT payload FROM spine.event_staging "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "AND literal = 'verification.ride_back_sent'",
                    (T1, card_ok),
                )
                rows = cur.fetchall()
                self.assertEqual(len(rows), 1)
                self.assertTrue(rows[0][0].get("recovered"))

            # Both victim cards' open slots are freed: lawful approve succeeds.
            approved = ride_back.approve(
                conn,
                tenant_id=T1,
                card_id=card_a1,
                approver_ref="dean-rivera",
                reason="fictional 2704 lawful retry",
            )
            self.assertEqual(approved["state"], "approved")

    def test_pg_housekeep_and_lapse_withdraw_expired_live_mismatched_asks(self):
        with _app_conn() as conn:
            card_b, report_b = self._seed_ride_back_card(conn)
            words_b = ride_back.words(conn, tenant_id=T1, card_id=card_b)

            # Part A: housekeep() withdraws expired live mismatched asks (sent & outcome_ambiguous)
            for state in ride_back.LIVE:
                for label, cross_kind in (("cross_approval", "approval"), ("cross_report", "report")):
                    with self.subTest(via="housekeep", state=state, case=label):
                        card_a, report_a = self._seed_ride_back_card(conn)
                        appr_id = (
                            self._insert_approval(conn, card_id=card_b, text=words_b)
                            if cross_kind == "approval"
                            else self._insert_approval(conn, card_id=card_a, text=words_b)
                        )
                        rep_id = report_b if cross_kind == "report" else report_a
                        expected_why = f"{cross_kind}_card_mismatch"
                        with conn.cursor() as cur:
                            cur.execute(
                                "INSERT INTO spine.ride_back_asks (tenant_id, card_id, "
                                "report_id, approval_id, leaf, channel, state, wire, "
                                "window_ends_at) VALUES (%s, %s, %s, %s, 'access.entrance', "
                                "'sms', %s, 'fictional_sms_2704', now() - interval '5 minutes') "
                                "RETURNING ask_id::text",
                                (T1, card_a, rep_id, appr_id, state),
                            )
                            ask_id = cur.fetchone()[0]
                        out = ride_back.housekeep(conn, tenant_id=T1)
                        self.assertNotIn("errors", out)
                        with conn.cursor() as cur:
                            cur.execute(
                                "SELECT state, why FROM spine.ride_back_asks "
                                "WHERE tenant_id = %s AND ask_id = %s",
                                (T1, ask_id),
                            )
                            self.assertEqual(cur.fetchone(), ("withdrawn", expected_why))

            # Part B: direct _lapse() also withdraws expired live mismatched asks
            card_direct, report_direct = self._seed_ride_back_card(conn)
            appr_direct_b = self._insert_approval(conn, card_id=card_b, text=words_b)
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.ride_back_asks (tenant_id, card_id, "
                    "report_id, approval_id, leaf, channel, state, wire, "
                    "window_ends_at) VALUES (%s, %s, %s, %s, 'access.entrance', "
                    "'sms', 'sent', 'fictional_sms_2704', now() - interval '5 minutes') "
                    "RETURNING ask_id::text",
                    (T1, card_direct, report_direct, appr_direct_b),
                )
                ask_direct = cur.fetchone()[0]
            direct_report: dict = {}
            ride_back._lapse(conn, T1, direct_report)
            self.assertEqual(direct_report.get("lapsed", 0), 0)
            self.assertGreaterEqual(direct_report.get("withdrawn", 0), 1)
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT state, why FROM spine.ride_back_asks "
                    "WHERE tenant_id = %s AND ask_id = %s",
                    (T1, ask_direct),
                )
                self.assertEqual(cur.fetchone(), ("withdrawn", "approval_card_mismatch"))

            # Part C: lawful expired sent ask still lapses cleanly via housekeep()
            card_law, report_law = self._seed_ride_back_card(conn)
            appr_law = self._insert_approval(conn, card_id=card_law, text=words_b)
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.ride_back_asks (tenant_id, card_id, "
                    "report_id, approval_id, leaf, channel, state, wire, "
                    "window_ends_at) VALUES (%s, %s, %s, %s, 'access.entrance', "
                    "'sms', 'sent', 'fictional_sms_2704', now() - interval '5 minutes') "
                    "RETURNING ask_id::text",
                    (T1, card_law, report_law, appr_law),
                )
                ask_law = cur.fetchone()[0]
            ride_back.housekeep(conn, tenant_id=T1)
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT state FROM spine.ride_back_asks "
                    "WHERE tenant_id = %s AND ask_id = %s",
                    (T1, ask_law),
                )
                self.assertEqual(cur.fetchone(), ("lapsed",))

    def test_pg_terminal_close_candidates_ignores_mismatched_lapsed(self):
        with _app_conn() as conn:
            card_b, report_b = self._seed_ride_back_card(conn)
            card_v1, report_v1 = self._seed_ride_back_card(conn)
            card_v2, report_v2 = self._seed_ride_back_card(conn)
            card_ok, report_ok = self._seed_ride_back_card(conn)
            words_b = ride_back.words(conn, tenant_id=T1, card_id=card_b)
            appr_b = self._insert_approval(conn, card_id=card_b, text=words_b)
            appr_v2 = self._insert_approval(conn, card_id=card_v2, text=words_b)
            appr_ok = self._insert_approval(conn, card_id=card_ok, text=words_b)

            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.ride_back_asks (tenant_id, card_id, "
                    "report_id, approval_id, leaf, channel, state, wire, "
                    "window_ends_at) VALUES (%s, %s, %s, %s, 'access.entrance', "
                    "'sms', 'lapsed', 'fictional_sms_2704', now() - interval '1 hour')",
                    (T1, card_v1, report_v1, appr_b),
                )
                cur.execute(
                    "INSERT INTO spine.ride_back_asks (tenant_id, card_id, "
                    "report_id, approval_id, leaf, channel, state, wire, "
                    "window_ends_at) VALUES (%s, %s, %s, %s, 'access.entrance', "
                    "'sms', 'lapsed', 'fictional_sms_2704', now() - interval '1 hour')",
                    (T1, card_v2, report_b, appr_v2),
                )
                cur.execute(
                    "INSERT INTO spine.ride_back_asks (tenant_id, card_id, "
                    "report_id, approval_id, leaf, channel, state, wire, "
                    "window_ends_at) VALUES (%s, %s, %s, %s, 'access.entrance', "
                    "'sms', 'lapsed', 'fictional_sms_2704', now() - interval '1 hour') "
                    "RETURNING ask_id::text",
                    (T1, card_ok, report_ok, appr_ok),
                )
                ask_ok = cur.fetchone()[0]
                candidates = ride_back.terminal_close_candidates(cur, T1)

            self.assertNotIn(card_v1, candidates)
            self.assertNotIn(card_v2, candidates)
            self.assertEqual(candidates.get(card_ok), ask_ok)

    def test_pg_attestation_approve_holds_count_and_negatives_ignore_mismatched_asks(self):
        with _app_conn() as conn:
            card_b, report_b = self._seed_ride_back_card(conn)
            words_b = ride_back.words(conn, tenant_id=T1, card_id=card_b)

            # 1. Mismatched answered/yes must NOT bypass "ask the reporter first"
            card_yes, report_yes = self._seed_ride_back_card(conn)
            appr_b_yes = self._insert_approval(conn, card_id=card_b, text=words_b)
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.ride_back_asks (tenant_id, card_id, "
                    "report_id, approval_id, leaf, channel, state, answer, "
                    "answered_at, wire, window_ends_at) VALUES (%s, %s, %s, %s, "
                    "'access.entrance', 'sms', 'answered', 'yes', now(), "
                    "'fictional_sms_2704', now() + interval '70 hours')",
                    (T1, card_yes, report_yes, appr_b_yes),
                )
                self.assertEqual(
                    ride_back.attestation_refusal(cur, T1, card_yes),
                    "'reporter_ride_back': ask the reporter first",
                )
                self.assertEqual(ride_back.holds_rows(cur, T1, card_yes), [])

            # 2. Mismatched lapsed must NOT deadlock attestation_refusal or lawful approve()
            card_lapsed, report_lapsed = self._seed_ride_back_card(conn)
            appr_lapsed_own = self._insert_approval(conn, card_id=card_lapsed, text=words_b)
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.ride_back_asks (tenant_id, card_id, "
                    "report_id, approval_id, leaf, channel, state, wire, "
                    "window_ends_at) VALUES (%s, %s, %s, %s, 'access.entrance', "
                    "'sms', 'lapsed', 'fictional_sms_2704', now() - interval '1 hour')",
                    (T1, card_lapsed, report_b, appr_lapsed_own),
                )
                self.assertEqual(
                    ride_back.attestation_refusal(cur, T1, card_lapsed),
                    "'reporter_ride_back': ask the reporter first",
                )
            approved = ride_back.approve(
                conn,
                tenant_id=T1,
                card_id=card_lapsed,
                approver_ref="dean-rivera",
                reason="fictional 2704 approval past mismatched lapsed",
            )
            self.assertEqual(approved["state"], "approved")

            # 3. Mismatched answered/no must NOT be counted by _count_answered_no
            #    AND must NOT inflate negatives / open escalation on first lawful No.
            before_report: dict = {}
            ride_back._count_answered_no(conn, T1, before_report)
            before_count = before_report.get("answered_no", 0)

            card_no, report_no = self._seed_ride_back_card(conn)
            appr_b_no = self._insert_approval(conn, card_id=card_b, text=words_b)
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.ride_back_asks (tenant_id, card_id, "
                    "report_id, approval_id, leaf, channel, state, answer, "
                    "answered_at, wire, window_ends_at) VALUES (%s, %s, %s, %s, "
                    "'access.entrance', 'sms', 'answered', 'no', now(), "
                    "'fictional_sms_2704', now() + interval '70 hours')",
                    (T1, card_no, report_no, appr_b_no),
                )
            after_bad_report: dict = {}
            ride_back._count_answered_no(conn, T1, after_bad_report)
            self.assertEqual(after_bad_report.get("answered_no", 0), before_count)

            # Now seed a lawful live ask on card_no and answer 'no' once:
            # negatives must be 1 (not 2) and zero escalation task opened.
            appr_no_lawful = self._insert_approval(conn, card_id=card_no, text=words_b)
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.ride_back_asks (tenant_id, card_id, "
                    "report_id, approval_id, leaf, channel, state, wire, "
                    "window_ends_at) VALUES (%s, %s, %s, %s, 'access.entrance', "
                    "'sms', 'sent', 'fictional_sms_2704', now() + interval '70 hours') "
                    "RETURNING page_token::text",
                    (T1, card_no, report_no, appr_no_lawful),
                )
                live_token = cur.fetchone()[0]
            self.assertTrue(
                ride_back.answer(conn, tenant_id=T1, token=live_token, word="no")
            )
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT payload FROM spine.event_staging "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "AND literal = 'verification.negative'",
                    (T1, card_no),
                )
                [(neg_payload,)] = cur.fetchall()
                self.assertEqual(neg_payload["negatives"], 1)
                self.assertNotIn("escalation_task_id", neg_payload)
                cur.execute(
                    "SELECT count(*) FROM spine.escalation_tasks "
                    "WHERE tenant_id = %s AND card_id = %s AND kind = %s",
                    (T1, card_no, ride_back.ESCALATION_KIND),
                )
                self.assertEqual(cur.fetchone()[0], 0)
            # And now that card_no has a lawful newest answered/no, count increments by 1!
            after_good_report: dict = {}
            ride_back._count_answered_no(conn, T1, after_good_report)
            self.assertEqual(after_good_report.get("answered_no", 0), before_count + 1)


if __name__ == "__main__":
    unittest.main()
