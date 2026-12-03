"""Overdue emergency_handoff pages escalate to the backup seat on call, and
one refused row in the stale-page arm never holds up the pages behind it
(issue #1550).

Every witness drives the product through its public doors (`worker.beat` with
`test_page_delivery.FakeWire` and a `window_at` seam, `PUT
/api/console/oncall/roster`, the real report and `/ask` doors, `POST
/api/console/pages/{id}/acknowledge`, `GET /api/console/pages/manual-required`,
and `GET /api/console/cards/{card}/export` verified by the published standalone
verifier). Every deadline passes on the database's clock by setting the global
`oncall_page_ack` policy row to 1 minute as a fixture (restored by cleanup) and
polling `clock_timestamp()`. No wall clock and no sleep holding state:
concurrency and contention are held open by real PostgreSQL row locks witnessed
in `pg_stat_activity`.

Fictional data only: dialable NANP fiction endpoints, `@example.edu`
addresses, fictional seat handles and synthetic campuses.
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
import json
import os
import pathlib
import re
import shutil
import string
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import page_delivery, worker  # noqa: E402
from packages.spine.intake import damper  # noqa: E402
from packages.spine.record_requests import page_subject  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
# Import modules only, never TestCase classes, so discover collects each once.
from packages.spine.tests import local_tsa  # noqa: E402
from packages.spine.tests import test_living_loop as loop  # noqa: E402
from packages.spine.tests import test_page_delivery as pd  # noqa: E402
from packages.spine.understand.health_store import (  # noqa: E402
    DbProviderHealth)

PW = loop.PW
SEAT = loop.SEAT
NOW = loop.NOW
AFTER_HOURS = lambda _now: "after_hours"  # noqa: E731
BUSINESS_HOURS = lambda _now: "business_hours"  # noqa: E731
VERIFIER = str(pathlib.Path(__file__).resolve().parents[3]
               / "verifier" / "verify_libration_export.py")
NOTHING = {"sent": 0, "accepted": 0, "refused": 0, "unknown": 0,
           "escalated": 0, "manual": 0, "failed": {}}
PAGE_SUBJECT_COUNT = 7  # 0147:493-494 (pages_subject_kind_check)

EP_A_ONCALL, EP_A_BACKUP = "+12015550190", "+12015550191"
EP_B_ONCALL = "+12015550192"
EP_E2E_ONCALL, EP_E2E_BACKUP = "+12015550193", "+12015550194"
EP_MOVE_ONCALL, EP_MOVE_BACKUP = "+12015550195", "+12015550196"
EP_NEW_ONCALL, EP_NEW_BACKUP = "+12015550197", "+12015550198"
EP_B_WREN, EP_B_OKAFOR = "+12015550188", "+12015550189"
EP_C4_WREN, EP_C4_OKAFOR = "+12015550186", "+12015550187"
EP_RACE_ONCALL, EP_RACE_BACKUP = "+12015550184", "+12015550185"


class _Rolled(Exception):
    """Sentinel that cleanly rolls back an admitted guard-probe transaction."""


def _approve_notice(client, notice_id: str, reason: str) -> None:
    """Single module helper for every notice-approve call."""
    r = client.post(f"/api/console/notices/{notice_id}/approve",
                    json={"reason": reason})
    if r.status_code != 200:
        raise AssertionError(f"approve failed ({r.status_code}): {r.text}")


def _set_one_minute_page_ack_fixture(conn) -> dict:
    """Fixture: shorten global `oncall_page_ack` to 1 minute as owner before
    any page is created, returning the prior JSON value for cleanup."""
    row = conn.execute(
        "SELECT value FROM spine.send_policy WHERE policy_key = 'oncall_page_ack' "
        "ORDER BY version DESC LIMIT 1"
    ).fetchone()
    if row is None:
        raise AssertionError("send_policy carries no 'oncall_page_ack' row")
    original = row[0]
    conn.execute(
        "UPDATE spine.send_policy SET value = '{\"minutes\": 1}' "
        "WHERE policy_key = 'oncall_page_ack'"
    )
    return original


def _set_tenant(conn, tenant_id: str) -> None:
    conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))


def _restore_page_ack_fixture(conn, original: dict) -> None:
    if conn is not None and not conn.closed:
        conn.execute(
            "UPDATE spine.send_policy SET value = %s::jsonb "
            "WHERE policy_key = 'oncall_page_ack'",
            (json.dumps(original),),
        )


def _wait_db_past_deadlines(conn, tenant_ids, page_ids, bound: float = 95.0):
    """Bounded poll on PostgreSQL `clock_timestamp()` until all listed pages'
    `ack_deadline` values are strictly in the past."""
    deadline = time.monotonic() + bound
    while time.monotonic() < deadline:
        ok = conn.execute(
            "SELECT count(*) = %s AND bool_and(clock_timestamp() > ack_deadline) "
            "FROM spine.pages WHERE tenant_id = ANY(%s::uuid[]) "
            "  AND page_id = ANY(%s::uuid[])",
            (len(page_ids), list(tenant_ids), list(page_ids)),
        ).fetchone()
        if ok and ok[0]:
            return
        time.sleep(0.2)
    raise AssertionError(
        f"bound reached: {len(page_ids)} page deadline(s) did not pass within {bound} s"
    )


def _understanding():
    def call(step, _prompt, _on_progress):
        return loop._confident(step)

    return worker.Understanding(
        call=call,
        prompts_for=loop._scripted_prompt,
        model_for=lambda _step: ("stub-model", "v0"),
        taxonomy_release="issue-taxonomy/v0",
        window_at=AFTER_HOURS,
        health=DbProviderHealth(
            lambda: psycopg.connect(db_util.DSN, autocommit=True)
        ),
    )


def _seed_operators(conn, tenant_id: str, handles) -> None:
    for handle in handles:
        conn.execute(
            "INSERT INTO spine.operators (tenant_id, handle, display_name, "
            "password_hash) VALUES (%s, %s, %s, crypt(%s, gen_salt('bf'))) "
            "ON CONFLICT (tenant_id, handle) DO NOTHING",
            (tenant_id, handle, f"Seat {handle}", PW),
        )


def _create_isolated_campus(conn, seed_tenant: str, *, slug_prefix: str,
                            ep_wren: str = EP_B_WREN,
                            ep_okafor: str = EP_B_OKAFOR,
                            seats=()) -> str:
    """Create a fresh synthetic campus copying the graph from `seed_tenant`."""
    tenant = str(uuid.uuid4())
    label = uuid.uuid4().hex.translate(str.maketrans(string.digits, "ghijklmnop"))
    conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
    conn.execute(
        "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic, "
        "timezone) VALUES (%s, %s, %s, true, %s)",
        (tenant, f"{slug_prefix}-{label}", f"Fictional {slug_prefix}",
         loop.CAMPUS_TZ),
    )
    for table in ("graph_releases", "graph_nodes", "graph_edges"):
        cols = [
            r[0] for r in conn.execute(
                "SELECT a.attname FROM pg_attribute a JOIN pg_class c ON c.oid = a.attrelid "
                "WHERE c.relnamespace = 'spine'::regnamespace AND c.relname = %s "
                "  AND a.attnum > 0 AND NOT a.attisdropped AND a.attgenerated = '' "
                "ORDER BY a.attnum",
                (table,),
            ).fetchall()
        ]
        names = ",".join('"' + c.replace('"', '""') + '"' for c in cols)
        sel = ",".join(
            "%s::uuid" if c == "tenant_id" else 'g."' + c.replace('"', '""') + '"'
            for c in cols
        )
        conn.execute(
            f"INSERT INTO spine.{table} ({names}) "
            f"SELECT {sel} FROM spine.{table} g WHERE g.tenant_id = %s",
            (tenant, seed_tenant),
        )
    for ref, ep in ((loop.WREN, ep_wren), (loop.OKAFOR, ep_okafor)):
        conn.execute(
            "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, "
            "relation, valid_from, source, as_of, mirrored_at) "
            "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
            (tenant, ref, loop.HALL, NOW - loop.timedelta(days=30),
             NOW - loop.timedelta(hours=1), NOW),
        )
        conn.execute(
            "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, "
            "endpoint, source, as_of, mirrored_at) "
            "VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s)",
            (tenant, ref, ep, NOW - loop.timedelta(hours=1), NOW),
        )
        conn.execute(
            "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, "
            "endpoint, source, as_of, mirrored_at) "
            "VALUES (%s, %s, 'email', %s, 'sis.contacts', %s, %s)",
            (tenant, ref, f"{ref}@example.edu", NOW - loop.timedelta(hours=1), NOW),
        )
    conn.execute(
        "INSERT INTO spine.declared_dependencies (tenant_id, member_ref, "
        "target_ref, target_kind, relation, placed_at) "
        "VALUES (%s, %s, %s, 'space', 'depends on it', %s)",
        (tenant, loop.WREN, loop.HALL, NOW - loop.timedelta(days=5)),
    )
    _seed_operators(conn, tenant, (SEAT, "shield-officer", "shield-backup", *seats))
    for handle, role in ((SEAT, "approver"),
                         ("shield-officer", "shield_officer"),
                         ("shield-backup", "shield_backup")):
        conn.execute(
            "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, "
            "granted_by) VALUES (%s, %s, %s, NULL, 'hand:ruling-140')",
            (tenant, handle, role),
        )
    return tenant


class _Helpers(unittest.TestCase):
    """Shared door helpers; defines no tests of its own."""

    def _beat(self, conn, tenant_id: str, **kwargs):
        _set_tenant(conn, tenant_id)
        return worker.beat(conn, tenant_id=tenant_id, **kwargs)

    def _settle_routed_cards(self, conn, tenant_id: str, card_ids) -> None:
        """Assign, acknowledge, and resolve any stale-route tasks on cards
        whose setup must leave no unrelated `escalation_task` page behind."""
        if not card_ids:
            return
        _set_tenant(conn, tenant_id)
        active = [
            r[0] for r in conn.execute(
                "SELECT c.card_id::text FROM spine.cards c "
                "WHERE c.tenant_id = %s AND c.card_id = ANY(%s::uuid[]) "
                "  AND c.base = 'active' AND c.resolve = 'owner_assigned' "
                "  AND NOT EXISTS ("
                "      SELECT 1 FROM spine.assignment_states a "
                "      WHERE a.tenant_id = c.tenant_id AND a.card_id = c.card_id "
                "        AND a.state IN ('assigned', 'assignee_acknowledged'))",
                (tenant_id, sorted(card_ids)),
            ).fetchall()
        ]
        if not active:
            return
        with self._tenant_env(tenant_id):
            self._sign_in(SEAT)
            for cid in active:
                r_assign = self.client.post(
                    f"/api/console/cards/{cid}/assign",
                    json={"assignee_ref": SEAT, "ack_minutes": 30},
                )
                self.assertEqual(r_assign.status_code, 200, r_assign.text)
                aid = r_assign.json()["assignment_id"]
                r_ack = self.client.post(
                    f"/api/console/assignments/{aid}/acknowledge", json={}
                )
                self.assertEqual(r_ack.status_code, 200, r_ack.text)
                _set_tenant(conn, tenant_id)
                open_tasks = [
                    r[0] for r in conn.execute(
                        "SELECT task_id::text FROM spine.escalation_tasks "
                        "WHERE tenant_id = %s AND card_id = %s "
                        "  AND resolved_at IS NULL",
                        (tenant_id, cid),
                    ).fetchall()
                ]
                for tid in open_tasks:
                    r_res = self.client.post(
                        f"/api/console/stale/{tid}/resolve",
                        json={"reason": "fixture: card acknowledged before escalation window"},
                    )
                    self.assertEqual(r_res.status_code, 200, r_res.text)

    @contextmanager
    def _tenant_env(self, tenant_id: str, dsn: str | None = None):
        updates = {"SPINE_TENANT_ID": tenant_id}
        if dsn is not None:
            updates["SPINE_DATABASE_URL"] = dsn
        with mock.patch.dict(os.environ, updates):
            self.client.cookies.clear()
            yield
            self.client.cookies.clear()

    def _sign_in(self, handle: str = SEAT):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _put_roster(self, tenant_id: str, primary_ref: str, primary_ep: str,
                    backup_ref: str | None = None,
                    backup_ep: str | None = None,
                    dsn: str | None = None) -> int:
        payload = {"primary_ref": primary_ref, "primary_endpoint": primary_ep}
        if backup_ref is not None:
            payload["backup_ref"] = backup_ref
            payload["backup_endpoint"] = backup_ep
        with self._tenant_env(tenant_id, dsn=dsn):
            self._sign_in(SEAT)
            r = self.client.put("/api/console/oncall/roster", json=payload)
            self.assertEqual(r.status_code, 200, r.text)
            return r.json()["revision"]

    def _create_emergency_page(self, conn, tenant_id: str,
                               dsn: str | None = None,
                               sign=None) -> tuple[str, str, str, pd.FakeWire]:
        """File a web emergency report, seal its deflection render, and run
        worker beats until its `emergency_handoff` page is created and its
        primary try 1 is sent. Returns (card_id, episode_id, page_id, wire)."""
        label = uuid.uuid4().hex.translate(
            str.maketrans(string.digits, "ghijklmnop")
        )
        with self._tenant_env(tenant_id, dsn=dsn):
            r = self.client.post("/api/reports", json={
                "content_text": f"There is a fire near the fictional library {label}."
            })
            self.assertEqual(r.status_code, 200, r.text)
            data = r.json()
            self.assertEqual(data["disposition"], "admitted", data)
            self.assertIs(data["emergency_redirect"], True, data)
            report_id, card_id = data["report_id"], data["card_id"]
            rendered = self.client.post(
                f"/api/reports/{report_id}/deflection-rendered",
                json={"render_token": data["render_token"]},
            )
            self.assertEqual(rendered.status_code, 200, rendered.text)
            self.assertEqual(rendered.json(),
                             {"sealed": True, "already_sealed": False})
        wire = pd.FakeWire()
        page_row = None
        for _ in range(3):
            out = self._beat(conn, tenant_id, adapter=wire,
                             sign=sign, window_at=AFTER_HOURS, now=NOW)
            self.assertEqual(out["errors"], {}, out)
            _set_tenant(conn, tenant_id)
            page_row = conn.execute(
                "SELECT page_id::text, subject_id::text FROM spine.pages "
                "WHERE tenant_id = %s AND subject_kind = 'emergency_handoff' "
                "  AND card_id = %s",
                (tenant_id, card_id),
            ).fetchone()
            if page_row is not None:
                break
        self.assertIsNotNone(page_row, "emergency_handoff page was not created")
        page_id, episode_id = page_row
        return card_id, episode_id, page_id, wire

    def _create_high_need_page(self, conn, tenant_id: str, refuse_ep: str) -> str:
        _set_tenant(conn, tenant_id)
        pending_before = {
            r[0] for r in conn.execute(
                "SELECT card_id::text FROM spine.cards "
                "WHERE tenant_id = %s AND base IN ('received', 'understanding')",
                (tenant_id,),
            ).fetchall()
        }
        with self._tenant_env(tenant_id):
            r = self.client.post("/api/reports", json={
                "reporter_ref": "wren@example.edu",
                "content_text": "Fictional Loop Hall east stair has no power.",
            })
            self.assertEqual(r.status_code, 200, r.text)
            card_id = r.json()["card_id"]
        # Run during daylight so only high-need paging (above window gate) fires.
        out1 = self._beat(conn, tenant_id, adapter=pd.FakeWire(),
                          understanding=_understanding(),
                          window_at=BUSINESS_HOURS, now=NOW)
        self.assertEqual(out1["errors"], {}, out1)
        _set_tenant(conn, tenant_id)
        notice_id = conn.execute(
            "SELECT notice_id::text FROM spine.notices "
            "WHERE tenant_id = %s AND card_id = %s",
            (tenant_id, card_id),
        ).fetchone()[0]
        with self._tenant_env(tenant_id):
            self._sign_in(SEAT)
            _approve_notice(self.client, notice_id,
                            "residents need the safety guidance")
        out2 = self._beat(conn, tenant_id,
                          adapter=pd.FakeWire(refuse={refuse_ep}),
                          window_at=BUSINESS_HOURS, now=NOW)
        self.assertEqual(out2["errors"], {}, out2)
        self._settle_routed_cards(conn, tenant_id, pending_before | {card_id})
        _set_tenant(conn, tenant_id)
        row = conn.execute(
            "SELECT page_id::text FROM spine.pages WHERE tenant_id = %s "
            "  AND subject_kind = 'restore_reach_high_need' AND card_id = %s",
            (tenant_id, card_id),
        ).fetchone()
        self.assertIsNotNone(row, "restore_reach_high_need page was not created")
        return row[0]

    def _create_escalation_task_page(self, conn, tenant_id: str) -> str:
        with self._tenant_env(tenant_id):
            r = self.client.post("/api/reports", json={
                "reporter_ref": "okafor@example.edu",
                "content_text": "The east corridor of Loop Hall lost power.",
            })
            self.assertEqual(r.status_code, 200, r.text)
            card_id = r.json()["card_id"]
        out1 = self._beat(conn, tenant_id, adapter=pd.FakeWire(),
                          understanding=_understanding(),
                          window_at=AFTER_HOURS, now=NOW)
        self.assertEqual(out1["errors"], {}, out1)
        later = loop.past_the_sealed_ack_deadline(conn, card_id, tenant_id)
        out2 = self._beat(conn, tenant_id, adapter=pd.FakeWire(),
                          window_at=AFTER_HOURS, now=later)
        self.assertEqual(out2["errors"], {}, out2)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        row = conn.execute(
            "SELECT page_id::text FROM spine.pages WHERE tenant_id = %s "
            "  AND subject_kind = 'escalation_task' AND card_id = %s",
            (tenant_id, card_id),
        ).fetchone()
        self.assertIsNotNone(row, "escalation_task page was not created")
        return row[0]

    def _create_appeal_unanswered_page(self, conn, tenant_id: str) -> str:
        with self._tenant_env(tenant_id):
            r = self.client.post("/api/reports", json={
                "reporter_ref": "tam@example.edu",
                "content_text": "Fictional Loop Hall north door is jammed.",
            })
            self.assertEqual(r.status_code, 200, r.text)
            receipt = r.json()["receipt"]
            contest = self.client.post("/api/reports", json={
                "content_text": "Nobody told me the fictional hall was closed.",
                "appeal": {"receipt": receipt},
            })
            self.assertEqual(contest.status_code, 200, contest.text)
            appeal_id = contest.json()["appeal_id"]
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        conn.execute(
            "UPDATE spine.appeal_clocks SET started_at = started_at - interval '250 minutes' "
            "WHERE tenant_id = %s AND appeal_id = %s",
            (tenant_id, appeal_id),
        )
        out = self._beat(conn, tenant_id, adapter=pd.FakeWire(),
                         window_at=AFTER_HOURS, now=NOW)
        self.assertEqual(out["errors"], {}, out)
        _set_tenant(conn, tenant_id)
        row = conn.execute(
            "SELECT page_id::text FROM spine.pages WHERE tenant_id = %s "
            "  AND subject_kind = 'appeal_unanswered' AND subject_id = %s",
            (tenant_id, appeal_id),
        ).fetchone()
        self.assertIsNotNone(row, "appeal_unanswered page was not created")
        return row[0]

    def _create_record_request_unanswered_page(self, conn, tenant_id: str) -> str:
        with self._tenant_env(tenant_id):
            r = self.client.post("/ask", data={
                "words": "What does the campus hold about my fictional dorm?"
            })
            self.assertEqual(r.status_code, 200, r.text)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        rid, salt = conn.execute(
            "SELECT request_id::text, seal_salt FROM spine.record_requests "
            "WHERE tenant_id = %s ORDER BY created_at DESC, request_id LIMIT 1",
            (tenant_id,),
        ).fetchone()
        subj = page_subject(bytes(salt), tenant_id,
                            "record_request_unanswered", rid)
        conn.execute(
            "UPDATE spine.operators SET active = false "
            "WHERE tenant_id = %s AND handle IN ('shield-officer', 'shield-backup')",
            (tenant_id,),
        )
        try:
            out = self._beat(conn, tenant_id, adapter=pd.FakeWire(),
                             window_at=AFTER_HOURS, now=NOW)
            self.assertEqual(out["errors"], {}, out)
        finally:
            conn.execute(
                "UPDATE spine.operators SET active = true "
                "WHERE tenant_id = %s AND handle IN ('shield-officer', 'shield-backup')",
                (tenant_id,),
            )
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        row = conn.execute(
            "SELECT page_id::text FROM spine.pages WHERE tenant_id = %s "
            "  AND subject_kind = 'record_request_unanswered' AND subject_id = %s",
            (tenant_id, subj),
        ).fetchone()
        self.assertIsNotNone(row, "record_request_unanswered page was not created")
        return row[0]

    def _create_record_request_flood_page(self, conn, tenant_id: str) -> str:
        with self._tenant_env(tenant_id):
            for i in range(21):
                r = self.client.post("/ask", data={
                    "words": f"Fictional flood inquiry {tenant_id[:8]} item {i}."
                })
                self.assertEqual(r.status_code, 200, r.text)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        opener_row = conn.execute(
            "SELECT request_id::text, seal_salt FROM spine.record_requests "
            "WHERE tenant_id = %s AND flood_opens ORDER BY created_at DESC LIMIT 1",
            (tenant_id,),
        ).fetchone()
        self.assertIsNotNone(opener_row, "ask flood did not open")
        opener_id, salt = opener_row
        subj = page_subject(bytes(salt), tenant_id,
                            "record_request_flood", opener_id)
        out = self._beat(conn, tenant_id, adapter=pd.FakeWire(),
                         window_at=AFTER_HOURS, now=NOW)
        self.assertEqual(out["errors"], {}, out)
        _set_tenant(conn, tenant_id)
        row = conn.execute(
            "SELECT page_id::text FROM spine.pages WHERE tenant_id = %s "
            "  AND subject_kind = 'record_request_flood' AND subject_id = %s",
            (tenant_id, subj),
        ).fetchone()
        self.assertIsNotNone(row, "record_request_flood page was not created")
        return row[0]

    def _create_fold_quarantine_page(self, conn, tenant_id: str) -> str:
        # Fixture: no public door inserts into staging_quarantine on demand.
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        qid = str(conn.execute(
            "INSERT INTO spine.staging_quarantine (tenant_id, staging_row, reason) "
            "VALUES (%s, %s, 'witness: a seal the fold refused') "
            "RETURNING quarantine_id",
            (tenant_id, json.dumps({"literal": "claim.ratified"})),
        ).fetchone()[0])
        out = self._beat(conn, tenant_id, adapter=pd.FakeWire(),
                         window_at=AFTER_HOURS, now=NOW)
        self.assertEqual(out["errors"], {}, out)
        _set_tenant(conn, tenant_id)
        row = conn.execute(
            "SELECT page_id::text FROM spine.pages WHERE tenant_id = %s "
            "  AND subject_kind = 'fold_quarantine' AND subject_id = %s",
            (tenant_id, qid),
        ).fetchone()
        self.assertIsNotNone(row, "fold_quarantine page was not created")
        return row[0]


class PageSubjectsBackupTableTest(_Helpers):
    """One table covering every declared page subject (`pages_subject_kind_check`)
    on both a campus with a named backup and a campus with no backup."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        loop.prepare_living_campus(cls)
        cls.addClassCleanup(cls.conn.close)
        cls.addClassCleanup(cls.client.close)

    def test_every_declared_subject_escalates_to_backup_or_manual_honestly(self):
        self.enterContext(
            mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 500})
        )
        t_backup = loop.T1
        oncall_a, backup_a = "table-a-oncall", "table-a-backup"
        oncall_b = "table-b-oncall"
        _seed_operators(self.conn, t_backup, (oncall_a, backup_a))
        t_manual = _create_isolated_campus(
            self.conn, t_backup, slug_prefix="table-manual",
            ep_wren=EP_B_WREN, ep_okafor=EP_B_OKAFOR, seats=(oncall_b,),
        )

        # Fixture: 1-minute global oncall_page_ack clock, restored by cleanup.
        orig_ack = _set_one_minute_page_ack_fixture(self.conn)
        self.addCleanup(_restore_page_ack_fixture, self.conn, orig_ack)

        rev_a = self._put_roster(t_backup, oncall_a, EP_A_ONCALL,
                                 backup_a, EP_A_BACKUP)
        self._put_roster(t_manual, oncall_b, EP_B_ONCALL)

        # Read declared page subjects live from PostgreSQL (`0147:493-494`).
        cdef = self.conn.execute(
            "SELECT pg_get_constraintdef(oid) FROM pg_constraint "
            "WHERE conrelid = 'spine.pages'::regclass "
            "  AND conname = 'pages_subject_kind_check'"
        ).fetchone()[0]
        declared = set(re.findall(r"'([^']+)'", cdef))
        self.assertEqual(len(declared), PAGE_SUBJECT_COUNT, sorted(declared))

        builders = {
            "emergency_handoff": lambda t, _ep:
                self._create_emergency_page(self.conn, t)[2],
            "escalation_task": lambda t, _ep:
                self._create_escalation_task_page(self.conn, t),
            "restore_reach_high_need": lambda t, ep:
                self._create_high_need_page(self.conn, t, ep),
            "appeal_unanswered": lambda t, _ep:
                self._create_appeal_unanswered_page(self.conn, t),
            "record_request_unanswered": lambda t, _ep:
                self._create_record_request_unanswered_page(self.conn, t),
            "record_request_flood": lambda t, _ep:
                self._create_record_request_flood_page(self.conn, t),
            "fold_quarantine": lambda t, _ep:
                self._create_fold_quarantine_page(self.conn, t),
        }
        # Run understanding-backed subjects before `emergency_handoff` so
        # `_understanding()` never sweeps an un-routed emergency card.
        build_order = (
            "escalation_task",
            "restore_reach_high_need",
            "appeal_unanswered",
            "record_request_unanswered",
            "record_request_flood",
            "fold_quarantine",
            "emergency_handoff",
        )
        self.assertEqual(set(builders), declared)
        self.assertEqual(set(build_order), declared)

        pages_a = {}
        pages_b = {}
        for kind in build_order:
            pages_a[kind] = builders[kind](t_backup, loop.EP[loop.WREN])
        for kind in build_order:
            pages_b[kind] = builders[kind](t_manual, EP_B_WREN)

        all_pages = list(pages_a.values()) + list(pages_b.values())
        self.assertEqual(len(set(all_pages)), 2 * PAGE_SUBJECT_COUNT)
        still_open = self.conn.execute(
            "SELECT count(*) = %s AND bool_and(clock_timestamp() < ack_deadline) "
            "FROM spine.pages WHERE tenant_id = ANY(%s::uuid[]) "
            "  AND page_id = ANY(%s::uuid[])",
            (len(all_pages), [t_backup, t_manual], all_pages),
        ).fetchone()
        self.assertTrue(
            still_open and still_open[0],
            "setup exceeded 1-minute page ack fixture before deadline wait",
        )
        _wait_db_past_deadlines(self.conn, (t_backup, t_manual), all_pages)

        wire_a = pd.FakeWire()
        out_a = self._beat(self.conn, t_backup, adapter=wire_a,
                           window_at=AFTER_HOURS, now=NOW)
        self.assertEqual(out_a["errors"], {}, out_a)

        wire_b = pd.FakeWire()
        out_b = self._beat(self.conn, t_manual, adapter=wire_b,
                           window_at=AFTER_HOURS, now=NOW)
        self.assertEqual(out_b["errors"], {}, out_b)

        # Verify Campus A (backup configured) for every declared subject.
        self.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                          (t_backup,))
        self.assertEqual([s for s in wire_a.sent if s[0] == EP_A_ONCALL], [])
        self.assertEqual(len(wire_a.sent), PAGE_SUBJECT_COUNT, wire_a.sent)

        for kind in sorted(declared):
            pid = pages_a[kind]
            with self.subTest(campus="backup", subject_kind=kind):
                subj_id, card_id, deadline = self.conn.execute(
                    "SELECT subject_id::text, card_id::text, ack_deadline "
                    "FROM spine.pages WHERE tenant_id = %s AND page_id = %s",
                    (t_backup, pid),
                ).fetchone()
                seals = self.conn.execute(
                    "SELECT payload FROM spine.event_staging "
                    "WHERE tenant_id = %s AND literal = 'page.stale_escalated' "
                    "  AND payload->>'page_id' = %s",
                    (t_backup, pid),
                ).fetchall()
                self.assertEqual(len(seals), 1, seals)
                payload = seals[0][0]
                expected_keys = {
                    "page_id", "subject_kind", "subject_id", "ack_deadline",
                    "cascade", "_actor",
                }
                if card_id is None:
                    expected_keys.add("scope")
                    self.assertEqual(payload.get("scope"), "system", payload)
                self.assertEqual(set(payload), expected_keys)
                self.assertEqual(
                    (payload["page_id"], payload["subject_kind"],
                     payload["subject_id"], payload["cascade"],
                     payload["_actor"]),
                    (pid, kind, subj_id, "backup",
                     {"type": "system_job", "ref": "paging.sweep"}),
                )
                self.assertEqual(
                    datetime.fromisoformat(payload["ack_deadline"]), deadline
                )
                delivery = self.conn.execute(
                    "SELECT sealed_cascade, phase, roster_revision, backup_slot "
                    "FROM spine.page_deliveries WHERE tenant_id = %s AND page_id = %s",
                    (t_backup, pid),
                ).fetchone()
                self.assertEqual(delivery, ("backup", "backup", rev_a, "backup"))
                attempts = self.conn.execute(
                    "SELECT attempt_id::text, try_no, state, roster_revision "
                    "FROM spine.page_delivery_attempts "
                    "WHERE tenant_id = %s AND page_id = %s AND slot = 'backup'",
                    (t_backup, pid),
                ).fetchall()
                self.assertEqual(len(attempts), 1, attempts)
                attempt_id, try_no, state, att_rev = attempts[0]
                self.assertEqual((try_no, state, att_rev), (1, "accepted", rev_a))
                matched = [
                    s for s in wire_a.sent
                    if s == (EP_A_BACKUP,
                             page_delivery.BACKUP_BODY.format(page_id=pid),
                             attempt_id)
                ]
                self.assertEqual(len(matched), 1, wire_a.sent)

        # Verify Campus B (no backup configured) for every declared subject.
        self.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                          (t_manual,))
        self.assertEqual(wire_b.sent, [], wire_b.sent)
        with self._tenant_env(t_manual):
            self._sign_in(SEAT)
            manual_resp = self.client.get("/api/console/pages/manual-required")
            self.assertEqual(manual_resp.status_code, 200, manual_resp.text)
            listed_manual = {
                row["page_id"]: row for row in manual_resp.json()["pages"]
            }

        for kind in sorted(declared):
            pid = pages_b[kind]
            with self.subTest(campus="manual", subject_kind=kind):
                subj_id, card_id, deadline = self.conn.execute(
                    "SELECT subject_id::text, card_id::text, ack_deadline "
                    "FROM spine.pages WHERE tenant_id = %s AND page_id = %s",
                    (t_manual, pid),
                ).fetchone()
                seals = self.conn.execute(
                    "SELECT payload FROM spine.event_staging "
                    "WHERE tenant_id = %s AND literal = 'page.stale_escalated' "
                    "  AND payload->>'page_id' = %s",
                    (t_manual, pid),
                ).fetchall()
                self.assertEqual(len(seals), 1, seals)
                payload = seals[0][0]
                expected_keys = {
                    "page_id", "subject_kind", "subject_id", "ack_deadline",
                    "cascade", "_actor",
                }
                if card_id is None:
                    expected_keys.add("scope")
                    self.assertEqual(payload.get("scope"), "system", payload)
                self.assertEqual(set(payload), expected_keys)
                self.assertEqual(payload["cascade"], "none_configured")
                self.assertEqual(
                    datetime.fromisoformat(payload["ack_deadline"]), deadline
                )
                delivery = self.conn.execute(
                    "SELECT sealed_cascade, phase, roster_revision, backup_slot "
                    "FROM spine.page_deliveries WHERE tenant_id = %s AND page_id = %s",
                    (t_manual, pid),
                ).fetchone()
                self.assertEqual(
                    delivery, ("none_configured", "manual_required", None, None)
                )
                backup_attempts = self.conn.execute(
                    "SELECT count(*) FROM spine.page_delivery_attempts "
                    "WHERE tenant_id = %s AND page_id = %s AND slot = 'backup'",
                    (t_manual, pid),
                ).fetchone()[0]
                self.assertEqual(backup_attempts, 0)
                self.assertIn(pid, listed_manual)
                self.assertEqual(listed_manual[pid]["cascade"], "none_configured")


class EmergencyPageEndToEndTest(_Helpers):
    """End-to-end receiving-side journey for an overdue emergency page on a
    backup campus, running every door and worker beat under `spine_app`."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        loop.prepare_living_campus(cls)
        cls.addClassCleanup(cls.conn.close)
        cls.addClassCleanup(cls.client.close)

    def test_emergency_page_reaches_backup_acknowledged_and_verifies_as_spine_app(self):
        oncall, backup, stranger = "e2e-oncall", "e2e-backup", "e2e-stranger"
        _seed_operators(self.conn, loop.T1, (oncall, backup, stranger))

        orig_ack = _set_one_minute_page_ack_fixture(self.conn)
        self.addCleanup(_restore_page_ack_fixture, self.conn, orig_ack)

        app_dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
        app_conn = psycopg.connect(app_dsn, autocommit=True)
        self.addCleanup(app_conn.close)
        app_conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (loop.T1,))
        self.assertEqual(
            app_conn.execute("SELECT current_user").fetchone()[0], "spine_app"
        )

        tsa = tempfile.mkdtemp(prefix="libration-c1550-tsa-")
        self.addCleanup(shutil.rmtree, tsa, True)
        local_tsa._generate_local_tsa(tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})
        ca_path = os.path.join(tsa, "ca.crt")

        rev = self._put_roster(loop.T1, oncall, EP_E2E_ONCALL,
                               backup, EP_E2E_BACKUP, dsn=app_dsn)

        card_id, _ep, page_id, wire1 = self._create_emergency_page(
            app_conn, loop.T1, dsn=app_dsn, sign=sign
        )
        _set_tenant(self.conn, loop.T1)
        [(primary_attempt,)] = self.conn.execute(
            "SELECT attempt_id::text FROM spine.page_delivery_attempts "
            "WHERE tenant_id = %s AND page_id = %s AND slot = 'primary' AND try_no = 1",
            (loop.T1, page_id),
        ).fetchall()
        self.assertEqual(
            wire1.sent,
            [(EP_E2E_ONCALL, page_delivery.PAGE_BODY.format(page_id=page_id),
              primary_attempt)],
        )

        _wait_db_past_deadlines(self.conn, (loop.T1,), (page_id,))

        wire2 = pd.FakeWire()
        out2 = self._beat(app_conn, loop.T1, adapter=wire2,
                          sign=sign, window_at=AFTER_HOURS, now=NOW)
        self.assertEqual(out2["errors"], {}, out2)

        em_stale = out2["emergency_handoff"]["pages"]["stale"]
        pg_stale = out2["page"]["stale_pages"]
        self.assertEqual(em_stale + pg_stale, 1, out2)

        delivery = app_conn.execute(
            "SELECT sealed_cascade, phase, roster_revision, backup_slot "
            "FROM spine.page_deliveries WHERE tenant_id = %s AND page_id = %s",
            (loop.T1, page_id),
        ).fetchone()
        self.assertEqual(delivery, ("backup", "backup", rev, "backup"))

        [(backup_attempt, state, att_rev)] = app_conn.execute(
            "SELECT attempt_id::text, state, roster_revision "
            "FROM spine.page_delivery_attempts "
            "WHERE tenant_id = %s AND page_id = %s AND slot = 'backup' AND try_no = 1",
            (loop.T1, page_id),
        ).fetchall()
        self.assertEqual((state, att_rev), ("accepted", rev))
        self.assertEqual(
            wire2.sent,
            [(EP_E2E_BACKUP,
              page_delivery.BACKUP_BODY.format(page_id=page_id),
              backup_attempt)],
        )

        # A seat neither primary nor backup is refused 403 and writes nothing.
        with self._tenant_env(loop.T1, dsn=app_dsn):
            self._sign_in(stranger)
            refused = self.client.post(
                f"/api/console/pages/{page_id}/acknowledge", json={}
            )
            self.assertEqual(refused.status_code, 403, refused.text)
            self.assertEqual(
                app_conn.execute(
                    "SELECT acked_at FROM spine.pages "
                    "WHERE tenant_id = %s AND page_id = %s",
                    (loop.T1, page_id),
                ).fetchone(),
                (None,),
            )

            # The named backup seat acknowledges: 200, acknowledged_by backup.
            self._sign_in(backup)
            acked = self.client.post(
                f"/api/console/pages/{page_id}/acknowledge", json={}
            )
            self.assertEqual(acked.status_code, 200, acked.text)
            self.assertEqual(acked.json(),
                             {"page_id": page_id, "acknowledged_by": backup})

        # Later beats fold `page.acknowledged` and text nobody.
        for _ in range(2):
            quiet = pd.FakeWire()
            out_q = self._beat(app_conn, loop.T1, adapter=quiet,
                               sign=sign, window_at=AFTER_HOURS, now=NOW)
            self.assertEqual(out_q["errors"], {}, out_q)
            self.assertEqual(out_q["page_delivery"], NOTHING)
            self.assertEqual(quiet.sent, [])

        # Export through the console route (as spine_app) and verify standalone.
        head_seq, head_hash = app_conn.execute(
            "SELECT head_seq, head_hash FROM spine.chain_state "
            "WHERE tenant_id = %s",
            (loop.T1,),
        ).fetchone()
        with self._tenant_env(loop.T1, dsn=app_dsn):
            self._sign_in(SEAT)
            served = self.client.get(f"/api/console/cards/{card_id}/export")
            self.assertEqual(served.status_code, 200, served.text)
            export_text = served.text
            bundle = served.json()

        work = tempfile.mkdtemp(prefix="libration-c1550-verify-")
        self.addCleanup(shutil.rmtree, work, True)
        proof_path = os.path.join(work, "proof.json")
        with open(proof_path, "w", encoding="utf-8") as fh:
            json.dump(bundle, fh)
        proc = subprocess.run(
            [sys.executable, VERIFIER, proof_path, "--ca", ca_path,
             "--head", f"{head_seq}:{bytes(head_hash).hex()}"],
            capture_output=True, text=True, timeout=600,
        )
        output = proc.stdout + proc.stderr
        self.assertEqual(proc.returncode, 0, output)
        self.assertTrue(output.startswith("GREEN:"), output)

        events = sorted(bundle["events"], key=lambda e: e["seq"])
        chain = [
            e for e in events
            if e["literal"].startswith("page.")
            and e["payload"].get("page_id") == page_id
        ]
        self.assertEqual(
            [(e["literal"], e["payload"].get("slot"),
              e["payload"].get("cascade")) for e in chain],
            [("page.sent", None, None),
             ("page.delivery_attempted", "primary", None),
             ("page.stale_escalated", None, "backup"),
             ("page.delivery_attempted", "backup", None),
             ("page.acknowledged", None, None)],
        )
        self.assertEqual((chain[4]["actor_type"], chain[4]["actor_ref"]),
                         ("human", backup))
        for endpoint in (EP_E2E_ONCALL, EP_E2E_BACKUP):
            self.assertNotIn(endpoint, export_text)


class EmergencyPageRacesAndGuardsTest(_Helpers):
    """Roster moves, contention, starvation isolation, concurrent worker beats,
    cross-campus isolation, and direct database guard checks."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        loop.prepare_living_campus(cls)
        cls.addClassCleanup(cls.conn.close)
        cls.addClassCleanup(cls.client.close)

        orig_ack = _set_one_minute_page_ack_fixture(cls.conn)
        cls.addClassCleanup(_restore_page_ack_fixture, cls.conn, orig_ack)

        helper = cls()
        # C1: roster moves after seal.
        cls.c1_oncall, cls.c1_backup = "c1-oncall", "c1-backup"
        cls.c1_oncall2, cls.c1_backup2 = "c1-oncall2", "c1-backup2"
        cls.c1 = _create_isolated_campus(
            cls.conn, loop.T1, slug_prefix="c1-move-after",
            seats=(cls.c1_oncall, cls.c1_backup,
                   cls.c1_oncall2, cls.c1_backup2),
        )
        helper._put_roster(cls.c1, cls.c1_oncall, EP_MOVE_ONCALL,
                           cls.c1_backup, EP_MOVE_BACKUP)
        _, _, cls.c1_page_b, _ = helper._create_emergency_page(cls.conn, cls.c1)
        _, _, cls.c1_page_p, _ = helper._create_emergency_page(cls.conn, cls.c1)

        # C2: roster drops backup before deadline.
        cls.c2_oncall, cls.c2_backup = "c2-oncall", "c2-backup"
        cls.c2 = _create_isolated_campus(
            cls.conn, loop.T1, slug_prefix="c2-drop-before",
            seats=(cls.c2_oncall, cls.c2_backup),
        )
        helper._put_roster(cls.c2, cls.c2_oncall, EP_MOVE_ONCALL,
                           cls.c2_backup, EP_MOVE_BACKUP)
        _, _, cls.c2_page, _ = helper._create_emergency_page(cls.conn, cls.c2)
        helper._put_roster(cls.c2, cls.c2_oncall, EP_MOVE_ONCALL)

        # C3: emergency sweep held (contention).
        cls.c3_oncall, cls.c3_backup = "c3-oncall", "c3-backup"
        cls.c3 = _create_isolated_campus(
            cls.conn, loop.T1, slug_prefix="c3-contention",
            seats=(cls.c3_oncall, cls.c3_backup),
        )
        helper._put_roster(cls.c3, cls.c3_oncall, EP_MOVE_ONCALL,
                           cls.c3_backup, EP_MOVE_BACKUP)
        _, cls.c3_ep, cls.c3_page, _ = helper._create_emergency_page(
            cls.conn, cls.c3
        )

        # C4: starvation case (3 pages in strict ack_deadline order).
        cls.c4_oncall, cls.c4_backup = "c4-oncall", "c4-backup"
        cls.c4 = _create_isolated_campus(
            cls.conn, loop.T1, slug_prefix="c4-starvation",
            ep_wren=EP_C4_WREN, ep_okafor=EP_C4_OKAFOR,
            seats=(cls.c4_oncall, cls.c4_backup),
        )
        helper._put_roster(cls.c4, cls.c4_oncall, EP_MOVE_ONCALL,
                           cls.c4_backup, EP_MOVE_BACKUP)
        _, _, cls.c4_em_page, _ = helper._create_emergency_page(cls.conn, cls.c4)
        cls.c4_hn_page = helper._create_high_need_page(
            cls.conn, cls.c4, EP_C4_WREN
        )
        cls.c4_esc_page = helper._create_escalation_task_page(cls.conn, cls.c4)

        # C5: two concurrent worker beats on one overdue emergency page.
        cls.c5_oncall, cls.c5_backup = "c5-oncall", "c5-backup"
        cls.c5 = _create_isolated_campus(
            cls.conn, loop.T1, slug_prefix="c5-race",
            seats=(cls.c5_oncall, cls.c5_backup),
        )
        helper._put_roster(cls.c5, cls.c5_oncall, EP_RACE_ONCALL,
                           cls.c5_backup, EP_RACE_BACKUP)
        _, _, cls.c5_page, _ = helper._create_emergency_page(cls.conn, cls.c5)

        # C6 (never backup beat), C6g (never backup guard), and C7 (has backup guard).
        # C6g stays unsealed by any worker beat so `stale_sealed_at` remains NULL
        # when `test_database_guard_eh_page_fact_as_spine_app_and_owner` probes it.
        cls.c6_oncall = "c6-oncall"
        cls.c6 = _create_isolated_campus(
            cls.conn, loop.T1, slug_prefix="c6-never-backup",
            seats=(cls.c6_oncall,),
        )
        helper._put_roster(cls.c6, cls.c6_oncall, EP_B_ONCALL)
        _, _, cls.c6_page_beat, _ = helper._create_emergency_page(cls.conn, cls.c6)

        cls.c6g_oncall = "c6g-oncall"
        cls.c6g = _create_isolated_campus(
            cls.conn, loop.T1, slug_prefix="c6g-never-backup-guard",
            seats=(cls.c6g_oncall,),
        )
        helper._put_roster(cls.c6g, cls.c6g_oncall, EP_B_ONCALL)
        _, _, cls.c6g_page_guard, _ = helper._create_emergency_page(cls.conn, cls.c6g)

        cls.c7_oncall, cls.c7_backup = "c7-oncall", "c7-backup"
        cls.c7 = _create_isolated_campus(
            cls.conn, loop.T1, slug_prefix="c7-has-backup",
            seats=(cls.c7_oncall, cls.c7_backup),
        )
        helper._put_roster(cls.c7, cls.c7_oncall, EP_A_ONCALL,
                           cls.c7_backup, EP_A_BACKUP)
        _, _, cls.c7_page_guard, _ = helper._create_emergency_page(cls.conn, cls.c7)

        # C9: concurrent acknowledgment race between `_stale_arm` SELECT and UPDATE.
        cls.c9_oncall, cls.c9_backup = "c9-oncall", "c9-backup"
        cls.c9 = _create_isolated_campus(
            cls.conn, loop.T1, slug_prefix="c9-ack-race",
            seats=(cls.c9_oncall, cls.c9_backup),
        )
        helper._put_roster(cls.c9, cls.c9_oncall, EP_MOVE_ONCALL,
                           cls.c9_backup, EP_MOVE_BACKUP)
        cls.c9_p0 = helper._create_escalation_task_page(cls.conn, cls.c9)
        c9_em_card, cls.c9_ep, cls.c9_p1_em, _ = helper._create_emergency_page(
            cls.conn, cls.c9
        )
        # Settle the emergency card off `received` before creating `c9_p2_esc`
        # so understanding on `c9_p2_esc` adds no unrelated `escalation_task`.
        out_c9_pre = helper._beat(
            cls.conn, cls.c9, adapter=pd.FakeWire(),
            understanding=_understanding(), window_at=BUSINESS_HOURS, now=NOW,
        )
        helper.assertEqual(out_c9_pre["errors"], {}, out_c9_pre)
        helper._settle_routed_cards(cls.conn, cls.c9, (c9_em_card,))
        cls.c9_p2_esc = helper._create_escalation_task_page(cls.conn, cls.c9)

        all_pages = (
            cls.c1_page_b, cls.c1_page_p, cls.c2_page, cls.c3_page,
            cls.c4_em_page, cls.c4_hn_page, cls.c4_esc_page, cls.c5_page,
            cls.c6_page_beat, cls.c6g_page_guard, cls.c7_page_guard,
            cls.c9_p0, cls.c9_p1_em, cls.c9_p2_esc,
        )
        tenants = (cls.c1, cls.c2, cls.c3, cls.c4, cls.c5, cls.c6, cls.c6g, cls.c7, cls.c9)
        # Confirm C2's backup drop happened before the deadline passed.
        _set_tenant(cls.conn, cls.c2)
        still_open = cls.conn.execute(
            "SELECT clock_timestamp() < ack_deadline FROM spine.pages "
            "WHERE tenant_id = %s AND page_id = %s",
            (cls.c2, cls.c2_page),
        ).fetchone()[0]
        if not still_open:
            raise AssertionError("C2 deadline elapsed before setup completed")
        _wait_db_past_deadlines(cls.conn, tenants, all_pages)

    def test_roster_moves_after_seal_keeps_bound_seats_and_refuses_new_seat(self):
        wire = pd.FakeWire()
        out = self._beat(self.conn, self.c1, adapter=wire,
                         window_at=AFTER_HOURS, now=NOW)
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(len(wire.sent), 2, wire.sent)

        # Move roster: first drop backup, then name a completely different pair.
        self._put_roster(self.c1, self.c1_oncall, EP_MOVE_ONCALL)
        self._put_roster(self.c1, self.c1_oncall2, EP_NEW_ONCALL,
                         self.c1_backup2, EP_NEW_BACKUP)

        with self._tenant_env(self.c1):
            # A seat named only in the newer revision is refused 403, writes nothing.
            for newcomer in (self.c1_backup2, self.c1_oncall2):
                self._sign_in(newcomer)
                r = self.client.post(
                    f"/api/console/pages/{self.c1_page_b}/acknowledge", json={}
                )
                self.assertEqual(r.status_code, 403, r.text)
                self.assertEqual(
                    r.json()["detail"],
                    "This page was not sent to this seat; nothing was written.",
                )
                self.assertEqual(
                    self.conn.execute(
                        "SELECT acked_at FROM spine.pages "
                        "WHERE tenant_id = %s AND page_id = %s",
                        (self.c1, self.c1_page_b),
                    ).fetchone(),
                    (None,),
                )

            # Bound backup and primary may both still acknowledge (200).
            self._sign_in(self.c1_backup)
            r_b = self.client.post(
                f"/api/console/pages/{self.c1_page_b}/acknowledge", json={}
            )
            self.assertEqual(r_b.status_code, 200, r_b.text)
            self.assertEqual(r_b.json()["acknowledged_by"], self.c1_backup)

            self._sign_in(self.c1_oncall)
            r_p = self.client.post(
                f"/api/console/pages/{self.c1_page_p}/acknowledge", json={}
            )
            self.assertEqual(r_p.status_code, 200, r_p.text)
            self.assertEqual(r_p.json()["acknowledged_by"], self.c1_oncall)

        # Retry: later beat adds nothing (one-try unique, second sweep seals nothing).
        quiet = pd.FakeWire()
        out_q = self._beat(self.conn, self.c1, adapter=quiet,
                           window_at=AFTER_HOURS, now=NOW)
        self.assertEqual(out_q["errors"], {}, out_q)
        self.assertEqual(out_q["page_delivery"], NOTHING)
        self.assertEqual(quiet.sent, [])

    def test_roster_drops_backup_before_deadline_seals_none_configured(self):
        wire = pd.FakeWire()
        out = self._beat(self.conn, self.c2, adapter=wire,
                         window_at=AFTER_HOURS, now=NOW)
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(wire.sent, [])
        self.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (self.c2,))
        seals = self.conn.execute(
            "SELECT payload->>'cascade' FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = 'page.stale_escalated' "
            "  AND payload->>'page_id' = %s",
            (self.c2, self.c2_page),
        ).fetchall()
        self.assertEqual(seals, [("none_configured",)])
        delivery = self.conn.execute(
            "SELECT sealed_cascade, phase, roster_revision "
            "FROM spine.page_deliveries WHERE tenant_id = %s AND page_id = %s",
            (self.c2, self.c2_page),
        ).fetchone()
        self.assertEqual(delivery, ("none_configured", "manual_required", None))

    def test_emergency_sweep_held_by_episode_lock_falls_back_to_stale_arm(self):
        locker = psycopg.connect(db_util.DSN, autocommit=False)
        self.addCleanup(locker.close)
        self.addCleanup(locker.rollback)
        locker.execute("SELECT set_config('app.tenant_id', %s, false)", (self.c3,))
        locker.execute(
            "SELECT 1 FROM spine.emergency_handoffs "
            "WHERE tenant_id = %s AND episode_id = %s FOR UPDATE",
            (self.c3, self.c3_ep),
        )
        beat_conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(beat_conn.close)
        _set_tenant(beat_conn, self.c3)
        beat_pid = beat_conn.info.backend_pid
        waited_queries = []
        stop_watch = threading.Event()

        def watch_locks():
            with psycopg.connect(db_util.DSN, autocommit=True) as obs:
                while not stop_watch.is_set():
                    rows = obs.execute(
                        "SELECT wait_event_type, query FROM pg_stat_activity "
                        "WHERE pid = %s AND state = 'active' "
                        "  AND wait_event_type = 'Lock'",
                        (beat_pid,),
                    ).fetchall()
                    for wet, q in rows:
                        waited_queries.append((wet, q))
                    time.sleep(0.02)

        watcher = threading.Thread(target=watch_locks, daemon=True)
        watcher.start()
        wire = pd.FakeWire()
        try:
            out = self._beat(beat_conn, self.c3, adapter=wire,
                             window_at=AFTER_HOURS, now=NOW)
        finally:
            stop_watch.set()
            watcher.join(timeout=5)
            locker.rollback()

        self.assertEqual(out["errors"], {}, out)
        self.assertGreaterEqual(out["emergency_handoff"]["contention"], 1, out)
        self.assertEqual(out["emergency_handoff"]["pages"]["stale"], 0, out)
        self.assertEqual(out["page"]["stale_pages"], 1, out)
        self.assertEqual(out["page_delivery"]["escalated"], 1, out)
        self.assertEqual(out["page_delivery"]["sent"], 1, out)
        # Only emergency_handoff's _rows lock on emergency_handoffs waited;
        # paging._stale_arm and page_delivery proceeded without holding or waiting on it.
        self.assertTrue(waited_queries, "lock wait was not observed in pg_stat_activity")
        self.assertTrue(
            all("emergency_handoffs" in q for _wet, q in waited_queries),
            f"unexpected organ query waited on emergency_handoffs lock: {waited_queries}",
        )
        self.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (self.c3,))
        seals = self.conn.execute(
            "SELECT payload->>'cascade' FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = 'page.stale_escalated' "
            "  AND payload->>'page_id' = %s",
            (self.c3, self.c3_page),
        ).fetchall()
        self.assertEqual(seals, [("backup",)])
        [(attempt_id,)] = self.conn.execute(
            "SELECT attempt_id::text FROM spine.page_delivery_attempts "
            "WHERE tenant_id = %s AND page_id = %s AND slot = 'backup' AND try_no = 1",
            (self.c3, self.c3_page),
        ).fetchall()
        self.assertEqual(
            wire.sent,
            [(EP_MOVE_BACKUP,
              page_delivery.BACKUP_BODY.format(page_id=self.c3_page),
              attempt_id)],
        )

    def test_starvation_refused_page_never_holds_up_others_and_never_leaks_text(self):
        self.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (self.c4,))
        deadlines = {
            pid: self.conn.execute(
                "SELECT ack_deadline FROM spine.pages "
                "WHERE tenant_id = %s AND page_id = %s",
                (self.c4, pid),
            ).fetchone()[0]
            for pid in (self.c4_em_page, self.c4_hn_page, self.c4_esc_page)
        }
        self.assertLess(deadlines[self.c4_em_page], deadlines[self.c4_hn_page])
        self.assertLess(deadlines[self.c4_hn_page], deadlines[self.c4_esc_page])

        marker = "ZZ_STARVATION_MARKER_SECRET_TEXT"
        trig = "zz_test_starvation_refusal"
        self.addCleanup(self.conn.execute,
                        f"DROP FUNCTION IF EXISTS spine.{trig}()")
        self.addCleanup(self.conn.execute,
                        f"DROP TRIGGER IF EXISTS {trig} ON spine.event_staging")
        self.conn.execute(
            f"CREATE OR REPLACE FUNCTION spine.{trig}() RETURNS trigger "
            "LANGUAGE plpgsql AS $$ BEGIN "
            "IF NEW.literal = 'page.stale_escalated' "
            f"   AND NEW.payload->>'page_id' = '{self.c4_em_page}' THEN "
            f"  RAISE EXCEPTION USING ERRCODE = '23514', "
            f"    CONSTRAINT = '{trig}', MESSAGE = '{marker}'; "
            "END IF; RETURN NEW; END $$"
        )
        self.conn.execute(
            f"CREATE TRIGGER {trig} BEFORE INSERT ON spine.event_staging "
            f"FOR EACH ROW EXECUTE FUNCTION spine.{trig}()"
        )

        wire = pd.FakeWire()
        out = self._beat(self.conn, self.c4, adapter=wire,
                         window_at=AFTER_HOURS, now=NOW)

        self.assertEqual(out["page"]["stale_pages"], 2, out)
        self.assertIn("page", out["errors"], out)
        err_msg = out["errors"]["page"]
        self.assertIn(self.c4_em_page, err_msg)
        self.assertIn("CheckViolation", err_msg)
        self.assertIn(trig, err_msg)
        self.assertNotIn(marker, err_msg)
        self.assertIn(
            {"page_id": self.c4_em_page, "error": "CheckViolation"},
            out["emergency_handoff"]["failures"],
        )

        # Both healthy overdue pages were sealed and their backup was texted.
        self.assertEqual(len(wire.sent), 2, wire.sent)
        for healthy in (self.c4_hn_page, self.c4_esc_page):
            sealed_at = self.conn.execute(
                "SELECT stale_sealed_at FROM spine.pages "
                "WHERE tenant_id = %s AND page_id = %s",
                (self.c4, healthy),
            ).fetchone()[0]
            self.assertIsNotNone(sealed_at)
            [(att_id,)] = self.conn.execute(
                "SELECT attempt_id::text FROM spine.page_delivery_attempts "
                "WHERE tenant_id = %s AND page_id = %s AND slot = 'backup'",
                (self.c4, healthy),
            ).fetchall()
            self.assertIn(
                (EP_MOVE_BACKUP,
                 page_delivery.BACKUP_BODY.format(page_id=healthy), att_id),
                wire.sent,
            )

        # Refused emergency page keeps no stamp and no seal.
        em_sealed = self.conn.execute(
            "SELECT stale_sealed_at FROM spine.pages "
            "WHERE tenant_id = %s AND page_id = %s",
            (self.c4, self.c4_em_page),
        ).fetchone()[0]
        self.assertIsNone(em_sealed)
        self.assertEqual(
            self.conn.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'page.stale_escalated' "
                "  AND payload->>'page_id' = %s",
                (self.c4, self.c4_em_page),
            ).fetchone()[0],
            0,
        )

        # Remove fixture trigger: next beat seals and escalates the emergency page once.
        self.conn.execute(f"DROP TRIGGER {trig} ON spine.event_staging")
        self.conn.execute(f"DROP FUNCTION spine.{trig}()")
        wire2 = pd.FakeWire()
        out2 = self._beat(self.conn, self.c4, adapter=wire2,
                          window_at=AFTER_HOURS, now=NOW)
        self.assertEqual(out2["errors"], {}, out2)
        self.assertEqual(
            out2["emergency_handoff"]["pages"]["stale"]
            + out2["page"]["stale_pages"],
            1,
            out2,
        )
        [(em_att,)] = self.conn.execute(
            "SELECT attempt_id::text FROM spine.page_delivery_attempts "
            "WHERE tenant_id = %s AND page_id = %s AND slot = 'backup'",
            (self.c4, self.c4_em_page),
        ).fetchall()
        self.assertEqual(
            wire2.sent,
            [(EP_MOVE_BACKUP,
              page_delivery.BACKUP_BODY.format(page_id=self.c4_em_page),
              em_att)],
        )

    def test_two_worker_beats_at_once_seal_and_text_backup_exactly_once(self):
        locker = psycopg.connect(db_util.DSN, autocommit=False)
        self.addCleanup(locker.close)
        self.addCleanup(locker.rollback)
        locker.execute("SELECT set_config('app.tenant_id', %s, false)", (self.c5,))
        locker.execute(
            "SELECT 1 FROM spine.pages WHERE tenant_id = %s AND page_id = %s "
            "FOR UPDATE",
            (self.c5, self.c5_page),
        )

        conn1 = psycopg.connect(db_util.DSN, autocommit=True)
        conn2 = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn1.close)
        self.addCleanup(conn2.close)
        _set_tenant(conn1, self.c5)
        _set_tenant(conn2, self.c5)
        pids = (conn1.info.backend_pid, conn2.info.backend_pid)
        wire1, wire2 = pd.FakeWire(), pd.FakeWire()
        results = {}
        errors = []

        def run_beat(key, conn, wire):
            try:
                results[key] = self._beat(
                    conn, self.c5, adapter=wire,
                    window_at=AFTER_HOURS, now=NOW,
                )
            except BaseException as exc:  # noqa: BLE001
                errors.append((key, exc))

        t1 = threading.Thread(target=run_beat, args=("b1", conn1, wire1))
        t2 = threading.Thread(target=run_beat, args=("b2", conn2, wire2))
        t1.start()
        t2.start()
        try:
            deadline = time.monotonic() + 15.0
            seen_both = False
            while time.monotonic() < deadline:
                waiting = self.conn.execute(
                    "SELECT count(*) FROM pg_stat_activity "
                    "WHERE pid = ANY(%s) AND state = 'active' "
                    "  AND wait_event_type = 'Lock'",
                    (list(pids),),
                ).fetchone()[0]
                if waiting == 2:
                    seen_both = True
                    break
                time.sleep(0.02)
            self.assertTrue(
                seen_both,
                "did not observe both concurrent worker beats waiting on the page lock",
            )
        finally:
            locker.rollback()
            t1.join(timeout=30)
            t2.join(timeout=30)

        self.assertEqual(errors, [], errors)
        self.assertEqual(results["b1"]["errors"], {}, results)
        self.assertEqual(results["b2"]["errors"], {}, results)

        self.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (self.c5,))
        self.assertEqual(
            self.conn.execute(
                "SELECT count(*) FROM spine.pages WHERE tenant_id = %s "
                "  AND page_id = %s AND stale_sealed_at IS NOT NULL",
                (self.c5, self.c5_page),
            ).fetchone()[0],
            1,
        )
        self.assertEqual(
            self.conn.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'page.stale_escalated' "
                "  AND payload->>'page_id' = %s",
                (self.c5, self.c5_page),
            ).fetchone()[0],
            1,
        )
        self.assertEqual(
            self.conn.execute(
                "SELECT count(*) FROM spine.page_deliveries "
                "WHERE tenant_id = %s AND page_id = %s",
                (self.c5, self.c5_page),
            ).fetchone()[0],
            1,
        )
        all_sent = wire1.sent + wire2.sent
        self.assertEqual(len(all_sent), 1, all_sent)
        [(att_id,)] = self.conn.execute(
            "SELECT attempt_id::text FROM spine.page_delivery_attempts "
            "WHERE tenant_id = %s AND page_id = %s AND slot = 'backup'",
            (self.c5, self.c5_page),
        ).fetchall()
        self.assertEqual(
            all_sent,
            [(EP_RACE_BACKUP,
              page_delivery.BACKUP_BODY.format(page_id=self.c5_page),
              att_id)],
        )

    def test_another_campus_without_backup_seals_none_configured(self):
        wire = pd.FakeWire()
        out = self._beat(self.conn, self.c6, adapter=wire,
                         window_at=AFTER_HOURS, now=NOW)
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(wire.sent, [])
        self.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (self.c6,))
        seals = self.conn.execute(
            "SELECT payload->>'cascade' FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = 'page.stale_escalated' "
            "  AND payload->>'page_id' = %s",
            (self.c6, self.c6_page_beat),
        ).fetchall()
        self.assertEqual(seals, [("none_configured",)])

    def test_database_guard_eh_page_fact_as_spine_app_and_owner(self):
        app_dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
        app_conn = psycopg.connect(app_dsn, autocommit=True)
        self.addCleanup(app_conn.close)
        self.assertEqual(
            app_conn.execute("SELECT current_user").fetchone()[0], "spine_app"
        )

        def stage_probe(conn, tenant_id: str, page_id: str, payload_builder,
                        expect_refused: bool):
            with self.assertRaises(_Rolled) if not expect_refused else self.assertRaises(psycopg.Error) as ctx:
                with conn.transaction():
                    conn.execute("SELECT set_config('app.tenant_id', %s, true)",
                                 (tenant_id,))
                    row = conn.execute(
                        "UPDATE spine.pages SET stale_sealed_at = now() "
                        "WHERE tenant_id = %s AND page_id = %s "
                        "RETURNING card_id, subject_id, ack_deadline",
                        (tenant_id, page_id),
                    ).fetchone()
                    card_id, subject_id, ack_deadline = row
                    payload = payload_builder(str(subject_id), ack_deadline)
                    conn.execute(
                        "INSERT INTO spine.event_staging "
                        "(tenant_id, card_id, literal, payload) "
                        "VALUES (%s, %s, 'page.stale_escalated', %s)",
                        (tenant_id, card_id, json.dumps(payload)),
                    )
                    conn.execute("SET CONSTRAINTS ALL IMMEDIATE")
                    if not expect_refused:
                        raise _Rolled()
            if expect_refused:
                self.assertEqual(ctx.exception.sqlstate, "23514")
                self.assertEqual(ctx.exception.diag.constraint_name,
                                 "eh_page_binding")

        def mk_payload(pid: str, cascade=None, extra=None, drop_cascade=False):
            def build(subject_id: str, ack_deadline):
                obj = {
                    "page_id": pid,
                    "subject_kind": "emergency_handoff",
                    "subject_id": subject_id,
                    "ack_deadline": ack_deadline.isoformat(),
                    "_actor": {"type": "system_job", "ref": "paging.sweep"},
                }
                if not drop_cascade:
                    obj["cascade"] = cascade
                if extra:
                    obj.update(extra)
                return obj
            return build

        # C6g never named a backup (while sibling C7 does): `backup` refused as
        # spine_app AND as owner (postgres, bypassing RLS).
        stage_probe(app_conn, self.c6g, self.c6g_page_guard,
                    mk_payload(self.c6g_page_guard, cascade="backup"), True)
        stage_probe(self.conn, self.c6g, self.c6g_page_guard,
                    mk_payload(self.c6g_page_guard, cascade="backup"), True)
        # C6g admits `none_configured`.
        stage_probe(app_conn, self.c6g, self.c6g_page_guard,
                    mk_payload(self.c6g_page_guard, cascade="none_configured"),
                    False)

        # C7 named a backup: admits `backup` and `none_configured`; refuses
        # `noc`, missing `cascade`, and an extra key.
        stage_probe(app_conn, self.c7, self.c7_page_guard,
                    mk_payload(self.c7_page_guard, cascade="backup"), False)
        stage_probe(app_conn, self.c7, self.c7_page_guard,
                    mk_payload(self.c7_page_guard, cascade="none_configured"),
                    False)
        stage_probe(app_conn, self.c7, self.c7_page_guard,
                    mk_payload(self.c7_page_guard, cascade="noc"), True)
        stage_probe(app_conn, self.c7, self.c7_page_guard,
                    mk_payload(self.c7_page_guard, drop_cascade=True), True)
        stage_probe(app_conn, self.c7, self.c7_page_guard,
                    mk_payload(self.c7_page_guard, cascade="backup",
                               extra={"extra": 1}), True)

    def test_concurrent_ack_during_stale_arm_skips_quietly_for_both_subjects(self):
        _set_tenant(self.conn, self.c9)
        d0, d1, d2 = [
            self.conn.execute(
                "SELECT ack_deadline FROM spine.pages "
                "WHERE tenant_id = %s AND page_id = %s",
                (self.c9, pid),
            ).fetchone()[0]
            for pid in (self.c9_p0, self.c9_p1_em, self.c9_p2_esc)
        ]
        self.assertLess(d0, d1)
        self.assertLess(d1, d2)

        locker_ep = psycopg.connect(db_util.DSN, autocommit=False)
        self.addCleanup(locker_ep.close)
        self.addCleanup(locker_ep.rollback)
        locker_ep.execute("SELECT set_config('app.tenant_id', %s, false)", (self.c9,))
        locker_ep.execute(
            "SELECT 1 FROM spine.emergency_handoffs "
            "WHERE tenant_id = %s AND episode_id = %s FOR UPDATE",
            (self.c9, self.c9_ep),
        )

        locker_p0 = psycopg.connect(db_util.DSN, autocommit=False)
        self.addCleanup(locker_p0.close)
        self.addCleanup(locker_p0.rollback)
        locker_p0.execute("SELECT set_config('app.tenant_id', %s, false)", (self.c9,))
        locker_p0.execute(
            "SELECT 1 FROM spine.pages WHERE tenant_id = %s AND page_id = %s "
            "FOR UPDATE",
            (self.c9, self.c9_p0),
        )

        beat_conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(beat_conn.close)
        _set_tenant(beat_conn, self.c9)
        beat_pid = beat_conn.info.backend_pid
        wire = pd.FakeWire()
        box = {}

        def run_beat():
            try:
                box["out"] = self._beat(
                    beat_conn, self.c9, adapter=wire,
                    window_at=AFTER_HOURS, now=NOW,
                )
            except BaseException as exc:  # noqa: BLE001
                box["exc"] = exc

        t = threading.Thread(target=run_beat, daemon=True)
        t.start()
        try:
            deadline = time.monotonic() + 15.0
            paused = False
            while time.monotonic() < deadline:
                row = self.conn.execute(
                    "SELECT wait_event_type, query FROM pg_stat_activity "
                    "WHERE pid = %s AND state = 'active'",
                    (beat_pid,),
                ).fetchone()
                if (row and row[0] == "Lock"
                        and "UPDATE spine.pages" in (row[1] or "")):
                    paused = True
                    break
                time.sleep(0.02)
            self.assertTrue(
                paused,
                "_stale_arm did not pause on locked c9_p0 after emergency handoff pass",
            )
            locker_ep.rollback()

            with self._tenant_env(self.c9):
                self._sign_in(self.c9_oncall)
                r1 = self.client.post(
                    f"/api/console/pages/{self.c9_p1_em}/acknowledge", json={}
                )
                self.assertEqual(r1.status_code, 200, r1.text)
                r2 = self.client.post(
                    f"/api/console/pages/{self.c9_p2_esc}/acknowledge", json={}
                )
                self.assertEqual(r2.status_code, 200, r2.text)
        finally:
            locker_ep.rollback()
            locker_p0.rollback()
            t.join(timeout=30)

        self.assertNotIn("exc", box, f"beat raised after concurrent ack: {box.get('exc')!r}")
        out = box["out"]
        self.assertEqual(out["errors"], {}, out)
        self.assertGreaterEqual(out["emergency_handoff"]["contention"], 1, out)
        self.assertEqual(out["emergency_handoff"]["pages"]["stale"], 0, out)
        self.assertEqual(out["page"]["stale_pages"], 1, out)

        _set_tenant(self.conn, self.c9)
        for pid in (self.c9_p1_em, self.c9_p2_esc):
            state_row = self.conn.execute(
                "SELECT acked_at IS NOT NULL, stale_sealed_at IS NOT NULL "
                "FROM spine.pages WHERE tenant_id = %s AND page_id = %s",
                (self.c9, pid),
            ).fetchone()
            self.assertEqual(state_row, (True, False), (pid, state_row))
            events = [
                r[0] for r in self.conn.execute(
                    "SELECT literal FROM spine.event_staging "
                    "WHERE tenant_id = %s AND payload->>'page_id' = %s "
                    "ORDER BY staging_seq",
                    (self.c9, pid),
                ).fetchall()
            ]
            self.assertIn("page.acknowledged", events, (pid, events))
            self.assertNotIn("page.stale_escalated", events, (pid, events))

        p0_sealed = self.conn.execute(
            "SELECT stale_sealed_at IS NOT NULL FROM spine.pages "
            "WHERE tenant_id = %s AND page_id = %s",
            (self.c9, self.c9_p0),
        ).fetchone()[0]
        self.assertTrue(p0_sealed)
        [(att_id,)] = self.conn.execute(
            "SELECT attempt_id::text FROM spine.page_delivery_attempts "
            "WHERE tenant_id = %s AND page_id = %s AND slot = 'backup'",
            (self.c9, self.c9_p0),
        ).fetchall()
        self.assertEqual(
            wire.sent,
            [(EP_MOVE_BACKUP,
              page_delivery.BACKUP_BODY.format(page_id=self.c9_p0),
              att_id)],
        )


if __name__ == "__main__":
    unittest.main()
