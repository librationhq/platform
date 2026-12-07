"""#2322 — Journey B SMS TCPA/consent opt-out on real (`synthetic = false`) campuses.

Defect (#2322): On `POST /webhooks/sms/inbound`, `_sms_stop_all()` returns `False` without
writing any opt-out whenever `spine.tenants.synthetic` is not `True` (every real campus),
because `SMS_STOP_ALL_REPLY` is an unseated DRAFT sentence (Ruling 201). Execution then
fell through to `keyword in ("STOP", "STOPALL", ...)`, which does not match `"STOP ALL"`
(space/punctuation), and fell all the way into `submit_report()`: recording 0 opt-outs
(TCPA/CTIA & Rulings 116/211 breach) and filing `"STOP ALL"` as a spurious incident report.

Fix (#2322): When `consent_commands.is_stop_all(body.body)` is `True` and
`not engages(body.body, SMS_CHANNEL)`:
  * Fictional campus (`_sms_stop_all` -> `True`): unchanged (`SMS_STOP_ALL_REPLY`,
    `disposition="consent"`, stops SMS + email).
  * Non-fictional campus (`_sms_stop_all` -> `False`): Ruling 201 still withholds the
    unseated `SMS_STOP_ALL_REPLY` / `DRAFT` and cross-channel email stop; fall back to
    seated SMS STOP (`_sms_consent(tenant_id, from_number, opted_out=True)` +
    `SmsInboundOut(reply=SMS_STOP_REPLY, disposition="consent")`), recording the SMS
    opt-out and endpoint suppression and NEVER filing a report.

Kill table (each claim paired with the sabotage that turns it red):
  * K1 (`SmsStopAllRealCampusOfflineContract::test_K1_real_campus_stop_all_variants_opt_out_sms_with_seated_reply_and_file_no_report`):
    Restore the `#2322` fall-through (`and _sms_stop_all(...)` in one `if`) or emit
    `SMS_STOP_ALL_REPLY` / `DRAFT` when `_sms_stop_all` returns `False`.
  * K2 (`SmsStopAllRealCampusOfflineContract::test_K2_fictional_campus_stop_all_still_uses_draft_reply_and_does_not_call_sms_consent`):
    Bypass `_sms_stop_all` unconditionally so fictional campuses no longer get `SMS_STOP_ALL_REPLY`.
  * K3 (`SmsStopAllRealCampusOfflineContract::test_K3_tripwire_or_reserved_emergency_word_still_wins_over_stop_all_on_real_campus`):
    Drop `and not engages(body.body, SMS_CHANNEL)` before the `STOP ALL` branch so an emergency
    text matching `is_stop_all` is swallowed as consent instead of entering `submit_report`.
  * K4 (`SmsStopAllRealCampusOfflineContract::test_K4_non_command_reports_containing_stop_all_still_reach_intake_on_real_campus`):
    Broaden `is_stop_all` to substring match so ordinary reports mentioning `STOP ALL` are swallowed.
  * K5 (`SmsStopAllRealCampusOfflineContract::test_K5_all_fictional_phones_in_this_module_are_dialable_e164`):
    Introduce a non-dialable or non-fictional phone number into this module's fixtures.
  * K6 (`SmsStopAllRealCampusLivePgWitness::test_K6_real_campus_stop_all_variants_record_sms_opt_out_leave_email_and_create_zero_reports`):
    Drop the seated SMS STOP fallback on `synthetic = false` (fails with 0 opt-outs and 1 report),
    or leak `STOP ALL` email opt-out / `DRAFT` onto `synthetic = false`, or violate `spine_app` RLS.
  * K7 (`SmsStopAllRealCampusLivePgWitness::test_K7_fictional_campus_stop_all_still_stops_sms_and_email_and_returns_draft`):
    Break fictional-campus `STOP ALL` so SMS+email are not both stopped or `SMS_STOP_ALL_REPLY` changes.
  * K8 (`SmsStopAllRealCampusLivePgWitness::test_K8_real_campus_emergency_with_stop_all_words_still_files_report_and_redirects`):
    Swallow emergency messages carrying `STOP ALL` words on a real campus instead of filing + redirecting.

All campuses, emails (`@example.edu`), and dialable E.164 phone numbers (`312-555-01xx`) are fictional.
"""
from __future__ import annotations

import os
import pathlib
import sys
import unittest
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.notify.twilio_shape import is_dialable_fictional_number  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

#: Fixed clock in the past for every fixture row in this module (never wall clock).
NOW = datetime(2026, 12, 1, 9, 0, tzinfo=timezone.utc)

#: Isolated non-fictional (`synthetic = false`) campus vs seeded fictional (`synthetic = true`) campus.
REAL_TENANT = "00000000-0000-4000-8000-000000002322"
FICTIONAL_TENANT = db_util.TENANT

#: Independent literal copy of the founder-seated SMS STOP reply (never computed from the code under test).
SEATED_SMS_STOP_REPLY = (
    "If this is an emergency, call 911 or campus safety now. "
    "If this number is registered for campus notices, it is now opted out of "
    "routine texts; reply START to opt back in. Emergency alerts may still be sent."
)

#: Dialable fictional E.164 numbers (`312-555-01xx`), one per fixture/scenario.
PHONE_OFFLINE_REAL = "+13125550101"
PHONE_OFFLINE_FICT = "+13125550102"
PHONE_OFFLINE_EMERG = "+13125550103"
PHONE_OFFLINE_REPORT = "+13125550104"

REAL_VARIANT_PHONES = (
    ("STOP ALL", "+13125550111"),
    ("stop all", "+13125550112"),
    ("STOP ALL.", "+13125550113"),
    ("STOP ALL!", "+13125550114"),
    ("  Stop  All  ", "+13125550115"),
)
PHONE_REAL_UNMATCHED = "+13125550116"
PHONE_REAL_RETRY = "+13125550117"
PHONE_FICT_CONTROL = "+13125550118"
PHONE_REAL_EMERG_1 = "+13125550119"
PHONE_REAL_EMERG_2 = "+13125550120"
PHONE_REAL_EMERG_3 = "+13125550121"

ALL_FICTIONAL_PHONES = (
    PHONE_OFFLINE_REAL,
    PHONE_OFFLINE_FICT,
    PHONE_OFFLINE_EMERG,
    PHONE_OFFLINE_REPORT,
    *(p for _, p in REAL_VARIANT_PHONES),
    PHONE_REAL_UNMATCHED,
    PHONE_REAL_RETRY,
    PHONE_FICT_CONTROL,
    PHONE_REAL_EMERG_1,
    PHONE_REAL_EMERG_2,
    PHONE_REAL_EMERG_3,
)

_ENV_KEYS = ("SPINE_DATABASE_URL", "SPINE_TENANT_ID")


class _FakeIntakeCursor:
    """Minimal cursor stub for zero-DB intake-fallthrough tests (`EXISTS` + `reply_thread`)."""

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        self._last = sql

    def fetchone(self):
        return (False,)

    def fetchall(self):
        return []


class _FakeIntakeConn:
    """Minimal connection stub used only when a zero-DB test expects intake to run."""

    def cursor(self):
        return _FakeIntakeCursor()


@contextmanager
def _fake_conn_cm():
    yield _FakeIntakeConn()


class SmsStopAllRealCampusOfflineContract(unittest.TestCase):
    """Zero-DB HTTP contract tests driving `TestClient(app)` directly through `POST /webhooks/sms/inbound`."""

    @classmethod
    def setUpClass(cls):
        from fastapi.testclient import TestClient
        from packages.spine.api import app as api_app
        from packages.spine.api import receipt_door

        cls.api = api_app
        cls.receipt_door = receipt_door
        cls.client = TestClient(api_app.app)
        cls.addClassCleanup(cls.client.close)

    def setUp(self):
        prior = os.environ.get("SPINE_TENANT_ID")
        os.environ["SPINE_TENANT_ID"] = REAL_TENANT

        def _restore():
            if prior is None:
                os.environ.pop("SPINE_TENANT_ID", None)
            else:
                os.environ["SPINE_TENANT_ID"] = prior

        self.addCleanup(_restore)

    def test_K1_real_campus_stop_all_variants_opt_out_sms_with_seated_reply_and_file_no_report(self):
        """K1: every `is_stop_all` variant on a non-fictional campus opts out SMS with seated reply and 0 reports."""
        variants = (
            "STOP ALL",
            "stop all",
            "Stop All",
            "STOP ALL.",
            "STOP ALL!",
            "STOP ALL!!",
            "  STOP  ALL  ",
            "\tSTOP\nALL\r\n",
            "STOP\u00a0ALL",
            "Stop all!.!",
        )
        for text in variants:
            with self.subTest(body=text):
                with (
                    mock.patch.object(self.api, "_sms_stop_all", return_value=False) as m_stop_all,
                    mock.patch.object(self.api, "_sms_consent") as m_consent,
                    mock.patch.object(self.api, "_conn", side_effect=_fake_conn_cm) as m_conn,
                    mock.patch.object(self.api, "assert_session_tenant"),
                    mock.patch("packages.spine.reply_thread.thread", return_value=[]),
                    mock.patch("packages.spine.reply_thread.provenance", return_value={}),
                    mock.patch.object(self.api, "_safety_line_elevated", return_value=False),
                    mock.patch.object(
                        self.api, "submit_report", return_value={"disposition": "admitted"}
                    ) as m_submit,
                ):
                    r = self.client.post(
                        "/webhooks/sms/inbound",
                        json={"from_number": PHONE_OFFLINE_REAL, "body": text},
                    )
                self.assertEqual(r.status_code, 200, r.text)
                payload = r.json()
                self.assertEqual(
                    payload,
                    {
                        "reply": SEATED_SMS_STOP_REPLY,
                        "disposition": "consent",
                        "emergency_redirect": False,
                    },
                )
                self.assertEqual(payload["reply"], self.api.SMS_STOP_REPLY)
                self.assertNotIn(self.receipt_door.NOT_SEATED, payload["reply"])
                self.assertNotIn("DRAFT", payload["reply"])
                self.assertNotIn("by email", payload["reply"])
                self.assertNotIn(self.api.SMS_STOP_ALL_DRAFT, payload["reply"])
                m_stop_all.assert_called_once_with(REAL_TENANT, PHONE_OFFLINE_REAL)
                m_consent.assert_called_once_with(REAL_TENANT, PHONE_OFFLINE_REAL, opted_out=True)
                m_submit.assert_not_called()
                m_conn.assert_not_called()

    def test_K2_fictional_campus_stop_all_still_uses_draft_reply_and_does_not_call_sms_consent(self):
        """K2: on a fictional campus (`_sms_stop_all` -> True), `STOP ALL` returns `SMS_STOP_ALL_REPLY` unchanged."""
        os.environ["SPINE_TENANT_ID"] = FICTIONAL_TENANT
        for text in ("STOP ALL", "stop all.", "STOP ALL!"):
            with self.subTest(body=text):
                with (
                    mock.patch.object(self.api, "_sms_stop_all", return_value=True) as m_stop_all,
                    mock.patch.object(self.api, "_sms_consent") as m_consent,
                    mock.patch.object(self.api, "submit_report") as m_submit,
                ):
                    r = self.client.post(
                        "/webhooks/sms/inbound",
                        json={"from_number": PHONE_OFFLINE_FICT, "body": text},
                    )
                self.assertEqual(r.status_code, 200, r.text)
                payload = r.json()
                self.assertEqual(
                    payload,
                    {
                        "reply": self.api.SMS_STOP_ALL_REPLY,
                        "disposition": "consent",
                        "emergency_redirect": False,
                    },
                )
                self.assertIn(self.receipt_door.NOT_SEATED, payload["reply"])
                self.assertIn(self.api.SMS_STOP_ALL_DRAFT, payload["reply"])
                m_stop_all.assert_called_once_with(FICTIONAL_TENANT, PHONE_OFFLINE_FICT)
                m_consent.assert_not_called()
                m_submit.assert_not_called()

    def test_K3_tripwire_or_reserved_emergency_word_still_wins_over_stop_all_on_real_campus(self):
        """K3: life-safety tripwire and reserved emergency words always reach `submit_report`, never consent."""
        emergency_texts = (
            ("911 STOP ALL", None),
            ("STOP ALL fire", None),
            ("STOP ALL\nthere is smoke in room 12", None),
            ("STOP ALL", "tripwire_hit"),
            ("STOP ALL", "reserved_word_hit"),
        )
        for text, seam in emergency_texts:
            with self.subTest(body=text, seam=seam):
                patches = [
                    mock.patch.object(self.api, "_sms_stop_all", return_value=False),
                    mock.patch.object(self.api, "_sms_consent"),
                    mock.patch.object(self.api, "_conn", _fake_conn_cm),
                    mock.patch.object(self.api, "assert_session_tenant"),
                    mock.patch("packages.spine.reply_thread.thread", return_value=[]),
                    mock.patch("packages.spine.reply_thread.provenance", return_value={}),
                    mock.patch.object(self.api, "_safety_line_elevated", return_value=False),
                    mock.patch.object(
                        self.api, "submit_report", return_value={"disposition": "admitted"}
                    ),
                ]
                if seam is not None:
                    patches.append(
                        mock.patch("packages.spine.intake.intake." + seam, return_value=True)
                    )
                with (
                    patches[0] as m_stop_all,
                    patches[1] as m_consent,
                    patches[2],
                    patches[3],
                    patches[4],
                    patches[5],
                    patches[6],
                    patches[7] as m_submit,
                ):
                    if seam is not None:
                        with patches[8]:
                            r = self.client.post(
                                "/webhooks/sms/inbound",
                                json={"from_number": PHONE_OFFLINE_EMERG, "body": text},
                            )
                    else:
                        r = self.client.post(
                            "/webhooks/sms/inbound",
                            json={"from_number": PHONE_OFFLINE_EMERG, "body": text},
                        )
                self.assertEqual(r.status_code, 200, r.text)
                payload = r.json()
                self.assertEqual(payload["disposition"], "admitted")
                self.assertIs(payload["emergency_redirect"], True)
                self.assertIn("911", payload["reply"])
                self.assertNotIn("DRAFT", payload["reply"])
                m_stop_all.assert_not_called()
                m_consent.assert_not_called()
                m_submit.assert_called_once()

    def test_K4_non_command_reports_containing_stop_all_still_reach_intake_on_real_campus(self):
        """K4: ordinary reports mentioning `STOP ALL` are still filed as reports on a real campus."""
        reports = (
            "the heater in room 12 is stuck on. STOP ALL",
            "STOP ALL\nthe heater in room 12 is stuck on",
            "STOP ALL?",
        )
        for text in reports:
            with self.subTest(body=text):
                with (
                    mock.patch.object(self.api, "_sms_stop_all", return_value=False) as m_stop_all,
                    mock.patch.object(self.api, "_sms_consent") as m_consent,
                    mock.patch.object(self.api, "_conn", _fake_conn_cm),
                    mock.patch.object(self.api, "assert_session_tenant"),
                    mock.patch("packages.spine.reply_thread.thread", return_value=[]),
                    mock.patch("packages.spine.reply_thread.provenance", return_value={}),
                    mock.patch.object(self.api, "_safety_line_elevated", return_value=False),
                    mock.patch.object(
                        self.api, "submit_report", return_value={"disposition": "admitted"}
                    ) as m_submit,
                ):
                    r = self.client.post(
                        "/webhooks/sms/inbound",
                        json={"from_number": PHONE_OFFLINE_REPORT, "body": text},
                    )
                self.assertEqual(r.status_code, 200, r.text)
                payload = r.json()
                self.assertEqual(payload["disposition"], "admitted")
                self.assertIs(payload["emergency_redirect"], False)
                self.assertNotIn("DRAFT", payload["reply"])
                m_stop_all.assert_not_called()
                m_consent.assert_not_called()
                m_submit.assert_called_once()

    def test_K5_all_fictional_phones_in_this_module_are_dialable_e164(self):
        """K5: every phone fixture in this module is a dialable fictional E.164 (`555-01xx`) number."""
        self.assertEqual(len(ALL_FICTIONAL_PHONES), len(set(ALL_FICTIONAL_PHONES)))
        for phone in ALL_FICTIONAL_PHONES:
            with self.subTest(phone=phone):
                self.assertTrue(
                    is_dialable_fictional_number(phone),
                    f"{phone!r} is not a dialable fictional E.164 number",
                )


class SmsStopAllRealCampusLivePgWitness(unittest.TestCase):
    """Live PG18 integration witness running the webhook under restricted `spine_app` + `FORCE RLS`."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()

        prior_env = {k: os.environ.get(k) for k in _ENV_KEYS}

        def _restore_env():
            for key, value in prior_env.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value

        cls.addClassCleanup(_restore_env)

        import psycopg
        from fastapi.testclient import TestClient
        from psycopg.conninfo import make_conninfo

        from packages.spine.api import app as api_app
        from packages.spine.api import receipt_door

        cls.psycopg = psycopg
        cls.api = api_app
        cls.receipt_door = receipt_door

        # Admin connection for fixture seeding and post-condition verification.
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)

        # Runtime DSN binds every webhook request to restricted `spine_app` (`NOSUPERUSER NOBYPASSRLS`).
        cls.app_dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
        os.environ["SPINE_DATABASE_URL"] = cls.app_dsn
        os.environ["SPINE_TENANT_ID"] = REAL_TENANT

        cls.client = TestClient(api_app.app)
        cls.addClassCleanup(cls.client.close)

        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (REAL_TENANT,))
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic, timezone) "
                "VALUES (%s, 'real-campus-2322', 'Alderbrook College', false, 'UTC') "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (REAL_TENANT,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (FICTIONAL_TENANT,))
            cur.execute(
                "UPDATE spine.tenants SET synthetic = true, timezone = COALESCE(timezone, 'UTC') "
                "WHERE tenant_id = %s",
                (FICTIONAL_TENANT,),
            )

    def _use_tenant(self, tenant_id: str) -> None:
        os.environ["SPINE_TENANT_ID"] = tenant_id
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))

    def _seed_member(self, tenant_id: str, member_ref: str, phone: str) -> str:
        email = f"{member_ref}@example.edu"
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            for channel, endpoint in (("sms", phone), ("email", email)):
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, endpoint, "
                    "source, as_of, mirrored_at) VALUES (%s, %s, %s, %s, 'sis.contacts', %s, %s)",
                    (tenant_id, member_ref, channel, endpoint, NOW - timedelta(hours=1), NOW),
                )
        return email

    def _live_contacts(self, tenant_id: str, member_ref: str) -> dict[str, tuple[str, bool, str]]:
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "SELECT channel, endpoint, opted_out, source FROM spine.member_contacts "
                "WHERE tenant_id = %s AND member_ref = %s AND superseded_at IS NULL",
                (tenant_id, member_ref),
            )
            return {ch: (ep, opted_out, src) for ch, ep, opted_out, src in cur.fetchall()}

    def _live_suppressions(self, tenant_id: str, endpoint: str) -> list[tuple[str, bool, str]]:
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "SELECT channel, suppressed, source FROM spine.channel_suppressions "
                "WHERE tenant_id = %s AND endpoint = %s AND superseded_at IS NULL "
                "ORDER BY channel",
                (tenant_id, endpoint),
            )
            return cur.fetchall()

    def _filed_counts(self, tenant_id: str, phone: str) -> tuple[int, int, int]:
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "SELECT "
                "  (SELECT count(*) FROM spine.reports WHERE tenant_id = %s AND reporter_ref = %s), "
                "  (SELECT count(*) FROM spine.intake_overflow WHERE tenant_id = %s AND payload->>'reporter_ref' = %s), "
                "  (SELECT count(*) FROM spine.cards WHERE tenant_id = %s)",
                (tenant_id, phone, tenant_id, phone, tenant_id),
            )
            return cur.fetchone()

    def _assert_restricted_spine_app_and_force_rls(self) -> None:
        with self.psycopg.connect(self.app_dsn, autocommit=True) as conn:
            role_info = conn.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = current_user"
            ).fetchone()
        self.assertEqual(role_info, ("spine_app", False, False))

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT c.relname, c.relrowsecurity, c.relforcerowsecurity "
                "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE n.nspname = 'spine' AND c.relname = ANY(%s) ORDER BY c.relname",
                (["cards", "channel_suppressions", "member_contacts", "reports", "tenants"],),
            )
            rls_rows = cur.fetchall()
        self.assertEqual(
            rls_rows,
            [
                ("cards", True, True),
                ("channel_suppressions", True, True),
                ("member_contacts", True, True),
                ("reports", True, True),
                ("tenants", True, True),
            ],
        )

    def test_K6_real_campus_stop_all_variants_record_sms_opt_out_leave_email_and_create_zero_reports(
        self,
    ):
        """K6: on `synthetic = false` under `spine_app` + `FORCE RLS`, STOP ALL records SMS opt-out and 0 reports."""
        self._assert_restricted_spine_app_and_force_rls()
        self._use_tenant(REAL_TENANT)

        cards_before = self._filed_counts(REAL_TENANT, PHONE_REAL_UNMATCHED)[2]

        for idx, (text, phone) in enumerate(REAL_VARIANT_PHONES):
            with self.subTest(body=text, phone=phone):
                ref = f"real-2322-v{idx}"
                email = self._seed_member(REAL_TENANT, ref, phone)
                r = self.client.post(
                    "/webhooks/sms/inbound",
                    json={"from_number": phone, "body": text},
                )
                self.assertEqual(r.status_code, 200, r.text)
                payload = r.json()
                self.assertEqual(
                    payload,
                    {
                        "reply": SEATED_SMS_STOP_REPLY,
                        "disposition": "consent",
                        "emergency_redirect": False,
                    },
                )
                self.assertNotIn(self.receipt_door.NOT_SEATED, payload["reply"])
                self.assertNotIn("DRAFT", payload["reply"])
                self.assertNotIn("by email", payload["reply"])
                self.assertNotIn(self.api.SMS_STOP_ALL_DRAFT, payload["reply"])

                live = self._live_contacts(REAL_TENANT, ref)
                self.assertEqual(
                    live,
                    {
                        "sms": (phone, True, "member_sms_stop"),
                        "email": (email, False, "sis.contacts"),
                    },
                )
                self.assertEqual(
                    self._live_suppressions(REAL_TENANT, phone),
                    [("sms", True, "sms_stop")],
                )
                self.assertEqual(self._live_suppressions(REAL_TENANT, email), [])
                reports, overflow, cards = self._filed_counts(REAL_TENANT, phone)
                self.assertEqual((reports, overflow, cards), (0, 0, cards_before))

        # Unmatched endpoint on real campus: anti-oracle seated reply, endpoint suppressed, 0 reports/cards.
        r_unmatched = self.client.post(
            "/webhooks/sms/inbound",
            json={"from_number": PHONE_REAL_UNMATCHED, "body": "STOP ALL"},
        )
        self.assertEqual(r_unmatched.status_code, 200, r_unmatched.text)
        self.assertEqual(
            r_unmatched.json(),
            {
                "reply": SEATED_SMS_STOP_REPLY,
                "disposition": "consent",
                "emergency_redirect": False,
            },
        )
        self.assertEqual(
            self._live_suppressions(REAL_TENANT, PHONE_REAL_UNMATCHED),
            [("sms", True, "sms_stop")],
        )
        self.assertEqual(
            self._filed_counts(REAL_TENANT, PHONE_REAL_UNMATCHED),
            (0, 0, cards_before),
        )

        # Retry idempotency on real campus: repeated STOP ALL writes no extra history rows.
        ref_retry = "real-2322-retry"
        self._seed_member(REAL_TENANT, ref_retry, PHONE_REAL_RETRY)
        first = self.client.post(
            "/webhooks/sms/inbound",
            json={"from_number": PHONE_REAL_RETRY, "body": "STOP ALL"},
        )
        self.assertEqual(first.status_code, 200, first.text)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (REAL_TENANT,))
            cur.execute(
                "SELECT count(*) FROM spine.member_contacts WHERE tenant_id = %s AND member_ref = %s",
                (REAL_TENANT, ref_retry),
            )
            mc_after_first = cur.fetchone()[0]
            cur.execute(
                "SELECT count(*) FROM spine.channel_suppressions WHERE tenant_id = %s AND endpoint = %s",
                (REAL_TENANT, PHONE_REAL_RETRY),
            )
            cs_after_first = cur.fetchone()[0]
        for again_body in ("stop all", "STOP ALL!"):
            r_again = self.client.post(
                "/webhooks/sms/inbound",
                json={"from_number": PHONE_REAL_RETRY, "body": again_body},
            )
            self.assertEqual(r_again.status_code, 200, r_again.text)
            self.assertEqual(r_again.json(), first.json())
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (REAL_TENANT,))
            cur.execute(
                "SELECT count(*) FROM spine.member_contacts WHERE tenant_id = %s AND member_ref = %s",
                (REAL_TENANT, ref_retry),
            )
            mc_after_retries = cur.fetchone()[0]
            cur.execute(
                "SELECT count(*) FROM spine.channel_suppressions WHERE tenant_id = %s AND endpoint = %s",
                (REAL_TENANT, PHONE_REAL_RETRY),
            )
            cs_after_retries = cur.fetchone()[0]
        self.assertEqual((mc_after_retries, cs_after_retries), (mc_after_first, cs_after_first))
        self.assertEqual(mc_after_first, 3)  # original sms + original email + opted-out sms
        self.assertEqual(cs_after_first, 1)

    def test_K7_fictional_campus_stop_all_still_stops_sms_and_email_and_returns_draft(self):
        """K7: on `synthetic = true` under `spine_app` + `FORCE RLS`, STOP ALL still stops SMS+email."""
        self._use_tenant(FICTIONAL_TENANT)
        ref = "fict-2322-control"
        email = self._seed_member(FICTIONAL_TENANT, ref, PHONE_FICT_CONTROL)
        cards_before = self._filed_counts(FICTIONAL_TENANT, PHONE_FICT_CONTROL)[2]

        r = self.client.post(
            "/webhooks/sms/inbound",
            json={"from_number": PHONE_FICT_CONTROL, "body": "STOP ALL"},
        )
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(
            r.json(),
            {
                "reply": self.api.SMS_STOP_ALL_REPLY,
                "disposition": "consent",
                "emergency_redirect": False,
            },
        )
        self.assertEqual(
            self._live_contacts(FICTIONAL_TENANT, ref),
            {
                "sms": (PHONE_FICT_CONTROL, True, "member_sms_stop_all"),
                "email": (email, True, "member_sms_stop_all"),
            },
        )
        self.assertEqual(
            self._live_suppressions(FICTIONAL_TENANT, PHONE_FICT_CONTROL),
            [("sms", True, "sms_stop_all")],
        )
        self.assertEqual(self._live_suppressions(FICTIONAL_TENANT, email), [])
        self.assertEqual(
            self._filed_counts(FICTIONAL_TENANT, PHONE_FICT_CONTROL),
            (0, 0, cards_before),
        )

    def test_K8_real_campus_emergency_with_stop_all_words_still_files_report_and_redirects(self):
        """K8: on `synthetic = false` under `spine_app`, emergency words still file a report and redirect."""
        self._use_tenant(REAL_TENANT)
        cases = (
            ("real-2322-e1", PHONE_REAL_EMERG_1, "911 STOP ALL", None),
            ("real-2322-e2", PHONE_REAL_EMERG_2, "STOP ALL fire in stairwell", None),
            ("real-2322-e3", PHONE_REAL_EMERG_3, "STOP ALL", "tripwire_hit"),
        )
        for ref, phone, text, seam in cases:
            with self.subTest(body=text, seam=seam):
                email = self._seed_member(REAL_TENANT, ref, phone)
                if seam is not None:
                    with mock.patch("packages.spine.intake.intake." + seam, return_value=True):
                        r = self.client.post(
                            "/webhooks/sms/inbound",
                            json={"from_number": phone, "body": text},
                        )
                else:
                    r = self.client.post(
                        "/webhooks/sms/inbound",
                        json={"from_number": phone, "body": text},
                    )
                self.assertEqual(r.status_code, 200, r.text)
                payload = r.json()
                self.assertIn(payload["disposition"], ("admitted", "queued"))
                self.assertIs(payload["emergency_redirect"], True)
                self.assertIn("911", payload["reply"])
                self.assertNotIn("DRAFT", payload["reply"])
                self.assertEqual(
                    self._live_contacts(REAL_TENANT, ref),
                    {
                        "sms": (phone, False, "sis.contacts"),
                        "email": (email, False, "sis.contacts"),
                    },
                )
                self.assertEqual(self._live_suppressions(REAL_TENANT, phone), [])
                reports, overflow, _ = self._filed_counts(REAL_TENANT, phone)
                self.assertEqual(reports + overflow, 1)


if __name__ == "__main__":
    unittest.main()
