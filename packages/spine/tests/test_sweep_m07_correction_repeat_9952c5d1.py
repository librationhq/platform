"""Follow-up receiving-side live PG18 witnesses for M07 correction + exact retry on 9952c5d1.

Separates the first urgent meaning-change correction ("nowhere" -> "now here") from an
immediate exact retry of that correction ("now here" repeated), verifying that:
  1. The first urgent correction MUST open a distinct Appeal #2 and distinct emergency duty
     visible to the named holder (`ops-lead`), preserving Appeal #1's clock.
  2. An exact retry of that correction MUST collapse (`collapsed is True`) INTO Appeal #2
     (`appeal_id == appeal_2_id`, `!= appeal_1_id`, same corrected `emergency.report_id`),
     NEVER collapsing into Appeal #1 and NEVER spawning a 3rd appeal/duty/page.

Runs against isolated PostgreSQL 18 (`SPINE_TEST_WORKER=5844`, cleaned up in
`tearDownModule`) over direct unprivileged `spine_app` login (`NOSUPERUSER NOBYPASSRLS`,
`FORCE ROW LEVEL SECURITY`) with strictly fictional campus, staff seats, `@example.edu`,
dialable fictional NANP endpoints, and in-process `LocalFakeReceiver` / `LocalFakeMail`
(`wire="fake"`). Non-inference: database rows and fake-receiver acceptances never
establish real external contact or human reading.
"""
from __future__ import annotations

import os

# Must precede any packages.spine test-harness import so db_util binds worker 5844.
os.environ.setdefault("SPINE_TEST_WORKER", "5844")

import json  # noqa: E402
import pathlib  # noqa: E402
import shutil  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import unittest  # noqa: E402
import uuid  # noqa: E402
from unittest import mock  # noqa: E402

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import conninfo_to_dict, make_conninfo  # noqa: E402

from packages.spine import appeal, page_delivery, worker  # noqa: E402
from packages.spine.api import app as app_mod  # noqa: E402
from packages.spine.api import receipt_door  # noqa: E402
from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake import worker as intake_worker  # noqa: E402
from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402
from packages.spine.tests.test_journey_1_member_reports import _page_texts  # noqa: E402

T1 = db_util.TENANT
CLOSER_SEAT = "dean-rivera"
ONCALL_SEAT = "ops-lead"
SANDBOX_PW = "meridian-sandbox"
ONCALL_ENDPOINT = "+12015550171"
APP_ROLE_PW = "fictional-spine-app-m07-repeat"
AFTER_HOURS = lambda _now: "after_hours"  # noqa: E731


class LocalFakeReceiver:
    """In-process SMS seam (`notify/sms.py` shape) recording every accepted page."""

    wire = "fake"

    def __init__(self) -> None:
        self.sent: list[tuple[str, str, str]] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        self.sent.append((endpoint, body, client_ref))
        return f"FAKE-SMS-{client_ref[:8]}"


class LocalFakeMail:
    """In-process email seam (`notify/email.py` shape) recording every accepted email."""

    wire = "fake"

    def __init__(self) -> None:
        self.sent: list[tuple[str, str, str, str]] = []

    def send(self, *, endpoint: str, subject: str, body: str, client_ref: str) -> str:
        self.sent.append((endpoint, subject, body, client_ref))
        return f"FAKE-MAIL-{client_ref[:8]}"


def _spine_app_dsn() -> str:
    """Build a direct `spine_app` login conninfo derived from `db_util.DSN`."""
    parts = conninfo_to_dict(db_util.DSN)
    parts["user"] = "spine_app"
    parts["password"] = APP_ROLE_PW
    return make_conninfo(**parts)


def _open_spine_app_conn(dsn: str) -> psycopg.Connection:
    conn = psycopg.connect(dsn, autocommit=True)
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
    return conn


def _assert_unprivileged_spine_app(tc: unittest.TestCase, conn: psycopg.Connection) -> None:
    with conn.cursor() as cur:
        cur.execute(
            "SELECT current_user, session_user, r.rolsuper, r.rolbypassrls "
            "FROM pg_roles r WHERE r.rolname = current_user"
        )
        who = cur.fetchone()
    tc.assertEqual(who, ("spine_app", "spine_app", False, False))


def _q(conn: psycopg.Connection, sql: str, *params):
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        cur.execute(sql, params)
        return cur.fetchall() if cur.description else []


def _signed_in_get(tc: unittest.TestCase, client, handle: str, path: str) -> dict:
    client.cookies.clear()
    signed = client.post(
        "/api/console/session/login",
        json={"handle": handle, "password": SANDBOX_PW},
    )
    tc.assertEqual(signed.status_code, 200, signed.text)
    try:
        resp = client.get(path)
        tc.assertEqual(resp.status_code, 200, resp.text)
        return resp.json()
    finally:
        client.cookies.clear()


def _signed_in_post(tc: unittest.TestCase, client, handle: str, path: str, body: dict) -> dict:
    client.cookies.clear()
    signed = client.post(
        "/api/console/session/login",
        json={"handle": handle, "password": SANDBOX_PW},
    )
    tc.assertEqual(signed.status_code, 200, signed.text)
    try:
        resp = client.post(path, json=body)
        tc.assertEqual(resp.status_code, 200, resp.text)
        return resp.json()
    finally:
        client.cookies.clear()


def _confirm_deflection_rendered(
    tc: unittest.TestCase, client, born_report_id: str, render_token: str | None = None
) -> dict:
    """Confirm the §5.8 deflection render on a `#1063` born emergency report."""
    tok = render_token or receipt_door.token(
        T1, born_report_id, domain=app_mod._RENDER_DOMAIN
    )
    client.cookies.clear()
    resp = client.post(
        f"/api/reports/{born_report_id}/deflection-rendered",
        json={"render_token": tok},
    )
    tc.assertEqual(resp.status_code, 200, resp.text)
    return resp.json()


def _run_beats(
    tc: unittest.TestCase,
    app_conn: psycopg.Connection,
    signer,
    fake_sms: LocalFakeReceiver,
    fake_mail: LocalFakeMail,
    count: int = 2,
) -> list[dict]:
    results = []
    for _ in range(count):
        [(db_now,)] = _q(app_conn, "SELECT clock_timestamp()")
        out = worker.beat(
            app_conn,
            tenant_id=T1,
            adapter=fake_sms,
            email_adapter=fake_mail,
            sign=signer,
            window_at=AFTER_HOURS,
            now=db_now,
            claimant="fictional-m07-repeat-worker",
        )
        tc.assertEqual(out["errors"], {}, out)
        results.append(out)
    return results


def _create_closed_report(
    tc: unittest.TestCase,
    client,
    app_conn: psycopg.Connection,
    signer,
    fake_sms: LocalFakeReceiver,
    fake_mail: LocalFakeMail,
) -> tuple[dict, str]:
    """File a calm report, run one beat, and close as `closed_not_campus` via API."""
    tag = uuid.uuid4().hex[:8]
    client.cookies.clear()
    filed = client.post(
        "/api/reports",
        json={
            "reporter_ref": f"member-{tag}@example.edu",
            "content_text": f"Loose railing by fictional Cedar Hall entry {tag}.",
        },
    )
    tc.assertEqual(filed.status_code, 200, filed.text)
    report = filed.json()
    tc.assertEqual(report["disposition"], "admitted")
    tc.assertIsNotNone(report.get("receipt"))
    _run_beats(tc, app_conn, signer, fake_sms, fake_mail, count=1)
    _signed_in_post(
        tc,
        client,
        CLOSER_SEAT,
        f"/api/console/cards/{report['card_id']}/not-campus",
        {"reason": f"Fictional not-campus disposition for unit {tag}."},
    )
    [(overlay, base)] = _q(
        app_conn,
        "SELECT overlay, base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
        T1,
        report["card_id"],
    )
    tc.assertEqual((overlay, base), ("none", "closed_not_campus"))
    return report, tag


def _msg_nowhere(tag: str) -> str:
    text = f"Gas leak and fire in fictional Cedar Hall unit {tag}; people are nowhere."
    if not tripwire_hit(text):
        raise AssertionError("fixture: nowhere message missed tripwire")
    return text


def _msg_now_here(tag: str) -> str:
    text = f"Gas leak and fire in fictional Cedar Hall unit {tag}; people are now here."
    if not tripwire_hit(text):
        raise AssertionError("fixture: now-here message missed tripwire")
    return text


def _msg_separate(tag: str) -> str:
    text = (
        f"Roof beam collapsed in fictional Cedar Hall west wing {tag} "
        "and someone is trapped and bleeding, call 911."
    )
    if not tripwire_hit(text):
        raise AssertionError("fixture: separate-danger message missed tripwire")
    return text


def _collect_snapshot(
    tc: unittest.TestCase,
    client,
    app_conn: psycopg.Connection,
    report: dict,
    holder_seat: str,
    fake_sms: LocalFakeReceiver,
    fake_mail: LocalFakeMail,
) -> dict:
    """Capture receiving-side DB, signed-in holder HTTP, fake-wire, and receipt state."""
    report_id = report["report_id"]
    card_id = report["card_id"]

    appeals_rows = _q(
        app_conn,
        "SELECT appeal_id::text, card_id::text, state, routed_to, concerns, created_at "
        "FROM spine.appeals WHERE tenant_id = %s AND concerns->>'report_id' = %s "
        "ORDER BY created_at, appeal_id",
        T1,
        report_id,
    )
    appeal_ids = [r[0] for r in appeals_rows]
    born_card_ids = [
        r[4]["emergency"]["card_id"]
        for r in appeals_rows
        if isinstance(r[4], dict) and isinstance(r[4].get("emergency"), dict)
    ]

    clocks_rows = (
        _q(
            app_conn,
            "SELECT appeal_id::text, started_at, escalated_at "
            "FROM spine.appeal_clocks WHERE tenant_id = %s "
            "AND appeal_id::text = ANY(%s) ORDER BY started_at, appeal_id",
            T1,
            appeal_ids,
        )
        if appeal_ids
        else []
    )

    born_cards_rows = (
        _q(
            app_conn,
            "SELECT c.card_id::text, c.overlay, c.base, r.content_text "
            "FROM spine.cards c JOIN spine.reports r "
            "  ON r.tenant_id = c.tenant_id AND r.card_id = c.card_id "
            "WHERE c.tenant_id = %s AND c.card_id::text = ANY(%s) "
            "ORDER BY c.created_at, c.card_id",
            T1,
            born_card_ids,
        )
        if born_card_ids
        else []
    )

    handoff_rows = (
        _q(
            app_conn,
            "SELECT episode_id::text, card_id::text, phase, page_id::text, page_status "
            "FROM spine.emergency_handoffs WHERE tenant_id = %s "
            "AND card_id::text = ANY(%s) ORDER BY origin_at, episode_id",
            T1,
            born_card_ids,
        )
        if born_card_ids
        else []
    )

    scoped_cards = [card_id, *born_card_ids]
    pages_rows = _q(
        app_conn,
        "SELECT page_id::text, subject_kind, card_id::text, contact_ref, acked_at "
        "FROM spine.pages WHERE tenant_id = %s "
        "AND (card_id::text = ANY(%s) OR subject_id::text = ANY(%s)) "
        "ORDER BY sent_at, page_id",
        T1,
        scoped_cards,
        appeal_ids or ["00000000-0000-0000-0000-000000000000"],
    )
    scoped_page_ids = {r[0] for r in pages_rows}

    scoped_sms = [
        (ep, body)
        for ep, body, _ref in fake_sms.sent
        if any(page_delivery.PAGE_BODY.format(page_id=pid) == body for pid in scoped_page_ids)
    ]

    overflow_active = _q(
        app_conn,
        "SELECT overflow_id::text, priority, payload FROM spine.intake_overflow "
        "WHERE tenant_id = %s AND drained_at IS NULL ORDER BY enqueued_at, overflow_id",
        T1,
    )
    quarantine_rows = _q(
        app_conn,
        "SELECT quarantine_id::text, reason FROM spine.staging_quarantine "
        "WHERE tenant_id = %s ORDER BY created_at, quarantine_id",
        T1,
    )

    holder_appeals_resp = _signed_in_get(tc, client, holder_seat, "/api/console/appeals")
    holder_appeals = [
        a for a in holder_appeals_resp["appeals"]
        if a["concerns"].get("report_id") == report_id
    ]
    holder_queue_resp = _signed_in_get(tc, client, holder_seat, "/api/console/queue")
    tc.assertFalse(holder_queue_resp.get("truncated"), "fixture: console queue truncated")
    holder_queue_born = [
        row for row in holder_queue_resp["rows"] if row["card_id"] in set(born_card_ids)
    ]

    client.cookies.clear()
    receipt_resp = client.get(f"/r/{report['receipt']}")
    tc.assertEqual(receipt_resp.status_code, 200)
    receipt_texts = _page_texts(receipt_resp.text)

    return {
        "appeals_db": [
            {
                "appeal_id": r[0],
                "card_id": r[1],
                "state": r[2],
                "routed_to": r[3],
                "description": r[4].get("description") if isinstance(r[4], dict) else None,
                "emergency": r[4].get("emergency") if isinstance(r[4], dict) else None,
            }
            for r in appeals_rows
        ],
        "clocks_db": [
            {
                "appeal_id": r[0],
                "started_at": r[1].isoformat(),
                "escalated_at": r[2].isoformat() if r[2] else None,
            }
            for r in clocks_rows
        ],
        "born_cards_db": [
            {"card_id": r[0], "overlay": r[1], "base": r[2], "content_text": r[3]}
            for r in born_cards_rows
        ],
        "handoffs_db": [
            {
                "episode_id": r[0],
                "card_id": r[1],
                "phase": r[2],
                "page_id": r[3],
                "page_status": r[4],
            }
            for r in handoff_rows
        ],
        "pages_db": [
            {
                "page_id": r[0],
                "subject_kind": r[1],
                "card_id": r[2],
                "contact_ref": r[3],
                "acked": r[4] is not None,
            }
            for r in pages_rows
        ],
        "fake_sms_scoped_count": len(scoped_sms),
        "fake_sms_endpoints": [ep for ep, _ in scoped_sms],
        "fake_mail_total_count": len(fake_mail.sent),
        "holder_appeals_descriptions": [
            a["concerns"].get("description") for a in holder_appeals
        ],
        "holder_appeals_ids": [a["appeal_id"] for a in holder_appeals],
        "holder_appeals_holders": [a.get("held_by") for a in holder_appeals],
        "holder_queue_born_texts": [r.get("content_text") for r in holder_queue_born],
        "receipt_texts": receipt_texts,
        "overflow_active_count": len(overflow_active),
        "quarantine_count": len(quarantine_rows),
    }


def _setup_unprivileged_campus(cls):
    """Configure `spine_app` LOGIN, TestClient, local TSA signer, and on-call roster."""
    cls.addClassCleanup(db_util.stop_db)
    cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
    cls.addClassCleanup(cls.su_conn.close)

    def _restore_nologin():
        with cls.su_conn.cursor() as cur:
            cur.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")

    with cls.su_conn.cursor() as cur:
        cur.execute(f"ALTER ROLE spine_app LOGIN PASSWORD '{APP_ROLE_PW}'")
    cls.addClassCleanup(_restore_nologin)

    cls.app_dsn = _spine_app_dsn()
    cls.app_conn = _open_spine_app_conn(cls.app_dsn)
    cls.addClassCleanup(cls.app_conn.close)

    cls._env = mock.patch.dict(
        os.environ,
        {
            "SPINE_DATABASE_URL": cls.app_dsn,
            "SPINE_TENANT_ID": T1,
            "SPINE_SESSION_SECRET": "fictional-m07-repeat-session-secret",
        },
    )
    cls._env.start()
    cls.addClassCleanup(cls._env.stop)

    from fastapi.testclient import TestClient

    cls.client = TestClient(app_mod.app)
    cls.addClassCleanup(cls.client.close)

    tsa_dir = tempfile.mkdtemp(prefix="libration-m07-repeat-tsa-")
    cls.addClassCleanup(shutil.rmtree, tsa_dir, True)
    _generate_local_tsa(tsa_dir)
    cls.signer = (worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa_dir})[0],)

    cls.client.post(
        "/api/console/session/login",
        json={"handle": CLOSER_SEAT, "password": SANDBOX_PW},
    )
    roster = cls.client.put(
        "/api/console/oncall/roster",
        json={"primary_ref": ONCALL_SEAT, "primary_endpoint": ONCALL_ENDPOINT},
    )
    cls.client.cookies.clear()
    if roster.status_code != 200:
        raise AssertionError(f"fixture: on-call roster failed: {roster.text}")


class M07CorrectionRepeatControlsTest(unittest.TestCase):
    """Passing controls on public 9952c5d1 proving our exact-retry-after-second-duty
    assertions are sound right now using non-colliding wording and true Msg 1 retries."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        _setup_unprivileged_campus(cls)

    def setUp(self):
        self.client.cookies.clear()
        self.fake_sms = LocalFakeReceiver()
        self.fake_mail = LocalFakeMail()
        _assert_unprivileged_spine_app(self, self.app_conn)

    def test_01_control_true_retry_of_first_urgent_collapses_cleanly_to_one_duty(self):
        """Identical retry of Msg 1 alone collapses cleanly into Appeal #1 (1 duty)."""
        report, tag = _create_closed_report(
            self, self.client, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail
        )
        msg1 = _msg_nowhere(tag)

        r1 = self.client.post(f"/r/{report['receipt']}", data={"why": msg1})
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(r1.text, receipt_door.deflection_page(queued=False))
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)
        [(appeal_1_id, holder_1)] = _q(
            self.app_conn,
            "SELECT appeal_id::text, routed_to FROM spine.appeals "
            "WHERE tenant_id = %s AND concerns->>'report_id' = %s",
            T1,
            report["report_id"],
        )
        self.assertEqual(holder_1, ONCALL_SEAT)
        [(clock_1_started,)] = _q(
            self.app_conn,
            "SELECT started_at FROM spine.appeal_clocks "
            "WHERE tenant_id = %s AND appeal_id = %s",
            T1,
            appeal_1_id,
        )

        retry_out = appeal.submit_appeal(
            self.app_conn,
            tenant_id=T1,
            by=None,
            words=msg1,
            provenance={"source": "member_web", "chain": "direct"},
            receipt=report["receipt"],
        )
        self.assertEqual(retry_out["disposition"], "appealed")
        self.assertIs(retry_out["collapsed"], True)
        self.assertEqual(retry_out["appeal_id"], appeal_1_id)
        self.assertEqual(retry_out["held_by"], holder_1)
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)

        snap = _collect_snapshot(
            self, self.client, self.app_conn, report, holder_1, self.fake_sms, self.fake_mail
        )
        self.assertEqual(len(snap["appeals_db"]), 1)
        self.assertEqual(snap["clocks_db"][0]["started_at"], clock_1_started.isoformat())
        self.assertEqual(len(snap["born_cards_db"]), 1)
        self.assertEqual(len(snap["handoffs_db"]), 1)
        self.assertEqual(len(snap["pages_db"]), 1)
        self.assertEqual(snap["fake_sms_scoped_count"], 1)
        self.assertEqual(snap["fake_mail_total_count"], 0)
        self.assertEqual(snap["holder_appeals_descriptions"], [msg1])
        self.assertNotIn(
            f"{receipt_door.CONTEST_LIST} {receipt_door.NOT_SEATED}",
            snap["receipt_texts"],
        )

    def test_02_control_non_colliding_second_danger_plus_exact_retry_lands_in_appeal_2(self):
        """Control proving our 2-duty + exact-retry-into-Appeal-2 contract passes right
        now on 9952c5d1 across (a) JSON door + direct retry, (b) receipt door, and
        (c) queued/overflow + drain when Msg 2 does not collide with Msg 1."""
        # (a) POST /api/reports (Msg 1 -> Msg 2) + appeal.submit_appeal (exact retry of Msg 2)
        rep_a, tag_a = _create_closed_report(
            self, self.client, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail
        )
        a_msg1 = _msg_nowhere(tag_a)
        a_msg2 = _msg_separate(tag_a)
        self.assertNotEqual(damper.content_key(a_msg1), damper.content_key(a_msg2))

        jr1 = self.client.post(
            "/api/reports",
            json={"content_text": a_msg1, "appeal": {"receipt": rep_a["receipt"]}},
        )
        self.assertEqual(jr1.status_code, 200, jr1.text)
        jr1_json = jr1.json()
        _confirm_deflection_rendered(
            self,
            self.client,
            jr1_json["emergency_report"]["report_id"],
            jr1_json["emergency_report"]["render_token"],
        )
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)
        [(a_clock1_started,)] = _q(
            self.app_conn,
            "SELECT started_at FROM spine.appeal_clocks "
            "WHERE tenant_id = %s AND appeal_id = %s",
            T1,
            jr1_json["appeal_id"],
        )

        jr2 = self.client.post(
            "/api/reports",
            json={"content_text": a_msg2, "appeal": {"receipt": rep_a["receipt"]}},
        )
        self.assertEqual(jr2.status_code, 200, jr2.text)
        jr2_json = jr2.json()
        self.assertNotEqual(jr2_json["appeal_id"], jr1_json["appeal_id"])
        _confirm_deflection_rendered(
            self,
            self.client,
            jr2_json["emergency_report"]["report_id"],
            jr2_json["emergency_report"]["render_token"],
        )
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)

        retry_a = appeal.submit_appeal(
            self.app_conn,
            tenant_id=T1,
            by=None,
            words=a_msg2,
            provenance={"source": "member_web", "chain": "direct"},
            receipt=rep_a["receipt"],
        )
        self.assertEqual(retry_a["disposition"], "appealed")
        self.assertIs(retry_a["collapsed"], True)
        self.assertEqual(retry_a["appeal_id"], jr2_json["appeal_id"])
        self.assertNotEqual(retry_a["appeal_id"], jr1_json["appeal_id"])
        self.assertEqual(retry_a["held_by"], ONCALL_SEAT)
        self.assertEqual(
            retry_a["emergency"]["report_id"],
            jr2_json["emergency_report"]["report_id"],
        )
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)

        snap_a = _collect_snapshot(
            self, self.client, self.app_conn, rep_a, ONCALL_SEAT, self.fake_sms, self.fake_mail
        )
        self.assertEqual(len(snap_a["appeals_db"]), 2)
        self.assertEqual(snap_a["holder_appeals_descriptions"], [a_msg1, a_msg2])
        self.assertEqual(set(snap_a["holder_queue_born_texts"]), {a_msg1, a_msg2})
        self.assertEqual(len(snap_a["clocks_db"]), 2)
        self.assertEqual(snap_a["clocks_db"][0]["appeal_id"], jr1_json["appeal_id"])
        self.assertEqual(snap_a["clocks_db"][0]["started_at"], a_clock1_started.isoformat())
        self.assertEqual(len(snap_a["born_cards_db"]), 2)
        self.assertEqual(len(snap_a["handoffs_db"]), 2)
        self.assertEqual(len(snap_a["pages_db"]), 2)
        self.assertEqual(snap_a["fake_sms_scoped_count"], 2)
        self.assertEqual(snap_a["fake_mail_total_count"], 0)
        self.assertIn(f"Contest 1: {appeal.HELD} {receipt_door.NOT_SEATED}", snap_a["receipt_texts"])
        self.assertIn(f"Contest 2: {appeal.HELD} {receipt_door.NOT_SEATED}", snap_a["receipt_texts"])
        self.assertNotIn(
            f"Contest 3: {appeal.HELD} {receipt_door.NOT_SEATED}", snap_a["receipt_texts"]
        )

        # (b) POST /r/{receipt} (Msg 1 -> Msg 2 -> exact retry of Msg 2)
        rep_b, tag_b = _create_closed_report(
            self, self.client, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail
        )
        b_msg1 = _msg_nowhere(tag_b)
        b_msg2 = _msg_separate(tag_b)
        rb1 = self.client.post(f"/r/{rep_b['receipt']}", data={"why": b_msg1})
        self.assertEqual(rb1.status_code, 200)
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)
        [(b_appeal1,)] = _q(
            self.app_conn,
            "SELECT appeal_id::text FROM spine.appeals "
            "WHERE tenant_id = %s AND concerns->>'report_id' = %s",
            T1,
            rep_b["report_id"],
        )
        [(b_clock1_started,)] = _q(
            self.app_conn,
            "SELECT started_at FROM spine.appeal_clocks "
            "WHERE tenant_id = %s AND appeal_id = %s",
            T1,
            b_appeal1,
        )

        rb2 = self.client.post(f"/r/{rep_b['receipt']}", data={"why": b_msg2})
        self.assertEqual(rb2.status_code, 200)
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)
        rb3 = self.client.post(f"/r/{rep_b['receipt']}", data={"why": b_msg2})
        self.assertEqual(rb3.status_code, 200)
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)

        snap_b = _collect_snapshot(
            self, self.client, self.app_conn, rep_b, ONCALL_SEAT, self.fake_sms, self.fake_mail
        )
        self.assertEqual(len(snap_b["appeals_db"]), 2)
        self.assertEqual(snap_b["holder_appeals_descriptions"], [b_msg1, b_msg2])
        self.assertEqual(set(snap_b["holder_queue_born_texts"]), {b_msg1, b_msg2})
        self.assertEqual(snap_b["clocks_db"][0]["started_at"], b_clock1_started.isoformat())
        self.assertEqual(len(snap_b["born_cards_db"]), 2)
        self.assertEqual(len(snap_b["handoffs_db"]), 2)
        self.assertEqual(len(snap_b["pages_db"]), 2)
        self.assertEqual(snap_b["fake_sms_scoped_count"], 2)
        self.assertEqual(snap_b["fake_mail_total_count"], 0)
        self.assertIn(f"Contest 2: {appeal.HELD} {receipt_door.NOT_SEATED}", snap_b["receipt_texts"])
        self.assertNotIn(
            f"Contest 3: {appeal.HELD} {receipt_door.NOT_SEATED}", snap_b["receipt_texts"]
        )

        # (c) Queued/overflow -> drain (Msg 1 immediate -> enqueue Msg 2 + enqueue Msg 2 retry)
        rep_c, tag_c = _create_closed_report(
            self, self.client, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail
        )
        c_msg1 = _msg_nowhere(tag_c)
        c_msg2 = _msg_separate(tag_c)
        rc1 = self.client.post(f"/r/{rep_c['receipt']}", data={"why": c_msg1})
        self.assertEqual(rc1.status_code, 200)
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)
        [(c_appeal1,)] = _q(
            self.app_conn,
            "SELECT appeal_id::text FROM spine.appeals "
            "WHERE tenant_id = %s AND concerns->>'report_id' = %s",
            T1,
            rep_c["report_id"],
        )
        [(c_clock1_started,)] = _q(
            self.app_conn,
            "SELECT started_at FROM spine.appeal_clocks "
            "WHERE tenant_id = %s AND appeal_id = %s",
            T1,
            c_appeal1,
        )

        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            rc2 = self.client.post(f"/r/{rep_c['receipt']}", data={"why": c_msg2})
            rc3 = self.client.post(f"/r/{rep_c['receipt']}", data={"why": c_msg2})
        self.assertEqual(rc2.text, receipt_door.deflection_page(queued=True))
        self.assertEqual(rc3.text, receipt_door.deflection_page(queued=True))

        drained_c = damper.drain_overflow(
            self.app_conn, tenant_id=T1, source_channel="member_web", limit=10
        )
        self.assertEqual(len(drained_c), 2)
        self.assertIs(drained_c[0]["collapsed"], False)
        self.assertNotEqual(drained_c[0]["appeal_id"], c_appeal1)
        self.assertIs(drained_c[1]["collapsed"], True)
        self.assertEqual(drained_c[1]["appeal_id"], drained_c[0]["appeal_id"])
        self.assertNotEqual(drained_c[1]["appeal_id"], c_appeal1)
        self.assertEqual(drained_c[1]["emergency"], drained_c[0]["emergency"])

        snap_c = _collect_snapshot(
            self, self.client, self.app_conn, rep_c, ONCALL_SEAT, self.fake_sms, self.fake_mail
        )
        self.assertEqual(len(snap_c["appeals_db"]), 2)
        self.assertEqual(snap_c["holder_appeals_descriptions"], [c_msg1, c_msg2])
        self.assertEqual(snap_c["clocks_db"][0]["started_at"], c_clock1_started.isoformat())
        self.assertEqual(len(snap_c["born_cards_db"]), 2)
        self.assertEqual(snap_c["overflow_active_count"], 0)
        self.assertEqual(snap_c["quarantine_count"], 0)
        self.assertIn(f"Contest 2: {appeal.HELD} {receipt_door.NOT_SEATED}", snap_c["receipt_texts"])
        self.assertNotIn(
            f"Contest 3: {appeal.HELD} {receipt_door.NOT_SEATED}", snap_c["receipt_texts"]
        )


class M07CorrectionRepeatFailingWitnessesTest(unittest.TestCase):
    """Failing witnesses on public 9952c5d1 enforcing the exact two-duty contract:
      - Step 1 ("nowhere") -> Appeal #1
      - Step 2 ("now here", first correction) -> distinct Appeal #2 + distinct duty
      - Step 3 ("now here", exact retry) -> collapses INTO Appeal #2 (NOT Appeal #1, NOT #3)
    """

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        _setup_unprivileged_campus(cls)

    def setUp(self):
        self.client.cookies.clear()
        self.fake_sms = LocalFakeReceiver()
        self.fake_mail = LocalFakeMail()
        _assert_unprivileged_spine_app(self, self.app_conn)

    def test_01_witness_a_json_door_first_correction_plus_direct_exact_retry(self):
        """Witness A (replaces conflated 76bf2e39 L1005-1018/L1064):
          1. POST /api/reports with j_before ('nowhere') -> Appeal #1
          2. POST /api/reports with j_after ('now here') -> MUST open distinct Appeal #2
          3. appeal.submit_appeal with exact retry j_after -> MUST collapse INTO Appeal #2
             (NOT Appeal #1 and NOT a 3rd duty)."""
        report_j, tag_j = _create_closed_report(
            self, self.client, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail
        )
        j_before = _msg_nowhere(tag_j)
        j_after = _msg_now_here(tag_j)
        self.assertEqual(damper.content_key(j_before), damper.content_key(j_after))

        # Step 1: initial urgent challenge ('nowhere')
        jr1 = self.client.post(
            "/api/reports",
            json={"content_text": j_before, "appeal": {"receipt": report_j["receipt"]}},
        )
        self.assertEqual(jr1.status_code, 200, jr1.text)
        jr1_json = jr1.json()
        _confirm_deflection_rendered(
            self,
            self.client,
            jr1_json["emergency_report"]["report_id"],
            jr1_json["emergency_report"]["render_token"],
        )
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)
        [(orig_started,)] = _q(
            self.app_conn,
            "SELECT started_at FROM spine.appeal_clocks "
            "WHERE tenant_id = %s AND appeal_id = %s",
            T1,
            jr1_json["appeal_id"],
        )

        # Step 2: first urgent safety correction ('now here') via POST /api/reports
        jr2 = self.client.post(
            "/api/reports",
            json={"content_text": j_after, "appeal": {"receipt": report_j["receipt"]}},
        )
        self.assertEqual(jr2.status_code, 200, jr2.text)
        jr2_json = jr2.json()
        _confirm_deflection_rendered(
            self,
            self.client,
            jr2_json["emergency_report"]["report_id"],
            jr2_json["emergency_report"]["render_token"],
        )
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)

        # Step 3: exact retry of j_after via direct appeal.submit_appeal on same report_j
        direct_out = appeal.submit_appeal(
            self.app_conn,
            tenant_id=T1,
            by=None,
            words=j_after,
            provenance={"source": "member_web", "chain": "direct"},
            receipt=report_j["receipt"],
        )
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)

        snap = _collect_snapshot(
            self, self.client, self.app_conn, report_j, ONCALL_SEAT, self.fake_sms, self.fake_mail
        )
        evidence = {
            "step1_appeal_id": jr1_json["appeal_id"],
            "step2_appeal_id": jr2_json["appeal_id"],
            "step2_collapsed_into_step1": jr2_json["appeal_id"] == jr1_json["appeal_id"],
            "step2_born_report_equals_step1": (
                jr2_json["emergency_report"]["report_id"]
                == jr1_json["emergency_report"]["report_id"]
            ),
            "step3_exact_retry": {
                "disposition": direct_out["disposition"],
                "collapsed": direct_out["collapsed"],
                "actual_destination_appeal_id": direct_out["appeal_id"],
                "destination_equals_step1": direct_out["appeal_id"] == jr1_json["appeal_id"],
                "destination_equals_step2": direct_out["appeal_id"] == jr2_json["appeal_id"],
                "held_by": direct_out["held_by"],
                "emergency_report_equals_step1": (
                    direct_out["emergency"]["report_id"]
                    == jr1_json["emergency_report"]["report_id"]
                ),
            },
            "holder": ONCALL_SEAT,
            "holder_appeals_descriptions": snap["holder_appeals_descriptions"],
            "holder_queue_born_texts": snap["holder_queue_born_texts"],
            "appeals_db_count": len(snap["appeals_db"]),
            "orig_clock_preserved": (
                len(snap["clocks_db"]) >= 1
                and snap["clocks_db"][0]["appeal_id"] == jr1_json["appeal_id"]
                and snap["clocks_db"][0]["started_at"] == orig_started.isoformat()
            ),
            "born_cards_count": len(snap["born_cards_db"]),
            "handoffs_count": len(snap["handoffs_db"]),
            "pages_count": len(snap["pages_db"]),
            "fake_sms_scoped_count": snap["fake_sms_scoped_count"],
            "fake_mail_total_count": snap["fake_mail_total_count"],
            "receipt_texts": snap["receipt_texts"],
        }

        self.assertNotEqual(
            jr2_json["appeal_id"],
            jr1_json["appeal_id"],
            "DEFECT CONFIRMED (Witness A — JSON door + direct exact retry): step 2 "
            "first correction ('now here') collapsed into step 1 ('nowhere'), leaving "
            "step 3's exact retry routed to step 1 instead of a distinct corrected "
            "Appeal #2.\nObserved evidence: " + json.dumps(evidence, sort_keys=True),
        )
        self.assertEqual(snap["holder_appeals_descriptions"], [j_before, j_after])
        self.assertEqual(set(snap["holder_queue_born_texts"]), {j_before, j_after})
        self.assertEqual(len(snap["appeals_db"]), 2)
        self.assertIs(direct_out["collapsed"], True)
        self.assertEqual(direct_out["appeal_id"], jr2_json["appeal_id"])
        self.assertNotEqual(direct_out["appeal_id"], jr1_json["appeal_id"])
        self.assertEqual(direct_out["held_by"], ONCALL_SEAT)
        self.assertEqual(
            direct_out["emergency"]["report_id"],
            jr2_json["emergency_report"]["report_id"],
        )
        self.assertEqual(len(snap["clocks_db"]), 2)
        self.assertEqual(snap["clocks_db"][0]["started_at"], orig_started.isoformat())
        self.assertEqual(len(snap["born_cards_db"]), 2)
        self.assertEqual(len(snap["handoffs_db"]), 2)
        self.assertEqual(len(snap["pages_db"]), 2)
        self.assertEqual(snap["fake_sms_scoped_count"], 2)
        self.assertEqual(snap["fake_mail_total_count"], 0)
        self.assertIn(f"Contest 2: {appeal.HELD} {receipt_door.NOT_SEATED}", snap["receipt_texts"])
        self.assertNotIn(
            f"Contest 3: {appeal.HELD} {receipt_door.NOT_SEATED}", snap["receipt_texts"]
        )

    def test_02_witness_b_receipt_door_and_standalone_direct_first_correction_plus_retry(self):
        """Witness B:
          - Sub-case B1 (POST /r/{receipt}): Msg 1 ('nowhere') -> Msg 2 ('now here')
            -> Msg 3 exact retry ('now here') MUST produce 2 distinct duties (NOT 1, NOT 3).
          - Sub-case B2 (standalone appeal.submit_appeal on fresh closed report):
            call 1 ('nowhere', collapsed=False) -> call 2 ('now here', MUST be collapsed=False)
            -> call 3 exact retry ('now here', MUST be collapsed=True into call 2, NOT call 1)."""
        # Sub-case B1: POST /r/{receipt}
        rep_b1, tag_b1 = _create_closed_report(
            self, self.client, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail
        )
        b1_before = _msg_nowhere(tag_b1)
        b1_after = _msg_now_here(tag_b1)

        r1 = self.client.post(f"/r/{rep_b1['receipt']}", data={"why": b1_before})
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(r1.text, receipt_door.deflection_page(queued=False))
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)
        [(b1_appeal1,)] = _q(
            self.app_conn,
            "SELECT appeal_id::text FROM spine.appeals "
            "WHERE tenant_id = %s AND concerns->>'report_id' = %s",
            T1,
            rep_b1["report_id"],
        )
        [(b1_clock1_started,)] = _q(
            self.app_conn,
            "SELECT started_at FROM spine.appeal_clocks "
            "WHERE tenant_id = %s AND appeal_id = %s",
            T1,
            b1_appeal1,
        )

        r2 = self.client.post(f"/r/{rep_b1['receipt']}", data={"why": b1_after})
        self.assertEqual(r2.status_code, 200)
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)

        r3 = self.client.post(f"/r/{rep_b1['receipt']}", data={"why": b1_after})
        self.assertEqual(r3.status_code, 200)
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)

        snap_b1 = _collect_snapshot(
            self, self.client, self.app_conn, rep_b1, ONCALL_SEAT, self.fake_sms, self.fake_mail
        )

        # Sub-case B2: standalone direct appeal.submit_appeal on its own fresh closed report
        rep_b2, tag_b2 = _create_closed_report(
            self, self.client, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail
        )
        b2_before = _msg_nowhere(tag_b2)
        b2_after = _msg_now_here(tag_b2)

        call1 = appeal.submit_appeal(
            self.app_conn,
            tenant_id=T1,
            by=None,
            words=b2_before,
            provenance={"source": "member_web", "chain": "direct"},
            receipt=rep_b2["receipt"],
        )
        self.assertIs(call1["collapsed"], False)
        _confirm_deflection_rendered(self, self.client, call1["emergency"]["report_id"])
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)
        [(b2_clock1_started,)] = _q(
            self.app_conn,
            "SELECT started_at FROM spine.appeal_clocks "
            "WHERE tenant_id = %s AND appeal_id = %s",
            T1,
            call1["appeal_id"],
        )

        call2 = appeal.submit_appeal(
            self.app_conn,
            tenant_id=T1,
            by=None,
            words=b2_after,
            provenance={"source": "member_web", "chain": "direct"},
            receipt=rep_b2["receipt"],
        )
        _confirm_deflection_rendered(self, self.client, call2["emergency"]["report_id"])
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)

        call3 = appeal.submit_appeal(
            self.app_conn,
            tenant_id=T1,
            by=None,
            words=b2_after,
            provenance={"source": "member_web", "chain": "direct"},
            receipt=rep_b2["receipt"],
        )
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)

        snap_b2 = _collect_snapshot(
            self, self.client, self.app_conn, rep_b2, ONCALL_SEAT, self.fake_sms, self.fake_mail
        )

        evidence = {
            "subcase_b1_receipt_door": {
                "holder": ONCALL_SEAT,
                "appeals_db_count": len(snap_b1["appeals_db"]),
                "holder_appeals_descriptions": snap_b1["holder_appeals_descriptions"],
                "holder_queue_born_texts": snap_b1["holder_queue_born_texts"],
                "orig_clock_preserved": (
                    snap_b1["clocks_db"][0]["started_at"] == b1_clock1_started.isoformat()
                ),
                "born_cards_count": len(snap_b1["born_cards_db"]),
                "handoffs_count": len(snap_b1["handoffs_db"]),
                "pages_count": len(snap_b1["pages_db"]),
                "fake_sms_scoped_count": snap_b1["fake_sms_scoped_count"],
                "fake_mail_total_count": snap_b1["fake_mail_total_count"],
                "receipt_texts": snap_b1["receipt_texts"],
            },
            "subcase_b2_standalone_direct": {
                "call1_collapsed": call1["collapsed"],
                "call1_appeal_id": call1["appeal_id"],
                "call2_collapsed": call2["collapsed"],
                "call2_appeal_id": call2["appeal_id"],
                "call2_equals_call1": call2["appeal_id"] == call1["appeal_id"],
                "call3_collapsed": call3["collapsed"],
                "call3_actual_destination_appeal_id": call3["appeal_id"],
                "call3_equals_call1": call3["appeal_id"] == call1["appeal_id"],
                "call3_equals_call2": call3["appeal_id"] == call2["appeal_id"],
                "call3_held_by": call3["held_by"],
                "holder_appeals_descriptions": snap_b2["holder_appeals_descriptions"],
                "orig_clock_preserved": (
                    snap_b2["clocks_db"][0]["started_at"] == b2_clock1_started.isoformat()
                ),
                "born_cards_count": len(snap_b2["born_cards_db"]),
                "handoffs_count": len(snap_b2["handoffs_db"]),
                "pages_count": len(snap_b2["pages_db"]),
                "fake_sms_scoped_count": snap_b2["fake_sms_scoped_count"],
                "fake_mail_total_count": snap_b2["fake_mail_total_count"],
            },
        }

        self.assertEqual(
            snap_b1["holder_appeals_descriptions"],
            [b1_before, b1_after],
            "DEFECT CONFIRMED (Witness B — receipt door B1 & standalone direct B2): "
            "first correction ('now here') collapsed into Appeal #1 ('nowhere') and "
            "exact retry landed in Appeal #1 instead of Appeal #2.\nObserved evidence: "
            + json.dumps(evidence, sort_keys=True),
        )
        self.assertEqual(len(snap_b1["appeals_db"]), 2)
        self.assertEqual(len(snap_b1["born_cards_db"]), 2)
        self.assertEqual(len(snap_b1["handoffs_db"]), 2)
        self.assertEqual(len(snap_b1["pages_db"]), 2)
        self.assertEqual(snap_b1["fake_sms_scoped_count"], 2)
        self.assertEqual(snap_b1["fake_mail_total_count"], 0)
        self.assertEqual(snap_b1["clocks_db"][0]["started_at"], b1_clock1_started.isoformat())
        self.assertIn(
            f"Contest 2: {appeal.HELD} {receipt_door.NOT_SEATED}", snap_b1["receipt_texts"]
        )
        self.assertNotIn(
            f"Contest 3: {appeal.HELD} {receipt_door.NOT_SEATED}", snap_b1["receipt_texts"]
        )

        # Sub-case B2 assertions (hold once M07 cure lands)
        self.assertIs(call2["collapsed"], False)
        self.assertNotEqual(call2["appeal_id"], call1["appeal_id"])
        self.assertIs(call3["collapsed"], True)
        self.assertEqual(call3["appeal_id"], call2["appeal_id"])
        self.assertNotEqual(call3["appeal_id"], call1["appeal_id"])
        self.assertEqual(call3["held_by"], ONCALL_SEAT)
        self.assertEqual(call3["emergency"], call2["emergency"])
        self.assertEqual(snap_b2["holder_appeals_descriptions"], [b2_before, b2_after])
        self.assertEqual(len(snap_b2["born_cards_db"]), 2)
        self.assertEqual(len(snap_b2["handoffs_db"]), 2)
        self.assertEqual(len(snap_b2["pages_db"]), 2)
        self.assertEqual(snap_b2["fake_sms_scoped_count"], 2)
        self.assertEqual(snap_b2["fake_mail_total_count"], 0)
        self.assertEqual(snap_b2["clocks_db"][0]["started_at"], b2_clock1_started.isoformat())

    def test_03_witness_c_queued_overflow_drain_first_correction_plus_exact_retry(self):
        """Witness C (Queued/overflow -> drain):
          Msg 1 ('nowhere') admitted immediately -> saturate member_web cap ->
          enqueue Msg 2 ('now here') AND enqueue Msg 3 (exact retry 'now here') ->
          reopen headroom and drain via both damper.drain_overflow (C1) and
          intake.worker.drain_tick (C2). First correction MUST open Appeal #2 and
          exact retry MUST collapse into Appeal #2 (NOT Appeal #1, NOT a 3rd duty),
          with finished overflow rows scrubbed and 0 quarantine rows."""
        # Sub-part C1: damper.drain_overflow exposes exact per-row collapsed/destination
        rep_c1, tag_c1 = _create_closed_report(
            self, self.client, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail
        )
        c1_before = _msg_nowhere(tag_c1)
        c1_after = _msg_now_here(tag_c1)

        r1 = self.client.post(f"/r/{rep_c1['receipt']}", data={"why": c1_before})
        self.assertEqual(r1.status_code, 200)
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)
        [(c1_appeal1,)] = _q(
            self.app_conn,
            "SELECT appeal_id::text FROM spine.appeals "
            "WHERE tenant_id = %s AND concerns->>'report_id' = %s",
            T1,
            rep_c1["report_id"],
        )
        [(c1_clock1_started,)] = _q(
            self.app_conn,
            "SELECT started_at FROM spine.appeal_clocks "
            "WHERE tenant_id = %s AND appeal_id = %s",
            T1,
            c1_appeal1,
        )

        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            r2 = self.client.post(f"/r/{rep_c1['receipt']}", data={"why": c1_after})
            r3 = self.client.post(f"/r/{rep_c1['receipt']}", data={"why": c1_after})
        self.assertEqual(r2.text, receipt_door.deflection_page(queued=True))
        self.assertEqual(r3.text, receipt_door.deflection_page(queued=True))
        active_c1 = _q(
            self.app_conn,
            "SELECT overflow_id::text, priority, payload->>'content_text' "
            "FROM spine.intake_overflow WHERE tenant_id = %s AND drained_at IS NULL "
            "ORDER BY enqueued_at, overflow_id",
            T1,
        )
        self.assertEqual(len(active_c1), 2)
        self.assertEqual([row[1] for row in active_c1], ["tripwire_lexicon", "tripwire_lexicon"])
        self.assertEqual([row[2] for row in active_c1], [c1_after, c1_after])

        drained_c1 = damper.drain_overflow(
            self.app_conn, tenant_id=T1, source_channel="member_web", limit=10
        )
        self.assertEqual(len(drained_c1), 2)
        scrubbed_c1 = _q(
            self.app_conn,
            "SELECT payload FROM spine.intake_overflow WHERE tenant_id = %s "
            "AND overflow_id::text = ANY(%s) AND drained_at IS NOT NULL",
            T1,
            [active_c1[0][0], active_c1[1][0]],
        )
        snap_c1 = _collect_snapshot(
            self, self.client, self.app_conn, rep_c1, ONCALL_SEAT, self.fake_sms, self.fake_mail
        )

        # Sub-part C2: full standing intake.worker.drain_tick on a fresh closed report
        rep_c2, tag_c2 = _create_closed_report(
            self, self.client, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail
        )
        c2_before = _msg_nowhere(tag_c2)
        c2_after = _msg_now_here(tag_c2)

        rc1 = self.client.post(f"/r/{rep_c2['receipt']}", data={"why": c2_before})
        self.assertEqual(rc1.status_code, 200)
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)
        [(c2_appeal1,)] = _q(
            self.app_conn,
            "SELECT appeal_id::text FROM spine.appeals "
            "WHERE tenant_id = %s AND concerns->>'report_id' = %s",
            T1,
            rep_c2["report_id"],
        )
        [(c2_clock1_started,)] = _q(
            self.app_conn,
            "SELECT started_at FROM spine.appeal_clocks "
            "WHERE tenant_id = %s AND appeal_id = %s",
            T1,
            c2_appeal1,
        )

        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            rc2 = self.client.post(f"/r/{rep_c2['receipt']}", data={"why": c2_after})
            rc3 = self.client.post(f"/r/{rep_c2['receipt']}", data={"why": c2_after})
        self.assertEqual(rc2.text, receipt_door.deflection_page(queued=True))
        self.assertEqual(rc3.text, receipt_door.deflection_page(queued=True))
        active_c2_ids = [
            row[0]
            for row in _q(
                self.app_conn,
                "SELECT overflow_id::text FROM spine.intake_overflow "
                "WHERE tenant_id = %s AND drained_at IS NULL",
                T1,
            )
        ]
        self.assertEqual(len(active_c2_ids), 2)

        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 500}):
            tick_c2 = intake_worker.drain_tick(self.app_conn, tenant_id=T1)
        self.assertEqual(tick_c2["drained"], 2)
        scrubbed_c2 = _q(
            self.app_conn,
            "SELECT payload FROM spine.intake_overflow WHERE tenant_id = %s "
            "AND overflow_id::text = ANY(%s) AND drained_at IS NOT NULL",
            T1,
            active_c2_ids,
        )
        snap_c2 = _collect_snapshot(
            self, self.client, self.app_conn, rep_c2, ONCALL_SEAT, self.fake_sms, self.fake_mail
        )

        evidence = {
            "subpart_c1_drain_overflow": {
                "msg1_appeal_id": c1_appeal1,
                "msg2_drained_collapsed": drained_c1[0]["collapsed"],
                "msg2_drained_appeal_id": drained_c1[0]["appeal_id"],
                "msg2_collapsed_into_msg1": drained_c1[0]["appeal_id"] == c1_appeal1,
                "msg3_retry_collapsed": drained_c1[1]["collapsed"],
                "msg3_retry_actual_destination": drained_c1[1]["appeal_id"],
                "msg3_retry_equals_msg1": drained_c1[1]["appeal_id"] == c1_appeal1,
                "msg3_retry_held_by": drained_c1[1]["held_by"],
                "scrubbed_payloads": [r[0] for r in scrubbed_c1],
                "holder_appeals_descriptions": snap_c1["holder_appeals_descriptions"],
                "orig_clock_preserved": (
                    snap_c1["clocks_db"][0]["started_at"] == c1_clock1_started.isoformat()
                ),
                "born_cards_count": len(snap_c1["born_cards_db"]),
                "handoffs_count": len(snap_c1["handoffs_db"]),
                "pages_count": len(snap_c1["pages_db"]),
                "fake_sms_scoped_count": snap_c1["fake_sms_scoped_count"],
                "fake_mail_total_count": snap_c1["fake_mail_total_count"],
                "overflow_active_count": snap_c1["overflow_active_count"],
                "quarantine_count": snap_c1["quarantine_count"],
                "receipt_texts": snap_c1["receipt_texts"],
            },
            "subpart_c2_drain_tick": {
                "tick": tick_c2,
                "scrubbed_payloads": [r[0] for r in scrubbed_c2],
                "appeals_db_count": len(snap_c2["appeals_db"]),
                "holder_appeals_descriptions": snap_c2["holder_appeals_descriptions"],
                "orig_clock_preserved": (
                    snap_c2["clocks_db"][0]["started_at"] == c2_clock1_started.isoformat()
                ),
                "born_cards_count": len(snap_c2["born_cards_db"]),
                "overflow_active_count": snap_c2["overflow_active_count"],
                "quarantine_count": snap_c2["quarantine_count"],
                "receipt_texts": snap_c2["receipt_texts"],
            },
        }

        self.assertIs(
            drained_c1[0]["collapsed"],
            False,
            "DEFECT CONFIRMED (Witness C — queued/overflow+drain): both queued "
            "correction ('now here') and its exact retry collapsed into Appeal #1 "
            "('nowhere') on drain and were permanently scrubbed from "
            "spine.intake_overflow with 0 quarantine rows.\nObserved evidence: "
            + json.dumps(evidence, sort_keys=True),
        )
        self.assertNotEqual(drained_c1[0]["appeal_id"], c1_appeal1)
        self.assertIs(drained_c1[1]["collapsed"], True)
        self.assertEqual(drained_c1[1]["appeal_id"], drained_c1[0]["appeal_id"])
        self.assertNotEqual(drained_c1[1]["appeal_id"], c1_appeal1)
        self.assertEqual(drained_c1[1]["held_by"], ONCALL_SEAT)
        self.assertEqual(snap_c1["holder_appeals_descriptions"], [c1_before, c1_after])
        self.assertEqual(len(snap_c1["born_cards_db"]), 2)
        self.assertEqual(snap_c1["clocks_db"][0]["started_at"], c1_clock1_started.isoformat())
        self.assertEqual(snap_c1["overflow_active_count"], 0)
        self.assertEqual(snap_c1["quarantine_count"], 0)
        self.assertIn(
            f"Contest 2: {appeal.HELD} {receipt_door.NOT_SEATED}", snap_c1["receipt_texts"]
        )
        self.assertNotIn(
            f"Contest 3: {appeal.HELD} {receipt_door.NOT_SEATED}", snap_c1["receipt_texts"]
        )

        # Sub-part C2 assertions (hold once M07 cure lands)
        self.assertEqual(snap_c2["holder_appeals_descriptions"], [c2_before, c2_after])
        self.assertEqual(len(snap_c2["appeals_db"]), 2)
        self.assertEqual(len(snap_c2["born_cards_db"]), 2)
        self.assertEqual(snap_c2["clocks_db"][0]["started_at"], c2_clock1_started.isoformat())
        self.assertEqual(snap_c2["overflow_active_count"], 0)
        self.assertEqual(snap_c2["quarantine_count"], 0)
        self.assertIn(
            f"Contest 2: {appeal.HELD} {receipt_door.NOT_SEATED}", snap_c2["receipt_texts"]
        )
        self.assertNotIn(
            f"Contest 3: {appeal.HELD} {receipt_door.NOT_SEATED}", snap_c2["receipt_texts"]
        )


def tearDownModule():
    db_util.remove_container()


if __name__ == "__main__":
    unittest.main()
