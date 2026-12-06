"""Ruling 165 (2026-09-30) — Member-Door Throttles Discernment Bounds Witness.

Ruling 165's discernment bound:
    "A throttle on attempts at a person's own record doors (the report receipt,
    the one-time code, the appeal), keyed on the identity presented and expiring
    within 24h — it never blocks or delays a report or an emergency redirect,
    never removes the person's right to be answered by a named human, and every
    throttling is logged."

Kill table (every failure mode refused by this module):
  K1  Unbounded throttle window (> 24h) or non-positive window constant on any
      member door (`appeal.APPEAL_BURST`, `member_sign_in.CAP_SHORT`,
      `member_sign_in.CAP_LONG`, `member_sign_in.STALE_MINUTES`,
      `damper.ADMISSION`, `damper.BURST`, `record_requests.FOLD_MINUTES`).
  K2  Non-dialable fictional phone literal in this witness module (outside the
      admitted `201-555-01xx` E.164 dialable fictional range).
  K3  One-time code door cap fails to enforce `CAP_SHORT` (3/15m) or `CAP_LONG`
      (5/24h), fails to log every throttle durably as `outcome = 'throttled'`
      in `spine.member_sign_ins`, or leaks the raw phone number or raw code
      into `spine.member_sign_ins`.
  K3b One-time code door throttle is campus-wide instead of keyed strictly on
      the identity presented (throttling `MEMBER_PHONE` at `CAP_LONG` also
      throttles a distinct current member `OTHER_MEMBER_PHONE`).
  K4  One-time code door throttle blocks or delays a new calm report or an
      emergency redirect over web (`POST /api/reports`) or SMS
      (`POST /webhooks/sms/inbound`) from the same throttled member/phone.
  K5  One-time code door throttle removes named-human access at `/ask`
      (`POST /ask` fails to return 200, yield `/ask/{token}`, or create a live
      `spine.record_requests` row routed to the campus's active shield officer).
  K6  One-time code door throttle fails to expire within 24h (prior sends moved
      25h earlier on the DB clock still prevent a fresh request from settling
      as `outcome = 'sent'`).
  K7  Appeal burst throttle fails to collapse a second calm contest on the same
      receipt inside 24h (`collapsed is True`, returning the live `appeal_id`
      and `held_by` named human), silently drops the contest, or duplicates
      `spine.appeals` / `appeal.opened` / `appeal.routed` rows.
  K8  Appeal burst collapse swallows an emergency-worded contest on the same
      receipt (`POST /r/{receipt}` fails to return 200 with the section 5.8
      model-free HTML deflection page `receipt_door.deflection_page`, fails to
      stage `redirect.deflection_sealed`, or fails to advance `spine.cards.overlay`
      to `contact_attempted`) or blocks new reports (`POST /api/reports`) or `/ask`.
  K9  Appeal burst collapse fails to expire within 24h (an open calm appeal
      older than `APPEAL_BURST['window_seconds']` still collapses a fresh calm
      contest instead of opening a new appeal with `collapsed is False`).
  K10 Repeated `GET /r/{receipt}` reads fail to return the honest status page,
      block `POST /api/reports`, emergency redirects, or `POST /ask`, or leak
      the raw receipt token into rendered HTML or `access.member_view` seals.

Declared scope limits (honest accounting — NOT whole-ruling closure):
  - **Appeal burst collapse is not durably logged on `main`:** Both collapse
    returns in `packages/spine/appeal.py` (identity leg and same-words leg)
    currently return `{"collapsed": True, ...}` with zero DB write, zero
    `spine.event_staging` seal, and zero log call, and neither `api/app.py`
    caller logs the collapse. A separate product follow-up is owed before
    Ruling 165's `"every throttling is logged"` clause is closed for the
    appeal door; this witness proves the built discernment bounds without
    claiming whole-ruling closure while that product leg is unbuilt.
  - **`/m/code` HTTP routes not yet mounted:** `/m/code` routes (#504 slice 1.1
    part 2) are not mounted in `api/app.py` yet, so the one-time-code door
    throttle is driven through `member_sign_in.request` + `member_sign_in.lane`
    directly.
  - **`GET /r/{receipt}` is unthrottled on `main`:** `api/app.py::report_read`
    does not consult `damper.ADMISSION`, and no separate per-identity
    receipt-read lockout table exists yet on `main`.
  - **Section 18 precedent row untouched:** Adding the Ruling 165 precedent row
    to section 18 of `3_Engineering.md` is a founder-wall edit and is untouched
    here.

Every identity, campus, seat, word, and phone number here is fictional.
"""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import re
import secrets
import sys
import unittest
from datetime import datetime, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import appeal, member_sign_in, record_requests  # noqa: E402
from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
from packages.spine.notify.twilio_shape import is_dialable_fictional_number  # noqa: E402

#: Dialable fictional E.164 phone numbers (`201-555-01xx` only).
MEMBER_PHONE = "+12015550171"
OTHER_MEMBER_PHONE = "+12015550172"
MODULE_PHONES = (MEMBER_PHONE, OTHER_MEMBER_PHONE)

#: Fictional test-only session secret (restored on cleanup).
TEST_SECRET = "test-session-secret-ruling-165-discernment"

#: Fictional campus seats seeded by 0092 / 0137.
ONCALL_SEAT = "ops-lead"
SHIELD_OFFICER = "shield-officer"

#: Deterministic calm and emergency probe texts (pinned offline against tripwire).
CALM_WEB_REPORT_CODE = "The Loop Hall third-floor radiator valve is leaking water."
CALM_SMS_REPORT_CODE = "The Loop Hall east stairwell light is flickering."
EMERGENCY_WEB_REPORT_CODE = "There is smoke and fire in Loop Hall basement right now."
EMERGENCY_SMS_REPORT_CODE = "There is a gas leak in Loop Hall kitchen right now."

CALM_APPEAL_BASE_REPORT = "The Loop Hall north hallway ceiling tile is loose."
CALM_APPEAL_FIRST = "The north hallway ceiling tile was not repaired yet."
CALM_APPEAL_SECOND = "Still waiting on the north hallway ceiling repair."
EMERGENCY_APPEAL_CONTEST = "There is thick smoke pouring from the north hallway ceiling right now."
CALM_WEB_REPORT_APPEAL = "The Loop Hall west entrance door closer is stiff."
EMERGENCY_WEB_REPORT_APPEAL = "Someone is trapped in the Loop Hall west elevator right now."
CALM_APPEAL_EXPIRED_BASE = "The Loop Hall south stairwell handrail bracket is loose."
CALM_APPEAL_EXPIRED_PRIOR = "Prior calm contest from over twenty-four hours ago."
CALM_APPEAL_EXPIRED_FRESH = "Follow-up calm contest after twenty-four hours elapsed."

CALM_RECEIPT_BASE_REPORT = "The Loop Hall courtyard bench slat is cracked."
CALM_WEB_REPORT_RECEIPT = "The Loop Hall east bicycle rack bolt is missing."
EMERGENCY_WEB_REPORT_RECEIPT = "There is an explosion sound and smoke in Loop Hall courtyard."

ASK_LINK_RE = re.compile(r'href="/ask/([A-Za-z0-9_-]{43})"')
CODE_DIGITS_RE = re.compile(r"code is ([0-9]{8})\.")

_CALM_PROBES = (
    CALM_WEB_REPORT_CODE,
    CALM_SMS_REPORT_CODE,
    CALM_APPEAL_BASE_REPORT,
    CALM_APPEAL_FIRST,
    CALM_APPEAL_SECOND,
    CALM_WEB_REPORT_APPEAL,
    CALM_APPEAL_EXPIRED_BASE,
    CALM_APPEAL_EXPIRED_PRIOR,
    CALM_APPEAL_EXPIRED_FRESH,
    CALM_RECEIPT_BASE_REPORT,
    CALM_WEB_REPORT_RECEIPT,
)
_EMERGENCY_PROBES = (
    EMERGENCY_WEB_REPORT_CODE,
    EMERGENCY_SMS_REPORT_CODE,
    EMERGENCY_APPEAL_CONTEST,
    EMERGENCY_WEB_REPORT_APPEAL,
    EMERGENCY_WEB_REPORT_RECEIPT,
)


class _VirtualClock:
    """Deterministic virtual clock passed into `SendBudget` (never wall clock)."""

    def __init__(self, start: float = 1000.0):
        self.t = start

    def __call__(self) -> float:
        return self.t


class _FakeSmsSeam:
    """In-process SMS seam recording every send (`notify/provider.py` compatible)."""

    wire = "fake"

    def __init__(self):
        self.sent: list[tuple[str, str, str]] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        self.sent.append((endpoint, body, client_ref))
        return f"SM-{client_ref[:8]}"


class Ruling165OfflineContract(unittest.TestCase):
    """Fast zero-DB witness for Ruling 165's <= 24h bounds and fictional hygiene."""

    def test_K1_all_member_door_throttle_windows_expire_within_24_hours(self):
        """K1. Every member-door throttle window is strictly positive and <= 24h."""
        max_seconds = 24 * 60 * 60  # 86400
        max_minutes = 24 * 60       # 1440

        appeal_win = appeal.APPEAL_BURST["window_seconds"]
        self.assertGreater(appeal_win, 0)
        self.assertLessEqual(appeal_win, max_seconds)

        short_count, short_mins = member_sign_in.CAP_SHORT
        long_count, long_mins = member_sign_in.CAP_LONG
        self.assertGreater(short_count, 0)
        self.assertGreaterEqual(long_count, short_count)
        self.assertGreater(short_mins, 0)
        self.assertLessEqual(short_mins, max_minutes)
        self.assertGreater(long_mins, 0)
        self.assertLessEqual(long_mins, max_minutes)
        self.assertLessEqual(short_mins, long_mins)
        self.assertGreater(member_sign_in.STALE_MINUTES, 0)
        self.assertLessEqual(member_sign_in.STALE_MINUTES, max_minutes)

        admission_win = damper.ADMISSION["window_seconds"]
        burst_win = damper.BURST["window_seconds"]
        self.assertGreater(admission_win, 0)
        self.assertLessEqual(admission_win, max_seconds)
        self.assertGreater(burst_win, 0)
        self.assertLessEqual(burst_win, max_seconds)

        self.assertGreater(record_requests.FOLD_MINUTES, 0)
        self.assertLessEqual(record_requests.FOLD_MINUTES, max_minutes)

    def test_K2_module_fictional_phones_are_dialable_201_555_01xx(self):
        """K2. Every fictional phone literal in this witness module is dialable."""
        self.assertGreaterEqual(len(MODULE_PHONES), 2)
        for phone in MODULE_PHONES:
            with self.subTest(phone=phone):
                self.assertTrue(
                    is_dialable_fictional_number(phone),
                    f"{phone!r} failed is_dialable_fictional_number",
                )
                self.assertTrue(
                    len(phone) == 12
                    and phone.startswith("+1")
                    and phone[2:5] == "201"
                    and phone[5:8] == "555"
                    and phone[8:10] == "01"
                    and phone[10:].isdigit(),
                    f"{phone!r} is not E.164 201-555-01xx",
                )

    def test_calm_and_emergency_probes_classify_as_expected(self):
        """Probes used by the live PG witness cannot go vacuous on lexicon drift."""
        for text in _CALM_PROBES:
            with self.subTest(calm=text):
                self.assertFalse(tripwire_hit(text), f"expected calm text: {text!r}")
        for text in _EMERGENCY_PROBES:
            with self.subTest(emergency=text):
                self.assertTrue(tripwire_hit(text), f"expected emergency hit: {text!r}")


class Ruling165MemberThrottlesLivePgWitness(unittest.TestCase):
    """Live PostgreSQL 18 witness proving Ruling 165's discernment bounds."""

    @classmethod
    def setUpClass(cls):
        import psycopg
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        from packages.spine.tests import db_util

        cls.tenant_id = db_util.TENANT
        saved_env = {
            key: os.environ.get(key)
            for key in ("SPINE_DATABASE_URL", "SPINE_TENANT_ID", "SPINE_SESSION_SECRET")
        }

        def _restore_env():
            for key, prior in saved_env.items():
                if prior is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = prior

        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.addClassCleanup(_restore_env)

        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = cls.tenant_id
        os.environ["SPINE_SESSION_SECRET"] = TEST_SECRET

        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.conn.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (cls.tenant_id,)
        )
        cls.conn.execute(
            "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
            "VALUES (%s, %s) ON CONFLICT DO NOTHING",
            (cls.tenant_id, ONCALL_SEAT),
        )
        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)

    def setUp(self):
        os.environ["SPINE_TENANT_ID"] = self.tenant_id
        os.environ["SPINE_SESSION_SECRET"] = TEST_SECRET
        self.client.cookies.clear()
        self._q(
            "UPDATE spine.member_sign_ins "
            "SET requested_at = requested_at - interval '1 day' "
            "WHERE tenant_id = %s AND state = 'queued'",
            self.tenant_id,
        )

    def _q(self, sql: str, *params):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (self.tenant_id,)
            )
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else []

    def _budget(self):
        from packages.spine.notify.budget import SendBudget

        return SendBudget(
            member_sign_in.MEMBER_CODE_BUDGET_SECONDS, clock=_VirtualClock()
        )

    def _seed_current_member(self, endpoint: str, ref: str) -> None:
        self._q(
            "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, "
            "relation, valid_from, source, as_of) "
            "VALUES (%s, %s, 'space-r165', 'residence', "
            "now() - interval '30 days', 'sis.housing', now() - interval '1 hour')",
            self.tenant_id,
            ref,
        )
        self._q(
            "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, "
            "endpoint, source, as_of, mirrored_at, opted_out) "
            "VALUES (%s, %s, 'sms', %s, 'sis.contacts', now(), now(), false)",
            self.tenant_id,
            ref,
            endpoint,
        )

    def _queue_code(self, endpoint: str) -> bytes:
        challenge = secrets.token_bytes(32)
        challenge_hash = hashlib.sha256(challenge).digest()
        member_sign_in.request(
            self.conn,
            tenant_id=self.tenant_id,
            challenge_hash=challenge_hash,
            endpoint=endpoint,
        )
        return challenge_hash

    def _code_rows(self, endpoint: str):
        mac = member_sign_in.handle_mac(
            TEST_SECRET.encode("utf-8"), self.tenant_id, endpoint
        )
        return self._q(
            "SELECT state, outcome, contact_ids IS NULL, code_mac IS NOT NULL "
            "FROM spine.member_sign_ins "
            "WHERE tenant_id = %s AND kind = 'code' AND handle_mac = %s "
            "ORDER BY requested_at, sign_in_id",
            self.tenant_id,
            mac,
        )

    def _assert_no_raw_code_or_phone_in_sign_ins(
        self, endpoint: str, wire: _FakeSmsSeam
    ) -> None:
        mac = member_sign_in.handle_mac(
            TEST_SECRET.encode("utf-8"), self.tenant_id, endpoint
        )
        dumped = "\n".join(
            row[0]
            for row in self._q(
                "SELECT s::text FROM spine.member_sign_ins s "
                "WHERE s.tenant_id = %s AND s.handle_mac = %s",
                self.tenant_id,
                mac,
            )
        )
        self.assertNotIn(endpoint, dumped, "raw phone number leaked into member_sign_ins")
        self.assertNotIn(
            endpoint.lstrip("+"),
            dumped,
            "bare phone digits leaked into member_sign_ins",
        )
        for sent_ep, body, _ref in wire.sent:
            if sent_ep != endpoint:
                continue
            match = CODE_DIGITS_RE.search(body)
            self.assertIsNotNone(match, f"unexpected code SMS body: {body!r}")
            self.assertNotIn(
                match.group(1),
                dumped,
                "raw one-time code leaked into member_sign_ins",
            )

    def _assert_ask_preserved(self, words: str) -> str:
        from packages.spine import roles
        from packages.spine.api import ask_door

        self.client.cookies.clear()
        resp = self.client.post("/ask", data={"words": words})
        self.assertEqual(resp.status_code, 200, "POST /ask must remain open")
        tokens = ASK_LINK_RE.findall(resp.text)
        self.assertEqual(len(tokens), 1, "POST /ask must yield one /ask/{token} link")
        token = tokens[0]

        digest = record_requests.hash_of(token)
        self.assertIsNotNone(digest)
        rows = self._q(
            "SELECT request_id::text, routed_to, final_class, words_scrubbed_at "
            "FROM spine.record_requests "
            "WHERE tenant_id = %s AND token_hash = %s",
            self.tenant_id,
            digest,
        )
        self.assertEqual(len(rows), 1, "POST /ask must persist a record_requests row")
        _req_id, routed_to, final_class, scrubbed_at = rows[0]
        self.assertEqual(routed_to, "shield_officer")
        self.assertIsNone(final_class)
        self.assertIsNone(scrubbed_at)

        holders = roles.holders(
            self.conn, tenant_id=self.tenant_id, role="shield_officer"
        )
        self.assertIn(SHIELD_OFFICER, holders)

        page = self.client.get(f"/ask/{token}")
        self.assertEqual(page.status_code, 200)
        self.assertIn(ask_door.ASK_DRAFTS["N-10"], page.text)
        return token

    def test_1_one_time_code_door_throttle_and_discernment_bounds(self):
        """K3, K3b, K4, K5, K6: Code-door CAP_SHORT & CAP_LONG throttle durably
        without leaking secrets, stay strictly keyed on the identity presented
        (never blocking another member), never block reports/emergency redirects/
        named-human /ask, and expire within 24h."""
        from packages.spine.api import app as api

        ep = MEMBER_PHONE
        other_ep = OTHER_MEMBER_PHONE
        self._seed_current_member(ep, "r165-member-code")
        self._seed_current_member(other_ep, "r165-member-other")
        wire = _FakeSmsSeam()
        mac = member_sign_in.handle_mac(
            TEST_SECRET.encode("utf-8"), self.tenant_id, ep
        )

        # 1. Drive CAP_SHORT (3 sends inside 15 min) -> 4th settles throttled.
        for _ in range(4):
            self._queue_code(ep)
        out_short = member_sign_in.lane(
            self.conn, tenant_id=self.tenant_id, adapter=wire, budget=self._budget()
        )
        self.assertEqual(out_short.get("sent"), 3, out_short)
        self.assertEqual(out_short.get("throttled"), 1, out_short)
        self.assertEqual(len([s for s in wire.sent if s[0] == ep]), 3)
        self.assertEqual(
            self._code_rows(ep),
            [
                ("done", "sent", True, True),
                ("done", "sent", True, True),
                ("done", "sent", True, True),
                ("done", "throttled", True, False),
            ],
        )
        self._assert_no_raw_code_or_phone_in_sign_ins(ep, wire)

        # 2. Backdate past CAP_SHORT (20 min ago, still inside 24h) -> 2 more send
        #    (total 5 inside 24h = CAP_LONG), 6th settles throttled.
        self._q(
            "UPDATE spine.member_sign_ins "
            "SET requested_at = requested_at - interval '20 minutes', "
            "    sent_at = sent_at - interval '20 minutes', "
            "    expires_at = expires_at - interval '20 minutes' "
            "WHERE tenant_id = %s AND handle_mac = %s",
            self.tenant_id,
            mac,
        )
        for _ in range(3):
            self._queue_code(ep)
        out_long = member_sign_in.lane(
            self.conn, tenant_id=self.tenant_id, adapter=wire, budget=self._budget()
        )
        self.assertEqual(out_long.get("sent"), 2, out_long)
        self.assertEqual(out_long.get("throttled"), 1, out_long)
        self.assertEqual(len([s for s in wire.sent if s[0] == ep]), 5)
        outcomes = [row[1] for row in self._code_rows(ep)]
        self.assertEqual(outcomes.count("sent"), 5)
        self.assertEqual(outcomes.count("throttled"), 2)
        self._assert_no_raw_code_or_phone_in_sign_ins(ep, wire)

        # 2b. K3b — Keyed strictly on the identity presented: while MEMBER_PHONE
        #     is throttled at CAP_LONG, a distinct current member (OTHER_MEMBER_PHONE)
        #     is NOT throttled and receives her code immediately.
        self._queue_code(other_ep)
        out_other = member_sign_in.lane(
            self.conn, tenant_id=self.tenant_id, adapter=wire, budget=self._budget()
        )
        self.assertEqual(out_other.get("sent"), 1, out_other)
        self.assertEqual(out_other.get("throttled", 0), 0, out_other)
        self.assertEqual(len([s for s in wire.sent if s[0] == other_ep]), 1)
        self.assertEqual(self._code_rows(other_ep), [("done", "sent", True, True)])
        self._assert_no_raw_code_or_phone_in_sign_ins(other_ep, wire)

        # 3. While throttled, prove ALL THREE discernment guarantees live:
        #    (a) New calm reports unblocked (web + SMS from same throttled phone)
        web_calm = self.client.post(
            "/api/reports",
            json={"reporter_ref": ep, "content_text": CALM_WEB_REPORT_CODE},
        )
        self.assertEqual(web_calm.status_code, 200, web_calm.text)
        web_calm_body = web_calm.json()
        self.assertEqual(web_calm_body["disposition"], "admitted")
        self.assertIsNotNone(web_calm_body["card_id"])
        self.assertIsNotNone(web_calm_body["report_id"])
        self.assertFalse(web_calm_body["emergency_redirect"])

        sms_calm = self.client.post(
            "/webhooks/sms/inbound",
            json={"from_number": ep, "body": CALM_SMS_REPORT_CODE},
        )
        self.assertEqual(sms_calm.status_code, 200, sms_calm.text)
        sms_calm_body = sms_calm.json()
        self.assertEqual(sms_calm_body["disposition"], "admitted")
        self.assertFalse(sms_calm_body["emergency_redirect"])
        self.assertIn(api.SMS_SAFETY_LINE, sms_calm_body["reply"])
        sms_rows = self._q(
            "SELECT count(*) FROM spine.reports "
            "WHERE tenant_id = %s AND source_channel = 'member_sms' "
            "AND reporter_ref = %s",
            self.tenant_id,
            ep,
        )
        self.assertEqual(sms_rows[0][0], 1)

        #    (b) Emergency redirects unblocked (web + SMS from same throttled phone)
        web_em = self.client.post(
            "/api/reports",
            json={"reporter_ref": ep, "content_text": EMERGENCY_WEB_REPORT_CODE},
        )
        self.assertEqual(web_em.status_code, 200, web_em.text)
        web_em_body = web_em.json()
        self.assertEqual(web_em_body["disposition"], "admitted")
        self.assertTrue(web_em_body["emergency_redirect"])
        self.assertIsNotNone(web_em_body["card_id"])

        sms_em = self.client.post(
            "/webhooks/sms/inbound",
            json={"from_number": ep, "body": EMERGENCY_SMS_REPORT_CODE},
        )
        self.assertEqual(sms_em.status_code, 200, sms_em.text)
        sms_em_body = sms_em.json()
        self.assertEqual(sms_em_body["disposition"], "admitted")
        self.assertTrue(sms_em_body["emergency_redirect"])
        self.assertIn(api.SMS_EMERGENCY_REDIRECT, sms_em_body["reply"])

        #    (c) Named human access at /ask preserved
        self._assert_ask_preserved(
            "What records does the campus hold about my fictional residence in Loop Hall?"
        )

        # 4. Expiry <= 24h: backdate prior rows by 25h (never sleep!) -> new code sends.
        self._q(
            "UPDATE spine.member_sign_ins "
            "SET requested_at = requested_at - interval '25 hours', "
            "    sent_at = sent_at - interval '25 hours', "
            "    expires_at = expires_at - interval '25 hours' "
            "WHERE tenant_id = %s AND handle_mac = %s",
            self.tenant_id,
            mac,
        )
        self._queue_code(ep)
        out_after = member_sign_in.lane(
            self.conn, tenant_id=self.tenant_id, adapter=wire, budget=self._budget()
        )
        self.assertEqual(out_after.get("sent"), 1, out_after)
        self.assertEqual(out_after.get("throttled", 0), 0, out_after)
        self.assertEqual(len([s for s in wire.sent if s[0] == ep]), 6)
        self.assertEqual(self._code_rows(ep)[-1], ("done", "sent", True, True))
        self._assert_no_raw_code_or_phone_in_sign_ins(ep, wire)

    def test_2_appeal_burst_throttle_and_discernment_bounds(self):
        """K7, K8, K9: Appeal burst collapse keeps the held appeal and named human,
        never swallows emergency redirects, new reports, or /ask, and expires <= 24h."""
        from packages.spine.api import receipt_door

        # 1. File a calm web report and obtain its receipt.
        rep = self.client.post(
            "/api/reports",
            json={
                "reporter_ref": "r165-appeal@example.edu",
                "content_text": CALM_APPEAL_BASE_REPORT,
            },
        )
        self.assertEqual(rep.status_code, 200, rep.text)
        mine = rep.json()
        self.assertEqual(mine["disposition"], "admitted")
        receipt = mine["receipt"]
        self.assertIsNotNone(receipt)

        # 2. Open a first calm appeal on that receipt via POST /r/{receipt}.
        first_resp = self.client.post(f"/r/{receipt}", data={"why": CALM_APPEAL_FIRST})
        self.assertEqual(first_resp.status_code, 200)
        self.assertIn(appeal.HELD, first_resp.text)
        self.assertFalse(receipt in first_resp.text, "receipt leaked in rendered HTML")

        appeal_rows = self._q(
            "SELECT appeal_id::text, state, routed_to FROM spine.appeals "
            "WHERE tenant_id = %s AND concerns->>'report_id' = %s",
            self.tenant_id,
            mine["report_id"],
        )
        self.assertEqual(len(appeal_rows), 1)
        first_appeal_id, state, routed_to = appeal_rows[0]
        self.assertEqual(state, "routed")
        self.assertEqual(routed_to, ONCALL_SEAT)

        # 3. Submit a second calm appeal on the same receipt inside 24h -> collapsed.
        second = appeal.submit_appeal(
            self.conn,
            tenant_id=self.tenant_id,
            by=None,
            words=CALM_APPEAL_SECOND,
            provenance={
                "source": "member_web",
                "chain": "direct",
                "time": datetime(2026, 12, 4, 12, 0, tzinfo=timezone.utc).isoformat(),
            },
            receipt=receipt,
        )
        self.assertEqual(second["disposition"], "appealed")
        self.assertTrue(second["collapsed"])
        self.assertEqual(second["appeal_id"], first_appeal_id)
        self.assertEqual(second["held_by"], ONCALL_SEAT)

        # Durable record intact and unduplicated in spine.appeals & spine.event_staging.
        self.assertEqual(
            self._q(
                "SELECT count(*) FROM spine.appeals "
                "WHERE tenant_id = %s AND concerns->>'report_id' = %s",
                self.tenant_id,
                mine["report_id"],
            )[0][0],
            1,
        )
        for literal in ("appeal.opened", "appeal.routed"):
            staged = self._q(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = %s "
                "AND payload->>'appeal_id' = %s",
                self.tenant_id,
                literal,
                first_appeal_id,
            )[0][0]
            self.assertEqual(staged, 1, f"expected 1 staged {literal}")

        # 4. While collapsed, prove ALL THREE discernment guarantees live:
        #    (a) Emergency-worded contest on the SAME receipt steps the throttle aside
        #        and returns the section 5.8 model-free HTML deflection page immediately.
        em_resp = self.client.post(
            f"/r/{receipt}", data={"why": EMERGENCY_APPEAL_CONTEST}
        )
        self.assertEqual(em_resp.status_code, 200)
        self.assertEqual(em_resp.text, receipt_door.deflection_page(queued=False))
        self.assertFalse(receipt in em_resp.text, "receipt leaked in deflection HTML")

        # Verify the emergency contest opened its own appeal + sealed tripwire hit + deflection.
        self.assertEqual(
            self._q(
                "SELECT count(*) FROM spine.appeals "
                "WHERE tenant_id = %s AND concerns->>'report_id' = %s",
                self.tenant_id,
                mine["report_id"],
            )[0][0],
            2,
            "emergency contest was swallowed by calm appeal collapse",
        )
        hit_count = self._q(
            "SELECT count(*) FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s AND literal = 'appeal.opened' "
            "AND payload->'tripwire'->'hit' = 'true'::jsonb",
            self.tenant_id,
            mine["card_id"],
        )[0][0]
        self.assertEqual(hit_count, 1)

        # Verify section 5.8 deflection seal and card overlay advance (no silent fail-open drop).
        deflection_seals = self._q(
            "SELECT count(*) FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s "
            "AND literal = 'redirect.deflection_sealed'",
            self.tenant_id,
            mine["card_id"],
        )[0][0]
        self.assertEqual(
            deflection_seals,
            1,
            "redirect.deflection_sealed must be staged for emergency contest deflection",
        )
        overlay = self._q(
            "SELECT overlay FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            self.tenant_id,
            mine["card_id"],
        )[0][0]
        self.assertEqual(
            overlay,
            "contact_attempted",
            "card overlay must advance to contact_attempted after deflection seal",
        )

        #    (b) New reports (calm + emergency) unblocked
        calm_new = self.client.post(
            "/api/reports",
            json={
                "reporter_ref": "r165-appeal@example.edu",
                "content_text": CALM_WEB_REPORT_APPEAL,
            },
        )
        self.assertEqual(calm_new.status_code, 200, calm_new.text)
        self.assertEqual(calm_new.json()["disposition"], "admitted")
        self.assertFalse(calm_new.json()["emergency_redirect"])

        em_new = self.client.post(
            "/api/reports",
            json={
                "reporter_ref": "r165-appeal@example.edu",
                "content_text": EMERGENCY_WEB_REPORT_APPEAL,
            },
        )
        self.assertEqual(em_new.status_code, 200, em_new.text)
        self.assertEqual(em_new.json()["disposition"], "admitted")
        self.assertTrue(em_new.json()["emergency_redirect"])

        #    (c) Named human /ask unblocked
        self._assert_ask_preserved(
            "What happened to my fictional Loop Hall report and appeal?"
        )

        # 5. Expiry <= 24h (0112 forbids UPDATE of spine.appeals.created_at, so we
        #    seed a prior open appeal inserted at now() - 25 hours, never sleeping!).
        exp_rep = self.client.post(
            "/api/reports",
            json={
                "reporter_ref": "r165-appeal-exp@example.edu",
                "content_text": CALM_APPEAL_EXPIRED_BASE,
            },
        )
        self.assertEqual(exp_rep.status_code, 200, exp_rep.text)
        exp_mine = exp_rep.json()
        old_appeal_id = self._q(
            "INSERT INTO spine.appeals "
            "(tenant_id, card_id, opened_by, concerns, state, routed_to, created_at) "
            "VALUES (%s, %s, %s, %s, 'routed', %s, now() - interval '25 hours') "
            "RETURNING appeal_id::text",
            self.tenant_id,
            exp_mine["card_id"],
            f"reporter-of:{exp_mine['report_id']}",
            json.dumps(
                {
                    "report_id": exp_mine["report_id"],
                    "description": CALM_APPEAL_EXPIRED_PRIOR,
                }
            ),
            ONCALL_SEAT,
        )[0][0]

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (self.tenant_id,)
            )
            self.assertFalse(
                appeal.folds_her_next_contest(
                    cur, tenant_id=self.tenant_id, report_id=exp_mine["report_id"]
                )
            )

        after_expiry = appeal.submit_appeal(
            self.conn,
            tenant_id=self.tenant_id,
            by=None,
            words=CALM_APPEAL_EXPIRED_FRESH,
            provenance={
                "source": "member_web",
                "chain": "direct",
                "time": datetime(2026, 12, 4, 13, 0, tzinfo=timezone.utc).isoformat(),
            },
            receipt=exp_mine["receipt"],
        )
        self.assertEqual(after_expiry["disposition"], "appealed")
        self.assertFalse(
            after_expiry["collapsed"],
            "appeal collapse outlived its 24h window",
        )
        self.assertNotEqual(after_expiry["appeal_id"], old_appeal_id)
        self.assertEqual(after_expiry["held_by"], ONCALL_SEAT)

    def test_3_receipt_door_reads_preserve_reports_emergencies_ask_and_hide_token(self):
        """K10: Repeated GET /r/{receipt} reads return the honest status page, log
        each view without leaking the raw receipt token, and never block reports,
        emergency redirects, or /ask."""
        from packages.spine import ride_back
        from packages.spine.api import receipt_door

        rep = self.client.post(
            "/api/reports",
            json={
                "reporter_ref": "r165-receipt@example.edu",
                "content_text": CALM_RECEIPT_BASE_REPORT,
            },
        )
        self.assertEqual(rep.status_code, 200, rep.text)
        mine = rep.json()
        receipt = mine["receipt"]
        self.assertIsNotNone(receipt)

        reads = 10
        for _ in range(reads):
            page = self.client.get(f"/r/{receipt}")
            self.assertEqual(page.status_code, 200)
            self.assertIn(ride_back.SAFETY, page.text)
            self.assertIn(receipt_door.TITLE, page.text)
            self.assertIn(receipt_door.DRAFTS["received"], page.text)
            self.assertFalse(receipt in page.text, "raw receipt leaked in HTML page")

        # Every view is logged in access.member_view without leaking the raw receipt token.
        views = self._q(
            "SELECT payload::text FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = 'access.member_view' "
            "AND payload->>'route' = 'GET /r/{receipt}' "
            "AND payload->'subjects'->'report' ? %s",
            self.tenant_id,
            mine["report_id"],
        )
        self.assertEqual(len(views), reads, "each receipt view must be access-logged")
        for (payload_text,) in views:
            self.assertFalse(
                receipt in payload_text, "raw receipt leaked in access.member_view"
            )

        # Reports (calm + emergency) and /ask remain immediately open after repeated reads.
        calm = self.client.post(
            "/api/reports",
            json={
                "reporter_ref": "r165-receipt@example.edu",
                "content_text": CALM_WEB_REPORT_RECEIPT,
            },
        )
        self.assertEqual(calm.status_code, 200, calm.text)
        self.assertEqual(calm.json()["disposition"], "admitted")
        self.assertFalse(calm.json()["emergency_redirect"])

        emergency = self.client.post(
            "/api/reports",
            json={
                "reporter_ref": "r165-receipt@example.edu",
                "content_text": EMERGENCY_WEB_REPORT_RECEIPT,
            },
        )
        self.assertEqual(emergency.status_code, 200, emergency.text)
        self.assertEqual(emergency.json()["disposition"], "admitted")
        self.assertTrue(emergency.json()["emergency_redirect"])

        self._assert_ask_preserved(
            "Please confirm what records the campus holds about my Loop Hall courtyard report."
        )


if __name__ == "__main__":
    unittest.main()
