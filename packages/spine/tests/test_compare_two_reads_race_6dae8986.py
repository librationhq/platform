"""Bounded private comparison on main@6dae8986: "a live change between the two reads".

Standalone independent-reader witness comparing signed-in `GET /api/console/dispatch`
(`packages/spine/console/dispatch_read.py:296-323`, 7 `DispatchFollowUp` fields)
and `GET /api/console/escalations` (`packages/spine/console/escalation_read.py:192-254`,
15 `Escalation` fields) when a legitimate shift change (`POST /api/console/assignments/{id}/reassign`
-> holder leaves -> `worker.beat`) commits between the two reads.

Execution stack:
  - Real PG18 container (worker 5899) with unprivileged `spine_app` role
    (`NOSUPERUSER`, `NOBYPASSRLS`) and `FORCE ROW LEVEL SECURITY` verified active
    on every runtime table for both `uvicorn` and `worker.beat`.
  - Real loopback `uvicorn` HTTP server bound to `127.0.0.1:0` so real HTTP/1.1
    response headers (`ETag`, `Last-Modified`, `Cache-Control`, `Date`) are captured.
  - Closed local fake SMS and email HTTP wires bound strictly to `127.0.0.1:0`.
  - External traffic, dialing, real delivery, and AI (`0` rows in `spine.ai_runs`)
    remain disabled throughout.

Strict negative boundaries asserted on every live scenario:
  1. Same active role (`DISPATCHER` = `ops-lead`) for every `GET /api/console/dispatch`
     and `GET /api/console/escalations` read and reread.
  2. Strictly ONE open ordinary `dispatch_expired` follow-up per scenario
     (`COUNT(*) == 1` in `spine.restore_reach_tasks`, `high_need=false`, `0` `spine.pages`).
  3. Zero closing (`resolved_at IS NULL`), zero acknowledgment (`acked_at IS NULL`),
     zero permissions/access-boundary exercise, unchanged `delivery_projections`,
     `claims_read=False`, `0` `spine.ai_runs`.
  4. Zero mocks, zero product edits, disconnected fictional synthetic data only
     (`@example.edu` emails and dialable fictional `312-555-01xx` NANP numbers).
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import http.client
import json
import os
import pathlib
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import httpx  # noqa: E402
import psycopg  # noqa: E402
from pydantic import ValidationError  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.console.dispatch_read import (  # noqa: E402
    DispatchFollowUp, OpenDispatch)
from packages.spine.console.escalation_read import (  # noqa: E402
    Escalation, OpenEscalations)
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.twilio_shape import (  # noqa: E402
    is_dialable_fictional_number)
from packages.spine.tests import db_util  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
T = db_util.TENANT
NOW = datetime(2026, 9, 10, 15, 0, tzinfo=timezone.utc)
CAMPUS_TZ = "America/Chicago"
PASSWORD = "meridian-sandbox"  # 0092 seeded fictional seat password
APPROVER = "dean-rivera"
DISPATCHER = "ops-lead"
DUTY = "seat-access-coordinator"
REASON = "dispatch_expired"

APP_LOGIN = "cmp_two_reads_app"
APP_PASSWORD = "cmp-two-reads-fictional-pass"

FOLLOW_UP_KEYS = frozenset({
    "task_id", "notice_id", "card_id", "holding_id", "held_by",
    "held_since", "ack_due",
})
ESCALATION_KEYS = frozenset({
    "task_id", "member_ref", "notice_id", "reason", "high_need",
    "opened_at", "notice_owner_ref", "notice_urgency",
    "notice_harm_correction", "notice_state", "holding_id",
    "held_by", "holder_basis", "held_since", "ack_due",
})
CAPTURED_HEADERS = ("etag", "last-modified", "cache-control", "date")
RLS_TABLES = (
    "restore_reach_tasks",
    "last_inch_holders",
    "notices",
    "assignment_states",
    "delivery_projections",
    "pages",
    "ai_runs",
)

# Disconnected fictional dialable NANP numbers (area code 312, 555-01xx) and
# @example.edu emails, distinct per scenario.
SCENARIO_FIXTURES = {
    "order1": {
        "hall": "space-cmp-order-one",
        "hall_label": "Compare Hall Order One",
        "resident": "cmp-o1-resident-a",
        "email": "cmp.o1.resident.a@example.edu",
        "phone": "+13125550111",
        "oncall": "cmp-o1-oncall",
        "backup": "cmp-o1-backup",
        "pager": "+13125550112",
        "backup_pager": "+13125550113",
        "assignee_a": "cmp-o1-assign-a",
        "assignee_b": "cmp-o1-assign-b",
    },
    "order2": {
        "hall": "space-cmp-order-two",
        "hall_label": "Compare Hall Order Two",
        "resident": "cmp-o2-resident-a",
        "email": "cmp.o2.resident.a@example.edu",
        "phone": "+13125550121",
        "oncall": "cmp-o2-oncall",
        "backup": "cmp-o2-backup",
        "pager": "+13125550122",
        "backup_pager": "+13125550123",
        "assignee_a": "cmp-o2-assign-a",
        "assignee_b": "cmp-o2-assign-b",
    },
    "fields": {
        "hall": "space-cmp-seven-fields",
        "hall_label": "Compare Hall Seven Fields",
        "resident": "cmp-sf-resident-a",
        "email": "cmp.sf.resident.a@example.edu",
        "phone": "+13125550131",
        "oncall": "cmp-sf-oncall",
        "backup": "cmp-sf-backup",
        "pager": "+13125550132",
        "backup_pager": "+13125550133",
        "assignee_a": "cmp-sf-assign-a",
        "assignee_b": "cmp-sf-assign-b",
    },
    "stale_a": {
        "hall": "space-cmp-stale-after",
        "hall_label": "Compare Hall Stale After",
        "resident": "cmp-sa-resident-a",
        "email": "cmp.sa.resident.a@example.edu",
        "phone": "+13125550141",
        "oncall": "cmp-sa-oncall",
        "backup": "cmp-sa-backup",
        "pager": "+13125550142",
        "backup_pager": "+13125550143",
        "assignee_a": "cmp-sa-assign-a",
        "assignee_b": "cmp-sa-assign-b",
    },
    "stale_b": {
        "hall": "space-cmp-stale-preleave",
        "hall_label": "Compare Hall Stale Preleave",
        "resident": "cmp-sb-resident-a",
        "email": "cmp.sb.resident.a@example.edu",
        "phone": "+13125550151",
        "oncall": "cmp-sb-oncall",
        "backup": "cmp-sb-backup",
        "pager": "+13125550152",
        "backup_pager": "+13125550153",
        "assignee_a": "cmp-sb-assign-a",
        "assignee_b": "cmp-sb-assign-b",
    },
    "stale_c": {
        "hall": "space-cmp-stale-reread",
        "hall_label": "Compare Hall Stale Reread",
        "resident": "cmp-sc-resident-a",
        "email": "cmp.sc.resident.a@example.edu",
        "phone": "+13125550161",
        "oncall": "cmp-sc-oncall",
        "backup": "cmp-sc-backup",
        "pager": "+13125550162",
        "backup_pager": "+13125550163",
        "assignee_a": "cmp-sc-assign-a",
        "assignee_b": "cmp-sc-assign-b",
        "assignee_c": "cmp-sc-assign-c",
    },
}


def _daytime(_moment):
    return "business_hours"


def _at(value: str | datetime) -> datetime:
    return datetime.fromisoformat(value) if isinstance(value, str) else value


# ── Closed local fake SMS & email HTTP wires on 127.0.0.1 ──────────────────
class _ClosedLoopbackWireServer:
    """Closed local HTTP server on `127.0.0.1:0` handling `/sms` and `/email`.

    Zero external network, zero dialing, zero delivery. Validates fictional
    endpoints on arrival and runs optional in-flight hooks (used to trigger
    mid-dispatch expiry during a resident's SMS POST)."""

    def __init__(self, *, on_sms: dict[str, Callable[[], None]] | None = None):
        self.on_sms = dict(on_sms or {})
        self.sms_requests: list[dict] = []
        self.email_requests: list[dict] = []
        self._lock = threading.Lock()
        owner = self

        class _Handler(BaseHTTPRequestHandler):
            def log_message(self, format, *args):  # noqa: A002
                return

            def do_POST(self):
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length)
                payload = json.loads(raw.decode("utf-8"))
                if self.path == "/sms":
                    endpoint = payload["endpoint"]
                    if not is_dialable_fictional_number(endpoint):
                        self.send_response(400)
                        self.end_headers()
                        self.wfile.write(b'{"error":"non_fictional_sms"}')
                        return
                    hook = owner.on_sms.get(endpoint)
                    with owner._lock:
                        owner.sms_requests.append({
                            "path": self.path,
                            "endpoint": endpoint,
                            "client_ref": payload["client_ref"],
                        })
                    if hook is not None:
                        hook()
                    sid = f"SM-{str(payload['client_ref'])[:12]}"
                    body = json.dumps({"sid": sid}).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                    return
                if self.path == "/email":
                    endpoint = payload["endpoint"]
                    if not endpoint.endswith("@example.edu"):
                        self.send_response(400)
                        self.end_headers()
                        self.wfile.write(b'{"error":"non_fictional_email"}')
                        return
                    with owner._lock:
                        owner.email_requests.append({
                            "path": self.path,
                            "endpoint": endpoint,
                            "client_ref": payload["client_ref"],
                        })
                    mid = f"SES-{str(payload['client_ref'])[:12]}"
                    body = json.dumps({"message_id": mid}).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                    return
                self.send_response(404)
                self.end_headers()

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        self.port = self._server.server_address[1]
        self._thread = threading.Thread(
            target=self._server.serve_forever, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._server.shutdown()
        self._server.server_close()
        self._thread.join(timeout=5)


class _LoopbackSmsWire:
    wire = "fake"

    def __init__(self, port: int):
        self.port = port

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        payload = json.dumps({
            "endpoint": endpoint,
            "body": body,
            "client_ref": str(client_ref),
        }).encode("utf-8")
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        try:
            conn.request(
                "POST", "/sms", body=payload,
                headers={"Content-Type": "application/json"})
            resp = conn.getresponse()
            data = json.loads(resp.read().decode("utf-8"))
            if resp.status != 200:
                raise RuntimeError(f"local fake sms wire returned {resp.status}")
            return data["sid"]
        finally:
            conn.close()

    def lookup(self, *, client_ref: str):
        return None


class _LoopbackEmailWire:
    wire = "fake"

    def __init__(self, port: int):
        self.port = port

    def send(self, *, endpoint: str, subject: str, body: str,
             client_ref: str) -> str:
        payload = json.dumps({
            "endpoint": endpoint,
            "subject": subject,
            "body": body,
            "client_ref": str(client_ref),
        }).encode("utf-8")
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        try:
            conn.request(
                "POST", "/email", body=payload,
                headers={"Content-Type": "application/json"})
            resp = conn.getresponse()
            data = json.loads(resp.read().decode("utf-8"))
            if resp.status != 200:
                raise RuntimeError(
                    f"local fake email wire returned {resp.status}")
            return data["message_id"]
        finally:
            conn.close()

    def lookup(self, *, client_ref: str):
        return None


# ── Private offline comparator (read-only client-side policy model) ────────
@dataclass(frozen=True)
class TwoReadOutcome:
    """Result of UX's candidate two-read reconciliation rule."""

    initial_agreed: bool
    initial_visible_holding_id: str | None
    initial_visible_held_by: str | None
    initial_stale: bool
    initial_ownership_claimed: bool
    rereads: int
    converged: bool
    stale: bool
    ownership_claimed: bool
    visible_holding_id: str | None
    visible_held_by: str | None
    reread_dispatch: dict | None = None
    reread_escalation: dict | None = None


def _replies_agree(dispatch_item: dict, escalation_item: dict) -> bool:
    return (
        dispatch_item["task_id"] == escalation_item["task_id"]
        and dispatch_item["holding_id"] is not None
        and dispatch_item["holding_id"] == escalation_item["holding_id"]
    )


def compare_two_reads(
    last_agreed: dict | None,
    dispatch_reply: dict,
    escalations_reply: dict,
    *,
    reread: Callable[[], tuple[dict, dict]] | None = None,
) -> TwoReadOutcome:
    """Pure read-only client-side policy model encoding UX's candidate rule:
      - If `dispatch_reply.holding_id == escalations_reply.holding_id`
        (and same `task_id`): accept immediately (`stale=False`,
        `ownership_claimed=True`, `rereads=0`).
      - If they disagree: keep `last_agreed` visible marked explicitly old
        (`stale=True`), withhold any fresh ownership claim
        (`ownership_claimed=False`), and perform strictly 1 bounded reread
        of both signed-in `GET`s; if the single reread agrees, advance to
        the newly agreed holding (`converged=True`, `rereads=1`); if it
        still disagrees, stay explicitly old with fresh ownership withheld
        (`converged=False`, `rereads=1`).
    """
    if _replies_agree(dispatch_reply, escalations_reply):
        return TwoReadOutcome(
            initial_agreed=True,
            initial_visible_holding_id=dispatch_reply["holding_id"],
            initial_visible_held_by=dispatch_reply["held_by"],
            initial_stale=False,
            initial_ownership_claimed=True,
            rereads=0,
            converged=True,
            stale=False,
            ownership_claimed=True,
            visible_holding_id=dispatch_reply["holding_id"],
            visible_held_by=dispatch_reply["held_by"],
        )

    prior_hid = None if last_agreed is None else last_agreed["holding_id"]
    prior_holder = None if last_agreed is None else last_agreed["held_by"]

    if reread is None:
        return TwoReadOutcome(
            initial_agreed=False,
            initial_visible_holding_id=prior_hid,
            initial_visible_held_by=prior_holder,
            initial_stale=True,
            initial_ownership_claimed=False,
            rereads=0,
            converged=False,
            stale=True,
            ownership_claimed=False,
            visible_holding_id=prior_hid,
            visible_held_by=prior_holder,
        )

    d2, e2 = reread()
    if _replies_agree(d2, e2):
        return TwoReadOutcome(
            initial_agreed=False,
            initial_visible_holding_id=prior_hid,
            initial_visible_held_by=prior_holder,
            initial_stale=True,
            initial_ownership_claimed=False,
            rereads=1,
            converged=True,
            stale=False,
            ownership_claimed=True,
            visible_holding_id=d2["holding_id"],
            visible_held_by=d2["held_by"],
            reread_dispatch=d2,
            reread_escalation=e2,
        )

    return TwoReadOutcome(
        initial_agreed=False,
        initial_visible_holding_id=prior_hid,
        initial_visible_held_by=prior_holder,
        initial_stale=True,
        initial_ownership_claimed=False,
        rereads=1,
        converged=False,
        stale=True,
        ownership_claimed=False,
        visible_holding_id=prior_hid,
        visible_held_by=prior_holder,
        reread_dispatch=d2,
        reread_escalation=e2,
    )


def audit_seven_fields_orderability(
    first: DispatchFollowUp, second: DispatchFollowUp
) -> dict:
    """Audit whether the 7 `DispatchFollowUp` fields can distinguish older from
    newer without guessing from a name (`held_by`) or deadline (`ack_due`)."""
    if first.holding_id is None or second.holding_id is None:
        raise ValueError("both DispatchFollowUp records require holding_id")
    if first.held_since is None or second.held_since is None:
        raise ValueError("both DispatchFollowUp records require held_since")
    if first.ack_due is None or second.ack_due is None:
        raise ValueError("both DispatchFollowUp records require ack_due")
    u1 = uuid.UUID(first.holding_id)
    u2 = uuid.UUID(second.holding_id)
    delta_us = int(
        (second.held_since - first.held_since) / timedelta(microseconds=1)
    )
    if delta_us > 0:
        held_since_order = "second_later"
    elif delta_us < 0:
        held_since_order = "first_later"
    else:
        held_since_order = "tie"
    model_field_names = set(type(first).model_fields)
    causal_fields = model_field_names & {
        "from_holding", "seq", "sequence", "version", "holding_seq", "generation"
    }
    return {
        "task_id_equal": first.task_id == second.task_id,
        "notice_id_equal": first.notice_id == second.notice_id,
        "card_id_equal": first.card_id == second.card_id,
        "holding_id_differs": first.holding_id != second.holding_id,
        "holding_id_versions": (u1.version, u2.version),
        "held_by_pair": (first.held_by, second.held_by),
        "ack_due_equal": first.ack_due == second.ack_due,
        "held_since_delta_us": delta_us,
        "held_since_order": held_since_order,
        "has_causal_or_sequence_field": bool(causal_fields),
    }


# ── Offline contract & fictional-register checks ───────────────────────────
class OfflineTwoReadsContractCheck(unittest.TestCase):
    """Fast zero-DB checks pinning the 7-field `DispatchFollowUp` contract,
    15-field `Escalation` contract, and fictional-register compliance."""

    def test_console_models_pin_exact_fields_and_omit_causal_order_fields(self):
        self.assertEqual(set(DispatchFollowUp.model_fields), FOLLOW_UP_KEYS)
        self.assertEqual(set(Escalation.model_fields), ESCALATION_KEYS)
        self.assertEqual(
            set(OpenDispatch.model_fields),
            {"pages", "assignments", "follow_ups"},
        )
        self.assertEqual(set(OpenEscalations.model_fields), {"escalations"})
        for absent in ("from_holding", "seq", "sequence", "version", "etag"):
            self.assertNotIn(absent, DispatchFollowUp.model_fields)
            self.assertNotIn(absent, Escalation.model_fields)
        self.assertNotIn("card_id", Escalation.model_fields)
        with self.assertRaises(ValidationError):
            DispatchFollowUp(
                task_id="00000000-0000-4000-8000-000000000010",
                notice_id="00000000-0000-4000-8000-000000000011",
                card_id="00000000-0000-4000-8000-000000000012",
                holding_id="00000000-0000-4000-8000-000000000013",
                held_by="cmp-o1-assign-a",
                held_since=NOW,
                ack_due=NOW + timedelta(minutes=15),
                from_holding="00000000-0000-4000-8000-000000000014",
            )

    def test_all_scenario_phones_are_dialable_fictional_and_emails_are_example_edu(
            self):
        seen_phones: set[str] = set()
        seen_emails: set[str] = set()
        for name, fx in SCENARIO_FIXTURES.items():
            with self.subTest(scenario=name):
                self.assertTrue(fx["email"].endswith("@example.edu"))
                self.assertNotIn(fx["email"], seen_emails)
                seen_emails.add(fx["email"])
                for key in ("phone", "pager", "backup_pager"):
                    phone = fx[key]
                    self.assertTrue(
                        is_dialable_fictional_number(phone),
                        f"{name}.{key}={phone!r}",
                    )
                    self.assertNotIn(phone, seen_phones)
                    seen_phones.add(phone)

    def test_private_offline_comparator_all_three_branches_and_bounded_reread_limit(
            self):
        task_id = str(uuid.uuid4())
        h1, h2, h3 = str(uuid.uuid4()), str(uuid.uuid4()), str(uuid.uuid4())
        snap_h1 = {"task_id": task_id, "holding_id": h1, "held_by": "cmp-seat-a"}
        snap_h2 = {"task_id": task_id, "holding_id": h2, "held_by": "cmp-seat-b"}
        snap_h3 = {"task_id": task_id, "holding_id": h3, "held_by": "cmp-seat-c"}

        # Branch 1: matching holding_id + task_id -> accepted with 0 rereads.
        calls_agree = 0

        def never_called():
            nonlocal calls_agree
            calls_agree += 1
            return snap_h2, snap_h2

        out_agree = compare_two_reads(
            snap_h1, snap_h1, snap_h1, reread=never_called)
        self.assertEqual(calls_agree, 0)
        self.assertEqual(out_agree.rereads, 0)
        self.assertFalse(out_agree.stale)
        self.assertTrue(out_agree.ownership_claimed)
        self.assertTrue(out_agree.converged)
        self.assertEqual(out_agree.visible_holding_id, h1)

        # Branch 2: disagree -> keep last_agreed explicitly old -> 1 reread agrees.
        calls_conv = 0

        def reread_converges():
            nonlocal calls_conv
            calls_conv += 1
            return snap_h2, snap_h2

        out_conv = compare_two_reads(
            snap_h1, snap_h1, snap_h2, reread=reread_converges)
        self.assertEqual(calls_conv, 1)
        self.assertEqual(out_conv.rereads, 1)
        self.assertEqual(out_conv.initial_visible_holding_id, h1)
        self.assertTrue(out_conv.initial_stale)
        self.assertFalse(out_conv.initial_ownership_claimed)
        self.assertTrue(out_conv.converged)
        self.assertFalse(out_conv.stale)
        self.assertTrue(out_conv.ownership_claimed)
        self.assertEqual(out_conv.visible_holding_id, h2)

        # Branch 3: disagree -> 1 reread still disagrees -> never retries a 2nd time.
        calls_persist = 0

        def reread_still_disagrees():
            nonlocal calls_persist
            calls_persist += 1
            return snap_h2, snap_h3

        out_persist = compare_two_reads(
            snap_h1, snap_h1, snap_h2, reread=reread_still_disagrees)
        self.assertEqual(calls_persist, 1)
        self.assertEqual(out_persist.rereads, 1)
        self.assertFalse(out_persist.converged)
        self.assertTrue(out_persist.stale)
        self.assertFalse(out_persist.ownership_claimed)
        self.assertEqual(out_persist.visible_holding_id, h1)


# ── Live PG18 (`spine_app` + FORCE RLS) + loopback `uvicorn` witnesses ─────
class LiveTwoReadsRaceComparison(unittest.TestCase):
    """Focused live PG18 + loopback HTTP comparison across all 4 UX scenarios:
      - Test 1: Order 1 (`GET /dispatch` -> shift change -> `GET /escalations`)
      - Test 2: Order 2 (`GET /escalations` -> shift change -> `GET /dispatch`)
      - Test 3: 7-field ordering audit (real delta + 0152 schema/trigger +
                pure offline tie & backward-step counterexamples)
      - Test 4A/4B/4C: Stale-while-agreeing counterexamples & persistent
                reread disagreement during a second shift change (`h2 -> h3`).
    """

    @classmethod
    def tearDownClass(cls):
        db_util.stop_db()
        db_util.remove_container()

    def setUp(self):
        db_util.start_db()
        self.artifacts = pathlib.Path(
            tempfile.mkdtemp(prefix="cmp-two-reads-"))
        self.addCleanup(shutil.rmtree, self.artifacts, True)

        self.conn = psycopg.connect(
            db_util.DSN, autocommit=True, application_name="cmp-owner")
        self.addCleanup(self.conn.close)

        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
            cur.execute(
                "SELECT release_id, ontology_release FROM graph.releases "
                "WHERE tenant_id = %s "
                "ORDER BY ratified_at DESC, release_id DESC LIMIT 1",
                (T,),
            )
            self.release, self.ontology = cur.fetchone()
            cur.execute(
                "UPDATE spine.tenants SET timezone = %s WHERE tenant_id = %s",
                (CAMPUS_TZ, T),
            )
            cur.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")
            cur.execute(
                f"CREATE ROLE {APP_LOGIN} LOGIN PASSWORD '{APP_PASSWORD}' "
                "NOSUPERUSER NOBYPASSRLS"
            )
            cur.execute(f"GRANT spine_app TO {APP_LOGIN}")
            cur.execute(f"ALTER ROLE {APP_LOGIN} SET role = 'spine_app'")
        self.addCleanup(self._drop_login)

        self.app_dsn = db_util.DSN.replace(
            "postgres:test@", f"{APP_LOGIN}:{APP_PASSWORD}@")
        self.app_conn = self._open_spine_app("cmp-worker")

        # Verify FORCE RLS is enabled on all relevant tables.
        rls_rows = {
            relname: (relrowsecurity, relforcerowsecurity)
            for relname, relrowsecurity, relforcerowsecurity in self._app_q(
                "SELECT c.relname, c.relrowsecurity, c.relforcerowsecurity "
                "FROM pg_catalog.pg_class c "
                "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
                "WHERE n.nspname = 'spine' AND c.relname = ANY(%s)",
                (list(RLS_TABLES),),
            )
        }
        self.assertEqual(set(rls_rows), set(RLS_TABLES))
        for table, flags in rls_rows.items():
            self.assertEqual(flags, (True, True), f"FORCE RLS missing on {table}")

        # Start real loopback `uvicorn` connected via `APP_LOGIN` -> `spine_app`.
        self._start_uvicorn()
        self.dispatcher_client = self._login_client(DISPATCHER)
        self.approver_client = self._login_client(APPROVER)

    def _drop_login(self):
        with psycopg.connect(db_util.DSN, autocommit=True) as admin:
            admin.execute(
                "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                "WHERE usename = %s",
                (APP_LOGIN,),
            )
            admin.execute(f"ALTER ROLE {APP_LOGIN} RESET ALL")
            admin.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")

    def _open_spine_app(self, app_name: str):
        conn = psycopg.connect(
            self.app_dsn, autocommit=True, application_name=app_name)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
            cur.execute(
                "SELECT current_user, rolsuper, rolbypassrls "
                "FROM pg_catalog.pg_roles WHERE rolname = current_user"
            )
            who, is_super, bypass_rls = cur.fetchone()
        self.assertEqual((who, is_super, bypass_rls), ("spine_app", False, False))
        return conn

    def _start_uvicorn(self):
        listener = socket.socket()
        listener.bind(("127.0.0.1", 0))
        listener.listen(128)
        self.api_port = listener.getsockname()[1]
        out = (self.artifacts / "uvicorn.stdout").open("wb")
        err = (self.artifacts / "uvicorn.stderr").open("wb")
        env = {
            "PATH": os.environ["PATH"],
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONUNBUFFERED": "1",
            "SPINE_DATABASE_URL": self.app_dsn,
            "SPINE_TENANT_ID": T,
            "SPINE_SESSION_SECRET": "cmp-two-reads-loopback-secret",
        }
        try:
            self.api_proc = subprocess.Popen(
                [
                    sys.executable, "-m", "uvicorn",
                    "packages.spine.api.app:app",
                    "--fd", str(listener.fileno()),
                    "--no-access-log",
                ],
                cwd=REPO,
                env=env,
                stdin=subprocess.DEVNULL,
                stdout=out,
                stderr=err,
                pass_fds=(listener.fileno(),),
            )
        finally:
            out.close()
            err.close()
            listener.close()
        self.addCleanup(self._stop_uvicorn)

        probe = httpx.Client(
            base_url=f"http://127.0.0.1:{self.api_port}",
            timeout=10,
            trust_env=False,
        )
        self.addCleanup(probe.close)
        deadline = time.monotonic() + 30
        while True:
            if self.api_proc.poll() is not None:
                raise AssertionError(
                    "uvicorn exited early:\n" + self._uvicorn_logs())
            try:
                r = probe.get("/healthz")
                if r.status_code == 200 and r.json() == {"status": "up"}:
                    return
            except (httpx.TransportError, ValueError):
                pass
            if time.monotonic() > deadline:
                raise AssertionError(
                    "uvicorn never answered /healthz:\n" + self._uvicorn_logs())
            time.sleep(0.05)

    def _stop_uvicorn(self):
        if self.api_proc.poll() is None:
            self.api_proc.terminate()
            try:
                self.api_proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.api_proc.kill()
                self.api_proc.wait(timeout=10)

    def _uvicorn_logs(self) -> str:
        parts = []
        for suffix in ("stdout", "stderr"):
            p = self.artifacts / f"uvicorn.{suffix}"
            if p.exists():
                parts.append(p.read_text(errors="replace"))
        return "\n".join(parts)

    def _login_client(self, handle: str) -> httpx.Client:
        client = httpx.Client(
            base_url=f"http://127.0.0.1:{self.api_port}",
            timeout=15,
            trust_env=False,
        )
        self.addCleanup(client.close)
        r = client.post(
            "/api/console/session/login",
            json={"handle": handle, "password": PASSWORD},
        )
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["handle"], handle)
        return client

    def _owner_q(self, sql: str, args=()):
        with self.conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchall() if cur.description else None

    def _app_q(self, sql: str, args=()):
        with self.app_conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchall() if cur.description else None

    def _db_now(self) -> datetime:
        return self._app_q("SELECT now()")[0][0]

    def _seat(self, handle: str, display_name: str) -> None:
        self._owner_q(
            "INSERT INTO spine.operators (tenant_id, handle, display_name, "
            "password_hash) VALUES (%s, %s, %s, crypt(%s, gen_salt('bf')))",
            (T, handle, display_name, PASSWORD),
        )

    def _leave(self, handle: str) -> None:
        self._owner_q(
            "UPDATE spine.operators SET active = false "
            "WHERE tenant_id = %s AND handle = %s",
            (T, handle),
        )

    def _start_wire(self, *, on_sms=None) -> tuple[
        _ClosedLoopbackWireServer, _LoopbackSmsWire, _LoopbackEmailWire
    ]:
        srv = _ClosedLoopbackWireServer(on_sms=on_sms)
        self.addCleanup(srv.stop)
        return srv, _LoopbackSmsWire(srv.port), _LoopbackEmailWire(srv.port)

    def _beat(self, sms_wire: _LoopbackSmsWire,
              email_wire: _LoopbackEmailWire) -> dict:
        out = worker.beat(
            self.app_conn,
            tenant_id=T,
            adapter=sms_wire,
            email_adapter=email_wire,
            window_at=_daytime,
            now=NOW,
            send_clock=self._db_now(),
        )
        for organ in ("lifecycle", "last_inch", "page", "page_delivery"):
            self.assertNotIn(organ, out["errors"], out["errors"])
        return out

    def _capture_headers(self, resp: httpx.Response) -> dict[str, str | None]:
        return {name: resp.headers.get(name) for name in CAPTURED_HEADERS}

    def _read_dispatch_as_dispatcher(self) -> tuple[dict, dict, dict[str, str | None]]:
        """Issue signed-in `GET /api/console/dispatch` as `DISPATCHER`."""
        r = self.dispatcher_client.get("/api/console/dispatch")
        self.assertEqual(r.status_code, 200, r.text)
        body = r.json()
        parsed = OpenDispatch.model_validate(body)
        self.assertEqual(len(parsed.pages), 0, body["pages"])
        self.assertEqual(len(parsed.follow_ups), 1, body["follow_ups"])
        fu = body["follow_ups"][0]
        self.assertEqual(set(fu), FOLLOW_UP_KEYS)
        return body, fu, self._capture_headers(r)

    def _read_escalations_as_dispatcher(self) -> tuple[dict, dict, dict[str, str | None]]:
        """Issue signed-in `GET /api/console/escalations` as `DISPATCHER`."""
        r = self.dispatcher_client.get("/api/console/escalations")
        self.assertEqual(r.status_code, 200, r.text)
        body = r.json()
        parsed = OpenEscalations.model_validate(body)
        self.assertEqual(len(parsed.escalations), 1, body["escalations"])
        esc = body["escalations"][0]
        self.assertEqual(set(esc), ESCALATION_KEYS)
        return body, esc, self._capture_headers(r)

    def _live_db_holding(self, task_id: str) -> dict:
        rows = self._app_q(
            "SELECT holding_id::text, holder_ref, basis, assigned_at, "
            "ack_deadline, acked_at, acked_by, ended_at, ended_reason, "
            "from_holding::text "
            "FROM spine.last_inch_holders "
            "WHERE tenant_id = %s AND task_id = %s AND ended_at IS NULL",
            (T, task_id),
        )
        self.assertEqual(len(rows), 1, rows)
        cols = (
            "holding_id", "holder_ref", "basis", "assigned_at",
            "ack_deadline", "acked_at", "acked_by", "ended_at",
            "ended_reason", "from_holding",
        )
        return dict(zip(cols, rows[0]))

    def _all_db_holdings(self, task_id: str) -> list[dict]:
        rows = self._app_q(
            "SELECT holding_id::text, holder_ref, basis, assigned_at, "
            "ack_deadline, acked_at, acked_by, ended_at, ended_reason, "
            "from_holding::text "
            "FROM spine.last_inch_holders "
            "WHERE tenant_id = %s AND task_id = %s "
            "ORDER BY assigned_at, ended_at NULLS LAST",
            (T, task_id),
        )
        cols = (
            "holding_id", "holder_ref", "basis", "assigned_at",
            "ack_deadline", "acked_at", "acked_by", "ended_at",
            "ended_reason", "from_holding",
        )
        return [dict(zip(cols, row)) for row in rows]

    def _delivery_snapshot(self, notice_id: str) -> list[tuple]:
        return self._app_q(
            "SELECT delivery_id::text, channel, state, coalesce(detail, ''), "
            "coalesce(receipt_ref, ''), accepted_at, updated_at "
            "FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id = %s "
            "ORDER BY channel, delivery_id",
            (T, notice_id),
        )

    def _assert_negative_boundaries(
        self, *, card_id: str, notice_id: str, baseline_deliveries: list[tuple]
    ) -> None:
        tasks = self._app_q(
            "SELECT task_id::text, reason, high_need, resolved_at "
            "FROM spine.restore_reach_tasks WHERE tenant_id = %s",
            (T,),
        )
        self.assertEqual(len(tasks), 1, tasks)
        _, reason, high_need, resolved_at = tasks[0]
        self.assertEqual(reason, REASON)
        self.assertIs(high_need, False)
        self.assertIsNone(resolved_at)

        [(acked_count,)] = self._app_q(
            "SELECT count(*) FROM spine.last_inch_holders "
            "WHERE tenant_id = %s AND (acked_at IS NOT NULL OR acked_by IS NOT NULL)",
            (T,),
        )
        self.assertEqual(acked_count, 0)

        [(page_count,)] = self._app_q(
            "SELECT count(*) FROM spine.pages WHERE tenant_id = %s",
            (T,),
        )
        self.assertEqual(page_count, 0)

        [(ai_runs_count,)] = self._app_q(
            "SELECT count(*) FROM spine.ai_runs WHERE tenant_id = %s",
            (T,),
        )
        self.assertEqual(ai_runs_count, 0)

        self.assertEqual(
            self._delivery_snapshot(notice_id), baseline_deliveries)

        r_notices = self.dispatcher_client.get(
            f"/api/console/cards/{card_id}/notices")
        self.assertEqual(r_notices.status_code, 200, r_notices.text)
        [shown] = [
            n for n in r_notices.json()["notices"]
            if n["notice_id"] == notice_id
        ]
        self.assertEqual(shown["state"], "dispatch_expired")
        self.assertGreater(len(shown["deliveries"]), 0)
        for rung in shown["deliveries"]:
            self.assertIs(rung["claims_read"], False, rung)
            self.assertNotEqual(rung["honesty"], "confirmed", rung)

    def _assert_headers_shape(self, headers: dict[str, str | None]) -> None:
        self.assertIsNone(headers["etag"], headers)
        self.assertIsNone(headers["last-modified"], headers)
        self.assertIsNone(headers["cache-control"], headers)
        self.assertIsNotNone(headers["date"], headers)
        self.assertGreater(len(headers["date"]), 0)

    def _seed_single_ordinary_follow_up(self, scenario_key: str) -> dict:
        fx = SCENARIO_FIXTURES[scenario_key]
        for key, label in (
            ("oncall", "On-Call"),
            ("backup", "Backup"),
            ("assignee_a", "Assignee A"),
            ("assignee_b", "Assignee B"),
        ):
            self._seat(fx[key], f"{fx['hall_label']} {label}")
        if "assignee_c" in fx:
            self._seat(fx["assignee_c"], f"{fx['hall_label']} Assignee C")

        r_roster = self.approver_client.put(
            "/api/console/oncall/roster",
            json={
                "primary_ref": fx["oncall"],
                "primary_endpoint": fx["pager"],
                "backup_ref": fx["backup"],
                "backup_endpoint": fx["backup_pager"],
            },
        )
        self.assertEqual(r_roster.status_code, 200, r_roster.text)

        self._owner_q(
            "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
            "ontology_release, node_id, node_type, label, epistemic_class, "
            "provenance) VALUES (%s, %s, %s, %s, 'space', %s, 'asserted_fact', "
            "'{\"source_document\":\"plan.pdf\"}')",
            (T, self.release, self.ontology, fx["hall"], fx["hall_label"]),
        )
        # Ordinary resident (spine.memberships, NOT declared_dependencies -> high_need=false).
        self._owner_q(
            "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, "
            "relation, valid_from, source, as_of, mirrored_at) "
            "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
            (T, fx["resident"], fx["hall"], NOW - timedelta(days=30),
             NOW - timedelta(hours=1), NOW),
        )
        for channel, endpoint in (("sms", fx["phone"]), ("email", fx["email"])):
            self._owner_q(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at, opted_out) "
                "VALUES (%s, %s, %s, %s, 'sis.contacts', %s, %s, false)",
                (T, fx["resident"], channel, endpoint,
                 NOW - timedelta(hours=1), NOW),
            )

        [(card_id,)] = self._owner_q(
            "INSERT INTO spine.cards (tenant_id, base, resolve, protect) "
            "VALUES (%s, 'triaged', 'none', 'none') RETURNING card_id::text",
            (T,),
        )
        r_assign = self.dispatcher_client.post(
            f"/api/console/cards/{card_id}/assign",
            json={"assignee_ref": fx["assignee_a"], "ack_minutes": 30},
        )
        self.assertEqual(r_assign.status_code, 200, r_assign.text)
        assignment_id = r_assign.json()["assignment_id"]

        drafted = assess_and_draft(
            self.conn,
            tenant_id=T,
            card_id=card_id,
            entities=[fx["hall"]],
            owner_ref=DUTY,
            now=NOW,
            urgency="urgent",
        )
        notice_id = str(drafted["notice_id"])
        r_card_notices = self.approver_client.get(
            f"/api/console/cards/{card_id}/notices")
        self.assertEqual(r_card_notices.status_code, 200, r_card_notices.text)
        digest = next(
            n["rendering_hash"]
            for n in r_card_notices.json()["notices"]
            if n["notice_id"] == notice_id
        )
        r_approve = self.approver_client.post(
            f"/api/console/notices/{notice_id}/approve",
            json={
                "reason": f"outage affects {fx['hall_label']}",
                "rendering_hash": digest,
            },
        )
        self.assertEqual(r_approve.status_code, 200, r_approve.text)

        ender_conn = self._open_spine_app(f"cmp-ender-{scenario_key}")

        def expire_mid_flight():
            self._owner_q(
                "UPDATE spine.notices SET expiry = clock_timestamp() "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T, notice_id),
            )
            ended = worker._expire(ender_conn, tenant_id=T)
            self.assertEqual(ended.get("dispatch_expired"), 1, ended)

        wire_srv, sms_wire, email_wire = self._start_wire(
            on_sms={fx["phone"]: expire_mid_flight})
        self._beat(sms_wire, email_wire)

        self.assertEqual(len(wire_srv.sms_requests), 1, wire_srv.sms_requests)
        self.assertEqual(
            wire_srv.sms_requests[0]["endpoint"], fx["phone"])
        self.assertEqual(
            len(wire_srv.email_requests), 1, wire_srv.email_requests)
        self.assertEqual(
            wire_srv.email_requests[0]["endpoint"], fx["email"])

        tasks = self._app_q(
            "SELECT task_id::text, reason, high_need, resolved_at "
            "FROM spine.restore_reach_tasks WHERE tenant_id = %s",
            (T,),
        )
        self.assertEqual(len(tasks), 1, tasks)
        task_id, reason, high_need, resolved_at = tasks[0]
        self.assertEqual((reason, high_need, resolved_at), (REASON, False, None))

        baseline_deliveries = self._delivery_snapshot(notice_id)
        self._assert_negative_boundaries(
            card_id=card_id,
            notice_id=notice_id,
            baseline_deliveries=baseline_deliveries,
        )
        return {
            "fx": fx,
            "card_id": card_id,
            "notice_id": notice_id,
            "assignment_id": assignment_id,
            "task_id": task_id,
            "baseline_deliveries": baseline_deliveries,
            "wire_srv": wire_srv,
            "sms_wire": sms_wire,
            "email_wire": email_wire,
        }

    def _shift_change(
        self,
        *,
        assignment_id: str,
        old_assignee: str,
        new_assignee: str,
        reason: str,
        sms_wire: _LoopbackSmsWire,
        email_wire: _LoopbackEmailWire,
    ) -> str:
        r_reassign = self.dispatcher_client.post(
            f"/api/console/assignments/{assignment_id}/reassign",
            json={
                "assignee_ref": new_assignee,
                "ack_minutes": 30,
                "reason": reason,
            },
        )
        self.assertEqual(r_reassign.status_code, 200, r_reassign.text)
        new_assignment_id = r_reassign.json()["assignment_id"]
        self._leave(old_assignee)
        self._beat(sms_wire, email_wire)
        return new_assignment_id

    # ── Test 1: Order 1 (GET /dispatch -> shift change -> GET /escalations) ──
    def test_1_order_1_dispatch_then_shift_change_then_escalations_converges_on_single_reread(
            self):
        ctx = self._seed_single_ordinary_follow_up("order1")
        fx = ctx["fx"]
        task_id = ctx["task_id"]

        # Establish `last_agreed` at h1 (ASSIGNEE_A).
        db_h1 = self._live_db_holding(task_id)
        self.assertEqual((db_h1["holder_ref"], db_h1["basis"]),
                         (fx["assignee_a"], "card_assignee"))
        _, d0, d0_headers = self._read_dispatch_as_dispatcher()
        _, e0, e0_headers = self._read_escalations_as_dispatcher()
        self._assert_headers_shape(d0_headers)
        self._assert_headers_shape(e0_headers)
        self.assertEqual(d0["holding_id"], db_h1["holding_id"])
        self.assertEqual(e0["holding_id"], db_h1["holding_id"])
        init_outcome = compare_two_reads(None, d0, e0)
        self.assertTrue(init_outcome.initial_agreed)
        self.assertEqual(init_outcome.rereads, 0)
        self.assertFalse(init_outcome.stale)
        self.assertTrue(init_outcome.ownership_claimed)
        self.assertEqual(init_outcome.visible_holding_id, db_h1["holding_id"])

        # Step 1: Read d1 = GET /api/console/dispatch; verify DB truth at d1's own read.
        _, d1, d1_headers = self._read_dispatch_as_dispatcher()
        db_at_d1 = self._live_db_holding(task_id)
        self.assertEqual(d1["holding_id"], db_at_d1["holding_id"])
        self.assertEqual(d1["held_by"], fx["assignee_a"])
        self.assertEqual(_at(d1["held_since"]), db_at_d1["assigned_at"])
        self.assertEqual(_at(d1["ack_due"]), db_at_d1["ack_deadline"])
        self._assert_headers_shape(d1_headers)

        # Step 2: Legitimate shift change (reassign -> _leave(A) -> worker.beat).
        self._shift_change(
            assignment_id=ctx["assignment_id"],
            old_assignee=fx["assignee_a"],
            new_assignee=fx["assignee_b"],
            reason="first assignee went off shift in order 1",
            sms_wire=ctx["sms_wire"],
            email_wire=ctx["email_wire"],
        )
        # Zero additional SMS/email sends during shift-change beat.
        self.assertEqual(len(ctx["wire_srv"].sms_requests), 1)
        self.assertEqual(len(ctx["wire_srv"].email_requests), 1)

        h1_row, h2_row = self._all_db_holdings(task_id)
        self.assertEqual(h1_row["holding_id"], db_h1["holding_id"])
        self.assertEqual(h1_row["ended_reason"], "holder_left")
        self.assertIsNotNone(h1_row["ended_at"])
        self.assertEqual(h2_row["holder_ref"], fx["assignee_b"])
        self.assertEqual(h2_row["basis"], "card_assignee")
        self.assertEqual(h2_row["from_holding"], h1_row["holding_id"])
        self.assertIsNone(h2_row["ended_at"])
        self.assertLessEqual(h2_row["ack_deadline"], h1_row["ack_deadline"])
        self.assertEqual(h2_row["ack_deadline"], h1_row["ack_deadline"])

        # Step 3: Read e1 = GET /api/console/escalations; verify DB truth at e1's own read.
        _, e1, e1_headers = self._read_escalations_as_dispatcher()
        db_at_e1 = self._live_db_holding(task_id)
        self.assertEqual(e1["holding_id"], db_at_e1["holding_id"])
        self.assertEqual(e1["holding_id"], h2_row["holding_id"])
        self.assertEqual(e1["held_by"], fx["assignee_b"])
        self.assertEqual(e1["holder_basis"], "card_assignee")
        self.assertEqual(_at(e1["held_since"]), db_at_e1["assigned_at"])
        self.assertEqual(_at(e1["ack_due"]), db_at_e1["ack_deadline"])
        self._assert_headers_shape(e1_headers)

        # Exact 7-field comparison between d1 (h1) and e1 (h2).
        self.assertEqual(d1["task_id"], e1["task_id"])
        self.assertEqual(d1["notice_id"], e1["notice_id"])
        self.assertEqual(d1["card_id"], ctx["card_id"])
        self.assertNotIn("card_id", e1)
        self.assertNotEqual(d1["holding_id"], e1["holding_id"])
        self.assertEqual((d1["held_by"], e1["held_by"]),
                         (fx["assignee_a"], fx["assignee_b"]))
        self.assertGreater(_at(e1["held_since"]), _at(d1["held_since"]))
        self.assertEqual(_at(d1["ack_due"]), _at(e1["ack_due"]))

        delta_us = int(
            (_at(e1["held_since"]) - _at(d1["held_since"]))
            / timedelta(microseconds=1)
        )
        self.assertGreater(delta_us, 0)

        # Step 4: Private offline comparator keeps h1 explicitly old, withholds
        # fresh ownership claim, performs 1 bounded reread (d2, e2), converges on h2.
        reread_calls = 0

        def bounded_reread() -> tuple[dict, dict]:
            nonlocal reread_calls
            reread_calls += 1
            _, d2_item, d2_hdrs = self._read_dispatch_as_dispatcher()
            _, e2_item, e2_hdrs = self._read_escalations_as_dispatcher()
            self._assert_headers_shape(d2_hdrs)
            self._assert_headers_shape(e2_hdrs)
            return d2_item, e2_item

        outcome = compare_two_reads(d0, d1, e1, reread=bounded_reread)
        self.assertEqual(reread_calls, 1)
        self.assertFalse(outcome.initial_agreed)
        self.assertEqual(outcome.initial_visible_holding_id, h1_row["holding_id"])
        self.assertEqual(outcome.initial_visible_held_by, fx["assignee_a"])
        self.assertTrue(outcome.initial_stale)
        self.assertFalse(outcome.initial_ownership_claimed)
        self.assertEqual(outcome.rereads, 1)
        self.assertTrue(outcome.converged)
        self.assertFalse(outcome.stale)
        self.assertTrue(outcome.ownership_claimed)
        self.assertEqual(outcome.visible_holding_id, h2_row["holding_id"])
        self.assertEqual(outcome.visible_held_by, fx["assignee_b"])
        self.assertIsNotNone(outcome.reread_dispatch)
        self.assertIsNotNone(outcome.reread_escalation)
        self.assertEqual(
            (outcome.reread_dispatch["holding_id"],
             outcome.reread_escalation["holding_id"]),
            (h2_row["holding_id"], h2_row["holding_id"]),
        )
        self.assertEqual(
            (outcome.reread_dispatch["held_by"],
             outcome.reread_escalation["held_by"]),
            (fx["assignee_b"], fx["assignee_b"]),
        )

        print(
            f"[ORDER1] h1={h1_row['holding_id']} h2={h2_row['holding_id']} "
            f"delta_us={delta_us} ack_due_equal=True "
            f"d1_headers={d1_headers} e1_headers={e1_headers} "
            f"rereads={outcome.rereads} converged={outcome.converged}",
            flush=True,
        )
        self._assert_negative_boundaries(
            card_id=ctx["card_id"],
            notice_id=ctx["notice_id"],
            baseline_deliveries=ctx["baseline_deliveries"],
        )

    # ── Test 2: Order 2 (GET /escalations -> shift change -> GET /dispatch) ──
    def test_2_order_2_escalations_then_shift_change_then_dispatch_converges_on_single_reread(
            self):
        ctx = self._seed_single_ordinary_follow_up("order2")
        fx = ctx["fx"]
        task_id = ctx["task_id"]

        db_h1 = self._live_db_holding(task_id)
        _, e0, _ = self._read_escalations_as_dispatcher()
        _, d0, _ = self._read_dispatch_as_dispatcher()
        self.assertEqual(
            (e0["holding_id"], d0["holding_id"]),
            (db_h1["holding_id"], db_h1["holding_id"]),
        )

        # Reverse read order: e1 first (at h1), then shift change, then d1 (at h2).
        _, e1, e1_headers = self._read_escalations_as_dispatcher()
        db_at_e1 = self._live_db_holding(task_id)
        self.assertEqual(e1["holding_id"], db_at_e1["holding_id"])
        self.assertEqual(e1["held_by"], fx["assignee_a"])
        self._assert_headers_shape(e1_headers)

        self._shift_change(
            assignment_id=ctx["assignment_id"],
            old_assignee=fx["assignee_a"],
            new_assignee=fx["assignee_b"],
            reason="first assignee went off shift in order 2",
            sms_wire=ctx["sms_wire"],
            email_wire=ctx["email_wire"],
        )
        self.assertEqual(len(ctx["wire_srv"].sms_requests), 1)
        self.assertEqual(len(ctx["wire_srv"].email_requests), 1)
        h1_row, h2_row = self._all_db_holdings(task_id)
        self.assertEqual(h1_row["ended_reason"], "holder_left")
        self.assertEqual(h2_row["from_holding"], h1_row["holding_id"])
        self.assertEqual(h2_row["ack_deadline"], h1_row["ack_deadline"])

        _, d1, d1_headers = self._read_dispatch_as_dispatcher()
        db_at_d1 = self._live_db_holding(task_id)
        self.assertEqual(d1["holding_id"], db_at_d1["holding_id"])
        self.assertEqual(d1["holding_id"], h2_row["holding_id"])
        self.assertEqual(d1["held_by"], fx["assignee_b"])
        self._assert_headers_shape(d1_headers)

        # Reverse disagreement: d1 holds h2 while e1 holds h1.
        self.assertEqual(d1["task_id"], e1["task_id"])
        self.assertEqual(d1["notice_id"], e1["notice_id"])
        self.assertNotEqual(d1["holding_id"], e1["holding_id"])
        self.assertEqual((d1["held_by"], e1["held_by"]),
                         (fx["assignee_b"], fx["assignee_a"]))
        self.assertGreater(_at(d1["held_since"]), _at(e1["held_since"]))
        self.assertEqual(_at(d1["ack_due"]), _at(e1["ack_due"]))

        delta_us = int(
            (_at(d1["held_since"]) - _at(e1["held_since"]))
            / timedelta(microseconds=1)
        )
        self.assertGreater(delta_us, 0)

        reread_calls = 0

        def bounded_reread() -> tuple[dict, dict]:
            nonlocal reread_calls
            reread_calls += 1
            _, d2_item, d2_hdrs = self._read_dispatch_as_dispatcher()
            _, e2_item, e2_hdrs = self._read_escalations_as_dispatcher()
            self._assert_headers_shape(d2_hdrs)
            self._assert_headers_shape(e2_hdrs)
            return d2_item, e2_item

        outcome = compare_two_reads(d0, d1, e1, reread=bounded_reread)
        self.assertEqual(reread_calls, 1)
        self.assertFalse(outcome.initial_agreed)
        self.assertEqual(outcome.initial_visible_holding_id, h1_row["holding_id"])
        self.assertTrue(outcome.initial_stale)
        self.assertFalse(outcome.initial_ownership_claimed)
        self.assertEqual(outcome.rereads, 1)
        self.assertTrue(outcome.converged)
        self.assertFalse(outcome.stale)
        self.assertTrue(outcome.ownership_claimed)
        self.assertEqual(outcome.visible_holding_id, h2_row["holding_id"])
        self.assertEqual(outcome.visible_held_by, fx["assignee_b"])

        print(
            f"[ORDER2] h1={h1_row['holding_id']} h2={h2_row['holding_id']} "
            f"delta_us={delta_us} ack_due_equal=True "
            f"e1_headers={e1_headers} d1_headers={d1_headers} "
            f"rereads={outcome.rereads} converged={outcome.converged}",
            flush=True,
        )
        self._assert_negative_boundaries(
            card_id=ctx["card_id"],
            notice_id=ctx["notice_id"],
            baseline_deliveries=ctx["baseline_deliveries"],
        )

    # ── Test 3: 7-field orderability audit + 0152 schema/trigger + counterexamples ──
    def test_3_seven_field_ordering_audit_and_clock_counterexamples(self):
        ctx = self._seed_single_ordinary_follow_up("fields")
        fx = ctx["fx"]
        task_id = ctx["task_id"]

        _, d_h1_raw, d_h1_hdrs = self._read_dispatch_as_dispatcher()
        self._assert_headers_shape(d_h1_hdrs)
        d_h1 = DispatchFollowUp.model_validate(d_h1_raw)

        self._shift_change(
            assignment_id=ctx["assignment_id"],
            old_assignee=fx["assignee_a"],
            new_assignee=fx["assignee_b"],
            reason="first assignee went off shift in seven-field audit",
            sms_wire=ctx["sms_wire"],
            email_wire=ctx["email_wire"],
        )
        self.assertEqual(len(ctx["wire_srv"].sms_requests), 1)
        self.assertEqual(len(ctx["wire_srv"].email_requests), 1)
        _, d_h2_raw, d_h2_hdrs = self._read_dispatch_as_dispatcher()
        self._assert_headers_shape(d_h2_hdrs)
        d_h2 = DispatchFollowUp.model_validate(d_h2_raw)

        # 1. Live 7-field audit on real h1 vs h2 DispatchFollowUp replies.
        live_audit = audit_seven_fields_orderability(d_h1, d_h2)
        self.assertTrue(live_audit["task_id_equal"])
        self.assertTrue(live_audit["notice_id_equal"])
        self.assertTrue(live_audit["card_id_equal"])
        self.assertTrue(live_audit["holding_id_differs"])
        self.assertEqual(live_audit["holding_id_versions"], (4, 4))
        self.assertEqual(
            live_audit["held_by_pair"], (fx["assignee_a"], fx["assignee_b"]))
        self.assertTrue(live_audit["ack_due_equal"])
        self.assertEqual(live_audit["held_since_order"], "second_later")
        self.assertGreater(live_audit["held_since_delta_us"], 0)
        self.assertFalse(live_audit["has_causal_or_sequence_field"])

        # 2. Live PG18 catalog inspection of migration 0152 schema & trigger:
        # prove `assigned_at` is plain `DEFAULT now()`, `holding_id` is
        # `DEFAULT gen_random_uuid()`, no monotonic `seq`/`version` column
        # exists, `from_holding` exists ONLY in the DB table (omitted from API),
        # and neither CHECKs nor trigger enforce `NEW.assigned_at > prev.assigned_at`.
        col_defaults = dict(self._app_q(
            "SELECT a.attname, pg_catalog.pg_get_expr(d.adbin, d.adrelid) "
            "FROM pg_catalog.pg_attribute a "
            "JOIN pg_catalog.pg_class c ON c.oid = a.attrelid "
            "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            "LEFT JOIN pg_catalog.pg_attrdef d "
            "  ON d.adrelid = a.attrelid AND d.adnum = a.attnum "
            "WHERE n.nspname = 'spine' AND c.relname = 'last_inch_holders' "
            "  AND a.attnum > 0 AND NOT a.attisdropped",
        ))
        self.assertEqual(col_defaults["assigned_at"], "now()")
        self.assertEqual(col_defaults["holding_id"], "gen_random_uuid()")
        self.assertIn("from_holding", col_defaults)
        for seq_col in ("seq", "sequence", "version", "holding_seq", "generation"):
            self.assertNotIn(seq_col, col_defaults)

        constraints = dict(self._app_q(
            "SELECT conname, pg_catalog.pg_get_constraintdef(oid) "
            "FROM pg_catalog.pg_constraint "
            "WHERE conrelid = 'spine.last_inch_holders'::regclass "
            "  AND contype = 'c'",
        ))
        assigned_at_checks = {
            name: defn for name, defn in constraints.items()
            if "assigned_at" in defn
        }
        self.assertEqual(
            set(assigned_at_checks), {"last_inch_deadline_within_window"})
        self.assertIn(
            "ack_deadline <=",
            assigned_at_checks["last_inch_deadline_within_window"],
        )

        [(trigger_src,)] = self._app_q(
            "SELECT pg_catalog.pg_get_functiondef(p.oid) "
            "FROM pg_catalog.pg_proc p "
            "JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace "
            "WHERE n.nspname = 'spine' "
            "  AND p.proname = 'a_last_inch_holding_is_kept'",
        )
        # INSERT branch returns NEW immediately with zero monotonicity check.
        self.assertIn("IF TG_OP = 'INSERT' THEN\n        RETURN NEW;", trigger_src)

        # Confirm the DB table DOES store the causal link `from_holding`,
        # which is absent from both DispatchFollowUp and Escalation.
        h1_row, h2_row = self._all_db_holdings(task_id)
        self.assertIsNone(h1_row["from_holding"])
        self.assertEqual(h2_row["from_holding"], h1_row["holding_id"])

        # 3. Pure offline 7-field counterexamples validated against the real
        # DispatchFollowUp schema (showing `held_since` has NO causal guarantee):
        # (a) DB clock tie (`h2.assigned_at == h1.assigned_at`): satisfies 0152's
        #     `ack_deadline <= assigned_at + window`; all non-excluded fields
        #     are identical except two unordered UUIDv4 holding_ids.
        t_open = datetime(2026, 9, 10, 16, 0, 0, tzinfo=timezone.utc)
        window = timedelta(minutes=15)
        ack_deadline = t_open + window
        tie_older = DispatchFollowUp(
            task_id=d_h1.task_id,
            notice_id=d_h1.notice_id,
            card_id=d_h1.card_id,
            holding_id=str(uuid.uuid4()),
            held_by=fx["assignee_a"],
            held_since=t_open,
            ack_due=ack_deadline,
        )
        tie_newer = DispatchFollowUp(
            task_id=d_h1.task_id,
            notice_id=d_h1.notice_id,
            card_id=d_h1.card_id,
            holding_id=str(uuid.uuid4()),
            held_by=fx["assignee_a"],  # also illustrates A -> B -> A return
            held_since=t_open,
            ack_due=ack_deadline,
        )
        self.assertLessEqual(tie_newer.ack_due, tie_newer.held_since + window)
        tie_audit = audit_seven_fields_orderability(tie_older, tie_newer)
        self.assertEqual(tie_audit["held_since_delta_us"], 0)
        self.assertEqual(tie_audit["held_since_order"], "tie")
        self.assertTrue(tie_audit["ack_due_equal"])
        self.assertEqual(tie_audit["holding_id_versions"], (4, 4))
        self.assertEqual(tie_older.held_by, tie_newer.held_by)

        # (b) Backward NTP clock step (`h2.assigned_at < h1.assigned_at`):
        #     task opened at t_open; h1 named at t_open + 10s; NTP steps DB clock
        #     back 5s so h2 (from_holding=h1) is stamped at t_open + 5s.
        #     Check 0152 constraint: ack_deadline (t_open+15m) <= (t_open+5s)+15m.
        step_older = DispatchFollowUp(
            task_id=d_h1.task_id,
            notice_id=d_h1.notice_id,
            card_id=d_h1.card_id,
            holding_id=str(uuid.uuid4()),
            held_by=fx["assignee_a"],
            held_since=t_open + timedelta(seconds=10),
            ack_due=ack_deadline,
        )
        step_newer = DispatchFollowUp(
            task_id=d_h1.task_id,
            notice_id=d_h1.notice_id,
            card_id=d_h1.card_id,
            holding_id=str(uuid.uuid4()),
            held_by=fx["assignee_b"],
            held_since=t_open + timedelta(seconds=5),
            ack_due=ack_deadline,
        )
        self.assertLessEqual(
            step_newer.ack_due, step_newer.held_since + window)
        step_audit = audit_seven_fields_orderability(step_older, step_newer)
        self.assertEqual(step_audit["held_since_delta_us"], -5_000_000)
        self.assertEqual(step_audit["held_since_order"], "first_later")
        # A naive `max(held_since)` heuristic picks the OLDER superseded holding!
        naive_pick = max((step_older, step_newer), key=lambda f: f.held_since)
        self.assertEqual(naive_pick.holding_id, step_older.holding_id)
        self.assertNotEqual(naive_pick.holding_id, step_newer.holding_id)

        print(
            f"[FIELDS] h1_held_since={d_h1.held_since.isoformat()} "
            f"h2_held_since={d_h2.held_since.isoformat()} "
            f"h1_ack_due={d_h1.ack_due.isoformat()} "
            f"h2_ack_due={d_h2.ack_due.isoformat()} "
            f"live_delta_us={live_audit['held_since_delta_us']} "
            f"ack_due_equal={live_audit['ack_due_equal']} "
            f"uuid_versions={live_audit['holding_id_versions']} "
            f"tie_delta_us={tie_audit['held_since_delta_us']} "
            f"backstep_delta_us={step_audit['held_since_delta_us']}",
            flush=True,
        )
        self._assert_negative_boundaries(
            card_id=ctx["card_id"],
            notice_id=ctx["notice_id"],
            baseline_deliveries=ctx["baseline_deliveries"],
        )

    # ── Test 4A: Stale-while-agreeing (shift change right after agreeing pair) ──
    def test_4a_stale_while_agreeing_shift_change_after_agreeing_pair(self):
        ctx = self._seed_single_ordinary_follow_up("stale_a")
        fx = ctx["fx"]
        task_id = ctx["task_id"]

        db_h1 = self._live_db_holding(task_id)
        _, d1, _ = self._read_dispatch_as_dispatcher()
        _, e1, _ = self._read_escalations_as_dispatcher()
        self.assertEqual(
            (d1["holding_id"], e1["holding_id"]),
            (db_h1["holding_id"], db_h1["holding_id"]),
        )

        # Immediately after the agreeing read pair, shift change moves DB to h2.
        self._shift_change(
            assignment_id=ctx["assignment_id"],
            old_assignee=fx["assignee_a"],
            new_assignee=fx["assignee_b"],
            reason="shift change committed right after agreeing read pair",
            sms_wire=ctx["sms_wire"],
            email_wire=ctx["email_wire"],
        )
        self.assertEqual(len(ctx["wire_srv"].sms_requests), 1)
        self.assertEqual(len(ctx["wire_srv"].email_requests), 1)
        db_h2 = self._live_db_holding(task_id)
        self.assertNotEqual(db_h2["holding_id"], db_h1["holding_id"])
        self.assertEqual(db_h2["holder_ref"], fx["assignee_b"])

        reread_calls = 0

        def should_not_reread():
            nonlocal reread_calls
            reread_calls += 1
            _, d2, _ = self._read_dispatch_as_dispatcher()
            _, e2, _ = self._read_escalations_as_dispatcher()
            return d2, e2

        # Disagree-only rule sees (h1, h1) -> accepts silently stale with rereads=0!
        outcome = compare_two_reads(d1, d1, e1, reread=should_not_reread)
        self.assertEqual(reread_calls, 0)
        self.assertEqual(outcome.rereads, 0)
        self.assertTrue(outcome.initial_agreed)
        self.assertFalse(outcome.stale)
        self.assertTrue(outcome.ownership_claimed)
        self.assertEqual(outcome.visible_holding_id, db_h1["holding_id"])
        self.assertEqual(outcome.visible_held_by, fx["assignee_a"])
        # Silently stale against live DB truth h2 (ASSIGNEE_B)!
        self.assertNotEqual(outcome.visible_holding_id, db_h2["holding_id"])
        self.assertNotEqual(outcome.visible_held_by, db_h2["holder_ref"])

        print(
            f"[STALE_4A] accepted={outcome.visible_holding_id} ({outcome.visible_held_by}) "
            f"live_db={db_h2['holding_id']} ({db_h2['holder_ref']}) "
            f"rereads={outcome.rereads} stale={outcome.stale} "
            f"ownership_claimed={outcome.ownership_claimed}",
            flush=True,
        )
        self._assert_negative_boundaries(
            card_id=ctx["card_id"],
            notice_id=ctx["notice_id"],
            baseline_deliveries=ctx["baseline_deliveries"],
        )

    # ── Test 4B: Stale-while-agreeing (pre-leave active-assignee reassignment) ──
    def test_4b_stale_while_agreeing_pre_leave_active_assignee_reassignment(self):
        ctx = self._seed_single_ordinary_follow_up("stale_b")
        fx = ctx["fx"]
        task_id = ctx["task_id"]

        db_h1 = self._live_db_holding(task_id)
        self.assertEqual(db_h1["holder_ref"], fx["assignee_a"])

        # Reassign card ASSIGNEE_A -> ASSIGNEE_B while ASSIGNEE_A stays active=true,
        # then run worker.beat. Because `owed.SEAT_HOLDS` is still true for
        # active ASSIGNEE_A (and `duty_moved` is unimplemented in this slice),
        # `last_inch_holders` stays on h1 (ASSIGNEE_A).
        r_reassign = self.dispatcher_client.post(
            f"/api/console/assignments/{ctx['assignment_id']}/reassign",
            json={
                "assignee_ref": fx["assignee_b"],
                "ack_minutes": 30,
                "reason": "card reassigned while prior assignee still active",
            },
        )
        self.assertEqual(r_reassign.status_code, 200, r_reassign.text)
        self._beat(ctx["sms_wire"], ctx["email_wire"])
        self.assertEqual(len(ctx["wire_srv"].sms_requests), 1)
        self.assertEqual(len(ctx["wire_srv"].email_requests), 1)

        [(a_active,)] = self._app_q(
            "SELECT active FROM spine.operators "
            "WHERE tenant_id = %s AND handle = %s",
            (T, fx["assignee_a"]),
        )
        self.assertIs(a_active, True)

        dispatch_body, d1, _ = self._read_dispatch_as_dispatcher()
        _, e1, _ = self._read_escalations_as_dispatcher()

        # On the VERY SAME `/dispatch` response, `assignments[0]` names ASSIGNEE_B
        # while `follow_ups[0]` and `/escalations[0]` agree identically on h1 (ASSIGNEE_A)!
        self.assertEqual(len(dispatch_body["assignments"]), 1)
        self.assertEqual(
            dispatch_body["assignments"][0]["assignee_ref"], fx["assignee_b"])
        self.assertEqual(
            dispatch_body["assignments"][0]["card_id"], ctx["card_id"])
        self.assertEqual(d1["card_id"], ctx["card_id"])
        self.assertEqual(d1["holding_id"], db_h1["holding_id"])
        self.assertEqual(e1["holding_id"], db_h1["holding_id"])
        self.assertEqual(d1["held_by"], fx["assignee_a"])
        self.assertEqual(e1["held_by"], fx["assignee_a"])
        self.assertEqual(e1["holder_basis"], "card_assignee")

        outcome = compare_two_reads(d1, d1, e1)
        self.assertEqual(outcome.rereads, 0)
        self.assertTrue(outcome.initial_agreed)
        self.assertFalse(outcome.stale)
        self.assertTrue(outcome.ownership_claimed)
        self.assertEqual(outcome.visible_holding_id, db_h1["holding_id"])
        self.assertEqual(outcome.visible_held_by, fx["assignee_a"])
        self.assertNotEqual(
            outcome.visible_held_by,
            dispatch_body["assignments"][0]["assignee_ref"],
        )

        print(
            f"[STALE_4B] follow_up_agreed={outcome.visible_holding_id} ({outcome.visible_held_by}) "
            f"dispatch_assignment={dispatch_body['assignments'][0]['assignee_ref']} "
            f"rereads={outcome.rereads} stale={outcome.stale}",
            flush=True,
        )
        self._assert_negative_boundaries(
            card_id=ctx["card_id"],
            notice_id=ctx["notice_id"],
            baseline_deliveries=ctx["baseline_deliveries"],
        )

    # ── Test 4C: Persistent disagreement (2nd shift change h2 -> h3 during reread) ──
    def test_4c_persistent_disagreement_second_shift_change_during_single_reread(
            self):
        ctx = self._seed_single_ordinary_follow_up("stale_c")
        fx = ctx["fx"]
        task_id = ctx["task_id"]

        # Establish `last_agreed` at h1 (ASSIGNEE_A).
        db_h1 = self._live_db_holding(task_id)
        _, d0, _ = self._read_dispatch_as_dispatcher()
        _, e0, _ = self._read_escalations_as_dispatcher()
        self.assertEqual(
            (d0["holding_id"], e0["holding_id"]),
            (db_h1["holding_id"], db_h1["holding_id"]),
        )

        # Trigger Order 1: d1=h1 -> shift change h1->h2 -> e1=h2.
        _, d1, _ = self._read_dispatch_as_dispatcher()
        assignment_b = self._shift_change(
            assignment_id=ctx["assignment_id"],
            old_assignee=fx["assignee_a"],
            new_assignee=fx["assignee_b"],
            reason="first shift change A to B",
            sms_wire=ctx["sms_wire"],
            email_wire=ctx["email_wire"],
        )
        db_h2 = self._live_db_holding(task_id)
        _, e1, _ = self._read_escalations_as_dispatcher()
        self.assertEqual(d1["holding_id"], db_h1["holding_id"])
        self.assertEqual(e1["holding_id"], db_h2["holding_id"])

        # During the single bounded reread: d2 reads h2, then a 2nd legitimate
        # shift change (ASSIGNEE_B -> ASSIGNEE_C + _leave(B) + beat) moves DB
        # to h3 before e2 reads h3.
        reread_calls = 0

        def racing_single_reread() -> tuple[dict, dict]:
            nonlocal reread_calls
            reread_calls += 1
            _, d2_item, _ = self._read_dispatch_as_dispatcher()
            self._shift_change(
                assignment_id=assignment_b,
                old_assignee=fx["assignee_b"],
                new_assignee=fx["assignee_c"],
                reason="second shift change B to C during reread",
                sms_wire=ctx["sms_wire"],
                email_wire=ctx["email_wire"],
            )
            _, e2_item, _ = self._read_escalations_as_dispatcher()
            return d2_item, e2_item

        outcome = compare_two_reads(d0, d1, e1, reread=racing_single_reread)
        db_h3 = self._live_db_holding(task_id)
        h1_row, h2_row, h3_row = self._all_db_holdings(task_id)
        self.assertEqual(h1_row["ended_reason"], "holder_left")
        self.assertEqual(h2_row["from_holding"], h1_row["holding_id"])
        self.assertEqual(h2_row["ended_reason"], "holder_left")
        self.assertEqual(h3_row["from_holding"], h2_row["holding_id"])
        self.assertEqual(h3_row["holder_ref"], fx["assignee_c"])
        self.assertEqual(h3_row["ack_deadline"], h1_row["ack_deadline"])

        # Comparator executes strictly 1 reread, sees h2 != h3, stays converged=False,
        # stale=True, ownership_claimed=False, keeping last_agreed=h1 visible.
        self.assertEqual(reread_calls, 1)
        self.assertEqual(outcome.rereads, 1)
        self.assertFalse(outcome.initial_agreed)
        self.assertFalse(outcome.converged)
        self.assertTrue(outcome.stale)
        self.assertFalse(outcome.ownership_claimed)
        self.assertEqual(outcome.visible_holding_id, db_h1["holding_id"])
        self.assertEqual(outcome.visible_held_by, fx["assignee_a"])
        self.assertIsNotNone(outcome.reread_dispatch)
        self.assertIsNotNone(outcome.reread_escalation)
        self.assertEqual(len(ctx["wire_srv"].sms_requests), 1)
        self.assertEqual(len(ctx["wire_srv"].email_requests), 1)
        self.assertEqual(
            outcome.reread_dispatch["holding_id"], db_h2["holding_id"])
        self.assertEqual(
            outcome.reread_escalation["holding_id"], db_h3["holding_id"])
        self.assertNotEqual(
            outcome.reread_dispatch["holding_id"],
            outcome.reread_escalation["holding_id"],
        )

        print(
            f"[STALE_4C] h1={db_h1['holding_id']} h2={db_h2['holding_id']} "
            f"h3={db_h3['holding_id']} visible={outcome.visible_holding_id} "
            f"rereads={outcome.rereads} converged={outcome.converged} "
            f"stale={outcome.stale} ownership_claimed={outcome.ownership_claimed}",
            flush=True,
        )
        self._assert_negative_boundaries(
            card_id=ctx["card_id"],
            notice_id=ctx["notice_id"],
            baseline_deliveries=ctx["baseline_deliveries"],
        )


if __name__ == "__main__":
    unittest.main()
