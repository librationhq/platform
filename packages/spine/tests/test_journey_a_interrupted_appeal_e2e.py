"""Critical Journey A end-to-end witness: interrupted return, receipt-page
contest, authorized human take-over and answer, and external proof verification.

Spans Rulings 144 (receipt capability door), 215 (interim: no internal seat
handle on member surfaces), 252 (appeals through the report door), 261 (receipt
page files a contest), 263 (seated why-not sentences, never operator free text),
plus #601 (dedicated receipt key rotation) and #635 (handling outcomes).

Two test cases live in this module:
- ``JourneyAOfflineContract``: fast, zero-database contract pins for
  ``receipt_door`` capability cryptography and key rotation, exhaustive
  ``appeal`` outcome vocabulary (Rulings 215 and 263), and fictional-register /
  dialable-phone hygiene on every witness fixture.
- ``JourneyAInterruptedAppealE2EWitness``: full unbroken Journey A flow against
  live Docker PostgreSQL 18 through public HTTP routes, ``worker.beat``, and
  external ``verifier/verify_libration_export.py`` subprocess verification
  (positive GREEN with pinned CA and head, and negative RED on a single-byte
  payload tamper).

Declared limits (NOT whole-ruling closure):
1. Fictional campus (``synthetic=true``), scripted stub understanding
   (``worker.Understanding``), and local test-TSA (no live LLM, real carrier,
   or external TSA).
2. HTTP/HTML server-door layer only; React SPA DOM/browser/screen-reader
   behavior is covered separately (#1757).
3. SMS appeal path is unbuilt (``POST /webhooks/sms/inbound`` issues no receipt
   to anchor on).
4. Member-code whole-record door (``member_record.py``) and departed-member SSO
   proofing are unbuilt on ``93c6aeac``.
5. Ruling of 1 Dec 2026 (#652: hiding contest prose on elevated reports from
   non-holder seats) is unbuilt on ``93c6aeac``; this witness uses an ordinary
   (non-elevated) report.
6. ``should_have_been`` / ``handling_was_wrong`` reopen/correction remains a
   separate operator console act (``POST /api/console/cards/{id}/reopen``), not
   automatic on ``appeal.answered``.
"""
from __future__ import annotations

import base64
import contextlib
import copy
import hashlib
import hmac
import json
import os
import pathlib
import re
import shutil
import string
import subprocess
import sys
import tempfile
import typing
import unittest
import uuid
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import appeal, pii, ride_back, worker  # noqa: E402
from packages.spine.api import app as api  # noqa: E402
from packages.spine.api import console_api, receipt_door  # noqa: E402
from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
from packages.spine.notify.twilio_shape import (  # noqa: E402
    is_dialable_fictional_number)
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402
from packages.spine.tests.test_journey_1_member_reports import (  # noqa: E402
    _page_headers, _page_html, _page_texts)
from packages.spine.tests.test_third_party_verifier import VERIFIER  # noqa: E402
from packages.spine.understand.health_store import (  # noqa: E402
    DbProviderHealth)

T1 = db_util.TENANT
OTHER_TENANT = "00000000-0000-4000-8000-00000000a0fe"

#: Seeded Meridian Ridge graph release and building nodes (migration 0032).
GRAPH_RELEASE = "meridian-ridge-graph/v0"
BLDG_ASPEN = "bldg-aspen"
BLDG_CEDAR = "bldg-cedar"

#: Seeded fictional seats (migration 0092 / 0137, FICTIONAL_CAMPUS_REGISTRY.md).
#: OP_A dispositions the card and becomes contested; INITIAL_HOLDER is the
#: campus-wide on-call seat selected by automatic routing when OP_A is skipped;
#: OP_B is a distinct authorized non-shield, non-contested seat that takes over
#: and answers the appeal.
OP_A = "dean-rivera"
INITIAL_HOLDER = "r-okafor"
OP_B = "ops-lead"
SHIELD_SEAT = "shield-officer"
ALL_SEATS = (OP_A, INITIAL_HOLDER, OP_B, SHIELD_SEAT, "shield-backup")
SANDBOX_PW = "meridian-sandbox"

#: Fictional keys (plain words, never real secrets).
SESSION_SECRET_1 = "fictional-journey-a-session-secret-one"
SESSION_SECRET_2 = "fictional-journey-a-session-secret-two"
RECEIPT_KEY_1 = "fictional-journey-a-receipt-key-one"
RECEIPT_KEY_2 = "fictional-journey-a-receipt-key-two"

#: Fictional dialable roster endpoint (555-01xx fictional range) and email fixture.
ROSTER_PRIMARY_PHONE = "+12015550164"
FIXTURE_EMAIL = "journey-a-fixture@example.edu"

#: High-entropy fictional sentinels (calm, non-tripwire, zero non-fictional PII)
#: used to prove zero disclosure on the member's receipt page.
REPORT_PROSE_SENTINEL = "cobalt-lantern-7q9m-corridor-switch"
REPORT_PROSE = (
    f"The exterior walkway sconce near Aspen Hall ({REPORT_PROSE_SENTINEL}) "
    "flickered off during evening study hours."
)
CONTEST_PROSE_SENTINEL = "amber-compass-4v8k-dispute-marker"
CONTEST_PROSE = (
    f"This walkway sconce ({CONTEST_PROSE_SENTINEL}) is on campus grounds "
    "between Aspen Hall and Cedar Library and should not be closed as "
    "off-campus."
)
RATIFY_REASON = (
    "fictional-ratify-quartz-3n6p: logged for campus grounds review"
)
NOT_CAMPUS_REASON = (
    "fictional-not-campus-slate-8b2r: municipal streetlamp outside parcel line"
)
TAKEOVER_REASON = (
    "fictional-takeover-cedar-5w1t: second reviewer assuming appeal review"
)
ANSWER_REASON_SENTINEL = (
    "fictional-answer-verdict-obsidian-9x4c: parcel map confirmed municipal "
    "ownership of the walkway pole"
)

#: Deterministic past clock passed explicitly to worker.beat (never wall clock).
BEAT_CLOCK = datetime(2026, 8, 12, 14, 0, tzinfo=timezone.utc)
BUSINESS_HOURS = lambda _now: "business_hours"  # noqa: E731


class _FakeWire:
    """Minimal SMS seam stub for worker.beat (nothing leaves the process)."""

    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append((endpoint, body, client_ref))
        return f"SM-{client_ref[:8]}"


def _ambiguous_understanding(step: str) -> dict:
    """Scripted stub U1-U8 answer that stops cleanly in ``triage_review`` on an
    ordinary, non-elevated, non-emergency report (narrow U3 top-1/top-2 gap)."""
    base = {"rationale": "fictional stub", "confidence": 0.9}
    return {
        "u1": {**base, "campus_relevant": True, "emergency_like": False,
               "person_implicating": False},
        "u2": {**base, "leaf": "utility.lighting"},
        "u3": {**base, "graph_release_ref": GRAPH_RELEASE,
               "candidates": [
                   {"entity_ref": BLDG_ASPEN, "rank": 1, "score": 0.55},
                   {"entity_ref": BLDG_CEDAR, "rank": 2, "score": 0.50},
               ]},
        "u4": {**base, "urgency": "routine", "safety_adjacent": False,
               "person_implicating": False},
        "u5": {**base},
        "u6": {**base},
        "u7": {**base, "issue_description": "walkway sconce outage"},
        "u8": {**base},
    }[step]


def _scripted_prompt(_conn, _card_id, step, _card_so_far, *,
                     taxonomy_release=None, graph_release=None) -> str:
    return f"fictional prompt for {step}"


def _forge_capability(tenant_id: str, subject_id: str, domain: bytes,
                      key: bytes) -> str:
    """Compute a 43-char base64url MAC in receipt_door's framing under ``key``."""
    raw_id = uuid.UUID(str(subject_id)).bytes
    mac = hmac.new(
        key,
        domain + uuid.UUID(str(tenant_id)).bytes + raw_id,
        hashlib.sha256,
    ).digest()[:16]
    return base64.urlsafe_b64encode(raw_id + mac).rstrip(b"=").decode("ascii")


@contextlib.contextmanager
def _receipt_env(session_secret: str, current: str | None = None,
                 accepted: str | None = None):
    """Scoped environment patch for receipt and session key configurations."""
    with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": session_secret}):
        for name, value in (("SPINE_RECEIPT_KEY", current),
                            ("SPINE_RECEIPT_KEY_ACCEPTED", accepted)):
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value
        yield


class JourneyAOfflineContract(unittest.TestCase):
    """Fast, zero-database contract pins for Journey A's crypto, vocabulary,
    redaction, and fictional-register invariants."""

    def test_receipt_door_capability_crypto_and_key_rotation(self):
        report_id = str(uuid.uuid4())
        with _receipt_env(SESSION_SECRET_1, current=RECEIPT_KEY_1):
            old_tok = receipt_door.token(T1, report_id)
            self.assertEqual(len(old_tok), 43)
            self.assertRegex(old_tok, r"\A[A-Za-z0-9_-]{43}\Z")
            self.assertEqual(receipt_door.read(old_tok, T1), report_id)

        # Rotate both receipt key (K1 -> K2, accepted K1) and session secret
        # (S1 -> S2): original receipt still opens; new receipts sign with K2;
        # session secret cannot forge a receipt while a receipt key is active.
        with _receipt_env(SESSION_SECRET_2, current=RECEIPT_KEY_2,
                          accepted=RECEIPT_KEY_1):
            self.assertEqual(
                receipt_door.read(old_tok, T1), report_id,
                "rotated accepted key must continue resolving prior receipt")
            new_tok = receipt_door.token(T1, report_id)
            self.assertEqual(len(new_tok), 43)
            self.assertNotEqual(
                new_tok, old_tok,
                "newly minted receipt must sign under current key, not accepted")
            self.assertEqual(receipt_door.read(new_tok, T1), report_id)

            forged_with_session = _forge_capability(
                T1, report_id, receipt_door._DOMAIN, SESSION_SECRET_2.encode())
            self.assertIsNone(
                receipt_door.read(forged_with_session, T1),
                "session secret must not verify receipts when SPINE_RECEIPT_KEY is set")

        # Dropping K1 from accepted revokes old_tok while keeping new_tok valid.
        with _receipt_env(SESSION_SECRET_2, current=RECEIPT_KEY_2):
            self.assertIsNone(
                receipt_door.read(old_tok, T1),
                "revoked receipt key must stop resolving once dropped from accepted")
            self.assertEqual(receipt_door.read(new_tok, T1), report_id)

        # Blank accepted keys must never admit MACs forged under blank bytes.
        for blank in ("", "   ", "\t", "\n", "\u200b"):
            with self.subTest(blank=repr(blank)), _receipt_env(
                    SESSION_SECRET_2, current=RECEIPT_KEY_2, accepted=blank):
                forged_blank = _forge_capability(
                    T1, report_id, receipt_door._DOMAIN, blank.encode())
                self.assertIsNone(
                    receipt_door.read(forged_blank, T1),
                    "blank SPINE_RECEIPT_KEY_ACCEPTED must admit nothing")
                self.assertEqual(receipt_door.read(new_tok, T1), report_id)

    def test_receipt_door_refuses_cross_tenant_cross_domain_tampered_and_truncated(self):
        report_id = str(uuid.uuid4())
        appeal_id = str(uuid.uuid4())
        with _receipt_env(SESSION_SECRET_2, current=RECEIPT_KEY_2,
                          accepted=RECEIPT_KEY_1):
            rep_tok = receipt_door.token(T1, report_id)
            other_tenant_tok = receipt_door.token(OTHER_TENANT, report_id)
            appeal_tok = receipt_door.token(
                T1, appeal_id, domain=receipt_door.APPEAL_DOMAIN)

            # Cross-tenant refusal in both directions.
            self.assertIsNone(receipt_door.read(rep_tok, OTHER_TENANT))
            self.assertIsNone(receipt_door.read(other_tenant_tok, T1))

            # Cross-domain refusal (report vs appeal, and render domain isolation).
            self.assertIsNone(
                receipt_door.read(rep_tok, T1, domain=receipt_door.APPEAL_DOMAIN))
            self.assertIsNone(receipt_door.read(appeal_tok, T1))
            self.assertEqual(
                receipt_door.read(appeal_tok, T1, domain=receipt_door.APPEAL_DOMAIN),
                appeal_id)
            forged_render = _forge_capability(
                T1, report_id, api._RENDER_DOMAIN, RECEIPT_KEY_1.encode())
            self.assertIsNone(
                receipt_door.read(forged_render, T1, domain=api._RENDER_DOMAIN),
                "render-domain capability must not ride receipt keys")

            # Tampered token (payload byte flip and MAC byte flip).
            raw = bytearray(base64.urlsafe_b64decode(rep_tok + "="))
            raw_payload_flip = bytearray(raw)
            raw_payload_flip[0] ^= 0x01
            tampered_payload = base64.urlsafe_b64encode(
                bytes(raw_payload_flip)).rstrip(b"=").decode("ascii")
            raw_mac_flip = bytearray(raw)
            raw_mac_flip[-1] ^= 0x01
            tampered_mac = base64.urlsafe_b64encode(
                bytes(raw_mac_flip)).rstrip(b"=").decode("ascii")
            self.assertIsNone(receipt_door.read(tampered_payload, T1))
            self.assertIsNone(receipt_door.read(tampered_mac, T1))

            # Non-canonical trailing base64url character (sets ignored trailing bits).
            alphabet = string.ascii_uppercase + string.ascii_lowercase + string.digits + "-_"
            sibling_last = alphabet[alphabet.index(rep_tok[-1]) ^ 1]
            self.assertIsNone(receipt_door.read(rep_tok[:-1] + sibling_last, T1))

            # Truncated, extended, padded, or raw-UUID spellings.
            for bad in ("", rep_tok[:-1], rep_tok + "A", rep_tok + "=",
                        report_id, "A" * 42, "A" * 44):
                with self.subTest(bad=bad):
                    self.assertIsNone(receipt_door.read(bad, T1))

    def test_appeal_outcome_vocabulary_ruling_215_and_ruling_263_invariants(self):
        # 1-to-1 exhaustive coverage across OUTCOMES, OUTCOME_WORDS, WHY_NOT,
        # and the console API's Pydantic Literal.
        expected_outcomes = (
            *appeal.COVERAGE_OUTCOMES,
            "record_expired",
            *appeal.HANDLING_OUTCOMES,
        )
        self.assertEqual(appeal.OUTCOMES, expected_outcomes)
        self.assertEqual(set(appeal.OUTCOMES), set(appeal.OUTCOME_WORDS))
        self.assertEqual(set(appeal.OUTCOMES), set(appeal.WHY_NOT))
        api_outcomes = typing.get_args(
            console_api.AppealAnswerIn.model_fields["outcome"].annotation)
        self.assertEqual(api_outcomes, appeal.OUTCOMES)

        # Ruling 215 interim: zero seat-handle placeholders or handles in HELD/UNHELD.
        for label, text in (("HELD", appeal.HELD), ("UNHELD", appeal.UNHELD)):
            self.assertNotIn("{", text, f"{label} must not interpolate a seat handle")
            self.assertNotIn("}", text, f"{label} must not interpolate a seat handle")
            for seat in ALL_SEATS:
                self.assertNotIn(seat, text)

        # Ruling 263: ANSWERED carries only {outcome}; WHY_NOT carries seated
        # sentences (<= 20 words, zero format slots) and never free text.
        self.assertEqual(appeal.ANSWERED, "Answered: {outcome}.")
        for outcome in appeal.OUTCOMES:
            with self.subTest(outcome=outcome):
                why = appeal.WHY_NOT[outcome]
                self.assertTrue(why.strip())
                self.assertNotIn("{", why)
                self.assertNotIn("}", why)
                self.assertLessEqual(len(why.split()), 20)

                rendered_held = appeal._said(
                    OP_B, outcome,
                    {"policy": "fictional-policy/v0",
                     "reason": ANSWER_REASON_SENTINEL})
                self.assertTrue(rendered_held.startswith(appeal.HELD))
                self.assertIn(why, rendered_held)
                self.assertNotIn(OP_B, rendered_held)
                self.assertNotIn(ANSWER_REASON_SENTINEL, rendered_held)

                rendered_unheld = appeal._said(
                    None, outcome,
                    {"policy": "fictional-policy/v0",
                     "reason": ANSWER_REASON_SENTINEL})
                self.assertTrue(rendered_unheld.startswith(appeal.UNHELD))
                self.assertNotIn(OP_B, rendered_unheld)
                self.assertNotIn(ANSWER_REASON_SENTINEL, rendered_unheld)

        # Rendered receipt-door HTML carries <form method=post> with no action=
        # attribute and never leaks card_id, seat handles, or operator reason.
        card_sentinel = str(uuid.uuid4())
        answered_line = appeal._said(
            OP_B, appeal.HANDLING_STANDS, {"reason": ANSWER_REASON_SENTINEL})
        st = receipt_door.Status(
            key="not_campus", card_id=card_sentinel, place=None, role=None,
            contests=(answered_line,), folds=False)
        page = receipt_door.render(st)
        self.assertIn("<form method=post>", page)
        self.assertNotIn("action=", page.lower())
        self.assertIn(appeal.OUTCOME_WORDS[appeal.HANDLING_STANDS], page)
        self.assertIn(appeal.WHY_NOT[appeal.HANDLING_STANDS], page)
        for forbidden in (card_sentinel, ANSWER_REASON_SENTINEL, *ALL_SEATS):
            self.assertNotIn(forbidden, page)

    def test_witness_fixtures_fictional_register_and_dialable_phone_hygiene(self):
        all_prose_fixtures = (
            FIXTURE_EMAIL,
            ROSTER_PRIMARY_PHONE,
            REPORT_PROSE,
            CONTEST_PROSE,
            RATIFY_REASON,
            NOT_CAMPUS_REASON,
            TAKEOVER_REASON,
            ANSWER_REASON_SENTINEL,
            SESSION_SECRET_1,
            SESSION_SECRET_2,
            RECEIPT_KEY_1,
            RECEIPT_KEY_2,
        )
        for value in all_prose_fixtures:
            self.assertEqual(
                pii.non_fictional_pii(value), [],
                f"fixture tripped non-fictional PII register: {value!r}")
            self.assertIsNone(
                re.search(r"(?<!\d)\d{10}(?!\d)", value),
                f"fixture contains bare 10-digit run: {value!r}")
        self.assertTrue(FIXTURE_EMAIL.endswith("@example.edu"))
        self.assertTrue(
            is_dialable_fictional_number(ROSTER_PRIMARY_PHONE),
            "roster fixture phone must be a dialable fictional 555-01xx number")
        self.assertFalse(
            tripwire_hit(REPORT_PROSE),
            "Journey A ordinary report fixture must not trip emergency lexicon")
        self.assertFalse(
            tripwire_hit(CONTEST_PROSE),
            "Journey A calm contest fixture must not trip emergency lexicon")


class JourneyAInterruptedAppealE2EWitness(unittest.TestCase):
    """Full unbroken Critical Journey A witness against live Docker PostgreSQL
    18 through public HTTP routes, ``worker.beat``, and external
    ``verifier/verify_libration_export.py`` verification."""

    @classmethod
    def setUpClass(cls):
        # LIFO cleanup order:
        #   1. close TestClients -> 2. close psycopg conn -> 3. stop_db -> 4. restore env
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN,
            "SPINE_TENANT_ID": T1,
            "SPINE_SESSION_SECRET": SESSION_SECRET_1,
            "SPINE_RECEIPT_KEY": RECEIPT_KEY_1,
        })
        env.start()
        cls.addClassCleanup(env.stop)
        os.environ.pop("SPINE_RECEIPT_KEY_ACCEPTED", None)

        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()

        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        from fastapi.testclient import TestClient

        cls.submitter = TestClient(api.app)
        cls.addClassCleanup(cls.submitter.close)

    def _new_client(self):
        from fastapi.testclient import TestClient

        client = TestClient(api.app)
        self.addCleanup(client.close)
        return client

    def _sign_in(self, client, handle: str):
        client.cookies.clear()
        r = client.post(
            "/api/console/session/login",
            json={"handle": handle, "password": SANDBOX_PW},
        )
        self.assertEqual(r.status_code, 200, r.text)
        return r

    def _authority(self):
        tsa_dir = tempfile.mkdtemp(prefix="libration-journey-a-tsa-")
        self.addCleanup(shutil.rmtree, tsa_dir, True)
        _generate_local_tsa(tsa_dir)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa_dir})
        ca_path = os.path.join(tsa_dir, "ca.crt")
        return sign, ca_path

    def _beat(self, sign, *, answers=None):
        mind = answers and worker.Understanding(
            call=lambda step, prompt, on_progress: answers(step),
            prompts_for=_scripted_prompt,
            model_for=lambda step: ("stub-model", "v0"),
            taxonomy_release="issue-taxonomy/v0",
            window_at=BUSINESS_HOURS,
            health=DbProviderHealth(
                lambda: psycopg.connect(db_util.DSN, autocommit=True)),
        )
        out = worker.beat(
            self.conn,
            tenant_id=T1,
            adapter=_FakeWire(),
            understanding=mind,
            sign=sign,
            window_at=BUSINESS_HOURS,
            now=BEAT_CLOCK,
        )
        self.assertEqual(out["errors"], {}, out)
        return out

    def _card_tuple(self, card_id: str) -> tuple[str, str]:
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT base, overlay FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            )
            return cur.fetchone()

    def _appeal_state_snapshot(self, card_id: str):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT appeal_id::text, state, routed_to, answer_class, "
                "answered_by FROM spine.appeals "
                "WHERE tenant_id = %s AND card_id = %s ORDER BY appeal_id",
                (T1, card_id),
            )
            appeals_rows = cur.fetchall()
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            )
            staged_count = cur.fetchone()[0]
        return appeals_rows, staged_count

    def _assert_receipt_page(self, response, *, receipt: str,
                             expected_texts: list[str], when: str,
                             forbidden: tuple[str, ...]):
        self.assertEqual(response.status_code, 200,
                         f"{when}: status {response.status_code}")
        # Check receipt absence with assertFalse so a failure never prints it.
        self.assertFalse(
            receipt in response.text,
            f"{when}: receipt capability leaked into HTML body")
        self.assertEqual(
            _page_texts(response.text), expected_texts,
            f"{when}: paragraph/heading texts drifted")
        expected_html = _page_html(expected_texts)
        self.assertEqual(
            response.text, expected_html,
            f"{when}: raw HTML carried unexpected bytes")
        self.assertEqual(
            sorted(response.headers.multi_items()),
            _page_headers(api, expected_html),
            f"{when}: response headers drifted")
        self.assertIn("<form method=post>", response.text)
        self.assertNotIn("action=", response.text.lower())
        for needle in forbidden:
            self.assertNotIn(
                needle, response.text,
                f"{when}: member receipt page disclosed forbidden text")

    def test_journey_a_interrupted_return_receipt_contest_authorized_answer_and_external_proof(self):
        self.enterContext(
            mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 500}))
        sign, ca_path = self._authority()

        # Configure campus on-call primary to OP_A through the public roster
        # route so that when OP_A becomes contested, automatic routing must
        # skip OP_A and route to INITIAL_HOLDER instead.
        op_a = self._new_client()
        self._sign_in(op_a, OP_A)
        roster_set = op_a.put(
            "/api/console/oncall/roster",
            json={
                "primary_ref": OP_A,
                "primary_endpoint": ROSTER_PRIMARY_PHONE,
            },
        )
        self.assertEqual(roster_set.status_code, 200, roster_set.text)

        # ── Step 1: Anonymous POST /api/reports -> valid 43-char receipt ──
        submitted = self.submitter.post(
            "/api/reports",
            json={"content_text": REPORT_PROSE},
        )
        self.assertEqual(submitted.status_code, 200, submitted.text)
        body = submitted.json()
        self.assertEqual(body["disposition"], "admitted", body)
        self.assertFalse(body["emergency_redirect"])
        card_id = body["card_id"]
        report_id = body["report_id"]
        receipt = body["receipt"]
        self.assertIsInstance(receipt, str)
        self.assertEqual(len(receipt), 43)
        self.assertRegex(receipt, r"\A[A-Za-z0-9_-]{43}\Z")
        self.assertEqual(self._card_tuple(card_id), ("received", "none"))

        # ── Step 2: Understand -> Ratify -> Disposition closed_not_campus ──
        beat_1 = self._beat(sign, answers=_ambiguous_understanding)
        self.assertEqual(beat_1["understanding"]["to_a_human"], 1, beat_1)
        self.assertEqual(self._card_tuple(card_id), ("triage_review", "none"))

        ratified = op_a.post(
            f"/api/console/cards/{card_id}/ratify",
            json={
                "issue_class": "utility.lighting",
                "entity_ref": BLDG_ASPEN,
                "urgency": "routine",
                "safety_adjacent": False,
                "reason": RATIFY_REASON,
            },
        )
        self.assertEqual(ratified.status_code, 200, ratified.text)
        self.assertEqual(self._card_tuple(card_id), ("triaged", "none"))

        disposed = op_a.post(
            f"/api/console/cards/{card_id}/not-campus",
            json={"reason": NOT_CAMPUS_REASON},
        )
        self.assertEqual(disposed.status_code, 200, disposed.text)
        self.assertEqual(
            self._card_tuple(card_id), ("closed_not_campus", "none"))

        # ── Step 3: Interruption + #601 Receipt-Key & Session-Secret Rotation ──
        # Rotate SPINE_RECEIPT_KEY to K2 while keeping K1 in
        # SPINE_RECEIPT_KEY_ACCEPTED, and rotate SPINE_SESSION_SECRET to S2
        # (invalidating OP_A's S1 cookie while preserving the member's receipt).
        self.enterContext(
            _receipt_env(SESSION_SECRET_2, current=RECEIPT_KEY_2,
                         accepted=RECEIPT_KEY_1))
        self.assertEqual(
            op_a.get("/api/console/session/whoami").status_code, 401,
            "rotating session secret must sign out old operator cookies")

        # Brand-new cookie-free TestClient simulates returning after interruption.
        returning = self._new_client()

        # ── Step 4: Returning member finds decision via GET /r/{receipt} ──
        mark = receipt_door.NOT_SEATED

        def page_texts(*said: str) -> list[str]:
            return [ride_back.SAFETY, receipt_door.TITLE, *said,
                    ride_back.DRAFT_MARK]

        def drafted(sentence: str) -> str:
            return f"{sentence} {mark}"

        d12 = drafted(receipt_door.ANYONE_WITH_THE_LINK)
        not_campus_seated = receipt_door.SEATED["not_campus"]
        not_campus_draft = drafted(receipt_door.DRAFTS["not_campus"])
        forbidden_base = (
            REPORT_PROSE_SENTINEL,
            CONTEST_PROSE_SENTINEL,
            RATIFY_REASON,
            NOT_CAMPUS_REASON,
            TAKEOVER_REASON,
            ANSWER_REASON_SENTINEL,
            card_id,
            report_id,
            *ALL_SEATS,
        )

        before_contest = returning.get(f"/r/{receipt}")
        self._assert_receipt_page(
            before_contest,
            receipt=receipt,
            expected_texts=page_texts(not_campus_seated, not_campus_draft, d12),
            when="returning after key rotation before contesting",
            forbidden=forbidden_base,
        )

        # Forged and foreign-tenant receipts return flat 404 byte-for-byte.
        refused_html = receipt_door.refused_page()
        refused_headers = _page_headers(api, refused_html)
        forged_receipt = (
            receipt[:-1] + ("B" if receipt[-1] != "B" else "C")
        )
        foreign_receipt = receipt_door.token(OTHER_TENANT, report_id)
        for label, bad_receipt in (("forged", forged_receipt),
                                   ("foreign_tenant", foreign_receipt)):
            resp = returning.get(f"/r/{bad_receipt}")
            self.assertEqual(
                (resp.status_code, resp.text, sorted(resp.headers.multi_items())),
                (404, refused_html, refused_headers),
                f"{label} receipt did not return flat 404 refused_page()",
            )

        # ── Step 5: Member appeals via HTML form POST /r/{receipt} ──
        contested_post = returning.post(
            f"/r/{receipt}",
            data={"why": CONTEST_PROSE},
        )
        # While an open contest is inside the fold window, DRAFTS["not_campus"]
        # is omitted (Issue #1048); appeal.HELD leads the page.
        expected_held = page_texts(drafted(appeal.HELD), not_campus_seated, d12)
        self._assert_receipt_page(
            contested_post,
            receipt=receipt,
            expected_texts=expected_held,
            when="immediately after POST /r/{receipt}",
            forbidden=forbidden_base,
        )
        reloaded_held = returning.get(f"/r/{receipt}")
        self._assert_receipt_page(
            reloaded_held,
            receipt=receipt,
            expected_texts=expected_held,
            when="GET /r/{receipt} reload after contest",
            forbidden=forbidden_base,
        )

        # Discover appeal_id via authenticated operator read (public route).
        op_b = self._new_client()
        self._sign_in(op_b, OP_B)
        listed_before = op_b.get("/api/console/appeals")
        self.assertEqual(listed_before.status_code, 200, listed_before.text)
        matching = [
            item for item in listed_before.json()["appeals"]
            if item["card_id"] == card_id
        ]
        self.assertEqual(len(matching), 1, listed_before.json())
        open_item = matching[0]
        appeal_id = open_item["appeal_id"]
        self.assertEqual(open_item["state"], "routed")
        self.assertEqual(
            open_item["held_by"], INITIAL_HOLDER,
            "automatic routing must skip contested OP_A and route to INITIAL_HOLDER")
        self.assertEqual(
            (open_item["this_seat"]["may_answer"],
             open_item["this_seat"]["may_take_over"],
             open_item["this_seat"]["code"]),
            (False, True, "not_yours"),
            open_item["this_seat"],
        )
        forbidden_all = (*forbidden_base, appeal_id)

        # ── Step 6: Authorization & Contested-Seat Refusal (#635 / Ruling 252) ──
        snapshot_before_refusals = self._appeal_state_snapshot(card_id)

        # 6a. Unauthenticated caller refused 401 on both /answer and /take-over.
        unauth = self._new_client()
        self.assertEqual(
            unauth.post(
                f"/api/console/appeals/{appeal_id}/answer",
                json={"outcome": appeal.HANDLING_STANDS,
                      "reason": ANSWER_REASON_SENTINEL},
            ).status_code,
            401,
        )
        self.assertEqual(
            unauth.post(
                f"/api/console/appeals/{appeal_id}/take-over",
                json={"reason": TAKEOVER_REASON},
            ).status_code,
            401,
        )

        # 6b. OP_A (contested seat who ratified & dispositioned the card) signs
        # in fresh under S2 and is refused 403 detail.code == "contested" on
        # BOTH /answer AND /take-over, with zero state mutation.
        self._sign_in(op_a, OP_A)
        for endpoint, payload in (
            (f"/api/console/appeals/{appeal_id}/answer",
             {"outcome": appeal.HANDLING_STANDS,
              "reason": ANSWER_REASON_SENTINEL}),
            (f"/api/console/appeals/{appeal_id}/take-over",
             {"reason": TAKEOVER_REASON}),
        ):
            refused = op_a.post(endpoint, json=payload)
            self.assertEqual(refused.status_code, 403, refused.text)
            detail = refused.json()["detail"]
            self.assertEqual(detail["code"], "contested", detail)
            self.assertFalse(detail["may_take_over"], detail)

        # 6c. Non-holder OP_B cannot answer before taking over (403 not_yours).
        early_answer = op_b.post(
            f"/api/console/appeals/{appeal_id}/answer",
            json={"outcome": appeal.HANDLING_STANDS,
                  "reason": ANSWER_REASON_SENTINEL},
        )
        self.assertEqual(early_answer.status_code, 403, early_answer.text)
        self.assertEqual(early_answer.json()["detail"]["code"], "not_yours")

        # Assert zero state mutation across every refusal above.
        self.assertEqual(
            self._appeal_state_snapshot(card_id),
            snapshot_before_refusals,
            "refused appeal attempts mutated appeal or staging state",
        )

        # ── Step 7: Authorized Human (OP_B) Take-Over & Answer ──
        taken = op_b.post(
            f"/api/console/appeals/{appeal_id}/take-over",
            json={"reason": TAKEOVER_REASON},
        )
        self.assertEqual(taken.status_code, 200, taken.text)
        self.assertEqual(
            taken.json(),
            {"appeal_id": appeal_id, "held_by": OP_B,
             "taken_from": INITIAL_HOLDER},
        )

        # Confirm OP_B now sees itself as holder with may_answer=True.
        listed_after_take = op_b.get("/api/console/appeals")
        self.assertEqual(listed_after_take.status_code, 200)
        [held_item] = [
            item for item in listed_after_take.json()["appeals"]
            if item["appeal_id"] == appeal_id
        ]
        self.assertEqual(held_item["held_by"], OP_B)
        self.assertTrue(held_item["this_seat"]["may_answer"])
        self.assertFalse(held_item["this_seat"]["may_take_over"])

        # Handling-was-wrong on a still-closed card is refused 409 (scope limit
        # #6: reopen is a separate console act), writing nothing.
        before_409 = self._appeal_state_snapshot(card_id)
        premature_wrong = op_b.post(
            f"/api/console/appeals/{appeal_id}/answer",
            json={"outcome": appeal.HANDLING_WAS_WRONG,
                  "reason": ANSWER_REASON_SENTINEL},
        )
        self.assertEqual(
            (premature_wrong.status_code, premature_wrong.json()["detail"]),
            (409, appeal.HANDLING_STILL_CLOSED),
        )
        self.assertEqual(self._appeal_state_snapshot(card_id), before_409)

        # Seal authorized handling_stands answer with distinct reason sentinel.
        answered = op_b.post(
            f"/api/console/appeals/{appeal_id}/answer",
            json={"outcome": appeal.HANDLING_STANDS,
                  "reason": ANSWER_REASON_SENTINEL},
        )
        self.assertEqual(answered.status_code, 200, answered.text)
        self.assertEqual(
            answered.json(),
            {"appeal_id": appeal_id, "outcome": appeal.HANDLING_STANDS,
             "answered_by": OP_B},
        )

        # ── Step 8: Returning cookie-free member receives authorized answer ──
        expected_answer_line = (
            f"{appeal.HELD} "
            f"{appeal.ANSWERED.format(outcome=appeal.OUTCOME_WORDS[appeal.HANDLING_STANDS])} "
            f"{appeal.WHY_NOT[appeal.HANDLING_STANDS]}"
        )
        expected_answered_page = page_texts(
            drafted(expected_answer_line),
            not_campus_seated,
            not_campus_draft,
            d12,
        )
        answered_page = returning.get(f"/r/{receipt}")
        self._assert_receipt_page(
            answered_page,
            receipt=receipt,
            expected_texts=expected_answered_page,
            when="GET /r/{receipt} after authorized human answer",
            forbidden=forbidden_all,
        )
        self.assertIn(
            appeal.OUTCOME_WORDS[appeal.HANDLING_STANDS], answered_page.text)
        self.assertIn(
            appeal.WHY_NOT[appeal.HANDLING_STANDS], answered_page.text)

        # ── Step 9: Fold, Anchor, Export & External Stranger Verification ──
        self._beat(sign)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT head_seq, head_hash FROM spine.chain_state "
                "WHERE tenant_id = %s",
                (T1,),
            )
            head_seq, head_hash = cur.fetchone()
        pinned_head = f"{head_seq}:{bytes(head_hash).hex()}"

        exported = op_b.get(f"/api/console/cards/{card_id}/export")
        self.assertEqual(exported.status_code, 200, exported.text)
        bundle = exported.json()

        work_dir = tempfile.mkdtemp(prefix="libration-journey-a-proof-")
        self.addCleanup(shutil.rmtree, work_dir, True)
        good_path = os.path.join(work_dir, "export-good.json")
        with open(good_path, "wb") as fh:
            fh.write(exported.content)

        verify_ok = subprocess.run(
            [sys.executable, VERIFIER, good_path, "--ca", ca_path,
             "--head", pinned_head],
            capture_output=True, text=True, timeout=600,
        )
        self.assertEqual(
            verify_ok.returncode, 0, verify_ok.stdout + verify_ok.stderr)
        self.assertTrue(verify_ok.stdout.startswith("GREEN:"), verify_ok.stdout)
        self.assertIn("head pinned and reached", verify_ok.stdout)

        # Verify full ordered event chain on this card (note: take-over seals a
        # human-authored `appeal.routed{to, from, reason}` event).
        card_events = [
            e for e in sorted(bundle["events"], key=lambda ev: ev["seq"])
            if e["card_id"] == card_id
        ]
        observed_triples = [
            (e["literal"], e["actor_type"], e["actor_ref"])
            for e in card_events
        ]
        expected_chain = [
            ("report.received", "human", "anonymous"),
            ("claim.ratified", "human", OP_A),
            ("report.dispositioned", "human", OP_A),
            ("appeal.opened", "human", f"reporter-of:{report_id}"),
            ("appeal.routed", "system_job", "appeal.route"),
            ("appeal.routed", "human", OP_B),
            ("appeal.answered", "human", OP_B),
        ]
        cursor = 0
        for expected_event in expected_chain:
            self.assertIn(
                expected_event, observed_triples[cursor:],
                f"missing {expected_event!r} in order; observed={observed_triples}")
            cursor += observed_triples[cursor:].index(expected_event) + 1
        self.assertNotIn(
            ("appeal.answered", "human", OP_A), observed_triples,
            "contested seat OP_A must never appear as appeal.answered actor")

        # Confirm sealed payloads on take-over and answer events.
        [takeover_ev] = [
            e for e in card_events
            if e["literal"] == "appeal.routed" and e["actor_type"] == "human"
        ]
        self.assertEqual(takeover_ev["payload"]["appeal_id"], appeal_id)
        self.assertEqual(takeover_ev["payload"]["to"], OP_B)
        self.assertEqual(takeover_ev["payload"]["from"], INITIAL_HOLDER)
        self.assertEqual(takeover_ev["payload"]["reason"], TAKEOVER_REASON)

        [answered_ev] = [
            e for e in card_events
            if e["literal"] == "appeal.answered"
        ]
        self.assertEqual(answered_ev["payload"]["appeal_id"], appeal_id)
        self.assertEqual(
            answered_ev["payload"]["outcome"], appeal.HANDLING_STANDS)
        self.assertEqual(
            answered_ev["payload"]["reason"], ANSWER_REASON_SENTINEL)

        # Negative control: mutate a single payload byte in a copied export
        # bundle and prove the external verifier refuses it (non-zero / RED).
        tampered_bundle = copy.deepcopy(bundle)
        [tampered_ev] = [
            e for e in tampered_bundle["events"]
            if e["card_id"] == card_id and e["literal"] == "appeal.answered"
        ]
        original_reason = tampered_ev["payload"]["reason"]
        flipped_first = "g" if original_reason[0] != "g" else "h"
        tampered_ev["payload"]["reason"] = flipped_first + original_reason[1:]
        bad_path = os.path.join(work_dir, "export-tampered.json")
        with open(bad_path, "w", encoding="utf-8") as fh:
            json.dump(tampered_bundle, fh)

        verify_bad = subprocess.run(
            [sys.executable, VERIFIER, bad_path, "--ca", ca_path,
             "--head", pinned_head],
            capture_output=True, text=True, timeout=600,
        )
        self.assertNotEqual(
            verify_bad.returncode, 0,
            "verifier must exit non-zero on single-byte payload mutation")
        self.assertEqual(
            verify_bad.returncode, 1, verify_bad.stdout + verify_bad.stderr)
        self.assertTrue(
            verify_bad.stdout.startswith("RED [canonical]"), verify_bad.stdout)


if __name__ == "__main__":
    unittest.main()
