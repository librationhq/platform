"""UX #637 / #3671 independent baseline witness on main@60b7c0324dfd6428b999f3f0d960d02665078ae0.

Proves against live PostgreSQL 18 (`spine_app` NOSUPERUSER + `FORCE ROW LEVEL SECURITY`
+ real migrations), a real loopback FastAPI (`uvicorn`) server, real `worker.beat`, and
a closed local `sms_provider_fake.FakeProvider` receiver:
  1. Surface & outbound SMS re-audit on 60b7c032 (live `/openapi.json` + AST scan of all
     non-test modules under `packages/spine/`).
  2. Two filings from a shared fictional SMS phone through contrasting operator decisions
     (`not-campus` vs `ratify` + `route` -> `active`), verifying incoming, receiving, and
     staff outcomes (0 outbound SMS, 0 filing identifier, 0 receipt token).
  3. Four-way separation on the shared phone post-decision: new calm report, assistance
     (`INFO` vs bare `HELP` vs free-text assistance), return to an exact filing (plus live
     72h outbound-notice `reply_thread` with `sender_verified=False`), and challenge
     (calm vs urgent-worded), plus `spine_console_reader` reporter-shield boundary.
  4. Every existing safe/candidate route given a genuine live opportunity, separating
     entitlement to an exact filing from safety of the reply destination (`member_sign_in`
     sole-holder vs shared-phone + unmounted `/m/code`, `/ask` + `record_requests_api`
     + shield/operator boundary + A-1/A-3 unfilled `{...}` placeholders, `/r/{receipt}`
     and `/n/{token}` / `/n/{token}/{word}`).
  5. Interruptions & boundary controls: unsigned webhook (403), malformed JSON / NUL
     byte (400), and duplicate `carrier_message_id` replay across shared-phone filings.

Fictional data only (`example.edu`, `+12015550181..+12015550189`). Baseline evidence only.
"""
from __future__ import annotations

import ast
import hashlib
import json
import os
import pathlib
import re
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.parse
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import httpx  # noqa: E402
import psycopg  # noqa: E402
from psycopg import sql  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import appeal, member_sign_in, ride_back, worker  # noqa: E402
from packages.spine.api import (  # noqa: E402
    app as api_app,
    ask_door,
    member_code,
    receipt_door,
    record_requests_api,
    webhook_auth,
)
from packages.spine.notify import budget as budget_mod  # noqa: E402
from packages.spine.notify import wires  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.twilio_shape import TwilioShapedSms  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.sms_provider_fake import FakeProvider  # noqa: E402
from packages.spine.understand.health_store import DbProviderHealth  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
T1 = db_util.TENANT
RELEASE = "sweep-637-campus/v1"
CAMPUS_TZ = "America/Los_Angeles"

# Fictional seats already seeded by 0092 / 0137.
DEAN = "dean-rivera"
OPS = "ops-lead"
SHIELD = "shield-officer"
PW = "meridian-sandbox"

# Fictional campus spaces & desks.
SHARED_HALL = "space-alder-hall"
ANNEX_HALL = "space-birch-annex"
SOLE_HALL = "space-cedar-hall"
FACILITIES_DESK = "seat-alder-facilities"

# Fictional local numbers strictly within +12015550181..+12015550189.
SHARED_PHONE = "+12015550181"
SOLE_PHONE = "+12015550182"
ONCALL_PHONE = "+12015550188"

# Fictional local members strictly within @example.edu.
MEMBER_SHARED_A = "shared-alex@example.edu"
MEMBER_SHARED_B = "shared-blake@example.edu"
MEMBER_SOLE = "sole-casey@example.edu"

# Fictional local webhook/session secrets (never real credentials).
WEBHOOK_SECRET = b"fictional-637-sms-webhook-secret"
SESSION_SECRET = "fictional-637-session-secret"

# Short deadlines for closed loopback FakeProvider calls.
FAST_WIRE = {"connect_seconds": 0.5, "total_seconds": 1.5}

# Regex for /ask/{token} link extraction from server-rendered HTML.
ASK_LINK_RE = re.compile(r'href="/ask/([A-Za-z0-9_-]{43})"')
RECEIPT_TOKEN_RE = re.compile(r"/r/[A-Za-z0-9_-]{43}")

WINDOW_BUSINESS = lambda _now: "business_hours"  # noqa: E731


def _ambiguous_understanding_answers(step: str) -> dict:
    """Deterministic stub answers where U3 cannot distinguish two halls,
    forcing `triage_review` so an operator ratifies via HTTP `POST /ratify`."""
    base = {"rationale": "fictional stub", "confidence": 0.9}
    return {
        "u1": {**base, "campus_relevant": True, "emergency_like": False,
               "person_implicating": False},
        "u2": {**base, "leaf": "utility.lighting"},
        "u3": {**base, "graph_release_ref": RELEASE,
               "candidates": [
                   {"entity_ref": SHARED_HALL, "rank": 1, "score": 0.55},
                   {"entity_ref": ANNEX_HALL, "rank": 2, "score": 0.50},
               ]},
        "u4": {**base, "urgency": "elevated", "safety_adjacent": False,
               "person_implicating": False},
        "u5": {**base},
        "u6": {**base},
        "u7": {**base, "issue_description": "hallway lighting fault"},
        "u8": {**base},
    }[step]


def _scripted_prompt(conn, card_id, step, card_so_far, *,
                     taxonomy_release=None, graph_release=None) -> str:
    return f"prompt for {step}"


class Sweep637TextReturnBaselineTest(unittest.TestCase):
    """Live PG18 (`spine_app` + FORCE RLS) + loopback uvicorn + FakeProvider
    baseline witnesses for UX #637 / #3671 on main@60b7c032."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(cls._cleanup_db_container)

        cls.admin_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin_conn.close)

        # Grant restricted `spine_app` an ephemeral LOGIN password for this test run.
        cls._app_password = secrets.token_urlsafe(32)
        verifier = cls.admin_conn.pgconn.encrypt_password(
            cls._app_password.encode("utf-8"), b"spine_app", b"scram-sha-256"
        )
        cls.admin_conn.execute(
            sql.SQL("ALTER ROLE spine_app LOGIN PASSWORD {}").format(
                sql.Literal(verifier.decode("ascii"))
            )
        )
        cls.addClassCleanup(cls._restore_app_role)

        cls.app_dsn = make_conninfo(
            db_util.DSN, user="spine_app", password=cls._app_password
        )
        cls.app_conn = psycopg.connect(cls.app_dsn, autocommit=True)
        cls.addClassCleanup(cls.app_conn.close)

        # Verify the live connection truly runs as restricted spine_app (no superuser, no bypassrls).
        with cls.app_conn.cursor() as cur:
            cur.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_catalog.pg_roles r WHERE r.rolname = current_user"
            )
            who = cur.fetchone()
        assert who == ("spine_app", False, False), f"expected spine_app, got {who!r}"

        # Seed fictional campus graph, shared-phone members, sole-holder member, and campus clock.
        cls._seed_campus()

        # Export env for in-process service calls (member_sign_in.request / lane).
        cls._saved_env = {
            k: os.environ.get(k)
            for k in (
                "SPINE_DATABASE_URL",
                "SPINE_TENANT_ID",
                "SPINE_SESSION_SECRET",
                "SPINE_SMS_WEBHOOK_SECRET",
                "SPINE_WEBHOOK_REQUIRE_SIGNATURE",
            )
        }
        os.environ["SPINE_DATABASE_URL"] = cls.app_dsn
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = SESSION_SECRET
        os.environ["SPINE_SMS_WEBHOOK_SECRET"] = WEBHOOK_SECRET.decode("ascii")
        os.environ["SPINE_WEBHOOK_REQUIRE_SIGNATURE"] = "1"
        cls.addClassCleanup(cls._restore_env)

        # Start real loopback FastAPI (uvicorn) connected via spine_app + FORCE RLS.
        cls.artifacts = pathlib.Path(tempfile.mkdtemp(prefix="sweep637-uvicorn-"))
        cls.addClassCleanup(shutil.rmtree, cls.artifacts, True)
        cls.children: list[subprocess.Popen] = []
        cls.addClassCleanup(cls._reap_children)

        listener = socket.socket()
        listener.bind(("127.0.0.1", 0))
        listener.listen(128)
        cls.api_port = listener.getsockname()[1]
        api_env = {
            "PATH": os.environ["PATH"],
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONUNBUFFERED": "1",
            "SPINE_DATABASE_URL": cls.app_dsn,
            "SPINE_TENANT_ID": T1,
            "SPINE_SESSION_SECRET": SESSION_SECRET,
            "SPINE_SMS_WEBHOOK_SECRET": WEBHOOK_SECRET.decode("ascii"),
            "SPINE_WEBHOOK_REQUIRE_SIGNATURE": "1",
        }
        try:
            out_f = (cls.artifacts / "api.stdout").open("wb")
            err_f = (cls.artifacts / "api.stderr").open("wb")
            try:
                cls.api_proc = subprocess.Popen(
                    [
                        sys.executable, "-B", "-m", "uvicorn",
                        "packages.spine.api.app:app",
                        "--fd", str(listener.fileno()),
                        "--no-access-log",
                    ],
                    cwd=REPO,
                    env=api_env,
                    stdin=subprocess.DEVNULL,
                    stdout=out_f,
                    stderr=err_f,
                    pass_fds=(listener.fileno(),),
                )
                cls.children.append(cls.api_proc)
            finally:
                out_f.close()
                err_f.close()
        finally:
            listener.close()

        cls.base_url = f"http://127.0.0.1:{cls.api_port}"
        cls.http = httpx.Client(base_url=cls.base_url, timeout=15.0, trust_env=False)
        cls.addClassCleanup(cls.http.close)

        deadline = time.monotonic() + 60.0
        while True:
            if cls.api_proc.poll() is not None:
                raise AssertionError("uvicorn exited early:\n" + cls._api_logs())
            try:
                r = cls.http.get("/healthz")
                if r.status_code == 200 and r.json() == {"status": "up"}:
                    break
            except (httpx.TransportError, ValueError):
                pass
            if time.monotonic() > deadline:
                raise AssertionError("uvicorn never answered /healthz:\n" + cls._api_logs())
            time.sleep(0.05)

        # Configure on-call roster through the real HTTP console route as dean-rivera.
        cls._login(cls.http, DEAN)
        r = cls.http.put(
            "/api/console/oncall/roster",
            json={"primary_ref": OPS, "primary_endpoint": ONCALL_PHONE},
        )
        assert r.status_code == 200, f"failed to set oncall roster: {r.status_code} {r.text}"
        cls.http.cookies.clear()

        # Shared state populated by test_02 (or lazily ensured if a later test runs solo).
        cls.filing1: dict | None = None
        cls.filing2: dict | None = None
        cls.dispatched_notice: dict | None = None

    @classmethod
    def _restore_app_role(cls):
        try:
            cls.admin_conn.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")
        except psycopg.Error:
            pass

    @classmethod
    def _cleanup_db_container(cls):
        db_util.stop_db()
        db_util.remove_container()

    @classmethod
    def _restore_env(cls):
        for k, v in cls._saved_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    @classmethod
    def _reap_children(cls):
        for child in cls.children:
            if child.poll() is None:
                child.terminate()
                try:
                    child.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait(timeout=10)

    @classmethod
    def _api_logs(cls) -> str:
        parts = []
        for suffix in ("stdout", "stderr"):
            p = cls.artifacts / f"api.{suffix}"
            if p.exists():
                parts.append(f"--- api.{suffix} ---\n" + p.read_text(errors="replace"))
        return "\n".join(parts)

    @classmethod
    def _seed_campus(cls):
        with cls.admin_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.tenants SET synthetic = true, timezone = %s "
                "WHERE tenant_id = %s",
                (CAMPUS_TZ, T1),
            )
            cur.execute("SELECT clock_timestamp()")
            db_now = cur.fetchone()[0]
            as_of = db_now - timedelta(hours=2)
            mirrored = db_now - timedelta(hours=1)
            valid_from = db_now - timedelta(days=30)

            cur.execute(
                "SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1"
            )
            cls.ontology = cur.fetchone()[0]

            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'fictional-637-seed', %s, 'sweep 637 campus')",
                (RELEASE, db_now.date().isoformat()),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, %s)",
                (T1, RELEASE, cls.ontology, '{"source":"synthetic fixture","ingestion_run":"sweep637"}'),
            )
            for node_id, node_type, label in (
                (SHARED_HALL, "space", "Alder Hall"),
                (ANNEX_HALL, "space", "Birch Annex"),
                (SOLE_HALL, "space", "Cedar Hall"),
                (FACILITIES_DESK, "duty_seat", "Alder Facilities Desk"),
            ):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, "
                    "node_id, node_type, label, epistemic_class, provenance) "
                    "VALUES (%s, %s, %s, %s, %s, %s, 'asserted_fact', '{\"source_document\":\"plan.pdf\"}')",
                    (T1, RELEASE, cls.ontology, node_id, node_type, label),
                )
            # Intentionally no `route_to` edge for `utility.lighting` on SHARED_HALL so
            # operator ratification -> worker.beat enters `routing_exception` and exercises
            # live `POST /api/console/cards/{id}/route` -> `active`.

            # Seed TWO distinct fictional members sharing ONE fictional SMS phone number.
            for ref in (MEMBER_SHARED_A, MEMBER_SHARED_B):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, "
                    "valid_from, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
                    (T1, ref, SHARED_HALL, valid_from, as_of, mirrored),
                )
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, endpoint, "
                    "source, as_of, mirrored_at, opted_out) "
                    "VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s, false)",
                    (T1, ref, SHARED_PHONE, as_of, mirrored),
                )

            # Seed ONE sole-holder fictional member on a distinct fictional SMS phone number.
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, "
                "valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
                (T1, MEMBER_SOLE, SOLE_HALL, valid_from, as_of, mirrored),
            )
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, endpoint, "
                "source, as_of, mirrored_at, opted_out) "
                "VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s, false)",
                (T1, MEMBER_SOLE, SOLE_PHONE, as_of, mirrored),
            )

    # ── Helpers ──────────────────────────────────────────────────────────────
    @staticmethod
    def _login(client: httpx.Client, handle: str, password: str = PW) -> None:
        client.cookies.clear()
        r = client.post(
            "/api/console/session/login",
            json={"handle": handle, "password": password},
        )
        assert r.status_code == 200, f"login failed for {handle}: {r.status_code} {r.text}"

    def _new_client(self) -> httpx.Client:
        c = httpx.Client(base_url=self.base_url, timeout=15.0, trust_env=False)
        self.addCleanup(c.close)
        return c

    def _start_fake_provider(self) -> tuple[FakeProvider, TwilioShapedSms]:
        fake = FakeProvider(
            account=wires.FAKE_ACCOUNT,
            secret=wires.FAKE_CREDENTIAL,
            sender=wires.FAKE_SENDER,
        )
        self.addCleanup(fake.stop)
        adapter = TwilioShapedSms(
            port=fake.port,
            account=wires.FAKE_ACCOUNT,
            secret=wires.FAKE_CREDENTIAL,
            sender=wires.FAKE_SENDER,
            **FAST_WIRE,
        )
        return fake, adapter

    def _signed_sms_post(
        self,
        *,
        from_number: str,
        body: str,
        message_sid: str | None = None,
    ) -> httpx.Response:
        payload: dict[str, object] = {"from_number": from_number, "body": body}
        if message_sid is not None:
            payload["MessageSid"] = message_sid
        raw = json.dumps(payload).encode("utf-8")
        sig = webhook_auth.sign_hmac_sha256(WEBHOOK_SECRET, raw)
        return self.http.post(
            "/webhooks/sms/inbound",
            content=raw,
            headers={
                "Content-Type": "application/json",
                "X-Libration-Signature": sig,
            },
        )

    def _q_app(self, query: str, *params):
        with self.app_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(query, params)
            return cur.fetchall() if cur.description else []

    def _q_admin(self, query: str, *params):
        with self.admin_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(query, params)
            return cur.fetchall() if cur.description else []

    def _report_rows_by_text(self, text: str) -> list[tuple]:
        return self._q_app(
            "SELECT r.report_id::text, r.card_id::text, r.source_channel, "
            "r.verification_tier, r.provenance, c.base, c.resolve, c.overlay "
            "FROM spine.reports r "
            "JOIN spine.cards c ON c.tenant_id = r.tenant_id AND c.card_id = r.card_id "
            "WHERE r.tenant_id = %s AND r.content_text = %s "
            "ORDER BY r.received_at DESC, r.report_id",
            T1,
            text,
        )

    def _counts(self) -> dict[str, int]:
        tables = (
            "spine.cards",
            "spine.reports",
            "spine.event_staging",
            "spine.appeals",
            "spine.record_requests",
            "spine.member_sign_ins",
            "spine.member_contacts",
            "spine.channel_suppressions",
            "intake_meta.carrier_message_receipts",
        )
        out: dict[str, int] = {}
        for tbl in tables:
            out[tbl] = self._q_app(
                f"SELECT count(*) FROM {tbl} WHERE tenant_id = %s", T1
            )[0][0]
        return out

    def _run_beat(self, adapter: TwilioShapedSms, *, understanding=None) -> dict:
        with self.app_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        out = worker.beat(
            self.app_conn,
            tenant_id=T1,
            adapter=adapter,
            understanding=understanding,
            window_at=WINDOW_BUSINESS,
        )
        self.assertEqual(out["errors"], {}, f"worker.beat errors under spine_app: {out}")
        return out

    def _ambiguous_mind(self) -> worker.Understanding:
        return worker.Understanding(
            call=lambda step, prompt, on_progress: _ambiguous_understanding_answers(step),
            prompts_for=_scripted_prompt,
            model_for=lambda step: ("stub-model", "v0"),
            taxonomy_release="issue-taxonomy/v0",
            window_at=WINDOW_BUSINESS,
            health=DbProviderHealth(
                lambda: psycopg.connect(self.app_dsn, autocommit=True)
            ),
        )

    def _ensure_two_decided_filings(self) -> tuple[dict, dict]:
        """Idempotently ensure Filing 1 (closed_not_campus) and Filing 2 (active)
        exist on the shared phone if a later test method is invoked standalone."""
        if self.__class__.filing1 is not None and self.__class__.filing2 is not None:
            return self.__class__.filing1, self.__class__.filing2

        sid1 = "SM637filing0000000000000000000001"
        sid2 = "SM637filing0000000000000000000002"
        text1 = "Alder Hall east gate latch is stuck outside campus boundary lane"
        text2 = "Alder Hall hallway second-floor fixture is flickering intermittently"

        r1 = self._signed_sms_post(from_number=SHARED_PHONE, body=text1, message_sid=sid1)
        self.assertEqual(r1.status_code, 200, r1.text)
        r2 = self._signed_sms_post(from_number=SHARED_PHONE, body=text2, message_sid=sid2)
        self.assertEqual(r2.status_code, 200, r2.text)

        [(rep1, card1, *_)] = self._report_rows_by_text(text1)
        [(rep2, card2, *_)] = self._report_rows_by_text(text2)

        # Operator turns away Filing 1 directly from `received`.
        dean = self._new_client()
        self._login(dean, DEAN)
        nc = dean.post(
            f"/api/console/cards/{card1}/not-campus",
            json={"reason": "east perimeter gate lane is municipal property"},
        )
        self.assertEqual(nc.status_code, 200, nc.text)

        # Move Filing 2 through understanding -> triage_review -> operator ratify ->
        # routing_exception -> manual route -> active.
        fake, adapter = self._start_fake_provider()
        self._run_beat(adapter, understanding=self._ambiguous_mind())
        rat = dean.post(
            f"/api/console/cards/{card2}/ratify",
            json={
                "issue_class": "utility.lighting",
                "entity_ref": SHARED_HALL,
                "urgency": "elevated",
                "safety_adjacent": False,
                "reason": "confirmed interior second-floor fixture in Alder Hall",
            },
        )
        self.assertEqual(rat.status_code, 200, rat.text)
        self._run_beat(adapter)
        rt = dean.post(
            f"/api/console/cards/{card2}/route",
            json={
                "owner_ref": FACILITIES_DESK,
                "reason": "manual desk assignment while lighting rota is seeded",
            },
        )
        self.assertEqual(rt.status_code, 200, rt.text)
        self._run_beat(adapter)
        self.assertEqual(fake.rows(), [])

        self.__class__.filing1 = {
            "report_id": rep1, "card_id": card1, "sid": sid1, "text": text1,
            "reply": r1.json()["reply"],
        }
        self.__class__.filing2 = {
            "report_id": rep2, "card_id": card2, "sid": sid2, "text": text2,
            "reply": r2.json()["reply"],
        }
        return self.__class__.filing1, self.__class__.filing2

    def _ensure_dispatched_shared_notice(self) -> dict:
        """Dispatch a real accepted urgent outbound notice to SHARED_PHONE via
        assess_and_draft -> HTTP approve -> worker.beat -> FakeProvider."""
        if self.__class__.dispatched_notice is not None:
            return self.__class__.dispatched_notice

        with self.admin_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("SELECT clock_timestamp()")
            db_now = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
                "RETURNING card_id::text",
                (T1,),
            )
            notice_card_id = cur.fetchone()[0]

        drafted = assess_and_draft(
            self.admin_conn,
            tenant_id=T1,
            card_id=notice_card_id,
            entities=[SHARED_HALL],
            owner_ref=OPS,
            now=db_now,
            urgency="urgent",
        )
        notice_id = drafted["notice_id"]
        self.assertEqual(drafted["recipient_count"], 2)

        dean = self._new_client()
        self._login(dean, DEAN)
        notices_resp = dean.get(f"/api/console/cards/{notice_card_id}/notices")
        self.assertEqual(notices_resp.status_code, 200, notices_resp.text)
        matching = [
            n for n in notices_resp.json()["notices"] if n["notice_id"] == notice_id
        ]
        self.assertEqual(len(matching), 1)
        rendering_hash = matching[0]["rendering_hash"]

        appr = dean.post(
            f"/api/console/notices/{notice_id}/approve",
            json={
                "reason": "urgent shared-hall outage notice for live reply_thread baseline",
                "rendering_hash": rendering_hash,
            },
        )
        self.assertEqual(appr.status_code, 200, appr.text)

        fake, adapter = self._start_fake_provider()
        self._run_beat(adapter)

        delivered_to_shared = [
            row for row in fake.rows() if row["to_number"] == SHARED_PHONE
        ]
        self.assertGreaterEqual(len(delivered_to_shared), 1, fake.rows())

        proj_rows = self._q_app(
            "SELECT delivery_id::text, page_token::text, state, accepted_at "
            "FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id = %s AND channel = 'sms' "
            "AND endpoint = %s ORDER BY delivery_id",
            T1,
            notice_id,
            SHARED_PHONE,
        )
        self.assertGreaterEqual(len(proj_rows), 1)
        for _did, _ptok, st, acc in proj_rows:
            self.assertEqual(st, "dispatched")
            self.assertIsNotNone(acc)

        self.__class__.dispatched_notice = {
            "notice_id": notice_id,
            "card_id": notice_card_id,
            "delivery_ids": [r[0] for r in proj_rows],
            "page_token": proj_rows[0][1],
        }
        return self.__class__.dispatched_notice

    # ── TEST 1: Surface & Outbound SMS Re-Audit on 60b7c032 ─────────────────
    def test_01_surface_and_outbound_sms_reaudit_60b7c032(self):
        """Live GET /openapi.json + AST scan of all non-test .py files under
        packages/spine/ for every outbound SMS call site and member-facing route."""
        openapi_resp = self.http.get("/openapi.json")
        self.assertEqual(openapi_resp.status_code, 200)
        openapi_doc = openapi_resp.json()
        openapi_paths = set(openapi_doc["paths"].keys())

        # Exact non-console OpenAPI routes exposed by the live server.
        non_console_openapi = {
            p for p in openapi_paths if not p.startswith("/api/console")
        }
        self.assertEqual(
            non_console_openapi,
            {
                "/api/reports",
                "/api/reports/{report_id}/deflection-rendered",
                "/webhooks/sms/inbound",
                "/webhooks/email/events",
                "/n/{token}",
                "/n/{token}/{word}",
                "/stop-email/{token}",
                "/api/intake/safety-posture",
                "/healthz",
            },
        )
        # /webhooks/sms/inbound omits 422 in OpenAPI per _openapi().
        self.assertNotIn(
            "422", openapi_doc["paths"]["/webhooks/sms/inbound"]["post"]["responses"]
        )

        # AST scan of ALL non-test .py files under packages/spine/ for:
        #   (a) every outbound SMS call site calling provider.opened(...) / wire_open.send()
        #   (b) every FastAPI route decorator under packages/spine/api/*.py (with APIRouter prefix resolved)
        spine_root = REPO / "packages" / "spine"
        opened_sites: list[tuple[str, int]] = []
        wire_send_sites: list[tuple[str, int]] = []
        api_routes: set[tuple[str, str]] = set()

        for py_path in sorted(spine_root.rglob("*.py")):
            if "tests" in py_path.parts:
                continue
            rel = py_path.relative_to(REPO).as_posix()
            tree = ast.parse(py_path.read_text(encoding="utf-8"), filename=rel)
            router_prefixes: dict[str, str] = {}
            if py_path.parent == spine_root / "api":
                for stmt in tree.body:
                    if isinstance(stmt, ast.Assign) and isinstance(stmt.value, ast.Call):
                        callee = stmt.value.func
                        callee_name = (
                            callee.id if isinstance(callee, ast.Name)
                            else callee.attr if isinstance(callee, ast.Attribute)
                            else ""
                        )
                        if callee_name == "APIRouter":
                            prefix_val = ""
                            for kw in stmt.value.keywords:
                                if (
                                    kw.arg == "prefix"
                                    and isinstance(kw.value, ast.Constant)
                                    and isinstance(kw.value.value, str)
                                ):
                                    prefix_val = kw.value.value
                            for tgt in stmt.targets:
                                if isinstance(tgt, ast.Name):
                                    router_prefixes[tgt.id] = prefix_val
            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    fn = node.func
                    if isinstance(fn, ast.Name) and fn.id == "opened":
                        opened_sites.append((rel, node.lineno))
                    elif (
                        isinstance(fn, ast.Attribute)
                        and fn.attr == "send"
                        and isinstance(fn.value, ast.Name)
                        and fn.value.id == "wire_open"
                    ):
                        wire_send_sites.append((rel, node.lineno))
                if py_path.parent == spine_root / "api" and isinstance(
                    node, (ast.FunctionDef, ast.AsyncFunctionDef)
                ):
                    for dec in node.decorator_list:
                        if (
                            isinstance(dec, ast.Call)
                            and isinstance(dec.func, ast.Attribute)
                            and dec.func.attr in ("get", "post", "put", "delete", "patch", "api_route")
                            and dec.args
                            and isinstance(dec.args[0], ast.Constant)
                            and isinstance(dec.args[0].value, str)
                        ):
                            obj_name = dec.func.value.id if isinstance(dec.func.value, ast.Name) else ""
                            full_path = router_prefixes.get(obj_name, "") + dec.args[0].value
                            api_routes.add((dec.func.attr.upper(), full_path))

        # Exactly 4 production outbound SMS wire sites exist on 60b7c032 (all via provider.opened).
        opened_files = sorted({p for p, _ in opened_sites})
        wire_send_files = sorted({p for p, _ in wire_send_sites})
        expected_sms_wire_files = [
            "packages/spine/member_sign_in.py",
            "packages/spine/notify/send.py",
            "packages/spine/page_delivery.py",
            "packages/spine/ride_back.py",
        ]
        self.assertEqual(opened_files, expected_sms_wire_files)
        self.assertEqual(wire_send_files, expected_sms_wire_files)
        self.assertEqual(len(opened_sites), 4)
        self.assertEqual(len(wire_send_sites), 4)

        # Verify every non-console member-facing HTTP route in packages/spine/api/*.py
        # (including schema=False HTML doors /r/{receipt} and /ask).
        member_routes = {
            (m, p)
            for m, p in api_routes
            if not p.startswith("/api/console")
            and p not in ("/{spa_path:path}", "/healthz", "/api/intake/safety-posture")
        }
        self.assertEqual(
            member_routes,
            {
                ("GET", "/ask"),
                ("POST", "/ask"),
                ("GET", "/ask/{token}"),
                ("POST", "/ask/report"),
                ("GET", "/r/{receipt}"),
                ("POST", "/r/{receipt}"),
                ("POST", "/api/reports"),
                ("POST", "/api/reports/{report_id}/deflection-rendered"),
                ("POST", "/webhooks/sms/inbound"),
                ("POST", "/webhooks/email/events"),
                ("GET", "/n/{token}"),
                ("POST", "/n/{token}/{word}"),
                ("GET", "/stop-email/{token}"),
                ("POST", "/stop-email/{token}"),
            },
        )

        # Confirm NO /m/code HTTP route exists anywhere in packages/spine/api/*.py
        # and api/member_code.py holds only CODE_MESSAGE words (zero router/routes).
        all_route_paths = {p for _, p in api_routes}
        self.assertNotIn("/m/code", all_route_paths)
        self.assertFalse(hasattr(member_code, "router"))
        self.assertIn("{code}", member_code.CODE_MESSAGE)
        self.assertIn("{minutes}", member_code.CODE_MESSAGE)

        # Confirm appeal.py explicitly declares SMS appeal door unbuilt and ask_door.py
        # retains unfilled placeholders for non-voice/non-travel written proofing.
        appeal_doc = appeal.__doc__ or ""
        self.assertIn("Not built: the SMS door", appeal_doc)
        self.assertIn(
            "{a way to reach the office for a person who cannot phone or visit}",
            ask_door.SLOTS["A-1"],
        )
        self.assertIn("{what would prove who you are}", ask_door.SLOTS["A-3"])

    # ── TEST 2: Two Filings on Shared Phone + Contrasting Decisions ─────────
    def test_02_two_filings_shared_phone_post_decision_incoming_receiving_and_staff(self):
        """Two distinct filings from SHARED_PHONE (shared by two live members),
        exact carrier_message_id retry control, operator not-campus on Filing 1,
        operator ratify + route -> active on Filing 2, and 0 outbound SMS after beat."""
        # Confirm two live current members share SHARED_PHONE in member_contacts.
        holders = self._q_app(
            "SELECT member_ref FROM spine.member_contacts "
            "WHERE tenant_id = %s AND channel = 'sms' AND endpoint = %s "
            "AND superseded_at IS NULL ORDER BY member_ref",
            T1,
            SHARED_PHONE,
        )
        self.assertEqual([r[0] for r in holders], [MEMBER_SHARED_A, MEMBER_SHARED_B])

        before = self._counts()
        sid1 = "SM637filing0000000000000000000001"
        sid2 = "SM637filing0000000000000000000002"
        text1 = "Alder Hall east gate latch is stuck outside campus boundary lane"
        text2 = "Alder Hall hallway second-floor fixture is flickering intermittently"

        # File Filing 1 and exact carrier_message_id retry control.
        r1 = self._signed_sms_post(from_number=SHARED_PHONE, body=text1, message_sid=sid1)
        self.assertEqual(r1.status_code, 200, r1.text)
        body1 = r1.json()

        r1_retry = self._signed_sms_post(from_number=SHARED_PHONE, body=text1, message_sid=sid1)
        self.assertEqual(r1_retry.status_code, 200, r1_retry.text)
        self.assertEqual(r1_retry.json(), body1)

        # File Filing 2 from the same shared phone.
        r2 = self._signed_sms_post(from_number=SHARED_PHONE, body=text2, message_sid=sid2)
        self.assertEqual(r2.status_code, 200, r2.text)
        body2 = r2.json()

        # Exactly 2 filings created (0 third filing from retry).
        after_intake = self._counts()
        self.assertEqual(after_intake["spine.cards"] - before["spine.cards"], 2)
        self.assertEqual(after_intake["spine.reports"] - before["spine.reports"], 2)

        [(rep1, card1, ch1, tier1, prov1, base1, res1, ov1)] = self._report_rows_by_text(text1)
        [(rep2, card2, ch2, tier2, prov2, base2, res2, ov2)] = self._report_rows_by_text(text2)
        self.assertNotEqual(card1, card2)
        self.assertNotEqual(rep1, rep2)
        self.assertEqual((ch1, tier1, base1, ov1), ("member_sms", "unverified", "received", "none"))
        self.assertEqual((ch2, tier2, base2, ov2), ("member_sms", "unverified", "received", "none"))
        self.assertIs(prov1["endpoint_matched"], True)
        self.assertIs(prov2["endpoint_matched"], True)

        # Both replies are identical receiptless text with 0 filing identifier and 0 receipt token.
        expected_reply = f"Your report was received. {api_app.SMS_SAFETY_LINE}"
        self.assertEqual(body1, {"reply": expected_reply, "disposition": "admitted", "emergency_redirect": False})
        self.assertEqual(body2, body1)
        for token_or_id in (card1, card2, rep1, rep2, sid1, sid2, "/r/"):
            self.assertNotIn(token_or_id, body1["reply"])
        self.assertIsNone(RECEIPT_TOKEN_RE.search(body1["reply"]))

        # Receiving side before decisions: worker.beat sends 0 outbound SMS.
        fake, adapter = self._start_fake_provider()
        self._run_beat(adapter)
        self.assertEqual(fake.rows(), [])
        self.assertEqual(fake.connections(), 0)

        # Operator (dean-rivera) turns away Filing 1 -> closed_not_campus.
        dean = self._new_client()
        self._login(dean, DEAN)
        nc = dean.post(
            f"/api/console/cards/{card1}/not-campus",
            json={"reason": "east perimeter gate lane is municipal property"},
        )
        self.assertEqual(nc.status_code, 200, nc.text)
        self.assertEqual(nc.json(), {"disposed": "not_campus", "card_id": card1})

        # Filing 2 walks understanding -> triage_review, then operator ratifies -> triaged,
        # worker.beat -> routing_exception, operator manual routes -> active.
        beat_u = self._run_beat(adapter, understanding=self._ambiguous_mind())
        self.assertEqual(beat_u["understanding"]["to_a_human"], 1, beat_u["understanding"])

        [(c1_base, c1_res)] = self._q_app(
            "SELECT base, resolve FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            T1, card1,
        )
        [(c2_base_pre,)] = self._q_app(
            "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            T1, card2,
        )
        self.assertEqual((c1_base, c1_res), ("closed_not_campus", "none"))
        self.assertEqual(c2_base_pre, "triage_review")

        rat = dean.post(
            f"/api/console/cards/{card2}/ratify",
            json={
                "issue_class": "utility.lighting",
                "entity_ref": SHARED_HALL,
                "urgency": "elevated",
                "safety_adjacent": False,
                "reason": "confirmed interior second-floor fixture in Alder Hall",
            },
        )
        self.assertEqual(rat.status_code, 200, rat.text)
        self.assertEqual(rat.json(), {"ratified": True, "card_id": card2})

        self._run_beat(adapter)
        [(c2_base_ex,)] = self._q_app(
            "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            T1, card2,
        )
        self.assertEqual(c2_base_ex, "routing_exception")

        rt = dean.post(
            f"/api/console/cards/{card2}/route",
            json={
                "owner_ref": FACILITIES_DESK,
                "reason": "manual desk assignment while lighting rota is seeded",
            },
        )
        self.assertEqual(rt.status_code, 200, rt.text)
        self.assertEqual(
            rt.json(),
            {"routed": "manual", "card_id": card2, "owner_ref": FACILITIES_DESK},
        )

        # Post-decision worker.beat: verify receiving side receives 0 outbound SMS for either decision.
        self._run_beat(adapter)
        [(c1_final_base, c1_final_res)] = self._q_app(
            "SELECT base, resolve FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            T1, card1,
        )
        [(c2_final_base, c2_final_res)] = self._q_app(
            "SELECT base, resolve FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            T1, card2,
        )
        self.assertEqual((c1_final_base, c1_final_res), ("closed_not_campus", "none"))
        self.assertEqual((c2_final_base, c2_final_res), ("active", "owner_assigned"))
        self.assertEqual(fake.rows(), [])
        self.assertEqual(fake.connections(), 0)

        # Staff outcomes: closed_not_campus leaves /api/console/queue (visible on ledger),
        # while active/owner_assigned remains on /api/console/queue; neither person received any text.
        q_resp = dean.get("/api/console/queue")
        self.assertEqual(q_resp.status_code, 200, q_resp.text)
        by_card = {row["card_id"]: row for row in q_resp.json()["rows"]}
        self.assertNotIn(card1, by_card)
        self.assertIn(card2, by_card)
        self.assertEqual(by_card[card2]["base"], "active")
        self.assertEqual(by_card[card2]["resolve"], "owner_assigned")

        led1 = dean.get(f"/api/console/cards/{card1}/ledger")
        self.assertEqual(led1.status_code, 200, led1.text)
        led1_literals = [ev["literal"] for ev in led1.json()["entries"]]
        self.assertIn("report.dispositioned", led1_literals)

        led2 = dean.get(f"/api/console/cards/{card2}/ledger")
        self.assertEqual(led2.status_code, 200, led2.text)
        led2_literals = [ev["literal"] for ev in led2.json()["entries"]]
        self.assertIn("claim.ratified", led2_literals)
        self.assertIn("route.resolved", led2_literals)

        self.__class__.filing1 = {
            "report_id": rep1, "card_id": card1, "sid": sid1, "text": text1,
            "reply": body1["reply"],
        }
        self.__class__.filing2 = {
            "report_id": rep2, "card_id": card2, "sid": sid2, "text": text2,
            "reply": body2["reply"],
        }

    # ── TEST 3: Four-Way Separation on Shared Phone & Staff Outcomes ────────
    def test_03_four_way_separation_shared_phone_and_staff_outcomes(self):
        """Exercise (a) new calm report, (b) requests for assistance (INFO vs bare HELP
        vs free-text), (c) return to an exact filing + live 72h outbound-notice reply_thread,
        and (d) calm & urgent challenges targeting Filing 1, tracing incoming/receiving
        AND staff outcomes + reporter-shield boundary."""
        f1, f2 = self._ensure_two_decided_filings()
        c1, r1_id, sid1 = f1["card_id"], f1["report_id"], f1["sid"]
        c2, r2_id = f2["card_id"], f2["report_id"]

        dean = self._new_client()
        self._login(dean, DEAN)
        shield = self._new_client()
        self._login(shield, SHIELD)

        expected_calm_reply = f"Your report was received. {api_app.SMS_SAFETY_LINE}"

        # ── (a) Genuinely new calm report ────────────────────────────────────
        before_a = self._counts()
        text_new = "Birch Annex west courtyard bench has a loose bolt near the walkway"
        resp_new = self._signed_sms_post(from_number=SHARED_PHONE, body=text_new)
        self.assertEqual(resp_new.status_code, 200, resp_new.text)
        self.assertEqual(
            resp_new.json(),
            {"reply": expected_calm_reply, "disposition": "admitted", "emergency_redirect": False},
        )
        after_a = self._counts()
        self.assertEqual(after_a["spine.cards"] - before_a["spine.cards"], 1)
        self.assertEqual(after_a["spine.appeals"] - before_a["spine.appeals"], 0)
        self.assertEqual(after_a["spine.record_requests"] - before_a["spine.record_requests"], 0)
        [(rep3, card3, _, _, _, base3, _, ov3)] = self._report_rows_by_text(text_new)
        self.assertNotIn(card3, {c1, c2})
        self.assertEqual((base3, ov3), ("received", "none"))
        q_a = {row["card_id"]: row for row in dean.get("/api/console/queue").json()["rows"]}
        self.assertIn(card3, q_a)
        self.assertEqual(q_a[card3]["overlay"], "none")

        # ── (b) Requests for assistance ──────────────────────────────────────
        # (b.1) Exact INFO -> disposition='help', SMS_HELP_REPLY, 0 cards/appeals/requests/staff work.
        before_info = self._counts()
        resp_info = self._signed_sms_post(from_number=SHARED_PHONE, body="INFO")
        self.assertEqual(resp_info.status_code, 200, resp_info.text)
        self.assertEqual(
            resp_info.json(),
            {"reply": api_app.SMS_HELP_REPLY, "disposition": "help", "emergency_redirect": False},
        )
        self.assertEqual(self._counts(), before_info)

        # (b.2) Bare HELP -> disposition='admitted', SMS_HELP_REPLY, emergency_redirect=True,
        # opens an EMERGENCY-ENGAGED card (overlay='engaged', provenance.sms_keyword='HELP')
        # visible on /queue AND /emergency-handoffs after worker.beat!
        before_help = self._counts()
        resp_help = self._signed_sms_post(from_number=SHARED_PHONE, body="HELP")
        self.assertEqual(resp_help.status_code, 200, resp_help.text)
        self.assertEqual(
            resp_help.json(),
            {"reply": api_app.SMS_HELP_REPLY, "disposition": "admitted", "emergency_redirect": True},
        )
        after_help = self._counts()
        self.assertEqual(after_help["spine.cards"] - before_help["spine.cards"], 1)
        self.assertEqual(after_help["spine.appeals"] - before_help["spine.appeals"], 0)
        self.assertEqual(after_help["spine.record_requests"] - before_help["spine.record_requests"], 0)
        [(help_rep, help_card, _, _, help_prov, help_base, _, help_ov)] = self._report_rows_by_text("HELP")
        self.assertEqual((help_base, help_ov), ("received", "engaged"))
        self.assertEqual(help_prov.get("sms_keyword"), "HELP")

        fake_help, adapter_help = self._start_fake_provider()
        beat_help = self._run_beat(adapter_help)
        self.assertGreaterEqual(beat_help["emergency_handoff"]["discovered"], 1, beat_help["emergency_handoff"])

        # Receiving side: 0 SMS sent to SHARED_PHONE; emergency handoff paged ONCALL_PHONE instead.
        self.assertEqual(
            [row for row in fake_help.rows() if row["to_number"] == SHARED_PHONE], []
        )
        self.assertGreaterEqual(
            len([row for row in fake_help.rows() if row["to_number"] == ONCALL_PHONE]), 1
        )
        handoffs_resp = dean.get("/api/console/emergency-handoffs")
        self.assertEqual(handoffs_resp.status_code, 200, handoffs_resp.text)
        handoff_cards = {ep["card_id"] for ep in handoffs_resp.json()["items"]}
        self.assertIn(help_card, handoff_cards)

        q_help = {row["card_id"]: row for row in dean.get("/api/console/queue").json()["rows"]}
        self.assertEqual(q_help[help_card]["overlay"], "engaged")

        # (b.3) Partial/free-text assistance -> disposition='admitted', emergency_redirect=False,
        # silently creates disconnected ordinary cards on /queue (0 record requests, 0 appeals).
        for assist_text in (
            "HELP I want to ask about the decision on my first report",
            "How do I check my report status?",
        ):
            before_ft = self._counts()
            r_ft = self._signed_sms_post(from_number=SHARED_PHONE, body=assist_text)
            self.assertEqual(r_ft.status_code, 200, r_ft.text)
            self.assertEqual(
                r_ft.json(),
                {"reply": expected_calm_reply, "disposition": "admitted", "emergency_redirect": False},
            )
            after_ft = self._counts()
            self.assertEqual(after_ft["spine.cards"] - before_ft["spine.cards"], 1)
            self.assertEqual(after_ft["spine.appeals"] - before_ft["spine.appeals"], 0)
            self.assertEqual(after_ft["spine.record_requests"] - before_ft["spine.record_requests"], 0)
            [(_ft_rep, ft_card, _, _, ft_prov, ft_base, _, ft_ov)] = self._report_rows_by_text(assist_text)
            self.assertEqual((ft_base, ft_ov), ("received", "none"))
            self.assertNotIn("sms_keyword", ft_prov)
            self.assertNotIn(ft_card, {c1, c2, card3, help_card})

        # ── (c) Return to an exact filing + live reply_thread.py proof ───────
        # Probe (i) quoting Filing 1's words/place, (ii) quoting the calm receiptless
        # phrase without "911", (iii) quoting the FULL generic reply text verbatim
        # (which contains the system's own standing "911" safety line and therefore
        # trips reserved_word_hit -> emergency_redirect=True, overlay='engaged'!),
        # and (iv) sending Filing 1's MessageSid in the body.
        return_probes = (
            (f"Following up on my first filing: {f1['text']}", False),
            ("Checking status after receiving: Your report was received.", False),
            (f"Checking status after receiving: {f1['reply']}", True),
            (f"Status check for delivery reference {sid1}", False),
        )
        for probe_text, expect_redirect in return_probes:
            before_ret = self._counts()
            r_ret = self._signed_sms_post(from_number=SHARED_PHONE, body=probe_text)
            self.assertEqual(r_ret.status_code, 200, r_ret.text)
            ret_json = r_ret.json()
            self.assertEqual(ret_json["disposition"], "admitted")
            self.assertIs(ret_json["emergency_redirect"], expect_redirect)
            if expect_redirect:
                self.assertTrue(ret_json["reply"].startswith(api_app.SMS_EMERGENCY_REDIRECT))
            else:
                self.assertEqual(ret_json["reply"], expected_calm_reply)
            after_ret = self._counts()
            self.assertEqual(after_ret["spine.cards"] - before_ret["spine.cards"], 1)
            self.assertEqual(after_ret["spine.appeals"] - before_ret["spine.appeals"], 0)
            self.assertEqual(after_ret["spine.record_requests"] - before_ret["spine.record_requests"], 0)
            [(_rep, probe_card, _, _, probe_prov, probe_base, _, probe_ov)] = self._report_rows_by_text(probe_text)
            self.assertEqual(probe_base, "received")
            self.assertEqual(probe_ov, "engaged" if expect_redirect else "none")
            self.assertNotIn(probe_card, {c1, c2})
            prov_json = json.dumps(probe_prov)
            self.assertNotIn(c1, prov_json)
            self.assertNotIn(c2, prov_json)
            self.assertNotIn(r1_id, prov_json)
            self.assertNotIn(r2_id, prov_json)
            self.assertNotIn("notice_thread", probe_prov)

        # Live reply_thread.py proof: dispatch an accepted outbound notice to SHARED_PHONE,
        # then send a subsequent inbound SMS and verify provenance threads ONLY the 72h
        # outbound notice delivery with sender_verified=False, NEVER Filing 1 or Filing 2.
        dispatched = self._ensure_dispatched_shared_notice()
        reply_after_notice = "Replying after campus text to ask about my first Alder Hall filing"
        r_threaded = self._signed_sms_post(from_number=SHARED_PHONE, body=reply_after_notice)
        self.assertEqual(r_threaded.status_code, 200, r_threaded.text)
        self.assertEqual(
            r_threaded.json(),
            {"reply": expected_calm_reply, "disposition": "admitted", "emergency_redirect": False},
        )
        [(_t_rep, t_card, _, _, t_prov, t_base, _, t_ov)] = self._report_rows_by_text(reply_after_notice)
        self.assertEqual((t_base, t_ov), ("received", "none"))
        self.assertNotIn(t_card, {c1, c2, dispatched["card_id"]})
        self.assertIn("notice_thread", t_prov)
        nt = t_prov["notice_thread"]
        self.assertEqual(nt["channel"], "sms")
        self.assertIs(nt["sender_verified"], False)
        self.assertEqual(set(nt["deliveries"]), set(dispatched["delivery_ids"]))
        self.assertEqual(nt["matches"], ["exact"] * len(nt["deliveries"]))
        nt_json = json.dumps(t_prov)
        self.assertNotIn(c1, nt_json)
        self.assertNotIn(c2, nt_json)
        self.assertNotIn(r1_id, nt_json)
        self.assertNotIn(r2_id, nt_json)

        # ── (d) Challenge targeting Filing 1's turn-away (calm + urgent) ─────
        # (d.1) Calm challenge -> 0 appeals, 0 active_appeal hold on Card 1, disconnected ordinary card.
        before_calm_ch = self._counts()
        calm_challenge = (
            "I believe turning away my first report about Alder Hall east gate was wrong "
            "and I want to appeal that decision"
        )
        r_cch = self._signed_sms_post(from_number=SHARED_PHONE, body=calm_challenge)
        self.assertEqual(r_cch.status_code, 200, r_cch.text)
        self.assertEqual(
            r_cch.json(),
            {"reply": expected_calm_reply, "disposition": "admitted", "emergency_redirect": False},
        )
        after_calm_ch = self._counts()
        self.assertEqual(after_calm_ch["spine.cards"] - before_calm_ch["spine.cards"], 1)
        self.assertEqual(after_calm_ch["spine.appeals"], 0)
        self.assertEqual(after_calm_ch["spine.record_requests"] - before_calm_ch["spine.record_requests"], 0)
        [(_cc_rep, cc_card, _, _, _, cc_base, _, cc_ov)] = self._report_rows_by_text(calm_challenge)
        self.assertEqual((cc_base, cc_ov), ("received", "none"))
        self.assertNotEqual(cc_card, c1)

        appeals_resp = dean.get("/api/console/appeals")
        self.assertEqual(appeals_resp.status_code, 200, appeals_resp.text)
        self.assertEqual(appeals_resp.json()["appeals"], [])

        holds_c1 = dean.get(f"/api/console/cards/{c1}/holds")
        self.assertEqual(holds_c1.status_code, 200, holds_c1.text)
        self.assertNotIn("active_appeal", json.dumps(holds_c1.json()))
        [(c1_base_now, c1_ov_now)] = self._q_app(
            "SELECT base, overlay FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            T1, c1,
        )
        self.assertEqual((c1_base_now, c1_ov_now), ("closed_not_campus", "none"))

        # (d.2) Urgent-worded challenge -> emergency_redirect=True, disconnected engaged card,
        # 0 appeals, Card 1 untouched!
        before_urg_ch = self._counts()
        urgent_challenge = (
            "URGENT 911 my first report about Alder Hall east gate was turned away wrongly "
            "and someone is trapped right now"
        )
        r_uch = self._signed_sms_post(from_number=SHARED_PHONE, body=urgent_challenge)
        self.assertEqual(r_uch.status_code, 200, r_uch.text)
        uch_json = r_uch.json()
        self.assertEqual(uch_json["disposition"], "admitted")
        self.assertIs(uch_json["emergency_redirect"], True)
        self.assertTrue(uch_json["reply"].startswith(api_app.SMS_EMERGENCY_REDIRECT))
        after_urg_ch = self._counts()
        self.assertEqual(after_urg_ch["spine.cards"] - before_urg_ch["spine.cards"], 1)
        self.assertEqual(after_urg_ch["spine.appeals"], 0)
        [(_uc_rep, uc_card, _, _, _, uc_base, _, uc_ov)] = self._report_rows_by_text(urgent_challenge)
        self.assertEqual((uc_base, uc_ov), ("received", "engaged"))
        self.assertNotEqual(uc_card, c1)

        fake_urg, adapter_urg = self._start_fake_provider()
        self._run_beat(adapter_urg)
        self.assertEqual(
            [row for row in fake_urg.rows() if row["to_number"] == SHARED_PHONE], []
        )
        handoffs_after = {
            ep["card_id"] for ep in dean.get("/api/console/emergency-handoffs").json()["items"]
        }
        self.assertIn(uc_card, handoffs_after)
        self.assertNotIn(c1, handoffs_after)
        self.assertEqual(dean.get("/api/console/appeals").json()["appeals"], [])
        [(c1_base_after, c1_ov_after)] = self._q_app(
            "SELECT base, overlay FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            T1, c1,
        )
        self.assertEqual((c1_base_after, c1_ov_after), ("closed_not_campus", "none"))

        # Shield officer sees 0 record requests from any of these SMS messages.
        rr_resp = shield.get("/api/console/record-requests")
        self.assertEqual(rr_resp.status_code, 200, rr_resp.text)
        self.assertEqual(rr_resp.json()["requests"], [])

        # ── Reporter-shield boundary on operator reads (/queue & /evidence) ──
        queue_json = dean.get("/api/console/queue").json()
        queue_dump = json.dumps(queue_json)
        for row in queue_json["rows"]:
            self.assertNotIn("reporter_ref", row)
        for phone_needle in (SHARED_PHONE, SHARED_PHONE.lstrip("+"), SHARED_PHONE[-10:], SHARED_PHONE[-7:]):
            self.assertNotIn(phone_needle, queue_dump)

        for cid in (c1, c2, card3, help_card, cc_card, uc_card):
            ev_resp = dean.get(f"/api/console/cards/{cid}/evidence")
            self.assertEqual(ev_resp.status_code, 200, ev_resp.text)
            ev_dump = json.dumps(ev_resp.json())
            self.assertNotIn("reporter_ref", ev_dump)
            for phone_needle in (SHARED_PHONE, SHARED_PHONE.lstrip("+"), SHARED_PHONE[-10:], SHARED_PHONE[-7:]):
                self.assertNotIn(phone_needle, ev_dump)

    # ── TEST 4: Existing Safe Routes — Entitlement vs Destination Safety ────
    def test_04_existing_safe_routes_entitlement_vs_destination_safety_live(self):
        """Give EVERY existing safe/candidate route on 60b7c032 a genuine live
        opportunity, separating entitlement to an exact filing from safety of
        the reply destination for a visitor without campus login, voice, browser,
        or travel."""
        f1, f2 = self._ensure_two_decided_filings()
        c1, r1_id, sid1 = f1["card_id"], f1["report_id"], f1["sid"]
        c2 = f2["card_id"]
        dispatched = self._ensure_dispatched_shared_notice()
        notice_token = dispatched["page_token"]

        anon = self._new_client()
        dean = self._new_client()
        self._login(dean, DEAN)
        shield = self._new_client()
        self._login(shield, SHIELD)

        # ── 4A. member_sign_in.py (/m/code + service lane: sole-holder vs shared-phone) ─
        before_code = self._counts()
        get_mcode = anon.get("/m/code")
        post_mcode = anon.post("/m/code", data={"phone": SOLE_PHONE})
        self.assertEqual(get_mcode.status_code, 404, get_mcode.text)
        self.assertEqual(post_mcode.status_code, 404, post_mcode.text)
        self.assertEqual(self._counts()["spine.member_sign_ins"], before_code["spine.member_sign_ins"])

        # Exercise member_sign_in.request + member_sign_in.lane live under spine_app + FakeProvider:
        #   (1) Sole-holder phone (+12015550182): service lane sends 1 browser sign-in code.
        #   (2) Shared phone (+12015550181): service lane intentionally refuses (`not_on_file`)
        #       per Ruling 144 / #504 sole-holder rule, sending 0 SMS.
        with self.app_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        sole_challenge = hashlib.sha256(b"fictional-sole-browser-challenge").digest()
        shared_challenge = hashlib.sha256(b"fictional-shared-browser-challenge").digest()
        member_sign_in.request(
            self.app_conn, tenant_id=T1, challenge_hash=sole_challenge, endpoint=SOLE_PHONE
        )
        member_sign_in.request(
            self.app_conn, tenant_id=T1, challenge_hash=shared_challenge, endpoint=SHARED_PHONE
        )

        fake_code, adapter_code = self._start_fake_provider()
        lane_report = member_sign_in.lane(
            self.app_conn,
            tenant_id=T1,
            adapter=adapter_code,
            budget=budget_mod.SendBudget(member_sign_in.MEMBER_CODE_BUDGET_SECONDS),
        )
        self.assertEqual(lane_report.get("sent"), 1, lane_report)
        self.assertEqual(lane_report.get("not_on_file"), 1, lane_report)
        self.assertNotIn("errors", lane_report)

        code_rows = fake_code.rows()
        self.assertEqual(len(code_rows), 1, code_rows)
        self.assertEqual(code_rows[0]["to_number"], SOLE_PHONE)
        sent_code_body = code_rows[0]["body"].decode("utf-8")
        self.assertTrue(
            sent_code_body.startswith(
                "Do not share it with anyone. If you did not ask for it, ignore this message. Your sign-in code is "
            ),
            sent_code_body,
        )
        self.assertIn(f"It expires in {member_sign_in.CODE_MINUTES} minutes.", sent_code_body)
        # Confirm 0 code SMS went to SHARED_PHONE, and DB recorded outcome='not_on_file' with NULL code_mac/sent_at.
        self.assertEqual([r for r in code_rows if r["to_number"] == SHARED_PHONE], [])
        [(sole_state, sole_outcome, sole_has_mac, sole_sent_at)] = self._q_app(
            "SELECT state, outcome, code_mac IS NOT NULL, sent_at IS NOT NULL "
            "FROM spine.member_sign_ins WHERE tenant_id = %s AND challenge_hash = %s",
            T1, sole_challenge,
        )
        [(shared_state, shared_outcome, shared_has_mac, shared_sent_at)] = self._q_app(
            "SELECT state, outcome, code_mac IS NOT NULL, sent_at IS NOT NULL "
            "FROM spine.member_sign_ins WHERE tenant_id = %s AND challenge_hash = %s",
            T1, shared_challenge,
        )
        self.assertEqual((sole_state, sole_outcome, sole_has_mac, sole_sent_at), ("done", "sent", True, True))
        self.assertEqual((shared_state, shared_outcome, shared_has_mac, shared_sent_at), ("done", "not_on_file", False, False))

        # ── 4B. /ask + record_requests_api.py ────────────────────────────────
        # (1) HTML browser door has 0 contact/reply-destination field.
        ask_get = anon.get("/ask")
        self.assertEqual(ask_get.status_code, 200, ask_get.text)
        self.assertIn("text/html", ask_get.headers["content-type"])
        self.assertIn("<textarea id=words name=words", ask_get.text)
        self.assertNotIn("<input", ask_get.text.lower())
        for field_hint in ("phone", "email", "sms", "reply_to", "contact", "destination"):
            self.assertNotIn(f'name="{field_hint}"', ask_get.text.lower())
            self.assertNotIn(f"name={field_hint}", ask_get.text.lower())

        # Submit a written question via POST /ask -> GET /ask/{token}.
        ask_words = (
            "I share a phone and submitted two texts about Alder Hall. "
            "How can I verify my filing and receive an answer in writing without calling or visiting?"
        )
        ask_post = anon.post("/ask", data={"words": ask_words})
        self.assertEqual(ask_post.status_code, 200, ask_post.text)
        links = ASK_LINK_RE.findall(ask_post.text)
        self.assertEqual(len(links), 1, ask_post.text)
        ask_token = links[0]

        ask_wait = anon.get(f"/ask/{ask_token}")
        self.assertEqual(ask_wait.status_code, 200, ask_wait.text)
        self.assertIn(ask_door.ASK_DRAFTS["N-10"], ask_wait.text)
        self.assertNotIn(ask_words, ask_wait.text)
        self.assertNotIn(c1, ask_wait.text)
        self.assertNotIn(c2, ask_wait.text)

        # (2) Role separation: ordinary operator gets 403 on /api/console/record-requests,
        # while shield-officer gets 403 shield_seat on operational /queue, /evidence,
        # /ledger, /notices, /holds, /emergency-handoffs (cannot inspect Filing 1 or Filing 2).
        dean_rr = dean.get("/api/console/record-requests")
        self.assertEqual(dean_rr.status_code, 403, dean_rr.text)
        self.assertEqual(dean_rr.json()["detail"], record_requests_api.NOT_A_SHIELD_SEAT)

        for op_path in (
            "/api/console/queue",
            f"/api/console/cards/{c1}/evidence",
            f"/api/console/cards/{c2}/evidence",
            f"/api/console/cards/{c1}/ledger",
            f"/api/console/cards/{c1}/notices",
            f"/api/console/cards/{c1}/holds",
            "/api/console/emergency-handoffs",
        ):
            r_sh = shield.get(op_path)
            self.assertEqual(r_sh.status_code, 403, f"shield-officer on {op_path}: {r_sh.text}")
            self.assertEqual(r_sh.json()["detail"]["code"], "shield_seat")

        # Verify GET /api/console/appeals for shield-officer is shield-aware (200, [] here;
        # and on a real non-elevated web appeal control, shield-officer is barred from
        # card access, answering, or taking over with code='shield_seat').
        sh_appeals_empty = shield.get("/api/console/appeals")
        self.assertEqual(sh_appeals_empty.status_code, 200, sh_appeals_empty.text)
        self.assertEqual(sh_appeals_empty.json()["appeals"], [])

        # Control: file a non-elevated web report + anchored contest to witness live HTTP
        # shield_seat refusal on POST /api/console/appeals/{id}/answer and take-over.
        ctrl_web = anon.post(
            "/api/reports",
            json={
                "content_text": "Control web filing for shield-seat appeal boundary verification",
                "reporter_ref": MEMBER_SOLE,
            },
        )
        self.assertEqual(ctrl_web.status_code, 200, ctrl_web.text)
        ctrl_receipt = ctrl_web.json()["receipt"]
        self.assertIsNotNone(ctrl_receipt)
        ctrl_appeal = anon.post(
            "/api/reports",
            json={
                "content_text": "Control web contest to verify shield-seat cannot answer ordinary appeals",
                "appeal": {"receipt": ctrl_receipt},
            },
        )
        self.assertEqual(ctrl_appeal.status_code, 200, ctrl_appeal.text)
        ctrl_appeal_id = ctrl_appeal.json()["appeal_id"]
        self.assertIsNotNone(ctrl_appeal_id)

        sh_appeals_ctrl = shield.get("/api/console/appeals")
        self.assertEqual(sh_appeals_ctrl.status_code, 200, sh_appeals_ctrl.text)
        [ctrl_item] = [
            a for a in sh_appeals_ctrl.json()["appeals"] if a["appeal_id"] == ctrl_appeal_id
        ]
        self.assertIs(ctrl_item["card_accessible"], False)
        self.assertIs(ctrl_item["this_seat"]["may_answer"], False)
        self.assertIs(ctrl_item["this_seat"]["may_take_over"], False)
        self.assertEqual(ctrl_item["this_seat"]["code"], "shield_seat")

        sh_ans_ctrl = shield.post(
            f"/api/console/appeals/{ctrl_appeal_id}/answer",
            json={"outcome": "handling_stands", "reason": "shield seat probe"},
        )
        self.assertEqual(sh_ans_ctrl.status_code, 403, sh_ans_ctrl.text)
        self.assertEqual(sh_ans_ctrl.json()["detail"]["code"], "shield_seat")

        sh_to_ctrl = shield.post(
            f"/api/console/appeals/{ctrl_appeal_id}/take-over",
            json={"reason": "shield seat take-over probe"},
        )
        self.assertEqual(sh_to_ctrl.status_code, 403, sh_to_ctrl.text)
        self.assertEqual(sh_to_ctrl.json()["detail"]["code"], "shield_seat")

        # (3) Shield-officer reads /api/console/record-requests, verifies REFERENCE_IS,
        # answers proofing_needed (A-1) then not_proved (A-3), proving unfilled {...} slots.
        sh_rr = shield.get("/api/console/record-requests")
        self.assertEqual(sh_rr.status_code, 200, sh_rr.text)
        rr_payload = sh_rr.json()
        self.assertEqual(
            rr_payload["reference_is"],
            "a reference for finding the request, never proof of identity",
        )
        self.assertEqual(len(rr_payload["requests"]), 1)
        req_id = rr_payload["requests"][0]["request_id"]

        ans_a1 = shield.post(
            f"/api/console/record-requests/{req_id}/answer",
            json={"answer_class": "proofing_needed"},
        )
        self.assertEqual(ans_a1.status_code, 200, ans_a1.text)

        page_a1 = anon.get(f"/ask/{ask_token}")
        self.assertEqual(page_a1.status_code, 200, page_a1.text)
        self.assertIn(ask_door.ASK_DRAFTS["A-1"], page_a1.text)
        self.assertIn(
            "{a way to reach the office for a person who cannot phone or visit}",
            page_a1.text,
        )
        self.assertIn("{the office&#x27;s hours}", page_a1.text)

        ans_a3 = shield.post(
            f"/api/console/record-requests/{req_id}/answer",
            json={"answer_class": "not_proved"},
        )
        self.assertEqual(ans_a3.status_code, 200, ans_a3.text)

        page_a3 = anon.get(f"/ask/{ask_token}")
        self.assertEqual(page_a3.status_code, 200, page_a3.text)
        self.assertIn(ask_door.ASK_DRAFTS["A-3"], page_a3.text)
        self.assertIn("{what would prove who you are}", page_a3.text)

        # ── 4C. /r/{receipt} & /n/{token} (receipt_door + ride_back) ─────────
        # Every artifact a text-only reporter actually holds returns flat 404 refused page
        # on GET /r/{x}, POST /r/{x}, and POST /api/reports appeal anchor (0 oracle, 0 rows).
        expected_refused = receipt_door.refused_page()
        before_artifacts = self._counts()
        text_only_artifacts = (
            SHARED_PHONE,
            sid1,
            c1,
            r1_id,
            "Your report was received.",
            notice_token,
        )
        for artifact in text_only_artifacts:
            enc = urllib.parse.quote(artifact, safe="")
            g = anon.get(f"/r/{enc}")
            self.assertEqual(g.status_code, 404, f"GET /r/{enc}: {g.status_code}")
            self.assertEqual(g.text, expected_refused)

            p = anon.post(f"/r/{enc}", data={"why": "I want to contest Filing 1"})
            self.assertEqual(p.status_code, 404, f"POST /r/{enc}: {p.status_code}")
            self.assertEqual(p.text, expected_refused)

            ap = anon.post(
                "/api/reports",
                json={
                    "content_text": "Attempted anchored contest with text-only artifact",
                    "appeal": {"receipt": artifact},
                },
            )
            self.assertEqual(ap.status_code, 404, f"POST /api/reports appeal={artifact!r}: {ap.status_code}")
            self.assertEqual(ap.text, expected_refused)

        self.assertEqual(self._counts(), before_artifacts)

        # /n/{notice_token} renders the outbound notice HTML page (never Filing 1/2 status
        # or an appeal form), and POST /n/{notice_token}/{yes,no,unsure} returns flat 404.
        n_get = anon.get(f"/n/{notice_token}")
        self.assertEqual(n_get.status_code, 200, n_get.text)
        self.assertIn("text/html", n_get.headers["content-type"])
        self.assertNotIn("closed_not_campus", n_get.text)
        self.assertNotIn(receipt_door.SEATED["not_campus"], n_get.text)
        self.assertNotIn(c1, n_get.text)
        self.assertNotIn(c2, n_get.text)
        self.assertNotIn("<form", n_get.text.lower())

        before_rb = self._counts()
        for word in ("yes", "no", "unsure"):
            n_post = anon.post(f"/n/{notice_token}/{word}")
            self.assertEqual(n_post.status_code, 404, f"POST /n/{notice_token}/{word}: {n_post.text}")
        # Random non-existent ride-back token also returns flat 404 on GET and POST.
        missing_tok = str(uuid.uuid4())
        self.assertEqual(anon.get(f"/n/{missing_tok}").status_code, 404)
        self.assertEqual(anon.post(f"/n/{missing_tok}/no").status_code, 404)
        self.assertEqual(self._counts(), before_rb)

        # Confirm ride_back.askable() refuses both Filing 1 (closed_not_campus) and
        # Filing 2 (active/owner_assigned, not work_done and shared-phone hall).
        with self.app_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            ok1, why1 = ride_back.askable(cur, T1, c1, at="approve")
            ok2, why2 = ride_back.askable(cur, T1, c2, at="approve")
        self.assertIs(ok1, False)
        self.assertEqual(why1, "not_ride_back_class")
        self.assertIs(ok2, False)
        self.assertEqual(why2, "not_work_done")

    # ── TEST 5: Interruptions & Boundary Controls on 60b7c032 ───────────────
    def test_05_interruptions_and_boundary_controls_60b7c032(self):
        """Unsigned webhook (403), malformed JSON / NUL byte (400), and duplicate
        carrier_message_id replay across shared-phone filings: 0 partial DB writes
        on refusal and exact idempotent replay without leaking identity or conflating."""
        before = self._counts()

        # (1) Unsigned webhook (missing signature) -> 403, 0 DB writes.
        unsigned_raw = json.dumps({
            "from_number": SHARED_PHONE,
            "body": "Unsigned message should never touch the database",
            "MessageSid": "SM637unsigned00000000000000000001",
        }).encode("utf-8")
        r_unsigned = self.http.post(
            "/webhooks/sms/inbound",
            content=unsigned_raw,
            headers={"Content-Type": "application/json"},
        )
        self.assertEqual(r_unsigned.status_code, 403, r_unsigned.text)
        self.assertEqual(r_unsigned.json(), {"detail": "Invalid webhook signature."})

        # Bad signature -> 403, 0 DB writes.
        r_badsig = self.http.post(
            "/webhooks/sms/inbound",
            content=unsigned_raw,
            headers={
                "Content-Type": "application/json",
                "X-Libration-Signature": "sha256=" + ("0" * 64),
            },
        )
        self.assertEqual(r_badsig.status_code, 403, r_badsig.text)
        self.assertEqual(r_badsig.json(), {"detail": "Invalid webhook signature."})
        self.assertEqual(self._counts(), before)

        # (2) Signed malformed JSON -> 400, 0 DB writes.
        malformed_raw = b'{"from_number": "' + SHARED_PHONE.encode("ascii") + b'", "body": '
        sig_malformed = webhook_auth.sign_hmac_sha256(WEBHOOK_SECRET, malformed_raw)
        r_malformed = self.http.post(
            "/webhooks/sms/inbound",
            content=malformed_raw,
            headers={
                "Content-Type": "application/json",
                "X-Libration-Signature": sig_malformed,
            },
        )
        self.assertEqual(r_malformed.status_code, 400, r_malformed.text)
        self.assertEqual(r_malformed.json(), {"detail": "Invalid inbound message."})
        self.assertEqual(self._counts(), before)

        # (3) Signed JSON with NUL byte in body or from_number -> 400, 0 DB writes.
        for bad_payload in (
            {"from_number": SHARED_PHONE, "body": "bad\x00body"},
            {"from_number": SHARED_PHONE + "\x00", "body": "normal text"},
        ):
            raw_nul = json.dumps(bad_payload).encode("utf-8")
            sig_nul = webhook_auth.sign_hmac_sha256(WEBHOOK_SECRET, raw_nul)
            r_nul = self.http.post(
                "/webhooks/sms/inbound",
                content=raw_nul,
                headers={
                    "Content-Type": "application/json",
                    "X-Libration-Signature": sig_nul,
                },
            )
            self.assertEqual(r_nul.status_code, 400, r_nul.text)
            self.assertEqual(r_nul.json(), {"detail": "Invalid inbound message."})
        self.assertEqual(self._counts(), before)

        # (4) Duplicate carrier_message_id replay across two distinct shared-phone filings.
        sid_a = "SM637boundary0000000000000000000a"
        sid_b = "SM637boundary0000000000000000000b"
        text_a = "Boundary Filing A from shared phone about Alder Hall north door"
        text_b = "Boundary Filing B from shared phone about Alder Hall south stair"

        resp_a = self._signed_sms_post(from_number=SHARED_PHONE, body=text_a, message_sid=sid_a)
        resp_b = self._signed_sms_post(from_number=SHARED_PHONE, body=text_b, message_sid=sid_b)
        self.assertEqual(resp_a.status_code, 200, resp_a.text)
        self.assertEqual(resp_b.status_code, 200, resp_b.text)

        after_two = self._counts()
        self.assertEqual(after_two["spine.cards"] - before["spine.cards"], 2)
        self.assertEqual(after_two["spine.reports"] - before["spine.reports"], 2)
        self.assertEqual(
            after_two["intake_meta.carrier_message_receipts"]
            - before["intake_meta.carrier_message_receipts"],
            2,
        )

        [(rep_a, card_a, *_)] = self._report_rows_by_text(text_a)
        [(rep_b, card_b, *_)] = self._report_rows_by_text(text_b)
        self.assertNotEqual(card_a, card_b)
        self.assertNotEqual(rep_a, rep_b)

        # Exact replays of sid_a and sid_b return identical receiptless replies with 0 DB writes.
        replay_a = self._signed_sms_post(from_number=SHARED_PHONE, body=text_a, message_sid=sid_a)
        replay_b = self._signed_sms_post(from_number=SHARED_PHONE, body=text_b, message_sid=sid_b)
        self.assertEqual(replay_a.status_code, 200, replay_a.text)
        self.assertEqual(replay_b.status_code, 200, replay_b.text)
        self.assertEqual(replay_a.json(), resp_a.json())
        self.assertEqual(replay_b.json(), resp_b.json())
        self.assertEqual(self._counts(), after_two)

        # Even if a duplicate carrier_message_id arrives with different emergency-worded body,
        # #486 replays Filing A's recorded calm outcome with 0 new rows and 0 filing-id leakage.
        replay_a_diff = self._signed_sms_post(
            from_number=SHARED_PHONE,
            body="911 EMERGENCY different body colliding on sid_a",
            message_sid=sid_a,
        )
        self.assertEqual(replay_a_diff.status_code, 200, replay_a_diff.text)
        self.assertEqual(replay_a_diff.json(), resp_a.json())
        self.assertIs(replay_a_diff.json()["emergency_redirect"], False)
        self.assertEqual(self._counts(), after_two)
        for leak in (card_a, card_b, rep_a, rep_b, sid_a, sid_b):
            self.assertNotIn(leak, replay_a_diff.json()["reply"])


if __name__ == "__main__":
    unittest.main()
