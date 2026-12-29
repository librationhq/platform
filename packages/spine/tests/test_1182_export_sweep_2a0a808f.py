"""Independent PostgreSQL 18 + OpenSSL 3.5.9 `#1182` scoped-card export and
shipped-verifier sweep on main `2a0a808f`.

Exercises the full last-inch follow-up responsibility transfer, console closure
(`POST /api/console/escalations/{task_id}/resolve`), card/tenant RFC-3161
checkpointing, `export_card_scoped`, and standalone shipped verifier
(`verifier/verify_libration_export.py` in its own subprocess with a separate
local test authority and OpenSSL 3.x), executing runtime worker, console API,
fold, checkpoint, and export paths under the non-owner `spine_app` role
(`NOSUPERUSER`, `NOBYPASSRLS`, `FORCE RLS` active).

Passing controls:
  - C1: Under `spine_app` + FORCE RLS, two fictional people on one notice ->
    first seat leaves -> worker transfers both tasks to backup -> backup closes
    only task A via console API -> task B stays open -> fold + card & tenant
    checkpoints -> `export_card_scoped` verifies `GREEN (SCOPED)` in both the
    shipped verifier subprocess and in-tree `verify_export`, preserves exact
    cross-task, cross-card, card-free, and cross-tenant FORCE-RLS isolation.
  - C2: Shipped verifier subprocess refuses every tampered closing-event
    provenance field (`resolved_by`, `actor_ref`, `member_ref`, `task_id`,
    `notice_id`, `resolved_reason`, post-export injected `holding_id`/`holder`),
    refuses re-derived chain bytes without TSA re-signing (`RED [chain]`),
    refuses dropped closing events (`RED [merkle]`), and refuses verification
    under an untrusted foreign test authority (`RED [chain]`).

Failing defect witnesses on `2a0a808f`:
  - D1 (BLOCKING, UX `#1182` export lead): verified `restore_reach.resolved` in
    the scoped export omits `holding_id` and `holder`
    (`packages/spine/notify/restore_reach.py:1940-2026`), `restore_reach.opened`
    strips `holding_id` (`restore_reach.py:1797-1799`), and `owed.hold_unheld`
    seals zero chain events when transferring responsibility (`owed.py:578-587`).
  - D2 (BLOCKING, multi-transfer provenance erasure): across a multi-hop
    transfer chain (Seat A -> Seat B -> Seat C), DB `spine.last_inch_holders`
    records all three holdings, yet the verified scoped export drops both
    transfers and omits `holding_id` and `holder` from `restore_reach.resolved`
    so Seat B vanishes completely from the tamper-evident proof.
  - D3 (BLOCKING, Founder Ruling `#1182`, `PRODUCT_RULINGS.md:1579-1594`): an
    unrelated active non-shield operator who does not hold a follow-up and has
    recorded no take-over closes another seat's follow-up with HTTP 200 via
    `POST /api/console/escalations/{task_id}/resolve` and seals it into a
    `GREEN (SCOPED)` proof (`console_api.py:3057-3151`,
    `restore_reach.py:1854-2033`).
  - D4 (BLOCKING, Founder Ruling `#1182`): an unheld follow-up (holder departed
    before worker reassignment, `held_by=None`) is closed with HTTP 200 without
    any recorded take-over.
  - D5 (BLOCKING, explicit card reassignment vs worker reassignment): when a
    dispatcher reassigns a card from Seat A to Seat B while Seat A stays active,
    `owed.hold_unheld` (`owed.py:505-522, 567-587`) never transfers the existing
    follow-up (`duty_moved` has no production writer), no follow-up take-over
    route exists (`taken_over` has no production writer), yet Seat B still closes
    Seat A's follow-up with HTTP 200 leaving contradictory closing provenance.
  - D6 (BLOCKING, `packages/spine/proof/export.py:749-755, 960`): a single stray
    foreign-CA row in INSERT-only `spine.checkpoints` at the same `seq_to`
    (the exact `#2306` recovery shape where `checkpoint_tenant` succeeds and
    full-chain `export_card` verifies `GREEN`) poisons `export_card_scoped`:
    `_select_scoped_anchor` selects only the unverified row and drops the valid
    signed tenant checkpoint, turning scoped exports `RED [chain]`.
  - D7 (BLOCKING, `packages/spine/proof/export.py:749-755, 960`): a stray
    `tsa1_ref = NULL` checkpoint row at a higher `seq_to` (after another card
    folds) retroactively breaks `export_card_scoped` for an already-anchored
    card whose valid tenant checkpoint at an earlier `seq_to` is untouched.

All data is strictly fictional (`example.edu`, `201-555-01xx`, synthetic campus).
Zero sleeps.
"""
from __future__ import annotations

import base64
import copy
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import psycopg  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.api.app import app  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.proof.export import (  # noqa: E402
    export_card,
    export_card_scoped,
    read_export,
    write_export,
)
from packages.spine.proof.verify import _canonical, verify_export  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_card,
    checkpoint_digest,
    checkpoint_tenant,
    local_tsa_signer,
    make_query,
    tenant_root,
)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402

VERIFIER_CLI = str(ROOT / "verifier" / "verify_libration_export.py")
T = db_util.TENANT
T_OTHER = "00000000-0000-4000-8000-000000001182"
NOW = datetime(2026, 8, 12, 14, 0, tzinfo=timezone.utc)
PASSWORD = "meridian-sandbox"
APPROVER = "dean-rivera"
DISPATCHER = "ops-lead"
COLLEAGUE = "r-okafor"
SEAT_A = "sw1182-seat-a"
SEAT_B = "sw1182-seat-b"
SEAT_C = "sw1182-seat-c"
DUTY = "seat-access-coordinator"
PAGER_A = "+12015550171"
PAGER_B = "+12015550172"


def _phone(seq: int) -> str:
    return "+1201555" + f"{100 + (seq % 100):04d}"


def _find_openssl3() -> str:
    candidates = [
        shutil.which("openssl"),
        "/opt/homebrew/opt/openssl@3/bin/openssl",
        "/usr/local/opt/openssl@3/bin/openssl",
    ]
    for cand in candidates:
        if not cand or not os.path.isfile(cand):
            continue
        r = subprocess.run(
            [cand, "version"],
            capture_output=True,
            text=True,
            timeout=15,
        )
        if r.returncode == 0 and re.match(r"OpenSSL 3\.", r.stdout):
            return cand
    raise RuntimeError("OpenSSL 3.x binary is required for this test suite")


class _Wire:
    """Fictional carrier/mail stand-in."""

    wire = "fake"

    def __init__(self) -> None:
        self.sent: list[str] = []

    def send(self, *, endpoint: str, client_ref: str, body: str, subject=None) -> str:
        self.sent.append(endpoint)
        return f"SM-{client_ref[:12]}"

    def lookup(self, *, client_ref: str):
        return None


def _layer_from_cli(verdict: str) -> str | None:
    first = verdict.partition("\n")[0]
    if first.startswith("GREEN"):
        return None
    if first.startswith("UNUSABLE"):
        return "unusable"
    return first.split("[", 1)[1].split("]", 1)[0]


class _Sweep1182Campus(unittest.TestCase):
    """Fresh cloned PG18 campus per test class with real non-owner `spine_app`
    execution for BOTH worker operations and console API HTTP routes, plus two
    independent RFC-3161 test authorities using OpenSSL 3.x."""

    _hall_seq = 0
    _bundle_seq = 0

    @classmethod
    def setUpClass(cls) -> None:
        cls.openssl = _find_openssl3()
        openssl_dir = os.path.dirname(cls.openssl)
        env = mock.patch.dict(
            os.environ,
            {
                "PATH": openssl_dir + os.pathsep + os.environ.get("PATH", ""),
                "SPINE_TENANT_ID": T,
                "SPINE_SESSION_SECRET": "sweep-1182-export-session-secret",
            },
        )
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()

        cls.login = f"sw1182_{cls.__name__.lower()}"[:58]
        cls.login_password = "sw1182-fictional-pass"
        cls.admin = psycopg.connect(
            db_util.DSN, autocommit=True, application_name=f"{cls.login}-admin"
        )
        cls.addClassCleanup(cls.admin.close)

        with cls.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
            cur.execute(
                "SELECT release_id, ontology_release FROM graph.releases "
                "WHERE tenant_id = %s "
                "ORDER BY ratified_at DESC, release_id DESC LIMIT 1",
                (T,),
            )
            cls.release, cls.ontology = cur.fetchone()
            cur.execute(f"DROP ROLE IF EXISTS {cls.login}")
            cur.execute(
                f"CREATE ROLE {cls.login} LOGIN PASSWORD '{cls.login_password}' "
                "NOSUPERUSER NOBYPASSRLS"
            )
            cur.execute(f"GRANT spine_app TO {cls.login}")
            cur.execute(f"ALTER ROLE {cls.login} SET role = 'spine_app'")
        cls.addClassCleanup(cls._drop_login)

        cls.app_dsn = db_util.DSN.replace(
            "postgres:test@", f"{cls.login}:{cls.login_password}@"
        )
        os.environ["SPINE_DATABASE_URL"] = cls.app_dsn

        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-sw1182-tsa-")
        cls.addClassCleanup(shutil.rmtree, cls.tsa_dir, True)
        _generate_local_tsa(cls.tsa_dir, name="Sweep1182 Primary TSA")
        cls.ca_path = os.path.join(cls.tsa_dir, "ca.crt")
        with open(cls.ca_path, "rb") as f:
            cls.ca_pem = f.read()
        cls.signer = staticmethod(local_tsa_signer(cls.tsa_dir))

        cls.foreign_tsa_dir = tempfile.mkdtemp(prefix="libration-sw1182-foreign-")
        cls.addClassCleanup(shutil.rmtree, cls.foreign_tsa_dir, True)
        _generate_local_tsa(cls.foreign_tsa_dir, name="Sweep1182 Foreign TSA")
        cls.foreign_ca_path = os.path.join(cls.foreign_tsa_dir, "ca.crt")
        with open(cls.foreign_ca_path, "rb") as f:
            cls.foreign_ca_pem = f.read()
        cls.foreign_signer = staticmethod(local_tsa_signer(cls.foreign_tsa_dir))

        cls.workdir = tempfile.mkdtemp(prefix="libration-sw1182-work-")
        cls.addClassCleanup(shutil.rmtree, cls.workdir, True)

        cls.clients: dict[str, TestClient] = {}

    @classmethod
    def _drop_login(cls) -> None:
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            conn.execute(
                "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                "WHERE usename = %s",
                (cls.login,),
            )
            conn.execute(f"DROP ROLE IF EXISTS {cls.login}")

    def _app_conn(self, name: str, *, tenant_id: str = T) -> psycopg.Connection:
        conn = psycopg.connect(
            self.app_dsn, autocommit=True, application_name=name
        )
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "SELECT current_user, rolsuper, rolbypassrls "
                "FROM pg_catalog.pg_roles WHERE rolname = current_user"
            )
            who, is_super, bypass_rls = cur.fetchone()
        self.assertEqual((who, is_super, bypass_rls), ("spine_app", False, False))
        return conn

    def _q(self, sql: str, args=()):
        with self.admin.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchall() if cur.description else None

    def _seat(self, handle: str, display_name: str) -> None:
        self._q(
            "INSERT INTO spine.operators (tenant_id, handle, display_name, "
            "password_hash) VALUES (%s, %s, %s, crypt(%s, gen_salt('bf'))) "
            "ON CONFLICT (tenant_id, handle) DO UPDATE SET active = true",
            (T, handle, display_name, PASSWORD),
        )

    def _grant_role(self, handle: str, role: str) -> None:
        self._q(
            "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, "
            "granted_by) VALUES (%s, %s, %s, NULL, 'hand:sw1182-fixture') "
            "ON CONFLICT DO NOTHING",
            (T, handle, role),
        )

    def _leave(self, handle: str) -> None:
        self._q(
            "UPDATE spine.operators SET active = false "
            "WHERE tenant_id = %s AND handle = %s",
            (T, handle),
        )

    def _client(self, handle: str) -> TestClient:
        if handle not in self.clients:
            browser = TestClient(app)
            type(self).addClassCleanup(browser.close)
            r = browser.post(
                "/api/console/session/login",
                json={"handle": handle, "password": PASSWORD},
            )
            self.assertEqual(r.status_code, 200, r.text)
            self.clients[handle] = browser
        return self.clients[handle]

    def _roster(self, by: str, primary: str, backup: str | None = None) -> None:
        body: dict[str, str] = {
            "primary_ref": primary,
            "primary_endpoint": PAGER_A,
        }
        if backup is not None:
            body["backup_ref"] = backup
            body["backup_endpoint"] = PAGER_B
        r = self._client(by).put("/api/console/oncall/roster", json=body)
        self.assertEqual(r.status_code, 200, r.text)

    def _escalations(self, notice_id: str, handle: str = APPROVER) -> dict[str, dict]:
        r = self._client(handle).get("/api/console/escalations")
        self.assertEqual(r.status_code, 200, r.text)
        return {
            e["member_ref"]: e
            for e in r.json()["escalations"]
            if e["notice_id"] == notice_id
        }

    def _dispatch_followups(self, handle: str) -> dict[str, dict]:
        r = self._client(handle).get("/api/console/dispatch")
        self.assertEqual(r.status_code, 200, r.text)
        return {f["task_id"]: f for f in r.json()["follow_ups"]}

    def _holdings(self, task_id: str) -> list[dict]:
        cols = (
            "holding_id",
            "holder_ref",
            "basis",
            "assigned_at",
            "ack_window_minutes",
            "window_source",
            "window_policy",
            "ack_deadline",
            "ended_at",
            "ended_reason",
            "from_holding",
        )
        rows = self._q(
            "SELECT holding_id::text, holder_ref, basis, assigned_at, "
            "ack_window_minutes, window_source, window_policy, ack_deadline, "
            "ended_at, ended_reason, from_holding::text "
            "FROM spine.last_inch_holders WHERE tenant_id = %s "
            "AND task_id = %s ORDER BY assigned_at, ended_at NULLS LAST",
            (T, task_id),
        )
        return [dict(zip(cols, row)) for row in rows]

    def _hall(self) -> tuple[str, str]:
        type(self)._hall_seq += 1
        n = type(self)._hall_seq
        node = f"space-sw1182-{n:03d}"
        self._q(
            "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
            "ontology_release, node_id, node_type, label, epistemic_class, "
            "provenance) VALUES (%s, %s, %s, %s, 'space', %s, 'asserted_fact', "
            "'{\"source_document\":\"campus-plan.pdf\"}')",
            (T, self.release, self.ontology, node, f"Sweep Hall {n}"),
        )
        return node, f"h{n:02d}"

    def _member(self, node: str, ref: str, sms: str) -> None:
        self._q(
            "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, "
            "relation, valid_from, source, as_of, mirrored_at) "
            "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
            (T, ref, node, NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW),
        )
        self._q(
            "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, "
            "endpoint, source, as_of, mirrored_at, opted_out) "
            "VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s, false)",
            (T, ref, sms, NOW - timedelta(hours=1), NOW),
        )

    def _expired_notice(
        self,
        app_conn: psycopg.Connection,
        tags: tuple[str, ...] = ("alpha", "bravo"),
        *,
        owner: str = DUTY,
        urgency: str = "urgent",
        assign_to: str | None = None,
    ) -> tuple[str, str, list[str], str | None]:
        node, hall_tag = self._hall()
        rows: list[tuple[str, str, str, str]] = []
        for idx, tag in enumerate(tags):
            ref = f"sw1182-{hall_tag}-{tag}@example.edu"
            phone = _phone(self._hall_seq * 4 + idx)
            self._member(node, ref, phone)
            rows.append((ref, "sms", phone, "queued"))
        card_id = self._q(
            "INSERT INTO spine.cards (tenant_id, base, resolve, protect) "
            "VALUES (%s, 'triaged', 'none', 'none') RETURNING card_id::text",
            (T,),
        )[0][0]
        assignment_id = None
        if assign_to is not None:
            r = self._client(DISPATCHER).post(
                f"/api/console/cards/{card_id}/assign",
                json={"assignee_ref": assign_to, "ack_minutes": 30},
            )
            self.assertEqual(r.status_code, 200, r.text)
            assignment_id = r.json()["assignment_id"]
        drafted = assess_and_draft(
            self.admin,
            tenant_id=T,
            card_id=card_id,
            entities=[node],
            owner_ref=owner,
            now=NOW,
            urgency=urgency,
        )
        notice_id = str(drafted["notice_id"])
        record_approval(
            self.admin,
            tenant_id=T,
            notice_id=notice_id,
            approver_ref=APPROVER,
            reason="fictional outage affects the residence hall",
        )
        self._q(
            "UPDATE spine.notices SET state = 'dispatching', "
            "expiry = clock_timestamp() WHERE tenant_id = %s AND notice_id = %s",
            (T, notice_id),
        )
        for ref, channel, endpoint, state in rows:
            self._q(
                "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
                "recipient_ref, channel, endpoint, state) "
                "VALUES (%s, %s, %s, %s, %s, %s)",
                (T, notice_id, ref, channel, endpoint, state),
            )
        ended = worker._expire(app_conn, tenant_id=T)
        self.assertGreaterEqual(ended.get("dispatch_expired", 0), 1, ended)
        swept = worker._sweep(app_conn, tenant_id=T, now=NOW)
        self.assertNotIn("unreadable_notices", swept, swept)
        return card_id, notice_id, [r[0] for r in rows], assignment_id

    def _beat(self, app_conn: psycopg.Connection) -> dict:
        out = worker.beat(
            app_conn,
            tenant_id=T,
            adapter=_Wire(),
            email_adapter=_Wire(),
            now=NOW,
        )
        self.assertNotIn("last_inch", out["errors"], out["errors"])
        return out

    def _seal_and_export_scoped(
        self,
        app_conn: psycopg.Connection,
        card_id: str,
        *,
        extra_card_ids: tuple[str, ...] = (),
        name: str,
    ) -> tuple[dict, str]:
        folded = fold_staging(app_conn, tenant_id=T)
        self.assertEqual(folded["quarantined"], 0, folded)
        for cid in (card_id, *extra_card_ids):
            checkpoint_card(
                app_conn,
                tenant_id=T,
                card_id=cid,
                sign=self.signer,
                trusted_ca_pem=self.ca_pem,
            )
        checkpoint_tenant(
            app_conn,
            tenant_id=T,
            sign=self.signer,
            trusted_ca_pem=self.ca_pem,
        )
        bundle = export_card_scoped(app_conn, tenant_id=T, card_id=card_id)
        type(self)._bundle_seq += 1
        path = os.path.join(self.workdir, f"{type(self)._bundle_seq:02d}-{name}.json")
        write_export(path, bundle)
        return bundle, path

    def _verify_shipped_and_intree(
        self,
        bundle_path: str,
        *,
        ca_path: str | None = None,
        ca_pem: bytes | None = None,
        head: dict | None = None,
    ) -> tuple[subprocess.CompletedProcess, object]:
        use_ca_path = ca_path or self.ca_path
        use_ca_pem = ca_pem if ca_pem is not None else self.ca_pem
        cmd = [
            sys.executable,
            VERIFIER_CLI,
            bundle_path,
            "--ca",
            use_ca_path,
            "--openssl",
            self.openssl,
        ]
        if head is not None:
            cmd += ["--head", f"{head['seq']}:{head['row_hash'].hex()}"]
        cli = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        intree = verify_export(
            read_export(bundle_path),
            trusted_ca_pem=use_ca_pem,
            expected_head=head,
        )
        diag = (
            f"cli rc={cli.returncode} stdout={cli.stdout!r} stderr={cli.stderr!r}; "
            f"intree ok={intree.ok} layer={intree.failed_layer} detail={intree.detail!r}"
        )
        self.assertEqual(cli.returncode == 0, intree.ok, diag)
        self.assertEqual(_layer_from_cli(cli.stdout), intree.failed_layer, diag)
        return cli, intree


class Test1182ControlsAndPrimaryLead(_Sweep1182Campus):
    """Passing controls + primary `#1182` export/provenance lead on live PG18
    + OpenSSL 3.5.9 under non-owner `spine_app` (FORCE RLS)."""

    def _run_primary_transfer_and_close_walk(self):
        self._seat(SEAT_A, "Sweep Seat A")
        self._seat(SEAT_B, "Sweep Seat B")
        self._roster(APPROVER, SEAT_A, SEAT_B)
        app_conn = self._app_conn("sw1182-primary")

        card_id, notice_id, people, _ = self._expired_notice(
            app_conn, ("resident-one", "resident-two")
        )
        person_a, person_b = people
        card_other, notice_other, [person_other], _ = self._expired_notice(
            app_conn, ("other-card-person",)
        )

        before = self._escalations(notice_id, APPROVER)
        self.assertEqual({e["held_by"] for e in before.values()}, {SEAT_A})
        task_a = before[person_a]["task_id"]
        task_b = before[person_b]["task_id"]
        holding_a1 = before[person_a]["holding_id"]
        holding_b1 = before[person_b]["holding_id"]

        # First seat leaves -> worker transfers both follow-ups to backup Seat B.
        self._leave(SEAT_A)
        self._beat(app_conn)
        after = self._escalations(notice_id, SEAT_B)
        self.assertEqual(
            {(after[p]["held_by"], after[p]["holder_basis"]) for p in people},
            {(SEAT_B, "on_call_backup")},
        )
        holding_a2 = after[person_a]["holding_id"]
        holding_b2 = after[person_b]["holding_id"]
        self.assertNotEqual(holding_a2, holding_a1)
        self.assertNotEqual(holding_b2, holding_b1)

        # Backup Seat B closes ONLY task_a through the console API; task_b stays open.
        close_reason = "called resident-one at the hall desk and read the notice aloud"
        res = self._client(SEAT_B).post(
            f"/api/console/escalations/{task_a}/resolve",
            json={"reason": close_reason},
        )
        self.assertEqual(res.status_code, 200, res.text)
        self.assertEqual(res.json()["resolved_by"], SEAT_B)

        bundle, path = self._seal_and_export_scoped(
            app_conn, card_id, extra_card_ids=(card_other,), name="primary-scoped"
        )
        cli, intree = self._verify_shipped_and_intree(path)
        self.assertEqual(cli.returncode, 0, cli.stdout + cli.stderr)
        self.assertTrue(cli.stdout.startswith("GREEN (SCOPED): "), cli.stdout)
        self.assertTrue(intree.ok, intree.detail)
        return {
            "app_conn": app_conn,
            "card_id": card_id,
            "card_other": card_other,
            "notice_id": notice_id,
            "notice_other": notice_other,
            "person_a": person_a,
            "person_b": person_b,
            "person_other": person_other,
            "task_a": task_a,
            "task_b": task_b,
            "holding_a1": holding_a1,
            "holding_a2": holding_a2,
            "holding_b1": holding_b1,
            "holding_b2": holding_b2,
            "close_reason": close_reason,
            "bundle": bundle,
            "path": path,
            "cli": cli,
            "intree": intree,
        }

    def test_control_01_spine_app_scoped_export_isolation_and_shipped_verifier_green(
        self,
    ):
        """Passing control: `spine_app` (FORCE RLS) end-to-end execution,
        shipped verifier `GREEN (SCOPED)` under OpenSSL 3.5.9, cross-task
        isolation (`task_b` stays open), cross-card / card-free isolation, and
        cross-tenant RLS refusal."""
        ctx = self._run_primary_transfer_and_close_walk()
        bundle = ctx["bundle"]
        raw_bytes = pathlib.Path(ctx["path"]).read_bytes()

        # Cross-card & card-free isolation: second card, its person, and
        # card-free access.member_view events must not leak into scoped export.
        self.assertEqual({e["card_id"] for e in bundle["events"]}, {ctx["card_id"]})
        self.assertEqual(
            {m["card_id"] for m in bundle["card_merkle"]}, {ctx["card_id"]}
        )
        for forbidden in (
            ctx["card_other"],
            ctx["person_other"],
            "access.member_view",
        ):
            self.assertNotIn(forbidden.encode("utf-8"), raw_bytes, forbidden)

        # Cross-task isolation: task_a has 1 opened + 1 resolved; task_b has
        # 1 opened and 0 resolved, and stays open on /escalations and /dispatch.
        opened_events = [
            e for e in bundle["events"] if e["literal"] == "restore_reach.opened"
        ]
        resolved_events = [
            e for e in bundle["events"] if e["literal"] == "restore_reach.resolved"
        ]
        self.assertEqual(
            {e["payload"]["task_id"] for e in opened_events},
            {ctx["task_a"], ctx["task_b"]},
        )
        self.assertEqual(len(resolved_events), 1, resolved_events)
        closing = resolved_events[0]
        p = closing["payload"]
        self.assertEqual(closing["actor_type"], "human")
        self.assertEqual(closing["actor_ref"], SEAT_B)
        self.assertEqual(p["task_id"], ctx["task_a"])
        self.assertEqual(p["notice_id"], ctx["notice_id"])
        self.assertEqual(p["member_ref"], ctx["person_a"])
        self.assertEqual(p["resolved_by"], SEAT_B)
        self.assertEqual(p["resolved_reason"], ctx["close_reason"])
        self.assertEqual(p["opened_reason"], "dispatch_expired")

        remaining = self._escalations(ctx["notice_id"], SEAT_B)
        self.assertEqual(set(remaining), {ctx["person_b"]})
        self.assertEqual(remaining[ctx["person_b"]]["task_id"], ctx["task_b"])
        self.assertEqual(remaining[ctx["person_b"]]["held_by"], SEAT_B)
        self.assertEqual(remaining[ctx["person_b"]]["holding_id"], ctx["holding_b2"])
        lane = self._dispatch_followups(SEAT_B)
        self.assertNotIn(ctx["task_a"], lane)
        self.assertIn(ctx["task_b"], lane)

        # Cross-tenant FORCE RLS check under spine_app.
        rival_conn = self._app_conn("sw1182-rival", tenant_id=T_OTHER)
        with self.assertRaises(ValueError):
            export_card_scoped(rival_conn, tenant_id=T, card_id=ctx["card_id"])
        for tbl in (
            "spine.events",
            "spine.restore_reach_tasks",
            "spine.last_inch_holders",
        ):
            count = rival_conn.execute(f"SELECT count(*) FROM {tbl}").fetchone()[0]
            self.assertEqual(count, 0, f"FORCE RLS leaked rows from {tbl}")

    def test_control_02_shipped_verifier_refuses_tampered_closing_provenance_and_foreign_ca(
        self,
    ):
        """Passing control: shipped verifier subprocess (OpenSSL 3.5.9) refuses
        every tamper to the closing event's provenance, re-derived forged bytes
        without TSA re-signing, dropped closing events, and untrusted CAs."""
        ctx = self._run_primary_transfer_and_close_walk()
        base_obj = json.loads(pathlib.Path(ctx["path"]).read_text(encoding="utf-8"))
        close_idx = next(
            i
            for i, e in enumerate(base_obj["events"])
            if e["literal"] == "restore_reach.resolved"
        )

        def write_mut(tag: str, mutator) -> str:
            mut = copy.deepcopy(base_obj)
            mutator(mut)
            out = os.path.join(self.workdir, f"tamper-{tag}.json")
            with open(out, "w", encoding="utf-8") as fh:
                json.dump(mut, fh, sort_keys=True, indent=2)
            return out

        canonical_cases = [
            ("resolved-by", lambda o: o["events"][close_idx]["payload"].__setitem__("resolved_by", APPROVER)),
            ("actor-ref", lambda o: o["events"][close_idx].__setitem__("actor_ref", APPROVER)),
            ("member-ref", lambda o: o["events"][close_idx]["payload"].__setitem__("member_ref", ctx["person_b"])),
            ("task-id", lambda o: o["events"][close_idx]["payload"].__setitem__("task_id", ctx["task_b"])),
            ("notice-id", lambda o: o["events"][close_idx]["payload"].__setitem__("notice_id", ctx["notice_other"])),
            ("resolved-reason", lambda o: o["events"][close_idx]["payload"].__setitem__("resolved_reason", "forged reason")),
            ("injected-holding", lambda o: o["events"][close_idx]["payload"].update({"holding_id": ctx["holding_a2"], "holder": SEAT_B})),
        ]
        for tag, mutator in canonical_cases:
            with self.subTest(tamper=tag):
                p = write_mut(tag, mutator)
                cli, intree = self._verify_shipped_and_intree(p)
                self.assertEqual(cli.returncode, 1, cli.stdout + cli.stderr)
                self.assertIn("RED [canonical]", cli.stdout)
                self.assertEqual(intree.failed_layer, "canonical")

        # Re-deriving canonical_bytes + row_hash after forging provenance must
        # still fail at CHAIN (audit path no longer matches signed tenant root).
        def rederive_forged(o):
            ev = o["events"][close_idx]
            ev["payload"]["holding_id"] = ctx["holding_a2"]
            ev["payload"]["holder"] = SEAT_B
            env = {
                "tenant_id": ev["tenant_id"],
                "seq": ev["seq"],
                "card_id": ev["card_id"],
                "literal": ev["literal"],
                "actor": {"type": ev["actor_type"], "ref": ev["actor_ref"]},
                "payload": ev["payload"],
            }
            canon = _canonical(env)
            prev = base64.b64decode(ev["prev_hash"]) if ev["prev_hash"] else b""
            rh = hashlib.sha256(prev + canon).digest()
            ev["canonical_bytes"] = base64.b64encode(canon).decode("ascii")
            ev["row_hash"] = base64.b64encode(rh).decode("ascii")

        cli, intree = self._verify_shipped_and_intree(
            write_mut("rederived-forged", rederive_forged)
        )
        self.assertEqual(cli.returncode, 1, cli.stdout + cli.stderr)
        self.assertEqual(intree.failed_layer, "chain")

        # Dropping restore_reach.resolved breaks the card Merkle root.
        cli, intree = self._verify_shipped_and_intree(
            write_mut("dropped-close", lambda o: o["events"].pop(close_idx))
        )
        self.assertEqual(cli.returncode, 1, cli.stdout + cli.stderr)
        self.assertEqual(intree.failed_layer, "merkle")

        # Verifying the untampered bundle under a separate untrusted CA fails.
        cli, intree = self._verify_shipped_and_intree(
            ctx["path"],
            ca_path=self.foreign_ca_path,
            ca_pem=self.foreign_ca_pem,
        )
        self.assertEqual(cli.returncode, 1, cli.stdout + cli.stderr)
        self.assertEqual(intree.failed_layer, "chain")

    def test_defect_01_verified_closing_event_omits_holding_id_holder_and_transfer_provenance(
        self,
    ):
        """BLOCKING (UX `#1182` export lead).
        Faults:
          - `packages/spine/notify/restore_reach.py:1940-2026`
            (`resolve_restore_reach_task` never reads `spine.last_inch_holders`
            and omits `holding_id` and `holder` from `restore_reach.resolved`).
          - `packages/spine/notify/restore_reach.py:1797-1799`
            (`open_restore_reach_tasks` drops `holding_id` returned by
            `owed.hold` before staging `restore_reach.opened`).
          - `packages/spine/notify/owed.py:578-587` (`hold_unheld` transfers
            responsibility on `holder_left` without staging any chain event).
        """
        ctx = self._run_primary_transfer_and_close_walk()
        events = ctx["bundle"]["events"]
        [opened_a] = [
            e
            for e in events
            if e["literal"] == "restore_reach.opened"
            and e["payload"]["task_id"] == ctx["task_a"]
        ]
        [closing_a] = [
            e
            for e in events
            if e["literal"] == "restore_reach.resolved"
            and e["payload"]["task_id"] == ctx["task_a"]
        ]

        # DB holds the exact transfer chain holding_a1 (SEAT_A) -> holding_a2 (SEAT_B).
        h1, h2 = self._holdings(ctx["task_a"])
        self.assertEqual((h1["holding_id"], h1["holder_ref"], h1["ended_reason"]), (ctx["holding_a1"], SEAT_A, "holder_left"))
        self.assertEqual((h2["holding_id"], h2["holder_ref"], h2["from_holding"]), (ctx["holding_a2"], SEAT_B, ctx["holding_a1"]))

        # The verified closing event MUST bind the exact active holding_id and
        # holder, the opening event MUST bind holding_a1, and the verified chain
        # MUST witness the transfer to SEAT_B before closure.
        self.assertEqual(
            closing_a["payload"].get("holding_id"),
            ctx["holding_a2"],
            "verified restore_reach.resolved omits active holding_id "
            f"(payload keys={sorted(closing_a['payload'])})",
        )
        self.assertEqual(
            closing_a["payload"].get("holder"),
            SEAT_B,
            "verified restore_reach.resolved omits responsible holder "
            f"(payload keys={sorted(closing_a['payload'])})",
        )
        self.assertEqual(
            opened_a["payload"].get("holding_id"),
            ctx["holding_a1"],
            "verified restore_reach.opened dropped holding_id",
        )
        transfer_events = [
            e
            for e in events
            if e["literal"] not in ("restore_reach.opened", "restore_reach.resolved")
            and ctx["holding_a2"] in json.dumps(e["payload"])
        ]
        self.assertTrue(
            transfer_events,
            "verified scoped export carries zero sealed holding-transfer event "
            "linking departed Seat A to backup Seat B",
        )


class Test1182MultiTransferChain(_Sweep1182Campus):
    """D2: Multi-transfer chain (Seat A -> Seat B -> Seat C) erased from
    verified scoped export."""

    def test_defect_02_multi_transfer_chain_a_to_b_to_c_erased_from_verified_scoped_export(
        self,
    ):
        """BLOCKING.
        Faults: `packages/spine/notify/owed.py:578-587` and
        `packages/spine/notify/restore_reach.py:1797-1799, 2010-2025`.
        Across Seat A -> Seat B -> Seat C (two `holder_left` transfers), the
        database records all three holdings (`h1 -> h2 -> h3`), yet the
        cryptographically verified scoped export contains zero mention of
        intermediate holder Seat B and omits `holding_id` and `holder` from
        Seat C's verified closing event."""
        self._seat(SEAT_A, "Chain Seat A")
        self._seat(SEAT_B, "Chain Seat B")
        self._seat(SEAT_C, "Chain Seat C")
        # Retire seeded campus-wide on_call holders so SEAT_C is deterministically
        # the third rung (`campus_on_call`) after SEAT_A and SEAT_B both leave.
        for (h,) in self._q(
            "SELECT handle FROM spine.operator_roles "
            "WHERE tenant_id = %s AND zone IS NULL AND role = 'on_call'",
            (T,),
        ):
            self._leave(h)
        self._grant_role(SEAT_C, "on_call")
        self._roster(APPROVER, SEAT_A, SEAT_B)

        app_conn = self._app_conn("sw1182-chain")
        card_id, notice_id, [person_a, person_b], _ = self._expired_notice(
            app_conn, ("chain-a", "chain-b")
        )
        task_a = self._escalations(notice_id, APPROVER)[person_a]["task_id"]

        # Transfer 1: Seat A leaves -> Seat B (`on_call_backup`).
        self._leave(SEAT_A)
        self._beat(app_conn)
        self.assertEqual(
            self._escalations(notice_id, SEAT_B)[person_a]["held_by"], SEAT_B
        )

        # Transfer 2: Seat B leaves -> Seat C (`campus_on_call`).
        self._leave(SEAT_B)
        self._beat(app_conn)
        after_c = self._escalations(notice_id, SEAT_C)[person_a]
        self.assertEqual(
            (after_c["held_by"], after_c["holder_basis"]),
            (SEAT_C, "campus_on_call"),
        )

        h1, h2, h3 = self._holdings(task_a)
        self.assertEqual(
            [
                (h["holder_ref"], h["ended_reason"], h["from_holding"])
                for h in (h1, h2, h3)
            ],
            [
                (SEAT_A, "holder_left", None),
                (SEAT_B, "holder_left", h1["holding_id"]),
                (SEAT_C, None, h2["holding_id"]),
            ],
        )

        res = self._client(SEAT_C).post(
            f"/api/console/escalations/{task_a}/resolve",
            json={"reason": "met chain-a in person at north entry"},
        )
        self.assertEqual(res.status_code, 200, res.text)

        bundle, path = self._seal_and_export_scoped(
            app_conn, card_id, name="multi-transfer"
        )
        cli, _ = self._verify_shipped_and_intree(path)
        self.assertEqual(cli.returncode, 0, cli.stdout + cli.stderr)

        [closing] = [
            e
            for e in bundle["events"]
            if e["literal"] == "restore_reach.resolved"
            and e["payload"]["task_id"] == task_a
        ]
        self.assertEqual(
            closing["payload"].get("holding_id"),
            h3["holding_id"],
            "verified closing event omits final holding_id h3 after A->B->C transfer",
        )
        self.assertEqual(
            closing["payload"].get("holder"),
            SEAT_C,
            "verified closing event omits final holder Seat C",
        )
        bundle_text = json.dumps(bundle["events"])
        self.assertIn(
            SEAT_B,
            bundle_text,
            "intermediate holder Seat B vanished completely from the verified scoped export",
        )
        self.assertIn(
            h2["holding_id"],
            bundle_text,
            "intermediate holding_id h2 vanished completely from the verified scoped export",
        )


class Test1182HolderEnforcementAndTakeover(_Sweep1182Campus):
    """D3, D4, D5: Non-holder closure, unheld closure, and card-reassignment
    vs missing follow-up take-over route (`PRODUCT_RULINGS.md:1579-1594`)."""

    def test_defect_03_non_holder_closes_another_seats_followup_without_takeover(
        self,
    ):
        """BLOCKING (Founder Ruling `#1182`, `PRODUCT_RULINGS.md:1579-1594`).
        Faults: `packages/spine/api/console_api.py:3057-3151` and
        `packages/spine/notify/restore_reach.py:1854-2033`.
        Only the seat holding the follow-up (or a seat that first recorded a
        reasoned take-over) may close it; any other seat must be refused with
        nothing written."""
        self._seat(SEAT_A, "Hold Seat A")
        self._seat(SEAT_B, "Hold Seat B")
        self._roster(APPROVER, SEAT_A, SEAT_B)
        app_conn = self._app_conn("sw1182-nonholder")

        card_id, notice_id, [person_a, _], _ = self._expired_notice(
            app_conn, ("held-a", "held-b")
        )
        self._leave(SEAT_A)
        self._beat(app_conn)
        row = self._escalations(notice_id, SEAT_B)[person_a]
        self.assertEqual(row["held_by"], SEAT_B)
        task_a = row["task_id"]

        # APPROVER (dean-rivera) does NOT hold task_a and recorded NO take-over.
        r = self._client(APPROVER).post(
            f"/api/console/escalations/{task_a}/resolve",
            json={"reason": "closing colleague's task without taking it over"},
        )
        self.assertIn(
            r.status_code,
            (403, 409),
            f"non-holder {APPROVER!r} closed {SEAT_B!r}'s follow-up without "
            f"take-over (HTTP {r.status_code}: {r.text})",
        )
        self.assertIn(person_a, self._escalations(notice_id, SEAT_B))

    def test_defect_04_unheld_followup_closed_without_takeover(self):
        """BLOCKING (Founder Ruling `#1182`, `PRODUCT_RULINGS.md:1584`:
        'a follow-up nobody holds needs a take-over before it can be closed').
        Faults: `packages/spine/api/console_api.py:3057-3151` and
        `packages/spine/notify/restore_reach.py:1854-2033`."""
        self._seat(SEAT_A, "Unheld Seat A")
        self._seat(SEAT_B, "Unheld Seat B")
        self._roster(APPROVER, SEAT_A, SEAT_B)
        app_conn = self._app_conn("sw1182-unheld")

        _card_id, notice_id, [person_u], _ = self._expired_notice(
            app_conn, ("unheld-person",)
        )
        # Seat A leaves and NO worker beat has run yet -> nobody holds task_u.
        self._leave(SEAT_A)
        row = self._escalations(notice_id, SEAT_B)[person_u]
        self.assertIsNone(row["held_by"], "fixture: follow-up should be unheld")
        task_u = row["task_id"]

        r = self._client(SEAT_B).post(
            f"/api/console/escalations/{task_u}/resolve",
            json={"reason": "closing unheld task without recording take-over"},
        )
        self.assertIn(
            r.status_code,
            (403, 409),
            f"unheld follow-up was closed without a recorded take-over "
            f"(HTTP {r.status_code}: {r.text})",
        )

    def test_defect_05_card_reassignment_orphans_followup_holding_with_no_takeover_route(
        self,
    ):
        """BLOCKING (explicit card reassignment vs worker reassignment + missing
        follow-up take-over route).
        Faults: `packages/spine/notify/owed.py:505-522, 567-587` (`hold_unheld`
        never moves an open follow-up when a card's assignment is reassigned
        while the prior assignee stays active; `duty_moved` is never written)
        and `packages/spine/api/console_api.py` (no take-over route exists for
        last-inch follow-ups; `taken_over` is never written)."""
        self._seat(SEAT_A, "Assign Seat A")
        self._seat(SEAT_B, "Assign Seat B")
        self._roster(APPROVER, SEAT_A, SEAT_B)
        app_conn = self._app_conn("sw1182-reassign")

        card_id, notice_id, [person_r], assignment_id = self._expired_notice(
            app_conn, ("reassigned-person",), assign_to=SEAT_A
        )
        self.assertIsNotNone(assignment_id)
        before = self._escalations(notice_id, SEAT_A)[person_r]
        self.assertEqual(
            (before["held_by"], before["holder_basis"]),
            (SEAT_A, "card_assignee"),
        )
        task_r = before["task_id"]

        # Dispatcher reassigns the card from Seat A to Seat B (Seat A stays active).
        reassigned = self._client(DISPATCHER).post(
            f"/api/console/assignments/{assignment_id}/reassign",
            json={
                "assignee_ref": SEAT_B,
                "ack_minutes": 30,
                "reason": "Seat A shifted off the building wing",
            },
        )
        self.assertEqual(reassigned.status_code, 200, reassigned.text)
        self._beat(app_conn)

        after = self._escalations(notice_id, SEAT_B)[person_r]
        takeover_routes = [
            getattr(route, "path", "")
            for route in app.routes
            if "escalation" in getattr(route, "path", "")
            and "take" in getattr(route, "path", "")
        ]
        self.assertTrue(
            after["held_by"] == SEAT_B or bool(takeover_routes),
            "after explicit card reassignment Seat A -> Seat B, follow-up "
            f"{task_r} remains stuck on {after['held_by']!r} (duty_moved never "
            "triggered) AND no follow-up take-over route exists on the console "
            "API for Seat B to lawfully assume responsibility",
        )


class Test1182ScopedExportStrayCheckpoint(_Sweep1182Campus):
    """D6: A stray unverified checkpoint row in INSERT-only `spine.checkpoints`
    poisons `export_card_scoped` even after `#2306` `checkpoint_tenant`
    recovery succeeds and full-chain `export_card` verifies GREEN."""

    def test_defect_06_stray_unverified_tenant_checkpoint_poisons_export_card_scoped(
        self,
    ):
        """BLOCKING (`packages/spine/proof/export.py:749-755, 960`).
        `spine_app` (non-owner role) holds INSERT on INSERT-only
        `spine.checkpoints`. When an unverified/null-token or foreign-CA row
        sits over the tenant root at `seq_to` before `checkpoint_tenant` signs
        the valid row (the `#2306` scenario), `checkpoint_tenant` succeeds and
        full-chain `export_card` verifies `GREEN`, yet `_select_scoped_anchor`
        matches the unverified row first (`break` without checking `tsa1_ref`)
        and `export_card_scoped` drops the valid tenant checkpoint, turning
        scoped exports `RED [chain]` under both verifiers."""
        self._seat(SEAT_A, "Anchor Seat A")
        self._seat(SEAT_B, "Anchor Seat B")
        self._roster(APPROVER, SEAT_A, SEAT_B)
        app_conn = self._app_conn("sw1182-stray-cp")

        card_id, notice_id, [person_a, _], _ = self._expired_notice(
            app_conn, ("anchor-a", "anchor-b")
        )
        self._leave(SEAT_A)
        self._beat(app_conn)
        task_a = self._escalations(notice_id, SEAT_B)[person_a]["task_id"]
        res = self._client(SEAT_B).post(
            f"/api/console/escalations/{task_a}/resolve",
            json={"reason": "reached anchor-a at front desk"},
        )
        self.assertEqual(res.status_code, 200, res.text)

        folded = fold_staging(app_conn, tenant_id=T)
        self.assertEqual(folded["quarantined"], 0, folded)
        checkpoint_card(
            app_conn,
            tenant_id=T,
            card_id=card_id,
            sign=self.signer,
            trusted_ca_pem=self.ca_pem,
        )

        # Compute current tenant root and insert a foreign-CA-signed stray row
        # as spine_app (non-owner role!) before checkpoint_tenant runs (#2306).
        chain_rows = app_conn.execute(
            "SELECT seq, row_hash FROM spine.events "
            "WHERE tenant_id = %s ORDER BY seq",
            (T,),
        ).fetchall()
        seq_from, seq_to = chain_rows[0][0], chain_rows[-1][0]
        t_root = tenant_root([bytes(h) for _, h in chain_rows])
        foreign_token = base64.b64encode(
            self.foreign_signer(
                make_query(checkpoint_digest(t_root, seq_from, seq_to))
            )
        ).decode("ascii")
        stray_id = app_conn.execute(
            "INSERT INTO spine.checkpoints (tenant_id, seq_from, seq_to, "
            "root_hash, tsa1_ref) VALUES (%s, %s, %s, %s, %s) "
            "RETURNING checkpoint_id::text",
            (T, seq_from, seq_to, t_root, foreign_token),
        ).fetchone()[0]

        # Per #2306, checkpoint_tenant ignores the foreign-CA stray row and
        # signs a genuine tenant checkpoint over the same head.
        valid_id = checkpoint_tenant(
            app_conn,
            tenant_id=T,
            sign=self.signer,
            trusted_ca_pem=self.ca_pem,
        )
        self.assertIsNotNone(valid_id)
        self.assertNotEqual(valid_id, stray_id)

        # Control: full-chain export_card verifies GREEN under both verifiers.
        full_path = os.path.join(self.workdir, "stray-full.json")
        write_export(full_path, export_card(app_conn, tenant_id=T, card_id=card_id))
        full_cli, full_intree = self._verify_shipped_and_intree(full_path)
        self.assertEqual(full_cli.returncode, 0, full_cli.stdout + full_cli.stderr)
        self.assertTrue(full_intree.ok, full_intree.detail)

        # Scoped export MUST also verify GREEN (SCOPED) using valid_id rather
        # than selecting only stray_id and dropping valid_id.
        scoped = export_card_scoped(app_conn, tenant_id=T, card_id=card_id)
        scoped_path = os.path.join(self.workdir, "stray-scoped.json")
        write_export(scoped_path, scoped)
        scoped_cli, scoped_intree = self._verify_shipped_and_intree(scoped_path)
        cp_ids = [cp.get("checkpoint_id") for cp in scoped["checkpoints"]]
        self.assertEqual(
            scoped_cli.returncode,
            0,
            f"export_card_scoped selected stray foreign-CA checkpoint {stray_id} "
            f"and dropped valid tenant checkpoint {valid_id} (shipped cp_ids="
            f"{cp_ids}): {scoped_cli.stdout}{scoped_cli.stderr}",
        )
        self.assertTrue(scoped_intree.ok, scoped_intree.detail)

class Test1182ScopedExportHigherNullCheckpoint(_Sweep1182Campus):
    """D7: A stray `tsa1_ref = NULL` checkpoint row at a higher `seq_to`
    retroactively breaks `export_card_scoped` for an already-anchored card."""

    def test_defect_07_higher_seq_null_token_checkpoint_poisons_older_anchored_card_scoped_export(
        self,
    ):
        """BLOCKING (`packages/spine/proof/export.py:749-755, 960`).
        Card 1 is fully anchored under a genuine tenant checkpoint `CP_valid`
        at seq `1..N`. Later, Card 2 folds an event (seq `N+1`) and a stray
        `tsa1_ref = NULL` row lands in INSERT-only `spine.checkpoints` at seq
        `1..N+1` over the new tenant root. Because `_select_scoped_anchor` sorts
        by `-seq_to` and `break`s on the first matching `root_hash` without
        checking `tsa1_ref`, Card 1's `export_card_scoped` switches away from
        `CP_valid` to the NULL-token row at `N+1` and turns permanently
        `RED [chain]` even though Card 1 and `CP_valid` are untouched."""
        self._seat(SEAT_A, "HigherSeq Seat A")
        self._seat(SEAT_B, "HigherSeq Seat B")
        self._roster(APPROVER, SEAT_A, SEAT_B)
        app_conn = self._app_conn("sw1182-higher-null-cp")

        card_1, notice_1, [person_1], _ = self._expired_notice(
            app_conn, ("anchored-one",)
        )
        self._leave(SEAT_A)
        self._beat(app_conn)
        task_1 = self._escalations(notice_1, SEAT_B)[person_1]["task_id"]
        r = self._client(SEAT_B).post(
            f"/api/console/escalations/{task_1}/resolve",
            json={"reason": "reached anchored-one in person"},
        )
        self.assertEqual(r.status_code, 200, r.text)

        # Anchor Card 1 + tenant cleanly; confirm baseline scoped export is GREEN.
        _, before_path = self._seal_and_export_scoped(
            app_conn, card_1, name="before-higher-null"
        )
        before_cli, before_intree = self._verify_shipped_and_intree(before_path)
        self.assertEqual(before_cli.returncode, 0, before_cli.stdout + before_cli.stderr)
        self.assertTrue(before_intree.ok, before_intree.detail)

        # Card 2 folds an event; a stray tsa1_ref=NULL checkpoint row lands at
        # the higher head seq N+k under spine_app.
        card_2, _, _, _ = self._expired_notice(app_conn, ("later-two",))
        folded_2 = fold_staging(app_conn, tenant_id=T)
        self.assertGreaterEqual(folded_2["sealed"], 1, folded_2)
        rows_after = app_conn.execute(
            "SELECT seq, row_hash FROM spine.events "
            "WHERE tenant_id = %s ORDER BY seq",
            (T,),
        ).fetchall()
        sf, st = rows_after[0][0], rows_after[-1][0]
        root_after = tenant_root([bytes(h) for _, h in rows_after])
        null_cp_id = app_conn.execute(
            "INSERT INTO spine.checkpoints (tenant_id, seq_from, seq_to, "
            "root_hash, tsa1_ref) VALUES (%s, %s, %s, %s, NULL) "
            "RETURNING checkpoint_id::text",
            (T, sf, st, root_after),
        ).fetchone()[0]
        self.assertNotEqual(card_1, card_2)

        # Card 1's scoped export MUST remain GREEN (SCOPED) by ignoring the
        # NULL-token row and staying anchored on its verified tenant checkpoint.
        scoped_after = export_card_scoped(app_conn, tenant_id=T, card_id=card_1)
        after_path = os.path.join(self.workdir, "after-higher-null.json")
        write_export(after_path, scoped_after)
        after_cli, after_intree = self._verify_shipped_and_intree(after_path)
        self.assertEqual(
            after_cli.returncode,
            0,
            f"Card 1 scoped export broke after stray NULL-token checkpoint "
            f"{null_cp_id} at higher seq_to={st}: "
            f"{after_cli.stdout}{after_cli.stderr}",
        )
        self.assertTrue(after_intree.ok, after_intree.detail)


if __name__ == "__main__":
    unittest.main()
