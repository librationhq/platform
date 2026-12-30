"""Receiving-side live PG18 investigation of M07 urgent meaning-change collapse on 0f05f893.

Exercises four cases on a closed (`closed_not_campus`) report over real PostgreSQL 18,
unprivileged `spine_app` (`NOSUPERUSER NOBYPASSRLS`, `FORCE ROW LEVEL SECURITY`),
live FastAPI `TestClient` doors (`POST /api/reports`, `GET/POST /r/{receipt}`, signed-in
holder console HTTP reads), `intake.worker.drain_tick` / `damper.drain_overflow`,
`worker.beat`, and in-process `LocalFakeReceiver` / `LocalFakeMail` (zero live contact):

  Case 1 (Control — PASS): True retry of identical urgent challenge inside burst window
      across immediate and queued/overflow+drain routes.
  Case 2 (Core defect witness — FAIL on 0f05f893): Urgent life-safety meaning change
      ("nowhere" -> "now here") colliding under `damper.content_key`'s whitespace removal,
      across BOTH immediate (`POST /r/{receipt}`, `POST /api/reports`, `appeal.submit_appeal`)
      and queued/overflow -> worker drain (`intake.worker.drain_tick` / `damper.drain_overflow`).
  Case 3 (Control/contrast — PASS): Separate new danger with non-colliding wording across
      immediate and queued/overflow+drain routes.
  Case 4 (Control — PASS, checked separately): Ordinary `#1056` calm (non-tripwire)
      follow-up addition on the same closed report with an open challenge
      (`folds_her_next_contest`, identity leg, receipt display, holder view, no false
      emergency duty or page).

Non-inference: database rows and fake-receiver acceptances never establish real contact
or human reading. Strictly fictional campus, staff seats, `@example.edu`, and dialable
fictional NANP numbers.
"""
from __future__ import annotations

import json
import os
import pathlib
import shutil
import sys
import tempfile
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import conninfo_to_dict, make_conninfo  # noqa: E402

from packages.spine import appeal, page_delivery, worker  # noqa: E402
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
APP_ROLE_PW = "fictional-spine-app-m07-test"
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
            claimant="fictional-m07-meaning-worker",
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


def _msg_calm(tag: str, part: int) -> str:
    if part == 1:
        text = f"The fictional Cedar Hall walkway {tag} is campus property, not off-campus."
    else:
        text = f"Follow-up map note for fictional Cedar Hall {tag}: north entrance is listed."
    if tripwire_hit(text):
        raise AssertionError("fixture: calm message unexpectedly tripped tripwire")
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
    overflow_drained = _q(
        app_conn,
        "SELECT overflow_id::text, priority, payload, drained_at IS NOT NULL "
        "FROM spine.intake_overflow WHERE tenant_id = %s AND drained_at IS NOT NULL "
        "ORDER BY enqueued_at, overflow_id",
        T1,
    )
    quarantine_rows = _q(
        app_conn,
        "SELECT quarantine_id::text, reason FROM spine.staging_quarantine "
        "WHERE tenant_id = %s ORDER BY created_at, quarantine_id",
        T1,
    )
    content_key_rows = _q(
        app_conn,
        "SELECT seen_count, expires_at > now() FROM intake_meta.content_keys "
        "WHERE tenant_id = %s AND source_channel = %s",
        T1,
        f"appeal:{report_id}",
    )

    # Signed-in named holder HTTP reads (no superuser, real FastAPI session).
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
    holder_handoffs_resp = _signed_in_get(
        tc, client, holder_seat, "/api/console/emergency-handoffs?limit=100"
    )
    holder_handoffs = [
        h for h in holder_handoffs_resp["items"] if h["card_id"] in set(born_card_ids)
    ]
    holder_dispatch_resp = _signed_in_get(tc, client, holder_seat, "/api/console/dispatch")
    holder_dispatch_pages = [
        p for p in holder_dispatch_resp["pages"] if p["page_id"] in scoped_page_ids
    ]

    # Private receipt read (token never logged or included in returned snapshot).
    client.cookies.clear()
    receipt_resp = client.get(f"/r/{report['receipt']}")
    tc.assertEqual(receipt_resp.status_code, 200)
    receipt_texts = _page_texts(receipt_resp.text)
    has_form = "<form method=post>" in receipt_resp.text

    with app_conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        folds_next = appeal.folds_her_next_contest(cur, tenant_id=T1, report_id=report_id)

    [(orig_overlay, orig_base)] = _q(
        app_conn,
        "SELECT overlay, base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
        T1,
        card_id,
    )

    return {
        "orig_card": (orig_overlay, orig_base),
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
        "holder_appeals_emergency_flags": [a.get("emergency") for a in holder_appeals],
        "holder_appeals_holders": [a.get("held_by") for a in holder_appeals],
        "holder_queue_born_texts": [r.get("content_text") for r in holder_queue_born],
        "holder_handoffs_count": len(holder_handoffs),
        "holder_dispatch_pages_count": len(holder_dispatch_pages),
        "receipt_texts": receipt_texts,
        "receipt_has_form": has_form,
        "folds_her_next_contest": folds_next,
        "overflow_active_count": len(overflow_active),
        "overflow_drained_payloads": [r[2] for r in overflow_drained],
        "quarantine_count": len(quarantine_rows),
        "content_keys": [(int(r[0]), bool(r[1])) for r in content_key_rows],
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
        cur.execute(
            f"ALTER ROLE spine_app LOGIN PASSWORD '{APP_ROLE_PW}'"
        )
    cls.addClassCleanup(_restore_nologin)

    cls.app_dsn = _spine_app_dsn()
    cls.app_conn = _open_spine_app_conn(cls.app_dsn)
    cls.addClassCleanup(cls.app_conn.close)

    cls._env = mock.patch.dict(
        os.environ,
        {
            "SPINE_DATABASE_URL": cls.app_dsn,
            "SPINE_TENANT_ID": T1,
            "SPINE_SESSION_SECRET": "fictional-m07-meaning-session-secret",
        },
    )
    cls._env.start()
    cls.addClassCleanup(cls._env.stop)

    from fastapi.testclient import TestClient
    from packages.spine.api.app import app

    cls.client = TestClient(app)
    cls.addClassCleanup(cls.client.close)

    tsa_dir = tempfile.mkdtemp(prefix="libration-m07-meaning-tsa-")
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


class M07MeaningChangeControlsTest(unittest.TestCase):
    """Passing baseline controls: Case 1 (true retry), Case 3 (separate new danger),
    and Case 4 (ordinary `#1056` calm addition) under unprivileged `spine_app`."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        _setup_unprivileged_campus(cls)

    def setUp(self):
        self.client.cookies.clear()
        self.fake_sms = LocalFakeReceiver()
        self.fake_mail = LocalFakeMail()
        _assert_unprivileged_spine_app(self, self.app_conn)

    def test_01_case1_true_retry_immediate_and_queued_collapses_cleanly(self):
        """Case 1 (Control): identical urgent challenge repeated inside burst window
        on immediate route and queued/overflow+drain route collapses cleanly (#669),
        preserving original clock and preventing duplicate page storms."""
        # Part A: immediate route
        report, tag = _create_closed_report(
            self, self.client, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail
        )
        urgent = _msg_nowhere(tag)

        r1 = self.client.post(f"/r/{report['receipt']}", data={"why": urgent})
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
        self.assertIsNotNone(holder_1)
        self.assertNotEqual(holder_1, CLOSER_SEAT)
        snap_before = _collect_snapshot(
            self, self.client, self.app_conn, report, holder_1, self.fake_sms, self.fake_mail
        )
        self.assertEqual(len(snap_before["appeals_db"]), 1)
        self.assertEqual(len(snap_before["born_cards_db"]), 1)
        self.assertEqual(len(snap_before["handoffs_db"]), 1)
        self.assertEqual(len(snap_before["pages_db"]), 1)
        self.assertEqual(snap_before["fake_sms_scoped_count"], 1)
        self.assertEqual(snap_before["fake_mail_total_count"], 0)
        orig_started_at = snap_before["clocks_db"][0]["started_at"]

        # Repeat identical urgent challenge via receipt door AND JSON door
        r2 = self.client.post(f"/r/{report['receipt']}", data={"why": urgent})
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(r2.text, receipt_door.deflection_page(queued=False))

        r3 = self.client.post(
            "/api/reports",
            json={"content_text": urgent, "appeal": {"receipt": report["receipt"]}},
        )
        self.assertEqual(r3.status_code, 200, r3.text)
        body3 = r3.json()
        self.assertEqual(body3["disposition"], "appealed")
        self.assertEqual(body3["appeal_id"], appeal_1_id)
        self.assertEqual(body3["card_id"], report["card_id"])
        self.assertEqual(
            body3["emergency_report"]["report_id"],
            snap_before["appeals_db"][0]["emergency"]["report_id"],
        )

        # Direct service-level check on spine_app confirms exact collapsed=True shape
        direct_retry = appeal.submit_appeal(
            self.app_conn,
            tenant_id=T1,
            by=None,
            words=urgent,
            provenance={"source": "member_web", "chain": "direct"},
            receipt=report["receipt"],
        )
        self.assertEqual(direct_retry["disposition"], "appealed")
        self.assertIs(direct_retry["collapsed"], True)
        self.assertEqual(direct_retry["appeal_id"], appeal_1_id)
        self.assertEqual(direct_retry["held_by"], holder_1)

        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)
        snap_after = _collect_snapshot(
            self, self.client, self.app_conn, report, holder_1, self.fake_sms, self.fake_mail
        )
        self.assertEqual(len(snap_after["appeals_db"]), 1)
        self.assertEqual(snap_after["appeals_db"][0]["appeal_id"], appeal_1_id)
        self.assertEqual(snap_after["clocks_db"][0]["started_at"], orig_started_at)
        self.assertEqual(len(snap_after["born_cards_db"]), 1)
        self.assertEqual(len(snap_after["handoffs_db"]), 1)
        self.assertEqual(len(snap_after["pages_db"]), 1)
        self.assertEqual(snap_after["fake_sms_scoped_count"], 1)
        self.assertEqual(snap_after["fake_mail_total_count"], 0)
        self.assertEqual(snap_after["holder_appeals_descriptions"], [urgent])
        self.assertEqual(snap_after["holder_queue_born_texts"], [urgent])
        self.assertEqual(snap_after["overflow_active_count"], 0)
        self.assertEqual(snap_after["quarantine_count"], 0)
        self.assertIn(f"{appeal.HELD} {receipt_door.NOT_SEATED}", snap_after["receipt_texts"])
        self.assertNotIn(
            f"{receipt_door.CONTEST_LIST} {receipt_door.NOT_SEATED}",
            snap_after["receipt_texts"],
        )

        # Part B: queued/overflow -> worker drain route for identical retry
        report_q, tag_q = _create_closed_report(
            self, self.client, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail
        )
        urgent_q = _msg_nowhere(tag_q)
        rq1 = self.client.post(f"/r/{report_q['receipt']}", data={"why": urgent_q})
        self.assertEqual(rq1.status_code, 200)
        self.assertEqual(rq1.text, receipt_door.deflection_page(queued=False))
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)
        [(appeal_q_id, holder_q)] = _q(
            self.app_conn,
            "SELECT appeal_id::text, routed_to FROM spine.appeals "
            "WHERE tenant_id = %s AND concerns->>'report_id' = %s",
            T1,
            report_q["report_id"],
        )
        [(orig_q_started,)] = _q(
            self.app_conn,
            "SELECT started_at FROM spine.appeal_clocks "
            "WHERE tenant_id = %s AND appeal_id = %s",
            T1,
            appeal_q_id,
        )

        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            rq2 = self.client.post(f"/r/{report_q['receipt']}", data={"why": urgent_q})
        self.assertEqual(rq2.status_code, 200)
        self.assertEqual(rq2.text, receipt_door.deflection_page(queued=True))
        active_q = _q(
            self.app_conn,
            "SELECT priority, payload->>'content_text' FROM spine.intake_overflow "
            "WHERE tenant_id = %s AND drained_at IS NULL",
            T1,
        )
        self.assertEqual(active_q, [("tripwire_lexicon", urgent_q)])

        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 500}):
            tick = intake_worker.drain_tick(self.app_conn, tenant_id=T1)
        self.assertEqual(tick["drained"], 1)
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)

        snap_q = _collect_snapshot(
            self, self.client, self.app_conn, report_q, holder_q, self.fake_sms, self.fake_mail
        )
        self.assertEqual(len(snap_q["appeals_db"]), 1)
        self.assertEqual(snap_q["appeals_db"][0]["appeal_id"], appeal_q_id)
        self.assertEqual(snap_q["clocks_db"][0]["started_at"], orig_q_started.isoformat())
        self.assertEqual(len(snap_q["born_cards_db"]), 1)
        self.assertEqual(len(snap_q["handoffs_db"]), 1)
        self.assertEqual(len(snap_q["pages_db"]), 1)
        self.assertEqual(snap_q["fake_sms_scoped_count"], 1)
        self.assertEqual(snap_q["overflow_active_count"], 0)
        self.assertEqual(snap_q["quarantine_count"], 0)
        self.assertTrue(
            all(p == {"source_channel": "member_web"} for p in snap_q["overflow_drained_payloads"])
        )

    def test_02_case3_separate_new_danger_immediate_and_queued_opens_second_duty(self):
        """Case 3 (Control/contrast): second urgent challenge with materially different
        non-colliding wording opens a distinct appeal, distinct emergency card/duty,
        separate page delivery, and multi-contest receipt list across immediate and
        queued/overflow+drain routes."""
        # Part A: immediate route
        report, tag = _create_closed_report(
            self, self.client, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail
        )
        first_msg = _msg_nowhere(tag)
        second_msg = _msg_separate(tag)
        self.assertNotEqual(damper.content_key(first_msg), damper.content_key(second_msg))

        r1 = self.client.post(f"/r/{report['receipt']}", data={"why": first_msg})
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
        [(clock_1_started,)] = _q(
            self.app_conn,
            "SELECT started_at FROM spine.appeal_clocks "
            "WHERE tenant_id = %s AND appeal_id = %s",
            T1,
            appeal_1_id,
        )

        r2 = self.client.post(f"/r/{report['receipt']}", data={"why": second_msg})
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(r2.text, receipt_door.deflection_page(queued=False))
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)

        snap = _collect_snapshot(
            self, self.client, self.app_conn, report, holder_1, self.fake_sms, self.fake_mail
        )
        self.assertEqual(snap["orig_card"], ("none", "closed_not_campus"))
        self.assertEqual(len(snap["appeals_db"]), 2)
        self.assertEqual(
            [a["description"] for a in snap["appeals_db"]],
            [first_msg, second_msg],
        )
        self.assertEqual(len(snap["clocks_db"]), 2)
        self.assertEqual(snap["clocks_db"][0]["appeal_id"], appeal_1_id)
        self.assertEqual(snap["clocks_db"][0]["started_at"], clock_1_started.isoformat())
        self.assertEqual(len(snap["born_cards_db"]), 2)
        self.assertEqual(
            [c["content_text"] for c in snap["born_cards_db"]],
            [first_msg, second_msg],
        )
        self.assertEqual(len(snap["handoffs_db"]), 2)
        self.assertEqual(len(snap["pages_db"]), 2)
        self.assertEqual(snap["fake_sms_scoped_count"], 2)
        self.assertEqual(snap["fake_sms_endpoints"], [ONCALL_ENDPOINT, ONCALL_ENDPOINT])
        self.assertEqual(snap["fake_mail_total_count"], 0)
        self.assertEqual(snap["holder_appeals_descriptions"], [first_msg, second_msg])
        self.assertEqual(snap["holder_appeals_emergency_flags"], [True, True])
        self.assertEqual(set(snap["holder_queue_born_texts"]), {first_msg, second_msg})
        self.assertEqual(snap["holder_handoffs_count"], 2)
        self.assertEqual(snap["holder_dispatch_pages_count"], 2)
        self.assertIn(
            f"{receipt_door.CONTEST_LIST} {receipt_door.NOT_SEATED}",
            snap["receipt_texts"],
        )
        self.assertIn(
            f"Contest 1: {appeal.HELD} {receipt_door.NOT_SEATED}",
            snap["receipt_texts"],
        )
        self.assertIn(
            f"Contest 2: {appeal.HELD} {receipt_door.NOT_SEATED}",
            snap["receipt_texts"],
        )
        self.assertEqual(snap["overflow_active_count"], 0)
        self.assertEqual(snap["quarantine_count"], 0)

        # Part B: queued/overflow -> worker drain route for separate new danger
        report_q, tag_q = _create_closed_report(
            self, self.client, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail
        )
        first_q = _msg_nowhere(tag_q)
        second_q = _msg_separate(tag_q)
        rq1 = self.client.post(f"/r/{report_q['receipt']}", data={"why": first_q})
        self.assertEqual(rq1.status_code, 200)
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)
        [(appeal_q1, holder_q)] = _q(
            self.app_conn,
            "SELECT appeal_id::text, routed_to FROM spine.appeals "
            "WHERE tenant_id = %s AND concerns->>'report_id' = %s",
            T1,
            report_q["report_id"],
        )

        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            rq2 = self.client.post(f"/r/{report_q['receipt']}", data={"why": second_q})
        self.assertEqual(rq2.status_code, 200)
        self.assertEqual(rq2.text, receipt_door.deflection_page(queued=True))

        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 500}):
            tick = intake_worker.drain_tick(self.app_conn, tenant_id=T1)
        self.assertEqual(tick["drained"], 1)
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=1)

        snap_q = _collect_snapshot(
            self, self.client, self.app_conn, report_q, holder_q, self.fake_sms, self.fake_mail
        )
        self.assertEqual(len(snap_q["appeals_db"]), 2)
        self.assertEqual(snap_q["appeals_db"][0]["appeal_id"], appeal_q1)
        self.assertEqual(snap_q["holder_appeals_descriptions"], [first_q, second_q])
        self.assertEqual(len(snap_q["clocks_db"]), 2)
        self.assertEqual(len(snap_q["born_cards_db"]), 2)
        # Queued emergency card starts at overlay='engaged' (unrendered clock governs Pass 1c)
        self.assertEqual(snap_q["born_cards_db"][1]["overlay"], "engaged")
        self.assertEqual(set(snap_q["holder_queue_born_texts"]), {first_q, second_q})
        self.assertIn(
            f"Contest 2: {appeal.HELD} {receipt_door.NOT_SEATED}",
            snap_q["receipt_texts"],
        )
        self.assertEqual(snap_q["overflow_active_count"], 0)
        self.assertEqual(snap_q["quarantine_count"], 0)

    def test_03_case4_ordinary_1056_calm_addition_checked_separately(self):
        """Case 4 (Checked separately): ordinary `#1056` calm (non-tripwire) follow-up
        addition on the same closed report with an open challenge folds via the identity
        leg, hides `DRAFTS['not_campus']` via `folds_her_next_contest`, does not queue
        into overflow, and creates no false emergency card, handoff episode, or page."""
        # Part A: open calm challenge -> calm follow-up addition
        report_a, tag_a = _create_closed_report(
            self, self.client, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail
        )
        calm_1 = _msg_calm(tag_a, 1)
        calm_2 = _msg_calm(tag_a, 2)
        self.assertNotEqual(damper.content_key(calm_1), damper.content_key(calm_2))

        r1 = self.client.post(f"/r/{report_a['receipt']}", data={"why": calm_1})
        self.assertEqual(r1.status_code, 200)
        [(appeal_a1, holder_a)] = _q(
            self.app_conn,
            "SELECT appeal_id::text, routed_to FROM spine.appeals "
            "WHERE tenant_id = %s AND concerns->>'report_id' = %s",
            T1,
            report_a["report_id"],
        )
        self.assertIsNotNone(holder_a)
        self.assertNotEqual(holder_a, CLOSER_SEAT)
        snap_before = _collect_snapshot(
            self, self.client, self.app_conn, report_a, holder_a, self.fake_sms, self.fake_mail
        )
        self.assertTrue(snap_before["folds_her_next_contest"])
        self.assertIn(f"{appeal.HELD} {receipt_door.NOT_SEATED}", snap_before["receipt_texts"])
        self.assertIn(receipt_door.SEATED["not_campus"], snap_before["receipt_texts"])
        self.assertNotIn(
            f"{receipt_door.DRAFTS['not_campus']} {receipt_door.NOT_SEATED}",
            snap_before["receipt_texts"],
        )
        self.assertTrue(snap_before["receipt_has_form"])
        orig_a_started = snap_before["clocks_db"][0]["started_at"]

        # Calm anchored follow-up bypasses overflow cap and folds on the identity leg
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            direct_calm = appeal.submit_appeal(
                self.app_conn,
                tenant_id=T1,
                by=None,
                words=calm_2,
                provenance={"source": "member_web", "chain": "direct"},
                receipt=report_a["receipt"],
            )
        self.assertEqual(direct_calm["disposition"], "appealed")
        self.assertIs(direct_calm["collapsed"], True)
        self.assertEqual(direct_calm["appeal_id"], appeal_a1)
        self.assertEqual(direct_calm["card_id"], report_a["card_id"])
        self.assertEqual(direct_calm["held_by"], holder_a)
        self.assertNotIn("emergency", direct_calm)

        r2 = self.client.post(f"/r/{report_a['receipt']}", data={"why": calm_2})
        self.assertEqual(r2.status_code, 200)
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)

        snap_after = _collect_snapshot(
            self, self.client, self.app_conn, report_a, holder_a, self.fake_sms, self.fake_mail
        )
        self.assertTrue(snap_after["folds_her_next_contest"])
        self.assertEqual(len(snap_after["appeals_db"]), 1)
        self.assertEqual(snap_after["appeals_db"][0]["description"], calm_1)
        self.assertEqual(snap_after["clocks_db"][0]["started_at"], orig_a_started)
        self.assertEqual(snap_after["holder_appeals_descriptions"], [calm_1])
        self.assertEqual(snap_after["holder_appeals_emergency_flags"], [False])
        self.assertEqual(snap_after["born_cards_db"], [])
        self.assertEqual(snap_after["handoffs_db"], [])
        self.assertEqual(snap_after["pages_db"], [])
        self.assertEqual(snap_after["fake_sms_scoped_count"], 0)
        self.assertEqual(snap_after["fake_mail_total_count"], 0)
        self.assertEqual(snap_after["overflow_active_count"], 0)
        self.assertEqual(snap_after["quarantine_count"], 0)
        self.assertNotIn(
            f"{receipt_door.CONTEST_LIST} {receipt_door.NOT_SEATED}",
            snap_after["receipt_texts"],
        )

        # Part B: open urgent challenge -> calm follow-up addition on same closed report
        report_b, tag_b = _create_closed_report(
            self, self.client, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail
        )
        urgent_b = _msg_nowhere(tag_b)
        calm_b = _msg_calm(tag_b, 2)
        rb1 = self.client.post(f"/r/{report_b['receipt']}", data={"why": urgent_b})
        self.assertEqual(rb1.status_code, 200)
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)
        [(appeal_b1, holder_b)] = _q(
            self.app_conn,
            "SELECT appeal_id::text, routed_to FROM spine.appeals "
            "WHERE tenant_id = %s AND concerns->>'report_id' = %s",
            T1,
            report_b["report_id"],
        )

        rb2 = self.client.post(f"/r/{report_b['receipt']}", data={"why": calm_b})
        self.assertEqual(rb2.status_code, 200)
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)

        snap_b = _collect_snapshot(
            self, self.client, self.app_conn, report_b, holder_b, self.fake_sms, self.fake_mail
        )
        self.assertTrue(snap_b["folds_her_next_contest"])
        self.assertEqual(len(snap_b["appeals_db"]), 1)
        self.assertEqual(snap_b["appeals_db"][0]["appeal_id"], appeal_b1)
        self.assertEqual(snap_b["holder_appeals_descriptions"], [urgent_b])
        self.assertEqual(len(snap_b["born_cards_db"]), 1)
        self.assertEqual(len(snap_b["handoffs_db"]), 1)
        self.assertEqual(len(snap_b["pages_db"]), 1)
        self.assertEqual(snap_b["fake_sms_scoped_count"], 1)
        self.assertEqual(snap_b["fake_mail_total_count"], 0)
        self.assertEqual(snap_b["overflow_active_count"], 0)
        self.assertEqual(snap_b["quarantine_count"], 0)


class M07MeaningChangeFailingWitnessesTest(unittest.TestCase):
    """Failing witnesses for Case 2 on 0f05f893: urgent safety correction via word-boundary
    shift ("nowhere" -> "now here") silently collapses into the earlier appeal because
    `damper.content_key` strips all whitespace."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        _setup_unprivileged_campus(cls)

    def setUp(self):
        self.client.cookies.clear()
        self.fake_sms = LocalFakeReceiver()
        self.fake_mail = LocalFakeMail()
        _assert_unprivileged_spine_app(self, self.app_conn)

    def test_01_case2_changed_meaning_immediate_route_must_not_collapse_safety_correction(self):
        """Case 2A (Immediate route): urgent safety correction ('nowhere' -> 'now here')
        on a closed report via `POST /r/{receipt}`, `POST /api/reports`, and
        `appeal.submit_appeal` must reach the named holder and open a distinct duty,
        never silently collapse and discard the corrected safety fact."""
        # 1. Receipt-door POST /r/{receipt} route
        report, tag = _create_closed_report(
            self, self.client, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail
        )
        msg_before = _msg_nowhere(tag)
        msg_after = _msg_now_here(tag)
        self.assertNotEqual(msg_before, msg_after)
        key_before = damper.content_key(msg_before)
        key_after = damper.content_key(msg_after)
        self.assertEqual(
            key_before,
            key_after,
            "precondition: damper.content_key strips whitespace so 'nowhere' == 'now here'",
        )

        r1 = self.client.post(f"/r/{report['receipt']}", data={"why": msg_before})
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
        self.assertIsNotNone(holder_1)
        self.assertNotEqual(holder_1, CLOSER_SEAT)
        [(orig_started,)] = _q(
            self.app_conn,
            "SELECT started_at FROM spine.appeal_clocks "
            "WHERE tenant_id = %s AND appeal_id = %s",
            T1,
            appeal_1_id,
        )

        # Member sends urgent safety correction inside burst window via POST /r/{receipt}
        r2 = self.client.post(f"/r/{report['receipt']}", data={"why": msg_after})
        self.assertEqual(r2.status_code, 200)
        r2_is_immediate_deflection = r2.text == receipt_door.deflection_page(queued=False)
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)

        snap = _collect_snapshot(
            self, self.client, self.app_conn, report, holder_1, self.fake_sms, self.fake_mail
        )

        # 2. JSON door POST /api/reports + direct appeal.submit_appeal on a fresh closed report
        report_j, tag_j = _create_closed_report(
            self, self.client, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail
        )
        j_before = _msg_nowhere(tag_j)
        j_after = _msg_now_here(tag_j)
        jr1 = self.client.post(
            "/api/reports",
            json={"content_text": j_before, "appeal": {"receipt": report_j["receipt"]}},
        )
        self.assertEqual(jr1.status_code, 200, jr1.text)
        jr1_json = jr1.json()
        jr2 = self.client.post(
            "/api/reports",
            json={"content_text": j_after, "appeal": {"receipt": report_j["receipt"]}},
        )
        self.assertEqual(jr2.status_code, 200, jr2.text)
        jr2_json = jr2.json()
        direct_out = appeal.submit_appeal(
            self.app_conn,
            tenant_id=T1,
            by=None,
            words=j_after,
            provenance={"source": "member_web", "chain": "direct"},
            receipt=report_j["receipt"],
        )

        evidence = {
            "content_key_equal": key_before == key_after,
            "content_key_prefix": key_before.hex()[:16],
            "receipt_post_returned_immediate_deflection": r2_is_immediate_deflection,
            "receipt_post_claims_campus_will_see_it": receipt_door.CONTEST_RECEIVED in r2.text,
            "json_door_appeal_ids_equal": jr2_json["appeal_id"] == jr1_json["appeal_id"],
            "json_door_born_report_ids_equal": (
                jr2_json["emergency_report"]["report_id"]
                == jr1_json["emergency_report"]["report_id"]
            ),
            "submit_appeal_return": {
                "disposition": direct_out["disposition"],
                "collapsed": direct_out["collapsed"],
                "appeal_id_equals_first": direct_out["appeal_id"] == jr1_json["appeal_id"],
                "card_id_equals_closed_card": direct_out["card_id"] == report_j["card_id"],
                "held_by": direct_out["held_by"],
                "has_emergency_link": direct_out.get("emergency") is not None,
            },
            "orig_clock_preserved": (
                len(snap["clocks_db"]) == 1
                and snap["clocks_db"][0]["started_at"] == orig_started.isoformat()
            ),
            "appeals_db_count": len(snap["appeals_db"]),
            "holder_appeals_descriptions": snap["holder_appeals_descriptions"],
            "holder_queue_born_texts": snap["holder_queue_born_texts"],
            "born_cards_count": len(snap["born_cards_db"]),
            "handoffs_count": len(snap["handoffs_db"]),
            "pages_count": len(snap["pages_db"]),
            "fake_sms_scoped_count": snap["fake_sms_scoped_count"],
            "fake_mail_total_count": snap["fake_mail_total_count"],
            "receipt_texts": snap["receipt_texts"],
            "overflow_active_count": snap["overflow_active_count"],
            "quarantine_count": snap["quarantine_count"],
            "content_keys": snap["content_keys"],
        }

        self.assertIn(
            msg_after,
            snap["holder_appeals_descriptions"],
            "DEFECT CONFIRMED (Case 2A immediate): urgent safety correction ('now here') "
            "silently collapsed into earlier appeal ('nowhere') and never reached the "
            "named holder.\nObserved evidence: " + json.dumps(evidence, sort_keys=True),
        )
        self.assertIs(direct_out["collapsed"], False)
        self.assertEqual(len(snap["born_cards_db"]), 2)
        self.assertEqual(len(snap["handoffs_db"]), 2)
        self.assertEqual(len(snap["pages_db"]), 2)
        self.assertEqual(snap["fake_sms_scoped_count"], 2)
        self.assertIn(
            f"Contest 2: {appeal.HELD} {receipt_door.NOT_SEATED}",
            snap["receipt_texts"],
        )

    def test_02_case2_changed_meaning_queued_overflow_drain_must_not_collapse_and_scrub_correction(
        self,
    ):
        """Case 2B (Queued/overflow -> worker drain): urgent safety correction
        ('nowhere' -> 'now here') queued past the web cap is silently collapsed on
        drain and permanently scrubbed from `spine.intake_overflow` with zero
        quarantine rows and zero trace reaching the named holder."""
        # Sub-part A: 1st urgent admitted immediately, 2nd correction queued past cap -> drain_tick
        report, tag = _create_closed_report(
            self, self.client, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail
        )
        msg_before = _msg_nowhere(tag)
        msg_after = _msg_now_here(tag)
        self.assertEqual(damper.content_key(msg_before), damper.content_key(msg_after))

        r1 = self.client.post(f"/r/{report['receipt']}", data={"why": msg_before})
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
        [(orig_started,)] = _q(
            self.app_conn,
            "SELECT started_at FROM spine.appeal_clocks "
            "WHERE tenant_id = %s AND appeal_id = %s",
            T1,
            appeal_1_id,
        )

        # Cap saturated -> urgent correction queues into spine.intake_overflow
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            r2 = self.client.post(f"/r/{report['receipt']}", data={"why": msg_after})
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(r2.text, receipt_door.deflection_page(queued=True))
        queued_before = _q(
            self.app_conn,
            "SELECT overflow_id::text, priority, payload->>'content_text', "
            "payload->'appeal'->>'report_id' "
            "FROM spine.intake_overflow WHERE tenant_id = %s AND drained_at IS NULL",
            T1,
        )
        self.assertEqual(len(queued_before), 1)
        overflow_id_a, prio_a, queued_text_a, queued_rep_a = queued_before[0]
        self.assertEqual(prio_a, "tripwire_lexicon")
        self.assertEqual(queued_text_a, msg_after)
        self.assertEqual(queued_rep_a, report["report_id"])

        # Headroom reopens while burst key is live -> standing intake worker drains
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 500}):
            tick_out = intake_worker.drain_tick(self.app_conn, tenant_id=T1)
        self.assertEqual(tick_out["drained"], 1)
        _run_beats(self, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail, count=2)

        [(drained_flag_a, scrubbed_payload_a)] = _q(
            self.app_conn,
            "SELECT drained_at IS NOT NULL, payload FROM spine.intake_overflow "
            "WHERE tenant_id = %s AND overflow_id = %s",
            T1,
            overflow_id_a,
        )
        snap = _collect_snapshot(
            self, self.client, self.app_conn, report, holder_1, self.fake_sms, self.fake_mail
        )

        # Sub-part B: BOTH urgent messages queued past cap during surge -> damper.drain_overflow
        report_b, tag_b = _create_closed_report(
            self, self.client, self.app_conn, self.signer[0], self.fake_sms, self.fake_mail
        )
        b_before = _msg_nowhere(tag_b)
        b_after = _msg_now_here(tag_b)
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            rb1 = self.client.post(f"/r/{report_b['receipt']}", data={"why": b_before})
            rb2 = self.client.post(f"/r/{report_b['receipt']}", data={"why": b_after})
        self.assertEqual(rb1.status_code, 200)
        self.assertEqual(rb2.status_code, 200)
        self.assertEqual(rb1.text, receipt_door.deflection_page(queued=True))
        self.assertEqual(rb2.text, receipt_door.deflection_page(queued=True))

        drained_batch = damper.drain_overflow(
            self.app_conn, tenant_id=T1, source_channel="member_web", limit=10
        )
        self.assertEqual(len(drained_batch), 2)
        both_scrubbed = _q(
            self.app_conn,
            "SELECT payload FROM spine.intake_overflow "
            "WHERE tenant_id = %s AND overflow_id::text = ANY(%s) AND drained_at IS NOT NULL",
            T1,
            [drained_batch[0]["overflow_id"], drained_batch[1]["overflow_id"]],
        )

        evidence = {
            "subpart_a_drain_tick": tick_out,
            "subpart_a_overflow_row_finished": bool(drained_flag_a),
            "subpart_a_overflow_row_scrubbed_payload": scrubbed_payload_a,
            "subpart_a_orig_clock_preserved": (
                len(snap["clocks_db"]) == 1
                and snap["clocks_db"][0]["started_at"] == orig_started.isoformat()
            ),
            "subpart_a_appeals_db_count": len(snap["appeals_db"]),
            "subpart_a_holder_appeals_descriptions": snap["holder_appeals_descriptions"],
            "subpart_a_holder_queue_born_texts": snap["holder_queue_born_texts"],
            "subpart_a_born_cards_count": len(snap["born_cards_db"]),
            "subpart_a_handoffs_count": len(snap["handoffs_db"]),
            "subpart_a_pages_count": len(snap["pages_db"]),
            "subpart_a_fake_sms_scoped_count": snap["fake_sms_scoped_count"],
            "subpart_a_fake_mail_total_count": snap["fake_mail_total_count"],
            "subpart_a_receipt_texts": snap["receipt_texts"],
            "subpart_a_overflow_active_count": snap["overflow_active_count"],
            "subpart_a_quarantine_count": snap["quarantine_count"],
            "subpart_b_batch_first_collapsed": drained_batch[0]["collapsed"],
            "subpart_b_batch_second_collapsed": drained_batch[1]["collapsed"],
            "subpart_b_batch_appeal_ids_equal": (
                drained_batch[0]["appeal_id"] == drained_batch[1]["appeal_id"]
            ),
            "subpart_b_batch_held_by": drained_batch[1]["held_by"],
            "subpart_b_batch_scrubbed_payloads": [r[0] for r in both_scrubbed],
        }

        self.assertIn(
            msg_after,
            snap["holder_appeals_descriptions"],
            "DEFECT CONFIRMED (Case 2B queued/overflow+drain): urgent safety correction "
            "('now here') drained from spine.intake_overflow was silently collapsed into "
            "earlier appeal ('nowhere') and permanently scrubbed from the overflow row "
            "with zero quarantine record.\nObserved evidence: "
            + json.dumps(evidence, sort_keys=True),
        )
        self.assertIs(drained_batch[1]["collapsed"], False)
        self.assertEqual(len(snap["born_cards_db"]), 2)
        self.assertIn(
            f"Contest 2: {appeal.HELD} {receipt_door.NOT_SEATED}",
            snap["receipt_texts"],
        )


def tearDownModule():
    db_util.remove_container()


if __name__ == "__main__":
    unittest.main()
