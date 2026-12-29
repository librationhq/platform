"""Independent backend + receiver UX sweep for #637 (SMS / Text Return Path
End-to-End) on verified landed main 016439a3b8d4d1809e55d0aa5ba8ded3726454f4.

Portable suite (zero hardcoded host paths; respects `SPINE_TEST_WORKER` or
`PGPORT` when selecting the isolated local Docker PostgreSQL 18 port via
`packages.spine.tests.db_util` with automatic `atexit` cleanup).

Stack exercised:
  * Real local FastAPI application (`packages.spine.api.app.app`) served over a
    real loopback TCP socket (`uvicorn.Server` on `127.0.0.1:<ephemeral>`).
  * Real local PostgreSQL 18 managed by `packages.spine.tests.db_util`.
  * Real local SMS receiver / fake Twilio-compatible provider process
    (`packages.spine.tests.sms_provider_fake.FakeProvider` +
    `packages.spine.notify.twilio_shape.TwilioShapedSms`).
  * Real signed `POST /webhooks/sms/inbound` (`X-Libration-Signature` and
    `X-Twilio-Signature` with `bodySHA256`), real overflow queue
    (`spine.intake_overflow`), real admission drain
    (`packages.spine.intake.worker.drain_tick`), and real heartbeat dispatch
    (`packages.spine.worker.beat`).

Structure:
  1. `PassingControlsOn016439a3`: 5 passing controls proving existing built
     protections and web return-path parity baseline work on 016439a3.
  2. `FailingWitnessesFor637ReturnPath`: 4 failing witnesses asserting what
     #637 requires from the receiving side so each failure proves the exact
     step ceiling and classifies Product Gap (PG) vs Functional Failure (FF).

Fictional data only: `201-555-01xx`, `415-555-01xx`, `617-555-01xx`,
`202-555-0100`, `@example.edu` addresses, and placeholder credentials.
"""
from __future__ import annotations

import base64
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import json
import os
import pathlib
import re
import socket
import sys
import threading
import time
import unittest
from unittest import mock
from zoneinfo import ZoneInfo

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

# Allow `PGPORT=9106` (or any port >= 5501) to drive `db_util`'s isolated
# worker port deterministically when `SPINE_TEST_WORKER` is not explicitly set.
if "SPINE_TEST_WORKER" not in os.environ and os.environ.get("PGPORT", "").isdigit():
    _requested_port = int(os.environ["PGPORT"])
    if _requested_port >= 5501:
        os.environ["SPINE_TEST_WORKER"] = str(_requested_port - 5501)

import httpx  # noqa: E402
import psycopg  # noqa: E402
import uvicorn  # noqa: E402

from packages.spine import appeal, worker  # noqa: E402
from packages.spine.api import app as api  # noqa: E402
from packages.spine.api import receipt_door  # noqa: E402
from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake.worker import drain_tick  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.twilio_shape import TwilioShapedSms  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.sms_provider_fake import FakeProvider  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000000637"
NOW = datetime(2026, 12, 29, 14, 0, tzinfo=timezone.utc)

SMS_WEBHOOK_SECRET = "fictional-sms-webhook-secret-sweep-637"
SESSION_SECRET = "fictional-session-secret-sweep-637"
FAKE_ACCOUNT = "loopback-fake-account"
FAKE_SECRET = "loopback-fake-placeholder-not-a-key"
FAKE_SENDER = "+12025550100"
ONCALL_PHONE = "+16175550142"
SEAT_PRIMARY = "dean-rivera"
SEAT_ONCALL = "ops-lead"
SANDBOX_PW = "meridian-sandbox"
FAST_DEADLINES = {"connect_seconds": 0.5, "total_seconds": 1.5}

_RECEIPT_LINK_RE = re.compile(r"/r/[A-Za-z0-9_-]{43}")
_RETURN_KEYWORD_HINT_RE = re.compile(
    r"\b(?:status|appeal|contest|dispute|track|reference|ref\s*#|case\s*#|code)\b",
    re.IGNORECASE,
)


class _LoopbackApiServer:
    """Real local loopback uvicorn server hosting `packages.spine.api.app.app`."""

    def __init__(self, asgi_app):
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._sock.bind(("127.0.0.1", 0))
        self._sock.listen(64)
        self.port = self._sock.getsockname()[1]
        self.base_url = f"http://127.0.0.1:{self.port}"
        config = uvicorn.Config(
            asgi_app,
            host="127.0.0.1",
            port=self.port,
            log_level="error",
            access_log=False,
        )
        self._server = uvicorn.Server(config)
        self._server.install_signal_handlers = lambda: None
        self._thread = threading.Thread(
            target=self._server.run,
            kwargs={"sockets": [self._sock]},
            daemon=True,
        )
        self._thread.start()
        deadline = time.monotonic() + 10.0
        while not self._server.started and time.monotonic() < deadline:
            if not self._thread.is_alive():
                raise RuntimeError("local FastAPI loopback server failed to start")
            time.sleep(0.02)
        if not self._server.started:
            self.stop()
            raise RuntimeError("local FastAPI loopback server timed out starting")

    def stop(self) -> None:
        self._server.should_exit = True
        self._thread.join(timeout=10.0)
        try:
            self._sock.close()
        except OSError:
            pass


def _sign_libration(secret: str, raw_body: bytes) -> str:
    digest = hmac.new(secret.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


def _sign_twilio_json(secret: str, full_url_with_body_sha: str) -> str:
    mac = hmac.new(
        secret.encode("utf-8"),
        full_url_with_body_sha.encode("utf-8"),
        hashlib.sha1,
    ).digest()
    return base64.b64encode(mac).decode("ascii")


def _signed_sms_post(
    client: httpx.Client,
    base_url: str,
    payload: dict,
    *,
    secret: str = SMS_WEBHOOK_SECRET,
    mode: str = "libration",
) -> httpx.Response:
    """POST to `/webhooks/sms/inbound` over loopback HTTP with valid HMAC auth."""
    raw = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    if mode == "libration":
        headers = {
            "Content-Type": "application/json",
            "X-Libration-Signature": _sign_libration(secret, raw),
        }
        return client.post("/webhooks/sms/inbound", content=raw, headers=headers)
    if mode == "twilio":
        body_sha = hashlib.sha256(raw).hexdigest()
        path = f"/webhooks/sms/inbound?bodySHA256={body_sha}"
        full_url = base_url + path
        headers = {
            "Content-Type": "application/json",
            "X-Twilio-Signature": _sign_twilio_json(secret, full_url),
        }
        return client.post(path, content=raw, headers=headers)
    raise ValueError(f"unknown signing mode: {mode!r}")


def _set_quiet_hours_away_from(conn, tenant_id: str, instant: datetime):
    """Place campus quiet hours 4 hours ahead of `instant` so sends are due."""
    tz = "America/Los_Angeles"
    with conn.cursor() as cur:
        cur.execute(
            "SELECT timezone FROM spine.tenants WHERE tenant_id = %s",
            (tenant_id,),
        )
        old_tz = cur.fetchone()[0]
        cur.execute(
            "SELECT value FROM spine.send_policy WHERE policy_key = 'quiet_hours'"
        )
        old_window = cur.fetchone()[0]
        cur.execute(
            "UPDATE spine.tenants SET timezone = %s WHERE tenant_id = %s",
            (tz, tenant_id),
        )
        shifted = (instant + timedelta(hours=4)).astimezone(ZoneInfo(tz))
        window = {
            "start": (shifted - timedelta(minutes=30)).strftime("%H:%M"),
            "end": (shifted + timedelta(minutes=60)).strftime("%H:%M"),
        }
        cur.execute(
            "UPDATE spine.send_policy SET value = %s "
            "WHERE policy_key = 'quiet_hours'",
            (json.dumps(window),),
        )

    def _restore() -> None:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.tenants SET timezone = %s WHERE tenant_id = %s",
                (old_tz, tenant_id),
            )
            cur.execute(
                "UPDATE spine.send_policy SET value = %s "
                "WHERE policy_key = 'quiet_hours'",
                (json.dumps(old_window),),
            )

    return _restore


def _seed_graph_and_oncall(conn, tenant_id: str, release_id: str) -> str:
    """Seed one active graph release, one space node, and campus on-call seat."""
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        cur.execute(
            "SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1"
        )
        ontology = cur.fetchone()[0]
        cur.execute(
            "INSERT INTO spine.releases (release_id, kind, ratified_by, "
            "ratified_at, note) VALUES (%s, 'graph', 'sweep-637', "
            "'2026-12-29', 'fictional sweep campus') ON CONFLICT DO NOTHING",
            (release_id,),
        )
        cur.execute(
            "INSERT INTO spine.graph_releases (tenant_id, release_id, "
            "ontology_release, compiled_from) VALUES (%s, %s, %s, %s) "
            "ON CONFLICT DO NOTHING",
            (
                tenant_id,
                release_id,
                ontology,
                '{"source":"fictional sweep","ingestion_run":"sweep-637"}',
            ),
        )
        cur.execute(
            "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
            "SELECT %s, %s WHERE NOT EXISTS ("
            "  SELECT 1 FROM spine.oncall_contacts "
            "  WHERE tenant_id = %s AND contact_ref = %s)",
            (tenant_id, SEAT_ONCALL, tenant_id, SEAT_ONCALL),
        )
    return ontology


def _register_member_contacts(
    conn,
    tenant_id: str,
    member_ref: str,
    phone: str,
    email: str | None = None,
) -> None:
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        cur.execute(
            "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
            "channel, endpoint, source, as_of, mirrored_at) "
            "VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s)",
            (tenant_id, member_ref, phone, NOW - timedelta(hours=1), NOW),
        )
        if email is not None:
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'email', %s, 'sis.contacts', %s, %s)",
                (tenant_id, member_ref, email, NOW - timedelta(hours=1), NOW),
            )


def _sign_in_operator(base_url: str, handle: str) -> httpx.Client:
    client = httpx.Client(base_url=base_url, timeout=15.0)
    resp = client.post(
        "/api/console/session/login",
        json={"handle": handle, "password": SANDBOX_PW},
    )
    if resp.status_code != 200:
        client.close()
        raise AssertionError(f"operator login failed for {handle}: {resp.text}")
    return client


def _make_sms_adapter(port: int) -> TwilioShapedSms:
    return TwilioShapedSms(
        port=port,
        account=FAKE_ACCOUNT,
        secret=FAKE_SECRET,
        sender=FAKE_SENDER,
        **FAST_DEADLINES,
    )


class PassingControlsOn016439a3(unittest.TestCase):
    """Passing controls proving existing built protections and web parity on
    landed main 016439a3."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls._env = mock.patch.dict(
            os.environ,
            {
                "SPINE_DATABASE_URL": db_util.DSN,
                "SPINE_TENANT_ID": T1,
                "SPINE_SESSION_SECRET": SESSION_SECRET,
                "SPINE_WEBHOOK_REQUIRE_SIGNATURE": "1",
                "SPINE_SMS_WEBHOOK_SECRET": SMS_WEBHOOK_SECRET,
            },
        )
        cls._env.start()
        cls.addClassCleanup(cls._env.stop)

        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.ontology = _seed_graph_and_oncall(cls.conn, T1, "sweep-637-controls/v1")

        # Seed a second synthetic campus so cross-campus receipt refusal can be proved.
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, 'sweep-other-campus', "
                "'Other Fictional Campus', true) ON CONFLICT DO NOTHING",
                (T2,),
            )

        cls.server = _LoopbackApiServer(api.app)
        cls.addClassCleanup(cls.server.stop)
        cls.http = httpx.Client(base_url=cls.server.base_url, timeout=15.0)
        cls.addClassCleanup(cls.http.close)

    def _sms_post(self, from_number: str, body: str, *, mode: str = "libration", **extra):
        payload = {"from_number": from_number, "body": body, **extra}
        return _signed_sms_post(self.http, self.server.base_url, payload, mode=mode)

    def _report_rows(self, reporter_ref: str) -> list[tuple]:
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT r.report_id::text, r.card_id::text, r.source_channel, "
                "r.verification_tier, r.intake_priority, r.provenance, c.overlay "
                "FROM spine.reports r "
                "JOIN spine.cards c ON c.tenant_id = r.tenant_id "
                "  AND c.card_id = r.card_id "
                "WHERE r.tenant_id = %s AND r.reporter_ref = %s "
                "ORDER BY r.received_at, r.report_id",
                (T1, reporter_ref),
            )
            return cur.fetchall()

    def test_control_1_consent_stop_stop_all_start_info_help_and_suppression_honored(self):
        """Signed webhook enforcement, STOP / STOP ALL / START / INFO / HELP
        behavior, and live outbound suppression verified via FakeProvider."""
        # 1a. Unsigned webhook is refused fail-closed (403) before DB access.
        unsigned = self.http.post(
            "/webhooks/sms/inbound",
            json={"from_number": "+12015550110", "body": "STOP"},
        )
        self.assertEqual(unsigned.status_code, 403, unsigned.text)
        self.assertEqual(unsigned.json(), {"detail": "Invalid webhook signature."})

        # 1b. Register fictional member on SMS + email and place in a campus space.
        member_ref = "ctrl-consent-member"
        phone = "+12015550110"
        email = "ctrl-consent-member@example.edu"
        space_id = "space-ctrl-wire-hall"
        _register_member_contacts(self.conn, T1, member_ref, phone, email)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class, "
                "provenance) VALUES (%s, %s, %s, %s, 'space', 'Wire Hall Control', "
                "'asserted_fact', '{\"source_document\":\"fictional.pdf\"}')",
                (T1, "sweep-637-controls/v1", self.ontology, space_id),
            )
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
                (
                    T1,
                    member_ref,
                    space_id,
                    NOW - timedelta(days=30),
                    NOW - timedelta(hours=1),
                    NOW,
                ),
            )

        # 1c. Signed STOP (using X-Twilio-Signature + bodySHA256) opts out SMS.
        stop_resp = self._sms_post(phone, "STOP", mode="twilio")
        self.assertEqual(stop_resp.status_code, 200, stop_resp.text)
        self.assertEqual(
            stop_resp.json(),
            {
                "reply": api.SMS_STOP_REPLY,
                "disposition": "consent",
                "emergency_redirect": False,
            },
        )
        self.assertEqual(self._report_rows(phone), [])

        # 1d. Signed STOP ALL opts out email too and records sms_stop_all.
        stop_all_resp = self._sms_post(phone, "STOP ALL")
        self.assertEqual(stop_all_resp.status_code, 200, stop_all_resp.text)
        self.assertEqual(
            stop_all_resp.json(),
            {
                "reply": api.SMS_STOP_ALL_REPLY,
                "disposition": "consent",
                "emergency_redirect": False,
            },
        )
        self.assertEqual(self._report_rows(phone), [])

        # 1e. Live FakeProvider dispatch proves routine notice is suppressed while
        # urgent emergency notice still reaches the opted-out phone.
        notices = {}
        op = _sign_in_operator(self.server.base_url, SEAT_PRIMARY)
        self.addCleanup(op.close)
        for urgency in ("routine", "urgent"):
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                cur.execute(
                    "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
                    "RETURNING card_id",
                    (T1,),
                )
                card_id = str(cur.fetchone()[0])
            draft = assess_and_draft(
                self.conn,
                tenant_id=T1,
                card_id=card_id,
                entities=[space_id],
                owner_ref=SEAT_ONCALL,
                now=NOW,
                urgency=urgency,
            )
            notice_id = draft["notice_id"]
            notices[urgency] = notice_id
            card_notices = op.get(f"/api/console/cards/{card_id}/notices")
            self.assertEqual(card_notices.status_code, 200, card_notices.text)
            rendering_hash = next(
                n["rendering_hash"]
                for n in card_notices.json()["notices"]
                if n["notice_id"] == notice_id
            )
            approved = op.post(
                f"/api/console/notices/{notice_id}/approve",
                json={
                    "reason": f"fictional control {urgency} notice",
                    "rendering_hash": rendering_hash,
                },
            )
            self.assertEqual(approved.status_code, 200, approved.text)

        with self.conn.cursor() as cur:
            cur.execute("SELECT now()")
            send_clock = cur.fetchone()[0]
        self.addCleanup(_set_quiet_hours_away_from(self.conn, T1, send_clock))

        with FakeProvider(
            account=FAKE_ACCOUNT, secret=FAKE_SECRET, sender=FAKE_SENDER
        ) as fake:
            beat_out = worker.beat(
                self.conn,
                tenant_id=T1,
                adapter=_make_sms_adapter(fake.port),
                now=send_clock,
                send_clock=send_clock,
            )
            self.assertNotIn("dispatch", beat_out["errors"], beat_out["errors"])
            delivered = [r for r in fake.rows() if r["to_number"] == phone]
        self.assertEqual(
            len(delivered),
            1,
            "routine notice must be suppressed after STOP ALL while urgent alert sends once",
        )
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT notice_id::text, state, detail "
                "FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND recipient_ref = %s AND channel = 'sms'",
                (T1, member_ref),
            )
            proj = {nid: (st, det) for nid, st, det in cur.fetchall()}
        self.assertEqual(proj[notices["routine"]], ("endpoint_suppressed", "opted_out"))
        self.assertEqual(proj[notices["urgent"]][0], "dispatched")

        # 1f. START restores SMS consent; INFO stays reply-only; HELP replies AND files.
        start_resp = self._sms_post(phone, "START")
        self.assertEqual(start_resp.status_code, 200, start_resp.text)
        self.assertEqual(
            start_resp.json(),
            {
                "reply": api.SMS_START_REPLY,
                "disposition": "consent",
                "emergency_redirect": False,
            },
        )
        info_resp = self._sms_post("+12015550111", "INFO")
        self.assertEqual(info_resp.status_code, 200, info_resp.text)
        self.assertEqual(
            info_resp.json(),
            {
                "reply": api.SMS_HELP_REPLY,
                "disposition": "help",
                "emergency_redirect": False,
            },
        )
        self.assertEqual(self._report_rows("+12015550111"), [])

        help_resp = self._sms_post("+12015550111", "HELP")
        self.assertEqual(help_resp.status_code, 200, help_resp.text)
        self.assertEqual(
            help_resp.json(),
            {
                "reply": api.SMS_HELP_REPLY,
                "disposition": "admitted",
                "emergency_redirect": True,
            },
        )
        help_rows = self._report_rows("+12015550111")
        self.assertEqual(len(help_rows), 1)
        self.assertEqual(help_rows[0][5].get("sms_keyword"), "HELP")
        self.assertEqual(help_rows[0][6], "engaged")

    def test_control_2_emergency_worded_sms_english_and_spanish(self):
        """English and Spanish emergency SMS lead with 911 guidance and engage
        the emergency hold in the tripwire_lexicon lane."""
        en_resp = self._sms_post(
            "+12015550112",
            "There is smoke in the east stairwell of Wire Hall",
        )
        self.assertEqual(en_resp.status_code, 200, en_resp.text)
        en_body = en_resp.json()
        self.assertEqual(en_body["disposition"], "admitted")
        self.assertIs(en_body["emergency_redirect"], True)
        self.assertEqual(
            en_body["reply"],
            api.SMS_EMERGENCY_REDIRECT + " Your report was received.",
        )
        self.assertLess(en_body["reply"].index("911"), 60)
        en_rows = self._report_rows("+12015550112")
        self.assertEqual(len(en_rows), 1)
        self.assertEqual((en_rows[0][4], en_rows[0][6]), ("tripwire_lexicon", "engaged"))

        sos_resp = self._sms_post("+12015550113", "SOS")
        self.assertEqual(sos_resp.status_code, 200, sos_resp.text)
        self.assertIs(sos_resp.json()["emergency_redirect"], True)
        sos_rows = self._report_rows("+12015550113")
        self.assertEqual(len(sos_rows), 1)
        self.assertEqual((sos_rows[0][4], sos_rows[0][6]), ("tripwire_lexicon", "engaged"))

        es_resp = self._sms_post(
            "+12015550114",
            "Huele a humo en el pasillo de Wire Hall",
        )
        self.assertEqual(es_resp.status_code, 200, es_resp.text)
        es_body = es_resp.json()
        expected_es = (
            api.SMS_EMERGENCY_REDIRECT
            + " Your report was received.\n"
            + api.SMS_ES_REDIRECT
            + " "
            + api.SMS_ES_RECEIVED
            + " "
            + receipt_door.NOT_SEATED
        )
        self.assertEqual(
            es_body,
            {
                "reply": expected_es,
                "disposition": "admitted",
                "emergency_redirect": True,
            },
        )
        es_rows = self._report_rows("+12015550114")
        self.assertEqual(len(es_rows), 1)
        self.assertEqual((es_rows[0][4], es_rows[0][6]), ("tripwire_lexicon", "engaged"))

    def test_control_3_duplicate_carrier_retry_idempotency_486(self):
        """Duplicate carrier MessageSid replays the exact reply without creating
        a duplicate report; a stale STOP retry does not clobber a newer START."""
        phone = "+12015550115"
        sid_1 = "SM" + "1" * 32
        sid_2 = "SM" + "2" * 32
        text = "The lobby water fountain in Wire Hall is not dispensing"

        first = self._sms_post(phone, text, MessageSid=sid_1)
        retry = self._sms_post(phone, text, MessageSid=sid_1)
        self.assertEqual(first.status_code, 200, first.text)
        self.assertEqual(retry.status_code, 200, retry.text)
        self.assertEqual(first.json(), retry.json())
        self.assertEqual(len(self._report_rows(phone)), 1)

        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT count(*) FROM intake_meta.carrier_message_receipts "
                "WHERE tenant_id = %s AND carrier_message_id = %s",
                (T1, sid_1),
            )
            self.assertEqual(cur.fetchone()[0], 1)

        distinct = self._sms_post(phone, text, MessageSid=sid_2)
        self.assertEqual(distinct.status_code, 200, distinct.text)
        self.assertEqual(len(self._report_rows(phone)), 2)

        # Stale STOP retry after newer START replays STOP text without reversing opt-in.
        _register_member_contacts(self.conn, T1, "ctrl-idemp-member", phone)
        sid_stop = "SM" + "3" * 32
        sid_start = "SM" + "4" * 32
        r_stop = self._sms_post(phone, "STOP", MessageSid=sid_stop)
        r_start = self._sms_post(phone, "START", MessageSid=sid_start)
        r_stale_stop = self._sms_post(phone, "STOP", MessageSid=sid_stop)
        self.assertEqual(r_stop.json(), r_stale_stop.json())
        self.assertEqual(r_start.json()["reply"], api.SMS_START_REPLY)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT opted_out, source FROM spine.member_contacts "
                "WHERE tenant_id = %s AND member_ref = 'ctrl-idemp-member' "
                "AND channel = 'sms' AND superseded_at IS NULL",
                (T1,),
            )
            self.assertEqual(cur.fetchall(), [(False, "member_sms_start")])

    def test_control_4_stranger_phone_privacy_505_and_receipt_door_flat_refusal(self):
        """Member vs stranger replies are byte-identical (no directory oracle);
        forged and cross-campus `/r/{receipt}` GET/POST return flat 404 writing nothing."""
        member_phone = "+12015550116"
        stranger_phone = "+12015550117"
        _register_member_contacts(self.conn, T1, "ctrl-privacy-member", member_phone)

        m_report = self._sms_post(member_phone, "The east side door closer is loud")
        s_report = self._sms_post(stranger_phone, "The west side door closer is loud")
        self.assertEqual(m_report.status_code, 200)
        self.assertEqual(s_report.status_code, 200)
        self.assertEqual(m_report.json(), s_report.json())

        m_row = self._report_rows(member_phone)[0]
        s_row = self._report_rows(stranger_phone)[0]
        self.assertEqual((m_row[3], s_row[3]), ("unverified", "unverified"))
        self.assertIs(m_row[5]["endpoint_matched"], True)
        self.assertIs(s_row[5]["endpoint_matched"], False)

        self.assertEqual(
            self._sms_post(member_phone, "STOP").json(),
            self._sms_post(stranger_phone, "STOP").json(),
        )
        self.assertEqual(
            self._sms_post(member_phone, "STOP ALL").json(),
            self._sms_post(stranger_phone, "STOP ALL").json(),
        )

        # Create a real report in T2 and mint a genuine T2 receipt to probe cross-campus refusal.
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'received') "
                "RETURNING card_id",
                (T2,),
            )
            t2_card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                "verification_tier, intake_priority, content_text, provenance) "
                "VALUES (%s, %s, 'member_web', 'unverified', 'normal', "
                "'Other campus fictional light out', '{\"source\":\"member_web\"}') "
                "RETURNING report_id",
                (T2, t2_card),
            )
            t2_report = str(cur.fetchone()[0])
        cross_campus_receipt = receipt_door.token(T2, t2_report)
        forged_receipt = "A" * 43
        garbage_receipt = "not-a-valid-receipt"
        expected_refused = receipt_door.refused_page()

        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s", (T1,))
            staging_before = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM spine.appeals WHERE tenant_id = %s", (T1,))
            appeals_before = cur.fetchone()[0]

        for token in (forged_receipt, garbage_receipt, cross_campus_receipt):
            r_get = self.http.get(f"/r/{token}")
            self.assertEqual(r_get.status_code, 404, token)
            self.assertEqual(r_get.text, expected_refused)
            self.assertEqual(r_get.headers.get("referrer-policy"), "no-referrer")
            self.assertEqual(r_get.headers.get("x-content-type-options"), "nosniff")
            self.assertEqual(r_get.headers.get("cache-control"), "no-store")

            r_post = self.http.post(
                f"/r/{token}",
                content=b"why=probing+forged+or+cross+campus+receipt",
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )
            self.assertEqual(r_post.status_code, 404, token)
            self.assertEqual(r_post.text, expected_refused)

        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s", (T1,))
            self.assertEqual(cur.fetchone()[0], staging_before)
            cur.execute("SELECT count(*) FROM spine.appeals WHERE tenant_id = %s", (T1,))
            self.assertEqual(cur.fetchone()[0], appeals_before)

    def test_control_5_web_report_receipt_status_contest_and_human_answer_contrast(self):
        """Baseline contrast: a web reporter receives a signed receipt capability,
        checks status at `GET /r/{receipt}`, contests via `POST /r/{receipt}`,
        and sees the named human's answer on `GET /r/{receipt}`."""
        web_resp = self.http.post(
            "/api/reports",
            json={
                "reporter_ref": "web-control@example.edu",
                "content_text": "The north ramp handrail at Wire Hall is loose",
            },
        )
        self.assertEqual(web_resp.status_code, 200, web_resp.text)
        body = web_resp.json()
        self.assertEqual(body["disposition"], "admitted")
        self.assertIsNotNone(body["report_id"])
        self.assertIsNotNone(body["receipt"])
        self.assertEqual(len(body["receipt"]), 43)
        receipt = body["receipt"]

        # Status page renders status + contest form without exposing the receipt.
        status_get = self.http.get(f"/r/{receipt}")
        self.assertEqual(status_get.status_code, 200, status_get.text)
        self.assertNotIn(receipt, status_get.text)
        self.assertIn(receipt_door.DRAFTS["received"], status_get.text)
        self.assertIn(receipt_door.CONTEST_BUTTON, status_get.text)

        # Reporter contests handling through the receipt door.
        contest_post = self.http.post(
            f"/r/{receipt}",
            content=b"why=The+handrail+hazard+needs+review",
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        self.assertEqual(contest_post.status_code, 200, contest_post.text)
        self.assertIn(appeal.HELD, contest_post.text)

        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT appeal_id::text, state, routed_to FROM spine.appeals "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, body["card_id"]),
            )
            [(appeal_id, state, routed_to)] = cur.fetchall()
        self.assertEqual(state, "routed")
        self.assertEqual(routed_to, SEAT_ONCALL)

        # Holding operator answers the contest through the console route.
        op = _sign_in_operator(self.server.base_url, SEAT_ONCALL)
        self.addCleanup(op.close)
        ans = op.post(
            f"/api/console/appeals/{appeal_id}/answer",
            json={
                "outcome": appeal.HANDLING_STANDS,
                "reason": "Verified intake and queue routing record",
            },
        )
        self.assertEqual(ans.status_code, 200, ans.text)

        # Receipt page immediately shows the human answer and seated why-not.
        after_answer = self.http.get(f"/r/{receipt}")
        self.assertEqual(after_answer.status_code, 200, after_answer.text)
        expected_answer = appeal.ANSWERED.format(
            outcome=appeal.OUTCOME_WORDS[appeal.HANDLING_STANDS]
        )
        self.assertIn(expected_answer, after_answer.text)
        self.assertIn(appeal.WHY_NOT[appeal.HANDLING_STANDS], after_answer.text)


class FailingWitnessesFor637ReturnPath(unittest.TestCase):
    """Failing witnesses proving the exact #637 SMS / Text Return Path gaps
    on landed main 016439a3 from the receiving side."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls._env = mock.patch.dict(
            os.environ,
            {
                "SPINE_DATABASE_URL": db_util.DSN,
                "SPINE_TENANT_ID": T1,
                "SPINE_SESSION_SECRET": SESSION_SECRET,
                "SPINE_WEBHOOK_REQUIRE_SIGNATURE": "1",
                "SPINE_SMS_WEBHOOK_SECRET": SMS_WEBHOOK_SECRET,
            },
        )
        cls._env.start()
        cls.addClassCleanup(cls._env.stop)

        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.ontology = _seed_graph_and_oncall(cls.conn, T1, "sweep-637-witness/v1")

        cls.server = _LoopbackApiServer(api.app)
        cls.addClassCleanup(cls.server.stop)
        cls.http = httpx.Client(base_url=cls.server.base_url, timeout=15.0)
        cls.addClassCleanup(cls.http.close)

    def _run_open_beat(self, fake: FakeProvider) -> dict:
        """Run one real `worker.beat` outside quiet hours against live `fake`."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT now()")
            db_now = cur.fetchone()[0]
        restore_quiet = _set_quiet_hours_away_from(self.conn, T1, db_now)
        try:
            out = worker.beat(
                self.conn,
                tenant_id=T1,
                adapter=_make_sms_adapter(fake.port),
                now=db_now,
                send_clock=db_now,
            )
        finally:
            restore_quiet()
        for organ in ("lifecycle", "dispatch", "page_delivery", "last_inch"):
            self.assertNotIn(organ, out["errors"], out["errors"])
        return out

    def _sms_post(self, from_number: str, body: str, **extra) -> dict:
        resp = _signed_sms_post(
            self.http,
            self.server.base_url,
            {"from_number": from_number, "body": body, **extra},
        )
        self.assertEqual(resp.status_code, 200, resp.text)
        return resp.json()

    def _latest_report_for(self, phone: str) -> tuple[str, str]:
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT report_id::text, card_id::text FROM spine.reports "
                "WHERE tenant_id = %s AND reporter_ref = %s "
                "ORDER BY received_at DESC, report_id DESC LIMIT 1",
                (T1, phone),
            )
            row = cur.fetchone()
            self.assertIsNotNone(row, f"no report row landed for {phone}")
            return row

    def _report_count_for(self, phone: str) -> int:
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT count(*) FROM spine.reports "
                "WHERE tenant_id = %s AND reporter_ref = %s",
                (T1, phone),
            )
            return cur.fetchone()[0]

    def test_witness_1_immediate_sms_report_returns_no_receipt_reference_or_way_back(self):
        """[PRODUCT GAP (PG)] Immediate fictional SMS report returns ONLY a
        generic receiptless acknowledgment; zero receipt, reference, link, or
        text-only way back arrives synchronously or via outbound SMS."""
        matched_phone = "+12015550130"
        unmatched_phone = "+12015550131"
        _register_member_contacts(
            self.conn,
            T1,
            "witness-immediate-member",
            matched_phone,
            "witness-immediate@example.edu",
        )

        out_matched = self._sms_post(
            matched_phone,
            "The south stairwell light on floor 2 of Wire Hall is out",
        )
        out_unmatched = self._sms_post(
            unmatched_phone,
            "The bicycle rack latch outside Wire Hall is broken",
        )
        self.assertEqual(out_matched["disposition"], "admitted")
        self.assertIs(out_matched["emergency_redirect"], False)
        self.assertEqual(out_unmatched["disposition"], "admitted")
        self.assertIs(out_unmatched["emergency_redirect"], False)
        report_id, card_id = self._latest_report_for(matched_phone)

        with FakeProvider(
            account=FAKE_ACCOUNT, secret=FAKE_SECRET, sender=FAKE_SENDER
        ) as fake:
            self._run_open_beat(fake)
            outbound_for_reporter = [
                r
                for r in fake.rows()
                if r["to_number"] in (matched_phone, unmatched_phone)
            ]

        reply_text = out_matched["reply"]
        has_return_key = any(
            k in out_matched for k in ("receipt", "report_id", "reference", "code")
        )
        has_link_or_ref = bool(
            _RECEIPT_LINK_RE.search(reply_text)
            or report_id in reply_text
            or card_id in reply_text
            or _RETURN_KEYWORD_HINT_RE.search(reply_text)
        )
        has_outbound_return = len(outbound_for_reporter) > 0

        self.assertTrue(
            has_return_key or has_link_or_ref or has_outbound_return,
            "[PRODUCT GAP (PG) — #637 Immediate SMS Return Path Missing] "
            f"Immediate admitted SMS report (both matched & unmatched) returned "
            f"JSON keys={sorted(out_matched.keys())} and exact reply="
            f"{reply_text!r}; outbound SMS pushed to local receiver="
            f"{len(outbound_for_reporter)}. Receiver has ZERO receipt, ZERO "
            "reference/code, ZERO link, and ZERO text-only instruction to "
            "check status, challenge handling, or retrieve a human answer.",
        )

    def test_witness_3_text_only_status_check_falls_through_to_new_report_and_no_lifecycle_push(self):
        """[PRODUCT GAP (PG)] Text-only person (no browser/voice/travel/login)
        cannot check status: lifecycle transitions (routing, turn-away/close,
        reopen) push 0 outbound SMS, and inbound status queries fall through to
        new-report intake, polluting the queue with spurious cards."""
        phone = "+12015550133"
        _register_member_contacts(
            self.conn,
            T1,
            "witness-status-member",
            phone,
            "witness-status@example.edu",
        )

        initial = self._sms_post(
            phone,
            "The heating radiator in Wire Hall room 204 is leaking steam",
        )
        self.assertEqual(initial["disposition"], "admitted")
        _report_id, card_id = self._latest_report_for(phone)

        # Also file a second SMS report and route it via the console route
        # (`/api/console/cards/{card_id}/route`) to verify routing pushes 0 SMS.
        routed_phone = "+12015550134"
        _register_member_contacts(
            self.conn,
            T1,
            "witness-routed-member",
            routed_phone,
            "witness-routed@example.edu",
        )
        routed_initial = self._sms_post(
            routed_phone,
            "The hallway bench near Wire Hall room 105 has a loose bolt",
        )
        self.assertEqual(routed_initial["disposition"], "admitted")
        _routed_report_id, routed_card_id = self._latest_report_for(routed_phone)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.cards SET base = 'routing_exception' "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, routed_card_id),
            )

        # Operator routes card 2 (`active`/`owner_assigned`), turns card 1 away
        # (`closed_not_campus` terminal close), then reopens card 1 (`reopened_for_correction`).
        op = _sign_in_operator(self.server.base_url, SEAT_PRIMARY)
        self.addCleanup(op.close)
        routed_resp = op.post(
            f"/api/console/cards/{routed_card_id}/route",
            json={
                "owner_ref": SEAT_ONCALL,
                "reason": "Fictional manual routing for SMS lifecycle probe",
            },
        )
        self.assertEqual(routed_resp.status_code, 200, routed_resp.text)

        turn_away = op.post(
            f"/api/console/cards/{card_id}/not-campus",
            json={"reason": "Fictional initial turn-away decision"},
        )
        self.assertEqual(turn_away.status_code, 200, turn_away.text)

        with FakeProvider(
            account=FAKE_ACCOUNT, secret=FAKE_SECRET, sender=FAKE_SENDER
        ) as fake:
            self._run_open_beat(fake)
            after_route_pushes = [
                r for r in fake.rows() if r["to_number"] == routed_phone
            ]
            after_turn_away_pushes = [
                r for r in fake.rows() if r["to_number"] == phone
            ]

            reopen = op.post(
                f"/api/console/cards/{card_id}/reopen",
                json={"reason": "Fictional correction reopen"},
            )
            self.assertEqual(reopen.status_code, 200, reopen.text)
            self._run_open_beat(fake)
            after_reopen_pushes = [
                r for r in fake.rows() if r["to_number"] == phone
            ]

        # Now probe inbound text-only status checks from the same phone.
        reports_before_probes = self._report_count_for(phone)
        status_probes = (
            "STATUS",
            "CHECK",
            "UPDATE",
            "What is the status of my report?",
        )
        probe_replies = {}
        for probe in status_probes:
            probe_replies[probe] = self._sms_post(phone, probe)
        reports_after_probes = self._report_count_for(phone)
        spurious_reports_created = reports_after_probes - reports_before_probes

        any_status_disclosed = any(
            any(
                word in out["reply"].lower()
                for word in ("reopened", "opened again", "not something", "routed", "status:")
            )
            for out in probe_replies.values()
        )
        any_lifecycle_push = (
            len(after_route_pushes) > 0
            or len(after_turn_away_pushes) > 0
            or len(after_reopen_pushes) > 0
        )

        self.assertTrue(
            (any_status_disclosed and spurious_reports_created == 0)
            or any_lifecycle_push,
            "[PRODUCT GAP (PG) — #637 Text-Only Status Check Impossible] "
            f"Outbound SMS pushes after routing={len(after_route_pushes)}, "
            f"after not-campus turn-away/close={len(after_turn_away_pushes)}, "
            f"after reopen={len(after_reopen_pushes)}. Inbound text-only status "
            f"probes ({list(status_probes)}) disclosed zero status information "
            f"(every reply={probe_replies['STATUS']['reply']!r}) and instead "
            f"filed {spurious_reports_created} spurious new report(s)/card(s).",
        )

    def test_witness_4_text_only_contest_and_human_answer_retrieval_impossible_by_sms(self):
        """[PRODUCT GAP (PG)] Text-only person (no browser/voice/travel/login)
        cannot (b) challenge handling by SMS (0 appeals opened; probes create
        spurious new reports) and cannot (c) retrieve a human appeal answer by
        SMS (0 outbound pushes on appeal.answered; inbound queries file new
        reports)."""
        phone = "+12015550135"
        _register_member_contacts(
            self.conn,
            T1,
            "witness-contest-member",
            phone,
            "witness-contest@example.edu",
        )

        initial = self._sms_post(
            phone,
            "The accessible ramp gate at Wire Hall is chained shut",
        )
        self.assertEqual(initial["disposition"], "admitted")
        report_id, card_id = self._latest_report_for(phone)

        # Operator disposes the card `not-campus` (giving reporter reason to contest).
        op_primary = _sign_in_operator(self.server.base_url, SEAT_PRIMARY)
        self.addCleanup(op_primary.close)
        turn_away = op_primary.post(
            f"/api/console/cards/{card_id}/not-campus",
            json={"reason": "Fictional mistaken off-campus turn-away"},
        )
        self.assertEqual(turn_away.status_code, 200, turn_away.text)

        # (b) Person with ONLY SMS tries to challenge handling by texting back.
        reports_before_contest = self._report_count_for(phone)
        contest_probes = (
            "APPEAL",
            "CONTEST",
            "WRONG",
            "This is wrong: the Wire Hall ramp is on campus and still chained shut",
        )
        contest_replies = {
            probe: self._sms_post(phone, probe) for probe in contest_probes
        }
        spurious_contest_reports = (
            self._report_count_for(phone) - reports_before_contest
        )

        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT count(*) FROM spine.appeals "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            )
            appeals_opened_by_sms = cur.fetchone()[0]

        # (c) Even if an appeal IS opened on this SMS report via the server's
        # web receipt door (which the SMS reporter never received) and answered
        # by an uncontested named human, check whether ANY outbound text pushes
        # to the phone or ANY inbound text query retrieves the human answer.
        synthetic_web_receipt = receipt_door.token(T1, report_id)
        web_contest = self.http.post(
            f"/r/{synthetic_web_receipt}",
            content=b"why=Simulating+backend+contest+to+probe+SMS+answer+return",
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        self.assertEqual(web_contest.status_code, 200, web_contest.text)

        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT appeal_id::text, routed_to FROM spine.appeals "
                "WHERE tenant_id = %s AND card_id = %s "
                "ORDER BY created_at DESC LIMIT 1",
                (T1, card_id),
            )
            [(appeal_id, routed_to)] = cur.fetchall()
        self.assertEqual(routed_to, SEAT_ONCALL)

        op_oncall = _sign_in_operator(self.server.base_url, SEAT_ONCALL)
        self.addCleanup(op_oncall.close)
        answered = op_oncall.post(
            f"/api/console/appeals/{appeal_id}/answer",
            json={
                "outcome": appeal.HANDLING_STANDS,
                "reason": "Reviewed turn-away disposition for SMS answer probe",
            },
        )
        self.assertEqual(answered.status_code, 200, answered.text)

        with FakeProvider(
            account=FAKE_ACCOUNT, secret=FAKE_SECRET, sender=FAKE_SENDER
        ) as fake:
            self._run_open_beat(fake)
            answer_pushes = [r for r in fake.rows() if r["to_number"] == phone]

        reports_before_answer_probes = self._report_count_for(phone)
        answer_probes = ("ANSWER", "RESULT", "Did anyone answer my appeal?")
        answer_replies = {
            probe: self._sms_post(phone, probe) for probe in answer_probes
        }
        spurious_answer_reports = (
            self._report_count_for(phone) - reports_before_answer_probes
        )
        expected_outcome_fragment = appeal.OUTCOME_WORDS[appeal.HANDLING_STANDS]
        any_answer_returned_by_sms = any(
            expected_outcome_fragment in out["reply"]
            or "answered:" in out["reply"].lower()
            for out in answer_replies.values()
        )

        self.assertTrue(
            appeals_opened_by_sms > 0
            and (len(answer_pushes) > 0 or any_answer_returned_by_sms),
            "[PRODUCT GAP (PG) — #637 Text-Only Contest & Human Answer Return Impossible] "
            f"Inbound SMS contest probes ({list(contest_probes)}) opened "
            f"{appeals_opened_by_sms} row(s) in spine.appeals (reply="
            f"{contest_replies['APPEAL']['reply']!r}) and instead filed "
            f"{spurious_contest_reports} spurious new report(s). After a named "
            f"human answered appeal {appeal_id}, outbound SMS pushes to receiver="
            f"{len(answer_pushes)}, and inbound answer probes ({list(answer_probes)}) "
            f"returned zero answer text (filing {spurious_answer_reports} more "
            "spurious report(s)).",
        )


class FailingWitnessQueuedSmsReturnPath(unittest.TestCase):
    """Isolated flood/overflow + real admission drain witness for #637 on its
    own fresh cloned PG18 database so `step_clock` never perturbs sibling tests."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls._env = mock.patch.dict(
            os.environ,
            {
                "SPINE_DATABASE_URL": db_util.DSN,
                "SPINE_TENANT_ID": T1,
                "SPINE_SESSION_SECRET": SESSION_SECRET,
                "SPINE_WEBHOOK_REQUIRE_SIGNATURE": "1",
                "SPINE_SMS_WEBHOOK_SECRET": SMS_WEBHOOK_SECRET,
            },
        )
        cls._env.start()
        cls.addClassCleanup(cls._env.stop)

        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.ontology = _seed_graph_and_oncall(cls.conn, T1, "sweep-637-queued/v1")

        cls.server = _LoopbackApiServer(api.app)
        cls.addClassCleanup(cls.server.stop)
        cls.http = httpx.Client(base_url=cls.server.base_url, timeout=15.0)
        cls.addClassCleanup(cls.http.close)

    def tearDown(self):
        db_util.reset_clock(self.conn)

    def _sms_post(self, from_number: str, body: str) -> dict:
        resp = _signed_sms_post(
            self.http,
            self.server.base_url,
            {"from_number": from_number, "body": body},
        )
        self.assertEqual(resp.status_code, 200, resp.text)
        return resp.json()

    def test_witness_2_queued_sms_overflow_and_real_drain_deliver_no_reference_or_admission_text(self):
        """[PRODUCT GAP (PG)] Queued (overflow/flood) SMS report gets no
        queue-time reference, reserves no queued_report_id (#485 is web-only),
        and sends zero outbound SMS to the receiver after real admission drain."""
        queued_phone = "+12015550132"
        _register_member_contacts(
            self.conn,
            T1,
            "witness-queued-member",
            queued_phone,
            "witness-queued@example.edu",
        )

        # Fill the real structural window for `member_sms` (cap = 20 / 60s).
        cap = damper.ADMISSION["unverified_per_window"]
        filler_idx = 0
        while damper.headroom(self.conn, tenant_id=T1, source_channel="member_sms") > 0:
            filler_phone = f"+1415555{100 + (filler_idx % 90):04d}"
            filler_out = self._sms_post(
                filler_phone,
                f"Fictional hall bench screw loose in alcove alpha-{filler_idx}",
            )
            self.assertEqual(filler_out["disposition"], "admitted")
            filler_idx += 1
            self.assertLessEqual(filler_idx, cap + 5)

        queued_out = self._sms_post(
            queued_phone,
            "The lobby bulletin board frame in Wire Hall has a loose hinge",
        )
        self.assertEqual(queued_out["disposition"], "queued")
        self.assertIs(queued_out["emergency_redirect"], False)

        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT count(*) FROM spine.reports "
                "WHERE tenant_id = %s AND reporter_ref = %s",
                (T1, queued_phone),
            )
            self.assertEqual(cur.fetchone()[0], 0)
            cur.execute(
                "SELECT overflow_id::text, payload FROM spine.intake_overflow "
                "WHERE tenant_id = %s AND payload->>'reporter_ref' = %s "
                "AND drained_at IS NULL",
                (T1, queued_phone),
            )
            [(overflow_id, payload)] = cur.fetchall()
        reserved_queued_report_id = payload.get("queued_report_id")

        # Advance PG18 database clock past the 60s admission window (no mocking)
        # and run the real standing admission drain.
        db_util.step_clock(damper.ADMISSION["window_seconds"] + 5, self.conn)
        drain_result = drain_tick(self.conn, tenant_id=T1)
        self.assertGreaterEqual(drain_result["drained"], 1)

        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT report_id::text FROM spine.reports "
                "WHERE tenant_id = %s AND reporter_ref = %s "
                "ORDER BY received_at DESC, report_id DESC LIMIT 1",
                (T1, queued_phone),
            )
            row = cur.fetchone()
            self.assertIsNotNone(row, "queued SMS did not land after drain_tick")
            landed_report_id = row[0]
            cur.execute("SELECT now()")
            db_now = cur.fetchone()[0]

        restore_quiet = _set_quiet_hours_away_from(self.conn, T1, db_now)
        try:
            with FakeProvider(
                account=FAKE_ACCOUNT, secret=FAKE_SECRET, sender=FAKE_SENDER
            ) as fake:
                beat_out = worker.beat(
                    self.conn,
                    tenant_id=T1,
                    adapter=_make_sms_adapter(fake.port),
                    now=db_now,
                    send_clock=db_now,
                )
                for organ in ("lifecycle", "dispatch", "page_delivery", "last_inch"):
                    self.assertNotIn(organ, beat_out["errors"], beat_out["errors"])
                admission_texts = [
                    r for r in fake.rows() if r["to_number"] == queued_phone
                ]
        finally:
            restore_quiet()

        queue_reply = queued_out["reply"]
        has_queue_ref = bool(
            _RECEIPT_LINK_RE.search(queue_reply)
            or overflow_id in queue_reply
            or _RETURN_KEYWORD_HINT_RE.search(queue_reply)
            or reserved_queued_report_id is not None
        )
        has_admission_push = len(admission_texts) > 0

        self.assertTrue(
            has_queue_ref and has_admission_push,
            "[PRODUCT GAP (PG) — #637 Queued SMS Return Path Missing] "
            f"Queue-time reply={queue_reply!r} (JSON keys={sorted(queued_out.keys())}, "
            f"reserved queued_report_id={reserved_queued_report_id!r}); after "
            f"real drain_tick admitted report {landed_report_id} and worker.beat "
            f"ran with FakeProvider, outbound admission texts received="
            f"{len(admission_texts)}. Queued SMS reporter receives no queue-time "
            "reference and zero post-drain confirmation or way back.",
        )


if __name__ == "__main__":
    unittest.main()
