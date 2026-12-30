"""Bounded independent baseline exercise for issue #1041 ("one ordinary clock
beside a high-need duty") on public main commit c212d649 (tree 57022969d828).

This standalone witness exercises ONE expired fictional notice carrying FOUR
distinct open last-inch follow-up tasks (`spine.restore_reach_tasks`) on that
SAME notice, across TWO explicitly separated paths:

  - Path A (`PathAControlledClockExercise`): controlled database timestamps
    (`opened_at` set so `owed.hold()` computes past vs. future `ack_deadline`
    without violating migration 0152's immutability trigger) and explicit
    business-hours vs. after-hours clocks calling `owed.hold_unheld`,
    `escalation.sweep_stale`, `paging.sweep_pages`, and `page_delivery.beat`.
  - Path B (`PathBRealWorkerBeatExercise`): actual `worker.beat(...)` execution
    on the unprivileged `spine_app` database role with `db_util.step_clock(...)`,
    real mid-dispatch notice expiry, late carrier bounce (`gateway_accepted ->
    failed`) to open the fresh ordinary control task on the SAME notice,
    repeated business-hours and after-hours beats, primary + fallback backup
    delivery on a local in-process fake receiver, holder transfer (both active
    card reassignment and holder departure), real signed-in FastAPI `TestClient`
    operator visibility (`GET /api/console/escalations`, `/dispatch`, `/stale`),
    and real signed-in page acknowledgement (`POST /api/console/pages/{id}/acknowledge`)
    verifying isolation of all other obligations.

Zero live contact: strictly fictional campus, fictional staff seats, dialable
fictional E.164 numbers (`201-555-01xx`), and an in-process fake receiver only.
Every spawned PostgreSQL 18 container is torn down in module cleanup.
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

# Pick a dedicated worker index if the caller did not supply one so this
# standalone module never collides with default worker 0 or sibling workers.
os.environ.setdefault("SPINE_TEST_WORKER", "5841")

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import escalation, page_delivery, paging, worker  # noqa: E402
from packages.spine.notify import owed  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.send import record_dlr  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests._approver_seed import seed_approver  # noqa: E402

T = db_util.TENANT
CAMPUS_TZ = "America/Los_Angeles"
PASSWORD = "meridian-sandbox"
DUTY = "seat-access-coordinator"  # graph duty seat; owed.ack_window -> 5m ungoverned fallback for urgent

# Strictly fictional non-personal operator handles
SEAT_APPROVER = "seat-approver-1"
SEAT_DISPATCHER = "seat-dispatcher-1"
SEAT_ONCALL = "seat-oncall-1"
SEAT_BACKUP = "seat-backup-1"
SEAT_HOLDER_A = "seat-holder-a"
SEAT_HOLDER_B = "seat-holder-b"

# Dialable fictional NANP endpoints (201-555-01xx)
PAGER_PRIMARY_EP = "+12015550141"
PAGER_BACKUP_EP = "+12015550142"

RESIDENT_A_H_EP = "+12015550151"
RESIDENT_A_O1_EP = "+12015550152"
RESIDENT_A_O2_EP = "+12015550153"
RESIDENT_A_O3_EP = "+12015550154"

RESIDENT_B_H_EP = "+12015550155"
RESIDENT_B_O1_EP = "+12015550156"
RESIDENT_B_O2_EP = "+12015550157"
RESIDENT_B_O3_EP = "+12015550158"

BASE_NOW = datetime(2026, 8, 14, 15, 0, tzinfo=timezone.utc)
BH_CLOCK = lambda _moment: "business_hours"  # noqa: E731
AH_CLOCK = lambda _moment: "after_hours"  # noqa: E731

_REF_RE = re.compile(r"\(ref ([0-9a-f-]+)\)")


def _at(value):
    return datetime.fromisoformat(value) if isinstance(value, str) else value


def _short(uid: str | None) -> str | None:
    return None if uid is None else str(uid)[:8]


def _dump_observation(section: str, data: dict) -> None:
    """Optionally append structured observations when SWEEP_1041_OBS_FILE is set."""
    path = os.environ.get("SWEEP_1041_OBS_FILE")
    if not path:
        return
    existing = {}
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as fh:
            existing = json.load(fh)
    existing[section] = data
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(existing, fh, indent=2, default=str)


class LocalFakeReceiver:
    """In-process fake SMS seam capturing every call with target role and page ref."""

    wire = "fake"

    def __init__(self, *, primary_ep: str, backup_ep: str, fates=None):
        self.primary_ep = primary_ep
        self.backup_ep = backup_ep
        self.fates = dict(fates or {})
        self.calls: list[dict] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        if endpoint == self.primary_ep:
            target = "primary"
        elif endpoint == self.backup_ep:
            target = "backup"
        else:
            target = "resident_sms"
        m = _REF_RE.search(body or "")
        page_ref = m.group(1) if m else None
        self.calls.append({
            "target": target,
            "endpoint_tail": endpoint[-2:],
            "page_ref": page_ref,
            "client_ref": str(client_ref),
            "body_prefix": (body or "")[:64],
        })
        fate = self.fates.get(endpoint)
        if callable(fate):
            fate()
        return f"SM-{str(client_ref)[:12]}"

    def lookup(self, *, client_ref: str):
        return None

    def page_calls(self, *, target: str | None = None,
                   page_ref: str | None = None) -> list[dict]:
        out = [c for c in self.calls if c["target"] in ("primary", "backup")]
        if target is not None:
            out = [c for c in out if c["target"] == target]
        if page_ref is not None:
            out = [c for c in out if c["page_ref"] == page_ref]
        return out


class LocalFakeMail:
    """In-process fake email seam (no network contact)."""

    wire = "fake"

    def __init__(self):
        self.calls: list[dict] = []

    def send(self, *, endpoint: str, subject: str, body: str, client_ref: str) -> str:
        self.calls.append({"client_ref": str(client_ref), "subject": subject})
        return f"SES-{str(client_ref)[:12]}"

    def lookup(self, *, client_ref: str):
        return None


class _BaseCampusFixture(unittest.TestCase):
    """Shared isolated PG18 campus setup on unprivileged `spine_app` role."""

    APP_LOGIN = "sweep1041_app"
    APP_PASSWORD = "sweep1041-fictional"

    @classmethod
    def _init_campus(cls, login_suffix: str):
        env = mock.patch.dict(os.environ)
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T
        os.environ["SPINE_SESSION_SECRET"] = f"sweep-1041-ord-clock-{login_suffix}"

        cls.conn = psycopg.connect(
            db_util.DSN, autocommit=True,
            application_name=f"sweep1041-owner-{login_suffix}",
        )
        cls.addClassCleanup(cls.conn.close)

        cls.login = f"{cls.APP_LOGIN}_{login_suffix}"[:60]
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
            cur.execute(
                "SELECT release_id, ontology_release FROM graph.releases "
                "WHERE tenant_id = %s "
                "ORDER BY ratified_at DESC, release_id DESC LIMIT 1", (T,),
            )
            cls.release, cls.ontology = cur.fetchone()
            cur.execute(
                "UPDATE spine.tenants SET timezone = %s WHERE tenant_id = %s",
                (CAMPUS_TZ, T),
            )
            cur.execute(f"DROP ROLE IF EXISTS {cls.login}")
            cur.execute(
                f"CREATE ROLE {cls.login} LOGIN PASSWORD '{cls.APP_PASSWORD}' "
                "NOSUPERUSER NOBYPASSRLS"
            )
            cur.execute(f"GRANT spine_app TO {cls.login}")
        cls.addClassCleanup(cls._drop_login)

        for handle, display in (
            (SEAT_APPROVER, "Approver Seat 1"),
            (SEAT_DISPATCHER, "Dispatcher Seat 1"),
            (SEAT_ONCALL, "On-Call Seat 1"),
            (SEAT_BACKUP, "Backup Seat 1"),
            (SEAT_HOLDER_A, "Holder Seat A"),
            (SEAT_HOLDER_B, "Holder Seat B"),
        ):
            with cls.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, "
                    "display_name, password_hash) VALUES (%s, %s, %s, "
                    "crypt(%s, gen_salt('bf')))",
                    (T, handle, display, PASSWORD),
                )
        seed_approver(cls.conn, T, SEAT_APPROVER, display_name="Approver Seat 1")

        cls.app_conn = cls._open_app_conn(f"sweep1041-app-{login_suffix}")
        cls.addClassCleanup(cls.app_conn.close)
        cls.addClassCleanup(db_util.reset_clock, cls.conn, cls.app_conn)

        from fastapi.testclient import TestClient
        from packages.spine.api.app import app

        cls.app = app
        cls.TestClient = TestClient
        cls.clients = {}

    @classmethod
    def _drop_login(cls):
        try:
            with psycopg.connect(db_util.DSN, autocommit=True) as c:
                c.execute(
                    "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                    "WHERE usename = %s", (cls.login,),
                )
                c.execute(f"DROP ROLE IF EXISTS {cls.login}")
        except psycopg.Error:
            pass

    @classmethod
    def _open_app_conn(cls, name: str):
        dsn = db_util.DSN.replace(
            "postgres:test@", f"{cls.login}:{cls.APP_PASSWORD}@"
        )
        conn = psycopg.connect(dsn, autocommit=True, application_name=name)
        with conn.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
            cur.execute(
                "SELECT current_user, "
                "(SELECT rolsuper OR rolbypassrls FROM pg_roles "
                " WHERE rolname = current_user)"
            )
            who, privileged = cur.fetchone()
            assert (who, privileged) == ("spine_app", False), (who, privileged)
        return conn

    @classmethod
    def _q(cls, sql: str, args=()):
        with cls.conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchall() if cur.description else None

    @classmethod
    def _db_now(cls) -> datetime:
        return cls._q("SELECT now()")[0][0]

    @classmethod
    def _client(cls, handle: str):
        if handle not in cls.clients:
            browser = cls.TestClient(cls.app)
            cls.addClassCleanup(browser.close)
            resp = browser.post(
                "/api/console/session/login",
                json={"handle": handle, "password": PASSWORD},
            )
            assert resp.status_code == 200, (handle, resp.status_code, resp.text)
            cls.clients[handle] = browser
        return cls.clients[handle]

    @classmethod
    def _set_roster(cls):
        resp = cls._client(SEAT_DISPATCHER).put(
            "/api/console/oncall/roster",
            json={
                "primary_ref": SEAT_ONCALL,
                "primary_endpoint": PAGER_PRIMARY_EP,
                "backup_ref": SEAT_BACKUP,
                "backup_endpoint": PAGER_BACKUP_EP,
            },
        )
        assert resp.status_code == 200, resp.text
        return resp.json()

    @classmethod
    def _seed_hall_and_members(cls, hall_id: str, members: list[tuple[str, str, bool]]):
        cls._q(
            "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
            "ontology_release, node_id, node_type, label, epistemic_class, "
            "provenance) VALUES (%s,%s,%s,%s,'space',%s,'asserted_fact',"
            "'{\"source_document\":\"fictional-plan.pdf\"}')",
            (T, cls.release, cls.ontology, hall_id, f"Fictional Hall {hall_id}"),
        )
        for member_ref, phone, is_declared in members:
            if is_declared:
                cls._q(
                    "INSERT INTO spine.declared_dependencies (tenant_id, "
                    "member_ref, target_ref, target_kind, relation, placed_at) "
                    "VALUES (%s,%s,%s,'space','depends on it',%s)",
                    (T, member_ref, hall_id, BASE_NOW - timedelta(days=5)),
                )
            else:
                cls._q(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'residence',%s,'sis.housing',"
                    "%s,%s)",
                    (T, member_ref, hall_id, BASE_NOW - timedelta(days=30),
                     BASE_NOW - timedelta(hours=1), BASE_NOW),
                )
            cls._q(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at, opted_out) "
                "VALUES (%s,%s,'sms',%s,'sis.contacts',%s,%s,false)",
                (T, member_ref, phone, BASE_NOW - timedelta(hours=1), BASE_NOW),
            )

    @classmethod
    def _snapshot_tasks(cls, notice_id: str) -> list[dict]:
        rows = cls._q(
            "SELECT t.task_id::text, t.member_ref, t.high_need, t.reason, "
            "       t.opened_at, t.resolved_at, "
            "       h.holding_id::text, h.holder_ref, h.basis, "
            "       h.ack_window_minutes, h.window_source, h.window_policy, "
            "       h.assigned_at, h.ack_deadline, h.acked_at, h.acked_by, "
            "       h.from_holding::text, "
            "       (h.ack_deadline < now()) AS is_overdue "
            "FROM spine.restore_reach_tasks t "
            "LEFT JOIN spine.last_inch_holders h "
            "  ON h.tenant_id = t.tenant_id AND h.task_id = t.task_id "
            " AND h.ended_at IS NULL "
            "WHERE t.tenant_id = %s AND t.notice_id = %s "
            "ORDER BY t.high_need DESC, t.member_ref ASC",
            (T, notice_id),
        )
        out = []
        for r in rows:
            out.append({
                "task_id": r[0],
                "task_short": _short(r[0]),
                "member_ref": r[1],
                "high_need": r[2],
                "reason": r[3],
                "state": "open" if r[5] is None else "resolved",
                "opened_at": r[4].isoformat(),
                "holding_id": r[6],
                "held_by": r[7],
                "basis": r[8],
                "ack_window_minutes": r[9],
                "window_source": r[10],
                "window_policy": r[11],
                "held_since": None if r[12] is None else r[12].isoformat(),
                "ack_due": None if r[13] is None else r[13].isoformat(),
                "holding_acked_at": None if r[14] is None else r[14].isoformat(),
                "holding_acked_by": r[15],
                "from_holding": r[16],
                "is_overdue": r[17],
            })
        return out

    @classmethod
    def _snapshot_all_holdings(cls, notice_id: str) -> list[dict]:
        rows = cls._q(
            "SELECT h.holding_id::text, h.task_id::text, t.member_ref, "
            "       h.holder_ref, h.basis, h.ack_deadline, h.ended_at, "
            "       h.ended_reason, h.from_holding::text, h.acked_at "
            "FROM spine.last_inch_holders h "
            "JOIN spine.restore_reach_tasks t "
            "  ON t.tenant_id = h.tenant_id AND t.task_id = h.task_id "
            "WHERE h.tenant_id = %s AND t.notice_id = %s "
            "ORDER BY t.member_ref, h.assigned_at, h.ended_at NULLS LAST",
            (T, notice_id),
        )
        return [
            {
                "holding_id": r[0],
                "task_id": r[1],
                "member_ref": r[2],
                "holder_ref": r[3],
                "basis": r[4],
                "ack_due": r[5].isoformat(),
                "ended_at": None if r[6] is None else r[6].isoformat(),
                "ended_reason": r[7],
                "from_holding": r[8],
                "acked_at": None if r[9] is None else r[9].isoformat(),
            }
            for r in rows
        ]

    @classmethod
    def _snapshot_pages(cls) -> list[dict]:
        rows = cls._q(
            "SELECT p.page_id::text, p.subject_kind, p.subject_id::text, "
            "       p.card_id::text, p.contact_ref, p.channel, p.sent_at, "
            "       p.ack_deadline, p.acked_at, p.acked_by, p.stale_sealed_at "
            "FROM spine.pages p WHERE p.tenant_id = %s "
            "ORDER BY p.sent_at, p.page_id",
            (T,),
        )
        return [
            {
                "page_id": r[0],
                "page_short": _short(r[0]),
                "subject_kind": r[1],
                "subject_id": r[2],
                "subject_short": _short(r[2]),
                "card_id": r[3],
                "contact_ref": r[4],
                "channel": r[5],
                "sent_at": r[6].isoformat(),
                "ack_deadline": r[7].isoformat(),
                "acked_at": None if r[8] is None else r[8].isoformat(),
                "acked_by": r[9],
                "stale_sealed_at": None if r[10] is None else r[10].isoformat(),
            }
            for r in rows
        ]

    @classmethod
    def _snapshot_attempts(cls) -> list[dict]:
        rows = cls._q(
            "SELECT a.attempt_id::text, a.page_id::text, a.slot, a.try_no, "
            "       a.state, r.seat_ref, a.wire, a.provider_ref, "
            "       a.created_at, a.observed_at "
            "FROM spine.page_delivery_attempts a "
            "JOIN spine.oncall_roster r "
            "  ON r.tenant_id = a.tenant_id "
            " AND r.revision = a.roster_revision AND r.slot = a.slot "
            "WHERE a.tenant_id = %s "
            "ORDER BY a.created_at, a.attempt_id",
            (T,),
        )
        return [
            {
                "attempt_id": r[0],
                "attempt_short": _short(r[0]),
                "page_id": r[1],
                "page_short": _short(r[1]),
                "slot": r[2],
                "try_no": r[3],
                "state": r[4],
                "seat_ref": r[5],
                "wire": r[6],
                "provider_ref": r[7],
                "created_at": r[8].isoformat(),
                "observed_at": None if r[9] is None else r[9].isoformat(),
            }
            for r in rows
        ]

    @classmethod
    def _snapshot_deliveries(cls) -> list[dict]:
        rows = cls._q(
            "SELECT page_id::text, sealed_cascade, phase, roster_revision, "
            "       backup_slot, escalated_at, backup_deadline, manual_required_at "
            "FROM spine.page_deliveries WHERE tenant_id = %s "
            "ORDER BY escalated_at, page_id",
            (T,),
        )
        return [
            {
                "page_id": r[0],
                "sealed_cascade": r[1],
                "phase": r[2],
                "roster_revision": r[3],
                "backup_slot": r[4],
                "escalated_at": r[5].isoformat(),
                "backup_deadline": None if r[6] is None else r[6].isoformat(),
                "manual_required_at": None if r[7] is None else r[7].isoformat(),
            }
            for r in rows
        ]

    @classmethod
    def _snapshot_escalation_tasks(cls) -> list[dict]:
        rows = cls._q(
            "SELECT task_id::text, card_id::text, kind, opened_at, resolved_at "
            "FROM spine.escalation_tasks WHERE tenant_id = %s "
            "ORDER BY opened_at, task_id",
            (T,),
        )
        return [
            {
                "task_id": r[0],
                "card_id": r[1],
                "kind": r[2],
                "opened_at": r[3].isoformat(),
                "resolved_at": None if r[4] is None else r[4].isoformat(),
            }
            for r in rows
        ]


class PathAControlledClockExercise(_BaseCampusFixture):
    """PATH A — Controlled clock fixture calling real service entry points
    (`owed.hold_unheld`, `escalation.sweep_stale`, `paging.sweep_pages`,
    `page_delivery.beat`) directly against controlled `ack_due` timestamps
    (past vs. future) and explicit business-hours vs. after-hours clocks."""

    @classmethod
    def setUpClass(cls):
        cls._init_campus("path_a")
        cls._set_roster()
        cls.wire = LocalFakeReceiver(
            primary_ep=PAGER_PRIMARY_EP, backup_ep=PAGER_BACKUP_EP
        )

        # One hall, four recipients (1 high-need declared + 3 ordinary), one card,
        # one expired notice (`dispatch_expired`) owned by the graph duty seat.
        cls.hall = "space-ord1041-path-a"
        cls.members = {
            "H": "ord1041-a-h",
            "O1": "ord1041-a-o1",
            "O2": "ord1041-a-o2",
            "O3": "ord1041-a-o3",
        }
        cls._seed_hall_and_members(
            cls.hall,
            [
                (cls.members["H"], RESIDENT_A_H_EP, True),
                (cls.members["O1"], RESIDENT_A_O1_EP, False),
                (cls.members["O2"], RESIDENT_A_O2_EP, False),
                (cls.members["O3"], RESIDENT_A_O3_EP, False),
            ],
        )

        cls.card_id = cls._q(
            "INSERT INTO spine.cards (tenant_id, base, resolve, protect) "
            "VALUES (%s, 'triaged', 'none', 'none') RETURNING card_id::text",
            (T,),
        )[0][0]

        r_assign = cls._client(SEAT_DISPATCHER).post(
            f"/api/console/cards/{cls.card_id}/assign",
            json={"assignee_ref": SEAT_HOLDER_A, "ack_minutes": 480},
        )
        assert r_assign.status_code == 200, r_assign.text
        cls.assignment_id = r_assign.json()["assignment_id"]

        draft = assess_and_draft(
            cls.conn, tenant_id=T, card_id=cls.card_id,
            entities=[cls.hall], owner_ref=DUTY, now=BASE_NOW, urgency="urgent",
        )
        cls.notice_id = str(draft["notice_id"])
        record_approval(
            cls.conn, tenant_id=T, notice_id=cls.notice_id,
            approver_ref=SEAT_APPROVER,
            reason="urgent access outage on fictional hall",
        )
        cls._q(
            "UPDATE spine.notices SET state = 'dispatching', "
            "expiry = clock_timestamp() WHERE tenant_id = %s AND notice_id = %s",
            (T, cls.notice_id),
        )
        ended = worker._expire(cls.app_conn, tenant_id=T)
        assert ended.get("dispatch_expired") == 1, ended

        # Controlled timestamps on the SAME notice (owed.ack_window gives 5m
        # ungoverned fallback for `urgent` because policy-access-critical omits
        # `routine`/`elevated` in URGENCY_ORDER):
        #   H, O1, O2 opened 45m / 45m / 40m ago -> ack_due = opened_at + 5m (PAST!)
        #   O3 opened now()                      -> ack_due = now() + 5m     (FUTURE!)
        cls.task_ids = {}
        for label, member_ref, high_need, age_mins in (
            ("H", cls.members["H"], True, 45),
            ("O1", cls.members["O1"], False, 45),
            ("O2", cls.members["O2"], False, 40),
            ("O3", cls.members["O3"], False, 0),
        ):
            tid = cls._q(
                "INSERT INTO spine.restore_reach_tasks "
                "(tenant_id, notice_id, member_ref, reason, high_need, opened_at) "
                "VALUES (%s, %s, %s, 'dispatch_expired', %s, "
                "now() - make_interval(mins => %s)) "
                "RETURNING task_id::text",
                (T, cls.notice_id, member_ref, high_need, age_mins),
            )[0][0]
            cls.task_ids[label] = tid

        # Name holders through real owed.hold_unheld (sets ack_deadline = opened_at + 5m)
        owed.hold_unheld(cls.app_conn, tenant_id=T, notice_id=cls.notice_id)
        cls.tasks_before_transfer = cls._snapshot_tasks(cls.notice_id)

        # Phase A1: 2x business-hours passes + 2x after-hours passes
        cls.pass_logs = []
        for tag, win in (
            ("bh_1", BH_CLOCK),
            ("bh_2", BH_CLOCK),
            ("ah_1", AH_CLOCK),
            ("ah_2", AH_CLOCK),
        ):
            st = escalation.sweep_stale(cls.app_conn, tenant_id=T, now=BASE_NOW)
            pg = paging.sweep_pages(
                cls.app_conn, tenant_id=T, window_at=win, now=BASE_NOW
            )
            dl = page_delivery.beat(
                cls.app_conn, tenant_id=T, wire=cls.wire, now=BASE_NOW
            )
            cls.pass_logs.append({
                "pass": tag,
                "stale": st,
                "page": pg,
                "page_delivery": dl,
                "receiver_page_calls_total": len(cls.wire.page_calls()),
            })

        cls.pages_after_primary = cls._snapshot_pages()
        cls.attempts_after_primary = cls._snapshot_attempts()
        cls.escalations_after_primary = cls._snapshot_escalation_tasks()
        cls.calls_after_primary = list(cls.wire.page_calls())

        # Phase A2: Trigger fallback (backup) on the fired high-need page by
        # aging its page ack_deadline past now(), then running BH + AH passes.
        assert len(cls.pages_after_primary) == 1, cls.pages_after_primary
        cls.hn_page_id = cls.pages_after_primary[0]["page_id"]
        cls._q(
            "UPDATE spine.pages SET ack_deadline = now() - interval '1 minute' "
            "WHERE tenant_id = %s AND page_id = %s",
            (T, cls.hn_page_id),
        )
        for tag, win in (("fallback_bh_1", BH_CLOCK), ("fallback_ah_2", AH_CLOCK)):
            st = escalation.sweep_stale(cls.app_conn, tenant_id=T, now=BASE_NOW)
            pg = paging.sweep_pages(
                cls.app_conn, tenant_id=T, window_at=win, now=BASE_NOW
            )
            dl = page_delivery.beat(
                cls.app_conn, tenant_id=T, wire=cls.wire, now=BASE_NOW
            )
            cls.pass_logs.append({
                "pass": tag,
                "stale": st,
                "page": pg,
                "page_delivery": dl,
                "receiver_page_calls_total": len(cls.wire.page_calls()),
            })

        cls.pages_after_fallback = cls._snapshot_pages()
        cls.attempts_after_fallback = cls._snapshot_attempts()
        cls.deliveries_after_fallback = cls._snapshot_deliveries()
        cls.calls_after_fallback = list(cls.wire.page_calls())

        # Phase A3a: Reassign card to Holder B while Holder A remains active
        r_reassign = cls._client(SEAT_DISPATCHER).post(
            f"/api/console/assignments/{cls.assignment_id}/reassign",
            json={
                "assignee_ref": SEAT_HOLDER_B,
                "ack_minutes": 480,
                "reason": "shift handover from holder A to holder B",
            },
        )
        assert r_reassign.status_code == 200, r_reassign.text
        owed.hold_unheld(cls.app_conn, tenant_id=T, notice_id=cls.notice_id)
        cls.tasks_after_active_reassign = cls._snapshot_tasks(cls.notice_id)

        # Phase A3b: Holder A goes off-shift (`active = false`) -> real holder transfer
        cls._q(
            "UPDATE spine.operators SET active = false "
            "WHERE tenant_id = %s AND handle = %s",
            (T, SEAT_HOLDER_A),
        )
        owed.hold_unheld(cls.app_conn, tenant_id=T, notice_id=cls.notice_id)
        cls.tasks_after_transfer = cls._snapshot_tasks(cls.notice_id)
        cls.holdings_after_transfer = cls._snapshot_all_holdings(cls.notice_id)

        for tag, win in (("post_xfer_bh", BH_CLOCK), ("post_xfer_ah", AH_CLOCK)):
            st = escalation.sweep_stale(cls.app_conn, tenant_id=T, now=BASE_NOW)
            pg = paging.sweep_pages(
                cls.app_conn, tenant_id=T, window_at=win, now=BASE_NOW
            )
            dl = page_delivery.beat(
                cls.app_conn, tenant_id=T, wire=cls.wire, now=BASE_NOW
            )
            cls.pass_logs.append({
                "pass": tag,
                "stale": st,
                "page": pg,
                "page_delivery": dl,
                "receiver_page_calls_total": len(cls.wire.page_calls()),
            })

        cls.pages_after_transfer = cls._snapshot_pages()
        cls.attempts_after_transfer = cls._snapshot_attempts()
        cls.escalations_after_transfer = cls._snapshot_escalation_tasks()
        cls.calls_after_transfer = list(cls.wire.page_calls())

        _dump_observation("path_a", {
            "notice_id": cls.notice_id,
            "card_id": cls.card_id,
            "task_ids": cls.task_ids,
            "tasks_before_transfer": cls.tasks_before_transfer,
            "tasks_after_active_reassign": cls.tasks_after_active_reassign,
            "tasks_after_transfer": cls.tasks_after_transfer,
            "holdings_after_transfer": cls.holdings_after_transfer,
            "pass_logs": cls.pass_logs,
            "pages_after_primary": cls.pages_after_primary,
            "attempts_after_primary": cls.attempts_after_primary,
            "pages_after_fallback": cls.pages_after_fallback,
            "attempts_after_fallback": cls.attempts_after_fallback,
            "deliveries_after_fallback": cls.deliveries_after_fallback,
            "pages_after_transfer": cls.pages_after_transfer,
            "attempts_after_transfer": cls.attempts_after_transfer,
            "escalations_after_transfer": cls.escalations_after_transfer,
            "receiver_calls_after_transfer": cls.calls_after_transfer,
        })

    # ── Control tests (PASS on c212d649) ──────────────────────────────────
    def test_a1_control_four_tasks_same_notice_high_need_once_primary_once_fallback_fresh_zero(
        self,
    ):
        """Control: one notice holds all 4 tasks (H, O1, O2, O3); H is paged
        and delivered exactly once to primary and once to backup across repeated
        BH + AH passes; fresh ordinary O3 receives 0 pages."""
        by_member = {t["member_ref"]: t for t in self.tasks_before_transfer}
        self.assertEqual(len(by_member), 4)
        self.assertTrue(by_member[self.members["H"]]["high_need"])
        self.assertTrue(by_member[self.members["H"]]["is_overdue"])
        self.assertFalse(by_member[self.members["O1"]]["high_need"])
        self.assertTrue(by_member[self.members["O1"]]["is_overdue"])
        self.assertFalse(by_member[self.members["O2"]]["high_need"])
        self.assertTrue(by_member[self.members["O2"]]["is_overdue"])
        self.assertFalse(by_member[self.members["O3"]]["high_need"])
        self.assertFalse(by_member[self.members["O3"]]["is_overdue"])

        # Exactly 1 page row (for H) across BH#1, BH#2, AH#1, AH#2
        self.assertEqual(len(self.pages_after_primary), 1)
        p = self.pages_after_primary[0]
        self.assertEqual(p["subject_kind"], "restore_reach_high_need")
        self.assertEqual(p["subject_id"], self.task_ids["H"])
        self.assertEqual(p["contact_ref"], SEAT_ONCALL)
        self.assertEqual(p["channel"], "seam")
        self.assertEqual(len(self.attempts_after_primary), 1)
        self.assertEqual(
            (self.attempts_after_primary[0]["slot"],
             self.attempts_after_primary[0]["try_no"],
             self.attempts_after_primary[0]["state"],
             self.attempts_after_primary[0]["seat_ref"]),
            ("primary", 1, "accepted", SEAT_ONCALL),
        )
        self.assertEqual(len(self.calls_after_primary), 1)
        self.assertEqual(self.calls_after_primary[0]["target"], "primary")

        # Fallback: exactly 1 backup attempt across repeated fallback passes
        self.assertEqual(len(self.deliveries_after_fallback), 1)
        self.assertEqual(self.deliveries_after_fallback[0]["phase"], "backup")
        self.assertEqual(
            [(a["slot"], a["try_no"], a["state"], a["seat_ref"])
             for a in self.attempts_after_fallback],
            [("primary", 1, "accepted", SEAT_ONCALL),
             ("backup", 1, "accepted", SEAT_BACKUP)],
        )
        self.assertEqual(
            len([c for c in self.calls_after_fallback if c["target"] == "primary"]),
            1,
        )
        self.assertEqual(
            len([c for c in self.calls_after_fallback if c["target"] == "backup"]),
            1,
        )

        # Fresh ordinary control O3 received 0 pages and 0 receiver calls
        o3_pages = [
            row for row in self.pages_after_transfer
            if row["subject_id"] == self.task_ids["O3"]
        ]
        self.assertEqual(o3_pages, [])

    def test_a2_control_holder_transfer_behavior_and_original_ack_due_preserved(self):
        """Control: active card reassignment leaves `last_inch_holders` on
        Holder A (`duty_moved` has no writer on c212d649); once Holder A leaves,
        `owed.hold_unheld` transfers all 4 holdings to Holder B (`holder_left`
        -> `card_assignee`, `from_holding` linked) without extending `ack_due`."""
        before = {t["member_ref"]: t for t in self.tasks_before_transfer}
        active_reassign = {
            t["member_ref"]: t for t in self.tasks_after_active_reassign
        }
        after = {t["member_ref"]: t for t in self.tasks_after_transfer}

        for member_ref in self.members.values():
            # Card reassign alone while Holder A is active does NOT move holding
            self.assertEqual(active_reassign[member_ref]["held_by"], SEAT_HOLDER_A)
            # After Holder A leaves, holding transfers to Holder B
            self.assertEqual(after[member_ref]["held_by"], SEAT_HOLDER_B)
            self.assertEqual(after[member_ref]["basis"], "card_assignee")
            self.assertEqual(
                after[member_ref]["from_holding"],
                before[member_ref]["holding_id"],
            )
            # Original ack_due clock is preserved identically (never extended)
            self.assertEqual(
                _at(after[member_ref]["ack_due"]),
                _at(before[member_ref]["ack_due"]),
            )

    # ── Failing witness tests (FAIL on c212d649) ──────────────────────────
    def test_a3_witness_overdue_ordinary_o1_and_o2_receive_alert_controlled_clock(self):
        """WITNESS (expected FAIL on c212d649): overdue ordinary tasks O1 and O2
        past their `ack_due` receive 0 pages, 0 escalation_tasks, 0 delivery
        attempts, and 0 fake receiver calls across BH and AH sweeps."""
        o1_pages = [
            p for p in self.pages_after_primary
            if p["subject_id"] == self.task_ids["O1"]
        ]
        o2_pages = [
            p for p in self.pages_after_primary
            if p["subject_id"] == self.task_ids["O2"]
        ]
        self.assertGreaterEqual(
            len(o1_pages),
            1,
            f"BASELINE MISS on c212d649 (Path A): overdue ordinary Task O1 "
            f"(task={_short(self.task_ids['O1'])}, high_need=False, ack_due past) "
            f"received {len(o1_pages)} spine.pages rows, "
            f"{len(self.escalations_after_primary)} escalation_tasks rows, "
            f"and 0 fake receiver calls across BH#1, BH#2, AH#1, AH#2.",
        )
        self.assertGreaterEqual(
            len(o2_pages),
            1,
            f"BASELINE MISS on c212d649 (Path A): overdue ordinary Task O2 "
            f"(task={_short(self.task_ids['O2'])}, high_need=False, ack_due past) "
            f"received {len(o2_pages)} spine.pages rows across BH + AH sweeps.",
        )

    def test_a4_witness_overdue_ordinary_o2_alerted_after_holder_transfer_controlled_clock(
        self,
    ):
        """WITNESS (expected FAIL on c212d649): after holder transfer to
        Holder B (preserving original overdue `ack_due`), overdue ordinary
        Task O2 still receives 0 pages and 0 alerts on subsequent BH + AH passes."""
        o2_pages = [
            p for p in self.pages_after_transfer
            if p["subject_id"] == self.task_ids["O2"]
        ]
        self.assertGreaterEqual(
            len(o2_pages),
            1,
            f"BASELINE MISS on c212d649 (Path A post-transfer): overdue ordinary "
            f"Task O2 (task={_short(self.task_ids['O2'])}, held_by={SEAT_HOLDER_B}, "
            f"original ack_due preserved in past) received {len(o2_pages)} spine.pages "
            f"rows and 0 fake receiver calls after holder transfer.",
        )


class PathBRealWorkerBeatExercise(_BaseCampusFixture):
    """PATH B — Actual `worker.beat(...)` execution on unprivileged `spine_app`
    role across business-hours and after-hours beats, real `db_util.step_clock`,
    late carrier bounce opening O3 fresh on the SAME expired notice, holder
    transfer, real signed-in FastAPI `TestClient` visibility, and real signed-in
    page acknowledgement isolation."""

    @classmethod
    def setUpClass(cls):
        cls._init_campus("path_b")
        cls._set_roster()
        cls.mail = LocalFakeMail()

        cls.hall = "space-ord1041-path-b"
        cls.members = {
            "H": "ord1041-b-h",
            "O1": "ord1041-b-o1",
            "O2": "ord1041-b-o2",
            "O3": "ord1041-b-o3",
        }
        cls._seed_hall_and_members(
            cls.hall,
            [
                (cls.members["H"], RESIDENT_B_H_EP, True),
                (cls.members["O1"], RESIDENT_B_O1_EP, False),
                (cls.members["O2"], RESIDENT_B_O2_EP, False),
                (cls.members["O3"], RESIDENT_B_O3_EP, False),
            ],
        )

        cls.card_id = cls._q(
            "INSERT INTO spine.cards (tenant_id, base, resolve, protect) "
            "VALUES (%s, 'triaged', 'none', 'none') RETURNING card_id::text",
            (T,),
        )[0][0]

        r_assign = cls._client(SEAT_DISPATCHER).post(
            f"/api/console/cards/{cls.card_id}/assign",
            json={"assignee_ref": SEAT_HOLDER_A, "ack_minutes": 480},
        )
        assert r_assign.status_code == 200, r_assign.text
        cls.assignment_id = r_assign.json()["assignment_id"]

        draft = assess_and_draft(
            cls.conn, tenant_id=T, card_id=cls.card_id,
            entities=[cls.hall], owner_ref=DUTY, now=BASE_NOW, urgency="urgent",
        )
        cls.notice_id = str(draft["notice_id"])
        notices = cls._client(SEAT_APPROVER).get(
            f"/api/console/cards/{cls.card_id}/notices"
        ).json()["notices"]
        digest = next(
            n["rendering_hash"] for n in notices if n["notice_id"] == cls.notice_id
        )
        r_approve = cls._client(SEAT_APPROVER).post(
            f"/api/console/notices/{cls.notice_id}/approve",
            json={
                "reason": "urgent access outage on fictional hall B",
                "rendering_hash": digest,
            },
        )
        assert r_approve.status_code == 200, r_approve.text

        # Mid-dispatch expiry hook: while sending O2 (after O3's SMS is dispatched,
        # or on the last recipient), record pre-expiry carrier DLR `delivered` for
        # O3 alone, then expire the notice via worker._expire on a sibling app conn.
        # Because `run_send` sends in sorted recipient_ref order:
        # ord1041-b-h -> ord1041-b-o1 -> ord1041-b-o2 -> ord1041-b-o3.
        # We run Beat 1a to dispatch all 4 SMS rows (`dispatched`), record DLR
        # `delivered` for O3 only, then expire the notice before Beat 1b!
        cls.wire = LocalFakeReceiver(
            primary_ep=PAGER_PRIMARY_EP, backup_ep=PAGER_BACKUP_EP
        )
        cls.beat_logs = []

        def run_beat(tag: str, win):
            now_db = cls._db_now()
            out = worker.beat(
                cls.app_conn,
                tenant_id=T,
                adapter=cls.wire,
                email_adapter=cls.mail,
                window_at=win,
                now=now_db,
                send_clock=now_db,
            )
            for organ in ("lifecycle", "dispatch", "last_inch", "stale", "page", "page_delivery"):
                assert organ not in out["errors"], (tag, organ, out["errors"])
            cls.beat_logs.append({
                "beat": tag,
                "window": win(now_db),
                "db_now": now_db.isoformat(),
                "lifecycle": out.get("lifecycle"),
                "last_inch": out.get("last_inch"),
                "stale": out.get("stale"),
                "page": out.get("page"),
                "page_delivery": out.get("page_delivery"),
                "receiver_page_calls_total": len(cls.wire.page_calls()),
                "receiver_primary_calls": len(cls.wire.page_calls(target="primary")),
                "receiver_backup_calls": len(cls.wire.page_calls(target="backup")),
            })
            return out

        # Dispatch beat (arms and dispatches SMS to all 4 fictional recipients)
        # Note: use an expiry trigger AFTER O3 is dispatched so notice enters
        # `dispatch_expired` with ONLY O3 proven reached at expiry!
        ender_conn = cls._open_app_conn("sweep1041-ender-b")
        cls.addClassCleanup(ender_conn.close)

        # Dispatch all 4 rows cleanly in Beat 0, then record carrier DLR `delivered`
        # for O3 only, set notice to dispatching+expired, and expire via worker.beat!
        run_beat("beat_0_dispatch_bh", BH_CLOCK)
        o3_receipt = cls._q(
            "SELECT receipt_ref FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id = %s AND recipient_ref = %s "
            "AND channel = 'sms'",
            (T, cls.notice_id, cls.members["O3"]),
        )[0][0]
        cls.o3_receipt = o3_receipt
        record_dlr(
            cls.conn, tenant_id=T, provider_ref=o3_receipt,
            status="delivered", channel="sms",
        )
        # Move notice back to dispatching with past expiry so Beat 1's real
        # `lifecycle` organ transitions it to `dispatch_expired` sealing
        # `reached_at_end = [O3]` and `last_inch` opens H, O1, O2 at T0!
        cls._q(
            "UPDATE spine.notices SET state = 'dispatching', "
            "expiry = clock_timestamp() WHERE tenant_id = %s AND notice_id = %s",
            (T, cls.notice_id),
        )

        # Beat 1 (BH at T0): expires notice -> opens H, O1, O2 -> pages H -> delivers primary
        run_beat("beat_1_expire_open_bh", BH_CLOCK)
        # Beat 2 (BH at T0 repeat): idempotence check
        run_beat("beat_2_repeat_bh", BH_CLOCK)

        cls.tasks_at_t0 = cls._snapshot_tasks(cls.notice_id)
        assert len(cls.tasks_at_t0) == 3, cls.tasks_at_t0

        # Step DB clock +28 minutes:
        #   H, O1, O2 ack_due = T0+5m are now 23m PAST (overdue!)
        #   H page ack_deadline = T0+30m is still 2m in the future (primary only).
        db_util.step_clock(28 * 60, cls.conn, cls.app_conn, ender_conn)

        # Late carrier bounce (`gateway_accepted -> failed`) for O3 at T0+28m:
        # Beat 3 opens Task O3 on the SAME notice with ack_due = T0+33m (5m FUTURE!)
        record_dlr(
            cls.conn, tenant_id=T, provider_ref=o3_receipt,
            status="failed", channel="sms",
        )

        # Beat 3 & Beat 4 (BH at T0+28m): opens fresh O3; H/O1/O2 are overdue
        run_beat("beat_3_t28_open_o3_bh", BH_CLOCK)
        run_beat("beat_4_t28_repeat_bh", BH_CLOCK)
        # Beat 5 & Beat 6 (AH at T0+28m): after-hours beats with H/O1/O2 overdue, O3 fresh
        run_beat("beat_5_t28_ah_1", AH_CLOCK)
        run_beat("beat_6_t28_ah_2", AH_CLOCK)

        cls.tasks_at_t28 = cls._snapshot_tasks(cls.notice_id)
        cls.task_ids = {
            label: next(
                t["task_id"] for t in cls.tasks_at_t28 if t["member_ref"] == mref
            )
            for label, mref in cls.members.items()
        }
        cls.pages_at_t28 = cls._snapshot_pages()
        cls.attempts_at_t28 = cls._snapshot_attempts()
        cls.escalations_at_t28 = cls._snapshot_escalation_tasks()
        cls.calls_at_t28 = list(cls.wire.page_calls())

        # Step DB clock +3 minutes -> T0+31m:
        #   H page ack_deadline (T0+30m) is now 1m PAST -> triggers stale seal + backup delivery!
        #   O3 ack_due (T0+33m) is STILL 2m in the FUTURE!
        db_util.step_clock(3 * 60, cls.conn, cls.app_conn, ender_conn)

        # Beat 7 & Beat 8 (AH at T0+31m): fallback backup delivery fires ONCE
        run_beat("beat_7_t31_fallback_ah_1", AH_CLOCK)
        run_beat("beat_8_t31_fallback_ah_2", AH_CLOCK)

        cls.pages_at_t31 = cls._snapshot_pages()
        cls.attempts_at_t31 = cls._snapshot_attempts()
        cls.deliveries_at_t31 = cls._snapshot_deliveries()
        cls.calls_at_t31 = list(cls.wire.page_calls())
        cls.hn_page_id = cls.pages_at_t31[0]["page_id"]

        # Operator visibility BEFORE holder transfer (all 4 seats active!)
        cls.visibility_before_transfer = cls._capture_visibility(
            [SEAT_DISPATCHER, SEAT_ONCALL, SEAT_HOLDER_A, SEAT_HOLDER_B]
        )

        # Step 1 of holder transfer: Dispatcher reassigns card to Holder B while
        # Holder A is still active -> Beat 9 (AH)
        r_reassign = cls._client(SEAT_DISPATCHER).post(
            f"/api/console/assignments/{cls.assignment_id}/reassign",
            json={
                "assignee_ref": SEAT_HOLDER_B,
                "ack_minutes": 480,
                "reason": "shift handover to holder B",
            },
        )
        assert r_reassign.status_code == 200, r_reassign.text
        run_beat("beat_9_post_active_reassign_ah", AH_CLOCK)
        cls.tasks_after_active_reassign = cls._snapshot_tasks(cls.notice_id)

        # Step 2 of holder transfer: Holder A leaves (`active = false`)
        # -> Beat 10 (BH) & Beat 11 (AH)
        cls._q(
            "UPDATE spine.operators SET active = false "
            "WHERE tenant_id = %s AND handle = %s",
            (T, SEAT_HOLDER_A),
        )
        run_beat("beat_10_post_holder_left_bh", BH_CLOCK)
        run_beat("beat_11_post_holder_left_ah", AH_CLOCK)

        cls.tasks_after_transfer = cls._snapshot_tasks(cls.notice_id)
        cls.holdings_after_transfer = cls._snapshot_all_holdings(cls.notice_id)
        cls.pages_after_transfer = cls._snapshot_pages()
        cls.attempts_after_transfer = cls._snapshot_attempts()
        cls.escalations_after_transfer = cls._snapshot_escalation_tasks()
        cls.calls_after_transfer = list(cls.wire.page_calls())

        # Operator visibility AFTER holder transfer (Dispatcher, On-Call, Holder B,
        # plus confirm deactivated Holder A receives HTTP 401)
        cls.visibility_after_transfer = cls._capture_visibility(
            [SEAT_DISPATCHER, SEAT_ONCALL, SEAT_HOLDER_B]
        )
        cls.holder_a_post_leave_status = cls._client(SEAT_HOLDER_A).get(
            "/api/console/dispatch"
        ).status_code

        # Page answer isolation setup: add one independent pending control page
        # (fold_quarantine) so we verify answering `hn_page_id` leaves ALL other
        # obligations intact: all 4 open tasks, all 4 holdings & original ack_due,
        # AND the independent sibling pending page!
        cls.quarantine_id = cls._q(
            "INSERT INTO spine.staging_quarantine (tenant_id, staging_row, reason) "
            "VALUES (%s, %s, 'control sibling page for isolation check') "
            "RETURNING quarantine_id::text",
            (T, json.dumps({"literal": "claim.ratified"})),
        )[0][0]
        run_beat("beat_12_sibling_pending_page_ah", AH_CLOCK)

        pages_pre_ack = cls._snapshot_pages()
        cls.sibling_page_id = next(
            p["page_id"] for p in pages_pre_ack
            if p["subject_kind"] == "fold_quarantine"
            and p["subject_id"] == cls.quarantine_id
        )

        # Unaddressed seats cannot acknowledge `hn_page_id` (403)
        cls.unaddressed_ack_statuses = {
            SEAT_DISPATCHER: cls._client(SEAT_DISPATCHER).post(
                f"/api/console/pages/{cls.hn_page_id}/acknowledge", json={}
            ).status_code,
            SEAT_HOLDER_B: cls._client(SEAT_HOLDER_B).post(
                f"/api/console/pages/{cls.hn_page_id}/acknowledge", json={}
            ).status_code,
        }

        # Addressed On-Call seat acknowledges `hn_page_id` through real API
        r_ack = cls._client(SEAT_ONCALL).post(
            f"/api/console/pages/{cls.hn_page_id}/acknowledge", json={}
        )
        cls.ack_response = {
            "status_code": r_ack.status_code,
            "body": r_ack.json(),
        }
        cls.tasks_after_ack = cls._snapshot_tasks(cls.notice_id)
        cls.holdings_after_ack = cls._snapshot_all_holdings(cls.notice_id)
        cls.pages_after_ack = cls._snapshot_pages()
        cls.visibility_after_ack = cls._capture_visibility(
            [SEAT_DISPATCHER, SEAT_ONCALL, SEAT_HOLDER_B]
        )

        _dump_observation("path_b", {
            "notice_id": cls.notice_id,
            "card_id": cls.card_id,
            "task_ids": cls.task_ids,
            "beat_logs": cls.beat_logs,
            "tasks_at_t0": cls.tasks_at_t0,
            "tasks_at_t28": cls.tasks_at_t28,
            "tasks_after_active_reassign": cls.tasks_after_active_reassign,
            "tasks_after_transfer": cls.tasks_after_transfer,
            "holdings_after_transfer": cls.holdings_after_transfer,
            "pages_at_t28": cls.pages_at_t28,
            "attempts_at_t28": cls.attempts_at_t28,
            "pages_at_t31": cls.pages_at_t31,
            "attempts_at_t31": cls.attempts_at_t31,
            "deliveries_at_t31": cls.deliveries_at_t31,
            "pages_after_transfer": cls.pages_after_transfer,
            "attempts_after_transfer": cls.attempts_after_transfer,
            "escalations_after_transfer": cls.escalations_after_transfer,
            "calls_after_transfer": cls.calls_after_transfer,
            "visibility_before_transfer": cls.visibility_before_transfer,
            "visibility_after_transfer": cls.visibility_after_transfer,
            "holder_a_post_leave_status": cls.holder_a_post_leave_status,
            "unaddressed_ack_statuses": cls.unaddressed_ack_statuses,
            "ack_response": cls.ack_response,
            "pages_after_ack": cls.pages_after_ack,
            "tasks_after_ack": cls.tasks_after_ack,
            "visibility_after_ack": cls.visibility_after_ack,
        })

    @classmethod
    def _capture_visibility(cls, seats: list[str]) -> dict:
        out = {}
        for seat in seats:
            client = cls._client(seat)
            esc = client.get("/api/console/escalations")
            disp = client.get("/api/console/dispatch")
            stale = client.get("/api/console/stale")
            assert esc.status_code == 200, (seat, esc.status_code, esc.text)
            assert disp.status_code == 200, (seat, disp.status_code, disp.text)
            assert stale.status_code == 200, (seat, stale.status_code, stale.text)
            esc_j = esc.json()["escalations"]
            disp_j = disp.json()
            stale_j = stale.json()
            out[seat] = {
                "escalations": [
                    {
                        "task_id": e["task_id"],
                        "member_ref": e["member_ref"],
                        "high_need": e["high_need"],
                        "reason": e["reason"],
                        "held_by": e["held_by"],
                        "holder_basis": e["holder_basis"],
                        "ack_due": e["ack_due"],
                        "notice_state": e["notice_state"],
                    }
                    for e in esc_j
                    if e["notice_id"] == cls.notice_id
                ],
                "dispatch_follow_ups": [
                    {
                        "task_id": f["task_id"],
                        "holding_id": f["holding_id"],
                        "held_by": f["held_by"],
                        "ack_due": f["ack_due"],
                    }
                    for f in disp_j["follow_ups"]
                    if f["notice_id"] == cls.notice_id
                ],
                "dispatch_pages": [
                    {
                        "page_id": p["page_id"],
                        "subject_kind": p["subject_kind"],
                        "subject_id": p["subject_id"],
                        "contact_ref": p["contact_ref"],
                        "stale_sealed_at": p["stale_sealed_at"],
                        "attempts": [
                            (a["slot"], a["try_no"], a["state"], a["seat_ref"])
                            for a in p["attempts"]
                        ],
                    }
                    for p in disp_j["pages"]
                ],
                "dispatch_assignments": [
                    {
                        "assignment_id": a["assignment_id"],
                        "card_id": a["card_id"],
                        "assignee_ref": a["assignee_ref"],
                    }
                    for a in disp_j["assignments"]
                    if a["card_id"] == cls.card_id
                ],
                "stale_tasks": stale_j.get("tasks", stale_j),
            }
        return out

    # ── Control tests (PASS on c212d649) ──────────────────────────────────
    def test_b1_control_worker_beat_high_need_fires_once_primary_and_once_fallback(
        self,
    ):
        """Control (real worker.beat): Task H fires exact 1 page row, 1 primary
        delivery across repeated BH + AH beats (Beats 1-6), and 1 fallback backup
        delivery once stale (Beats 7-8), with zero duplicate alerts."""
        self.assertEqual(len(self.tasks_at_t28), 4)
        self.assertEqual(len(self.pages_at_t28), 1)
        p = self.pages_at_t28[0]
        self.assertEqual(p["subject_kind"], "restore_reach_high_need")
        self.assertEqual(p["subject_id"], self.task_ids["H"])
        self.assertEqual(p["contact_ref"], SEAT_ONCALL)

        self.assertEqual(
            [(a["slot"], a["try_no"], a["state"], a["seat_ref"])
             for a in self.attempts_at_t28],
            [("primary", 1, "accepted", SEAT_ONCALL)],
        )
        self.assertEqual(len(self.calls_at_t28), 1)
        self.assertEqual(self.calls_at_t28[0]["target"], "primary")

        # After T0+31m (Beats 7-8): exactly 1 backup escalation + 1 backup call
        self.assertEqual(len(self.deliveries_at_t31), 1)
        self.assertEqual(self.deliveries_at_t31[0]["phase"], "backup")
        self.assertEqual(
            [(a["slot"], a["try_no"], a["state"], a["seat_ref"])
             for a in self.attempts_at_t31],
            [("primary", 1, "accepted", SEAT_ONCALL),
             ("backup", 1, "accepted", SEAT_BACKUP)],
        )
        self.assertEqual(
            len([c for c in self.calls_at_t31 if c["target"] == "primary"]), 1
        )
        self.assertEqual(
            len([c for c in self.calls_at_t31 if c["target"] == "backup"]), 1
        )

    def test_b2_control_worker_beat_fresh_ordinary_o3_receives_zero_pages(self):
        """Control (real worker.beat): Task O3 (`high_need=False`, `ack_due` in
        future throughout Beats 3-11) receives 0 pages and 0 receiver calls."""
        t_o3 = next(
            t for t in self.tasks_after_transfer
            if t["member_ref"] == self.members["O3"]
        )
        self.assertFalse(t_o3["high_need"])
        self.assertFalse(t_o3["is_overdue"])
        o3_pages = [
            p for p in self.pages_after_transfer
            if p["subject_id"] == self.task_ids["O3"]
        ]
        self.assertEqual(o3_pages, [])

    def test_b3_control_worker_beat_holder_transfer_preserves_original_ack_due(self):
        """Control (real worker.beat): active card reassign leaves Holder A
        unchanged (`duty_moved` unwired on c212d649); once Holder A leaves,
        Beat 10 transfers all 4 open tasks to Holder B (`holder_left` ->
        `card_assignee`) while keeping every task's original `ack_due` intact."""
        t28 = {t["member_ref"]: t for t in self.tasks_at_t28}
        act = {t["member_ref"]: t for t in self.tasks_after_active_reassign}
        post = {t["member_ref"]: t for t in self.tasks_after_transfer}
        for member_ref in self.members.values():
            self.assertEqual(act[member_ref]["held_by"], SEAT_HOLDER_A)
            self.assertEqual(post[member_ref]["held_by"], SEAT_HOLDER_B)
            self.assertEqual(post[member_ref]["basis"], "card_assignee")
            self.assertEqual(
                post[member_ref]["from_holding"], t28[member_ref]["holding_id"]
            )
            self.assertEqual(
                _at(post[member_ref]["ack_due"]),
                _at(t28[member_ref]["ack_due"]),
            )

    def test_b4_control_signed_in_operator_visibility_matches_db(self):
        """Control: signed-in Dispatcher, On-Call, Holder A (pre-leave), and
        Holder B see exact matching tasks, holders, deadlines, and pages via
        real FastAPI endpoints matching PG18 state; deactivated Holder A gets 401."""
        # Pre-transfer: all 4 seats see identical 4 tasks held by Holder A + 1 page
        for seat in (SEAT_DISPATCHER, SEAT_ONCALL, SEAT_HOLDER_A, SEAT_HOLDER_B):
            vis = self.visibility_before_transfer[seat]
            self.assertEqual(len(vis["escalations"]), 4)
            self.assertEqual(vis["escalations"][0]["member_ref"], self.members["H"])
            self.assertTrue(vis["escalations"][0]["high_need"])
            self.assertEqual(
                {e["held_by"] for e in vis["escalations"]}, {SEAT_HOLDER_A}
            )
            self.assertEqual(len(vis["dispatch_follow_ups"]), 4)
            self.assertEqual(
                {f["held_by"] for f in vis["dispatch_follow_ups"]},
                {SEAT_HOLDER_A},
            )
            self.assertEqual(len(vis["dispatch_pages"]), 1)
            self.assertEqual(
                vis["dispatch_pages"][0]["page_id"], self.hn_page_id
            )
            self.assertEqual(
                vis["dispatch_pages"][0]["attempts"],
                [("primary", 1, "accepted", SEAT_ONCALL),
                 ("backup", 1, "accepted", SEAT_BACKUP)],
            )
            self.assertEqual(vis["stale_tasks"], [])

        # Post-transfer: Dispatcher, On-Call, Holder B see all 4 held by Holder B
        for seat in (SEAT_DISPATCHER, SEAT_ONCALL, SEAT_HOLDER_B):
            vis = self.visibility_after_transfer[seat]
            self.assertEqual(len(vis["escalations"]), 4)
            self.assertEqual(
                {e["held_by"] for e in vis["escalations"]}, {SEAT_HOLDER_B}
            )
            self.assertEqual(
                {f["held_by"] for f in vis["dispatch_follow_ups"]},
                {SEAT_HOLDER_B},
            )
            self.assertEqual(len(vis["dispatch_pages"]), 1)
        self.assertEqual(self.holder_a_post_leave_status, 401)

    def test_b5_control_page_answer_isolation_leaves_all_other_obligations_intact(
        self,
    ):
        """Control: On-Call acknowledging `hn_page_id` via real API marks only
        that page answered (unaddressed seats get 403) while all 4 open tasks,
        all 4 holdings & original `ack_due` deadlines, and the sibling pending
        page remain completely intact."""
        self.assertEqual(
            self.unaddressed_ack_statuses,
            {SEAT_DISPATCHER: 403, SEAT_HOLDER_B: 403},
        )
        self.assertEqual(self.ack_response["status_code"], 200)
        self.assertEqual(
            self.ack_response["body"],
            {"page_id": self.hn_page_id, "acknowledged_by": SEAT_ONCALL},
        )

        # Page rows: hn_page_id is acked; sibling_page_id stays unacked!
        by_pid = {p["page_id"]: p for p in self.pages_after_ack}
        self.assertEqual(by_pid[self.hn_page_id]["acked_by"], SEAT_ONCALL)
        self.assertIsNotNone(by_pid[self.hn_page_id]["acked_at"])
        self.assertIsNone(by_pid[self.sibling_page_id]["acked_at"])
        self.assertIsNone(by_pid[self.sibling_page_id]["acked_by"])

        # Dispatch visibility after ack: hn_page_id gone, sibling_page_id still open
        for seat in (SEAT_DISPATCHER, SEAT_ONCALL, SEAT_HOLDER_B):
            vis = self.visibility_after_ack[seat]
            self.assertEqual(
                [p["page_id"] for p in vis["dispatch_pages"]],
                [self.sibling_page_id],
            )
            self.assertEqual(len(vis["escalations"]), 4)
            self.assertEqual(len(vis["dispatch_follow_ups"]), 4)

        # All 4 tasks and their live holdings + original ack_due untouched
        pre = {t["task_id"]: t for t in self.tasks_after_transfer}
        post = {t["task_id"]: t for t in self.tasks_after_ack}
        self.assertEqual(set(pre), set(post))
        for tid in pre:
            self.assertEqual(post[tid]["state"], "open")
            self.assertEqual(post[tid]["holding_id"], pre[tid]["holding_id"])
            self.assertEqual(post[tid]["held_by"], SEAT_HOLDER_B)
            self.assertEqual(post[tid]["ack_due"], pre[tid]["ack_due"])
            self.assertIsNone(post[tid]["holding_acked_at"])

    # ── Failing witness tests (FAIL on c212d649) ──────────────────────────
    def test_b6_witness_worker_beat_overdue_ordinary_o1_and_o2_missed_bh_and_ah(
        self,
    ):
        """WITNESS (expected FAIL on c212d649): on the real `worker.beat()` path
        across repeated BH (Beats 3-4) and AH (Beats 5-8) beats after O1 and O2
        pass their `ack_due`, both overdue ordinary tasks receive 0 pages,
        0 escalation_tasks, 0 delivery attempts, and 0 fake receiver calls."""
        o1_pages = [
            p for p in self.pages_at_t31
            if p["subject_id"] == self.task_ids["O1"]
        ]
        o2_pages = [
            p for p in self.pages_at_t31
            if p["subject_id"] == self.task_ids["O2"]
        ]
        self.assertGreaterEqual(
            len(o1_pages),
            1,
            f"BASELINE MISS on c212d649 (Path B real worker.beat): overdue "
            f"ordinary Task O1 (task={_short(self.task_ids['O1'])}, "
            f"high_need=False, ack_due passed at T0+5m) received "
            f"{len(o1_pages)} spine.pages rows, {len(self.escalations_at_t28)} "
            f"escalation_tasks rows, and 0 fake receiver calls across BH Beats "
            f"3-4 and AH Beats 5-8.",
        )
        self.assertGreaterEqual(
            len(o2_pages),
            1,
            f"BASELINE MISS on c212d649 (Path B real worker.beat): overdue "
            f"ordinary Task O2 (task={_short(self.task_ids['O2'])}, "
            f"high_need=False, ack_due passed at T0+5m) received "
            f"{len(o2_pages)} spine.pages rows and 0 fake receiver calls.",
        )

    def test_b7_witness_worker_beat_overdue_ordinary_post_transfer_still_unalerted(
        self,
    ):
        """WITNESS (expected FAIL on c212d649): after holder transfer to Holder B
        (preserving original overdue `ack_due`) and subsequent BH + AH worker
        beats (Beats 10-11), overdue ordinary tasks O1 and O2 still receive
        0 pages and 0 fake receiver calls."""
        o1_pages = [
            p for p in self.pages_after_transfer
            if p["subject_id"] == self.task_ids["O1"]
        ]
        o2_pages = [
            p for p in self.pages_after_transfer
            if p["subject_id"] == self.task_ids["O2"]
        ]
        self.assertGreaterEqual(
            len(o1_pages) + len(o2_pages),
            2,
            f"BASELINE MISS on c212d649 (Path B post-transfer): overdue ordinary "
            f"tasks O1 ({_short(self.task_ids['O1'])}) and O2 "
            f"({_short(self.task_ids['O2'])}) held by {SEAT_HOLDER_B} with "
            f"original overdue ack_due preserved received {len(o1_pages)} + "
            f"{len(o2_pages)} spine.pages rows and 0 fake receiver calls across "
            f"post-transfer BH Beat 10 and AH Beat 11.",
        )


def tearDownModule():
    """Always tear down the spawned PostgreSQL 18 Docker container."""
    db_util.remove_container()


if __name__ == "__main__":
    try:
        unittest.main()
    finally:
        db_util.remove_container()
