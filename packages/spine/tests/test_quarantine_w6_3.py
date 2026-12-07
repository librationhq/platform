"""#2108 · W6-3 quarantine existence-scoping, uniform 404, and concurrency witness (live PG18).

Proves against a real PostgreSQL 18 schema — running public routes and store
functions under the restricted `spine_app` role (NOSUPERUSER NOBYPASSRLS) —
that an operator listed in a linked card's `spine.cards.implicated_refs`:

  1. NEVER sees quarantined rows linked to that card via `GET /api/console/quarantine`
     or `read_quarantine` (whether linked by `card_id`, `payload.card_id`,
     `report_id`, `queued_report_id`, `overflow_id`, `payload.appeal.report_id`,
     `staging_id`, `event_id`, `appeal_id`, or `quarantine.readmitted`),
     including case/whitespace variations, operator UUID refs, and
     `app.reader_seat` GUC sessions;
  2. NEVER receives a `409` existence oracle from
     `POST /api/console/quarantine/{id}/readmit` or `damper.readmit_quarantined`
     (open fold-shaped row, already-reconciled scrubbed row, invalid-payload
     row, and valid open report-shaped row all return the exact same flat 404 /
     `LookupError` as a nonexistent or cross-tenant ID, with zero mutation and
     zero staged events);
  3. CANNOT slip through a concurrent implication race: a concurrent transaction
     locking the linked card (`FOR UPDATE`) and adding the operator to
     `implicated_refs` blocks `readmit_quarantined` until commit, after which
     `readmit_quarantined` re-reads the updated `implicated_refs` and refuses
     with uniform `LookupError`;
  4. Non-implicated seats still see the open rows, still receive genuine 409
     conflicts on fold-shaped / already-reconciled / invalid-payload rows, and
     still re-admit valid open reports; NULL/empty/NULL-element `implicated_refs`
     never hide rows; multi-tenant isolation holds strictly.

Fictional data only (`example.edu`, `555-01xx`).
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import threading
import time
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import appeal as spine_appeal  # noqa: E402
from packages.spine.api import receipt_door  # noqa: E402
from packages.spine.api.console_api import _FLAT_MISS_QUARANTINE  # noqa: E402
from packages.spine.console.quarantine_read import read_quarantine  # noqa: E402
from packages.spine.console.queue import READER_ROLE  # noqa: E402
from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake.damper import (  # noqa: E402
    INTAKE_SOURCE, readmit_quarantined)
from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-0000000000c8"
PROBE = "quarantine_w6_3_probe"
PROBE_PASSWORD = "quarantine-w6-3-probe"
IMPLICATED_SEAT = "dean-rivera"
BYSTANDER_SEAT = "ops-lead"
PW = "meridian-sandbox"


class QuarantineW63Live(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)
        with cls.owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, %s, %s, true) ON CONFLICT DO NOTHING",
                (T2, "rival-w6-3", "Rival W6-3 Campus"))
            cur.execute("DROP ROLE IF EXISTS " + PROBE)
            cur.execute(
                "CREATE ROLE " + PROBE + " LOGIN PASSWORD '" + PROBE_PASSWORD
                + "' NOSUPERUSER NOBYPASSRLS NOINHERIT NOCREATEDB "
                "NOCREATEROLE NOREPLICATION")
            cur.execute("GRANT spine_app TO " + PROBE)
            cur.execute("GRANT spine_console_reader TO " + PROBE)
        cls.addClassCleanup(cls._drop_probe)
        cls.app_dsn = make_conninfo(
            db_util.DSN, user=PROBE, password=PROBE_PASSWORD,
            options="-c role=spine_app")
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": cls.app_dsn,
            "SPINE_TENANT_ID": T1,
            "SPINE_SESSION_SECRET": "test-w6-3-session-secret",
        })
        env.start()
        cls.addClassCleanup(env.stop)
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)
        cls.app = psycopg.connect(cls.app_dsn, autocommit=True)
        cls.addClassCleanup(cls.app.close)
        cls.app.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    @classmethod
    def _drop_probe(cls):
        db_util.stop_db()
        admin = db_util.DSN.rsplit("/", 1)[0] + "/template1"
        with psycopg.connect(admin, autocommit=True) as conn:
            conn.execute("DROP ROLE IF EXISTS " + PROBE)

    def setUp(self):
        self.client.cookies.clear()
        with self.owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("DELETE FROM intake_meta.content_keys")
            cur.execute("DELETE FROM spine.intake_overflow")
            cur.execute("DELETE FROM spine.staging_quarantine")

    # ── fixtures ─────────────────────────────────────────────────────────
    def _own(self, sql, *params):
        with self.owner.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else cur.rowcount

    def _sign_in(self, handle: str):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _seed_card(self, *, tenant_id: str = T1,
                   implicated_refs: list[str | None] | None = None,
                   shield_level: str = "elevated",
                   content: str | None = None) -> tuple[str, str]:
        with self.owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
        out = intake_report(
            self.owner, tenant_id=tenant_id, source_channel="member_web",
            reporter_ref="reporter-w63@example.edu",
            verification_tier="unverified",
            content_text=content or f"Fictional elevated report {uuid.uuid4().hex}.",
            provenance={"source": "member_web", "chain": "direct"},
            intake_priority="normal")
        card_id, report_id = out["card_id"], out["report_id"]
        if shield_level != "default":
            self._own(
                "UPDATE spine.reports SET shield_level = %s "
                "WHERE tenant_id = %s AND report_id = %s",
                shield_level, tenant_id, report_id)
        if implicated_refs is not None:
            self._own(
                "UPDATE spine.cards SET implicated_refs = %s::text[] "
                "WHERE tenant_id = %s AND card_id = %s",
                implicated_refs, tenant_id, card_id)
        if tenant_id != T1:
            self._own("SELECT set_config('app.tenant_id', %s, false)", T1)
        return card_id, report_id

    def _insert_quarantine(self, staging_row: dict, *,
                           reason: str = "unfoldable staging row: DataError",
                           tenant_id: str = T1) -> str:
        with self.owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
            cur.execute(
                "INSERT INTO spine.staging_quarantine (tenant_id, staging_row, reason) "
                "VALUES (%s, %s::jsonb, %s) RETURNING quarantine_id::text",
                (tenant_id, json.dumps(staging_row), reason))
            qid = cur.fetchone()[0]
            if tenant_id != T1:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T1,))
        return qid

    def _operator_uuid(self, handle: str) -> str:
        [(op_id,)] = self._own(
            "SELECT operator_id::text FROM spine.operators "
            "WHERE tenant_id = %s AND handle = %s", T1, handle)
        return op_id

    # ── 1 · QUARANTINE READ EXISTENCE-SCOPING ACROSS ALL LINKAGE KEYS ────
    def test_quarantine_read_hides_implicated_items_across_all_link_keys(self):
        """An implicated operator sees NONE of the quarantined items linked
        via card_id, payload.card_id, report_id/queued_report_id/overflow_id/
        appeal.report_id, staging_id, event_id, or appeal_id — while seeing
        unrelated rows and while a non-implicated operator sees every row."""
        op_uuid = self._operator_uuid(IMPLICATED_SEAT)

        # Card 1: handle with mixed case + whitespace padding in implicated_refs
        card_handle, report_handle = self._seed_card(
            implicated_refs=[None, f"  {IMPLICATED_SEAT.upper()}  "])
        # Card 2: implicated by operator UUID string
        card_uuid, report_uuid = self._seed_card(
            implicated_refs=[op_uuid.upper()])
        # Card 3-5: ordinary cards with NULL / empty / NULL-element implicated_refs
        card_null, _ = self._seed_card(implicated_refs=None, shield_level="default")
        card_empty, _ = self._seed_card(implicated_refs=[], shield_level="default")
        card_only_null, _ = self._seed_card(implicated_refs=[None], shield_level="default")

        # Fold T1's real staged `report.received` into `spine.events` so we
        # have genuine `staging_id` (in `event_staging`) AND `event_id` (in
        # `events`) for `card_handle`.
        fold_staging(self.owner, tenant_id=T1)
        [(staging_id,)] = self._own(
            "SELECT staging_id::text FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s LIMIT 1",
            T1, card_handle)
        [(event_id,)] = self._own(
            "SELECT event_id::text FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s LIMIT 1",
            T1, card_handle)

        # Seed an appeal anchored to card_handle (appeal_id link)
        [(appeal_id,)] = self._own(
            "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, concerns) "
            "VALUES (%s, %s, 'appellant-w63@example.edu', '{\"text\":\"contest\"}'::jsonb) "
            "RETURNING appeal_id::text", T1, card_handle)

        hidden_ids = {
            "direct_card_id": self._insert_quarantine({
                "staging_id": str(uuid.uuid4()), "card_id": card_handle.upper(),
                "literal": "report.received", "payload": {}}),
            "payload_card_id": self._insert_quarantine({
                "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
                "payload": {"card_id": f" {card_uuid} ",
                            "source_channel": "member_web"}}),
            "queued_report_id": self._insert_quarantine({
                "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
                "payload": {"source_channel": "member_web",
                            "queued_report_id": report_handle}}),
            "overflow_id_as_report_id": self._insert_quarantine({
                "source": INTAKE_SOURCE, "overflow_id": report_uuid,
                "payload": {"source_channel": "member_web"}}),
            "anchored_appeal_report_id": self._insert_quarantine({
                "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
                "payload": {"source_channel": "member_web",
                            "appeal": {"report_id": report_handle}}}),
            "staging_id_link": self._insert_quarantine({
                "staging_id": staging_id, "card_id": None,
                "literal": "report.received", "payload": {}}),
            "event_id_link": self._insert_quarantine({
                "event_id": event_id, "card_id": None,
                "literal": "report.received", "payload": {}}),
            "appeal_id_link": self._insert_quarantine({
                "staging_id": str(uuid.uuid4()), "card_id": None,
                "literal": "appeal.opened",
                "payload": {"appeal_id": appeal_id}}),
        }

        visible_ids = {
            "unlinked_report": self._insert_quarantine({
                "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
                "payload": {"source_channel": "member_web",
                            "verification_tier": "unverified",
                            "content_text": "Ordinary hallway lamp out."}},
                reason="undrainable intake_overflow row: ValueError"),
            "null_implicated": self._insert_quarantine({
                "staging_id": str(uuid.uuid4()), "card_id": card_null,
                "literal": "report.received", "payload": {}}),
            "empty_implicated": self._insert_quarantine({
                "staging_id": str(uuid.uuid4()), "card_id": card_empty,
                "literal": "report.received", "payload": {}}),
            "null_element_implicated": self._insert_quarantine({
                "staging_id": str(uuid.uuid4()), "card_id": card_only_null,
                "literal": "report.received", "payload": {}}),
        }

        # HTTP GET /api/console/quarantine as IMPLICATED seat
        self._sign_in(IMPLICATED_SEAT)
        r_imp = self.client.get("/api/console/quarantine")
        self.assertEqual(r_imp.status_code, 200, r_imp.text)
        seen_imp = {q["quarantine_id"] for q in r_imp.json()["quarantined"]}
        for label, qid in hidden_ids.items():
            self.assertNotIn(
                qid, seen_imp,
                f"W6-3 leak: implicated seat saw {label} ({qid}) via GET /api/console/quarantine")
        for label, qid in visible_ids.items():
            self.assertIn(
                qid, seen_imp,
                f"ordinary row {label} ({qid}) wrongly hidden from implicated seat")

        # HTTP GET /api/console/quarantine as BYSTANDER seat -> sees EVERYTHING
        self._sign_in(BYSTANDER_SEAT)
        r_by = self.client.get("/api/console/quarantine")
        self.assertEqual(r_by.status_code, 200, r_by.text)
        seen_by = {q["quarantine_id"] for q in r_by.json()["quarantined"]}
        for label, qid in {**hidden_ids, **visible_ids}.items():
            self.assertIn(
                qid, seen_by,
                f"bystander seat lost {label} ({qid})")

        # Direct Python read_quarantine with app.reader_seat GUC
        with psycopg.connect(self.app_dsn, autocommit=True) as guc_conn:
            guc_conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            guc_conn.execute("SELECT set_config('app.reader_seat', %s, false)",
                             (f"  {IMPLICATED_SEAT.upper()} ",))
            seen_guc = {
                q.quarantine_id
                for q in read_quarantine(guc_conn, tenant_id=T1).quarantined
            }
        self.assertEqual(seen_guc, set(visible_ids.values()))

    # ── 2 · READMIT UNIFORM 404 (ZERO 409 ORACLE) & ZERO MUTATION ────────
    def test_readmit_has_zero_409_oracle_for_implicated_operator(self):
        """Every implicated target — open fold event, scrubbed already-reconciled
        row, malformed payload, valid open report, cross-tenant row, and
        nonexistent ID — produces byte-for-byte identical HTTP 404
        `_FLAT_MISS_QUARANTINE` for the implicated seat, with zero state
        mutation; the bystander seat keeps exact 409 / 200 semantics."""
        card_id, report_id = self._seed_card(
            implicated_refs=[f" {IMPLICATED_SEAT.upper()} "])

        # (a) Open fold-shaped event linked to implicated card
        qid_fold = self._insert_quarantine({
            "staging_id": str(uuid.uuid4()), "card_id": card_id,
            "literal": "report.received", "payload": {}})

        # (b) Already-reconciled & scrubbed SMS row whose ONLY link to the
        # implicated card is `quarantine.readmitted` in event_staging!
        qid_scrubbed = self._insert_quarantine({
            "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
            "payload": {"source_channel": "member_sms"}},
            reason="undrainable intake_overflow row: ValueError")
        self._own(
            "UPDATE spine.staging_quarantine SET reconciled_at = now(), "
            "reconciled_by = %s, reconciled_reason = 'already handled' "
            "WHERE tenant_id = %s AND quarantine_id = %s",
            BYSTANDER_SEAT, T1, qid_scrubbed)
        self._own(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
            "VALUES (%s, %s, 'quarantine.readmitted', %s::jsonb)",
            T1, card_id, json.dumps({
                "quarantine_id": qid_scrubbed,
                "readmitted_by": BYSTANDER_SEAT,
                "_actor": {"type": "human", "ref": BYSTANDER_SEAT}}))

        # (c) Open intake-shaped row with invalid channel linked to implicated card
        qid_bad_payload = self._insert_quarantine({
            "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
            "payload": {"source_channel": "not_a_real_channel",
                        "queued_report_id": report_id,
                        "verification_tier": "unverified",
                        "content_text": "Fictional report with bad channel."}},
            reason="queue row names no usable source_channel")

        # (d) Open intake-shaped row with VALID payload linked via anchored appeal
        qid_valid_linked = self._insert_quarantine({
            "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
            "payload": {
                "source_channel": "member_web",
                "reporter_ref": "appellant-linked@example.edu",
                "verification_tier": "unverified",
                "content_text": f"Fictional anchored follow-up {uuid.uuid4().hex}.",
                "provenance": {"source": "member_web", "chain": "direct"},
                "appeal": {"report_id": report_id},
            }},
            reason="undrainable intake_overflow row: ValueError")

        # (e) Rival-tenant row
        qid_rival = self._insert_quarantine({
            "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
            "payload": {"source_channel": "member_web"}},
            tenant_id=T2)

        reports_before = self._own(
            "SELECT count(*) FROM spine.reports WHERE tenant_id = %s", T1)[0][0]
        staging_before = self._own(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s", T1)[0][0]

        self._sign_in(IMPLICATED_SEAT)
        targets = [
            ("nonexistent", str(uuid.uuid4())),
            ("cross_tenant", qid_rival),
            ("open_fold", qid_fold),
            ("already_reconciled_scrubbed", qid_scrubbed),
            ("invalid_payload", qid_bad_payload),
            ("valid_open_linked", qid_valid_linked),
        ]
        for label, qid in targets:
            with self.subTest(seat=IMPLICATED_SEAT, case=label):
                r = self.client.post(
                    f"/api/console/quarantine/{qid}/readmit",
                    json={"reason": "testing uniform flat 404"})
                self.assertEqual(
                    r.status_code, 404,
                    f"W6-3 oracle on {label}: got {r.status_code} ({r.text}) instead of 404")
                self.assertEqual(r.json(), {"detail": _FLAT_MISS_QUARANTINE})

        # Zero state mutation and zero staged events
        self.assertEqual(
            self._own("SELECT count(*) FROM spine.reports WHERE tenant_id = %s", T1)[0][0],
            reports_before)
        self.assertEqual(
            self._own("SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s", T1)[0][0],
            staging_before)
        for qid in (qid_fold, qid_bad_payload, qid_valid_linked):
            self.assertIsNone(
                self._own(
                    "SELECT reconciled_at FROM spine.staging_quarantine "
                    "WHERE tenant_id = %s AND quarantine_id = %s", T1, qid)[0][0])

        # Bystander seat keeps exact 409 semantics on fold / reconciled / invalid
        self._sign_in(BYSTANDER_SEAT)
        r_fold = self.client.post(
            f"/api/console/quarantine/{qid_fold}/readmit",
            json={"reason": "bystander fold check"})
        self.assertEqual(r_fold.status_code, 409, r_fold.text)
        self.assertIn("not a queued report", r_fold.json()["detail"])

        r_done = self.client.post(
            f"/api/console/quarantine/{qid_scrubbed}/readmit",
            json={"reason": "bystander duplicate check"})
        self.assertEqual(r_done.status_code, 409, r_done.text)
        self.assertIn(BYSTANDER_SEAT, r_done.json()["detail"])

        r_bad = self.client.post(
            f"/api/console/quarantine/{qid_bad_payload}/readmit",
            json={"reason": "bystander bad payload check"})
        self.assertEqual(r_bad.status_code, 409, r_bad.text)

    # ── 3 · CONCURRENT / LATE IMPLICATION RACE (`FOR UPDATE`) ────────────
    def test_concurrent_implication_blocks_readmit_under_for_update_lock(self):
        """A concurrent transaction locking the linked card (`FOR UPDATE`)
        and writing `implicated_refs = ARRAY[IMPLICATED_SEAT]` prevents
        `readmit_quarantined` from slipping through: readmit blocks on the
        card lock, re-reads the committed `implicated_refs`, raises uniform
        `LookupError`, and leaves the quarantine row untouched."""
        card_id, report_id = self._seed_card(implicated_refs=None)
        unique_text = f"Fictional report raced {uuid.uuid4().hex}."
        qid = self._insert_quarantine({
            "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
            "payload": {
                "source_channel": "member_web",
                "reporter_ref": "concurrent-w63@example.edu",
                "verification_tier": "unverified",
                "content_text": unique_text,
                "provenance": {"source": "member_web", "chain": "direct"},
                "appeal": {"report_id": report_id},
            }},
            reason="undrainable intake_overflow row: ValueError")

        conn_imp = psycopg.connect(self.app_dsn, autocommit=True)
        conn_readmit = psycopg.connect(self.app_dsn, autocommit=True)
        self.addCleanup(conn_imp.close)
        self.addCleanup(conn_readmit.close)
        conn_imp.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        conn_readmit.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        readmit_pid = conn_readmit.execute("SELECT pg_backend_pid()").fetchone()[0]

        result: dict = {}

        def run_readmit():
            try:
                with mock.patch.dict(damper.ADMISSION,
                                     {"unverified_per_window": 10_000}):
                    result["out"] = readmit_quarantined(
                        conn_readmit, tenant_id=T1, quarantine_id=qid,
                        operator_ref=IMPLICATED_SEAT,
                        reason="racing late implication")
            except BaseException as exc:
                result["exc"] = exc

        with conn_imp.transaction():
            # Hold FOR UPDATE on the card (same lock route/apply.py takes)
            # and write implicated_refs BEFORE committing.
            conn_imp.execute(
                "SELECT card_id FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s FOR UPDATE",
                (T1, card_id))
            conn_imp.execute(
                "UPDATE spine.cards SET implicated_refs = %s::text[] "
                "WHERE tenant_id = %s AND card_id = %s",
                ([IMPLICATED_SEAT], T1, card_id))

            t = threading.Thread(target=run_readmit, daemon=True)
            t.start()

            # Wait deterministically via pg_stat_activity for conn_readmit
            # to be genuinely blocked on our card row lock (max 5s).
            blocked = False
            deadline = time.monotonic() + 5.0
            while time.monotonic() < deadline and t.is_alive():
                wait = self._own(
                    "SELECT wait_event_type, wait_event "
                    "FROM pg_stat_activity WHERE pid = %s", readmit_pid)
                if wait and wait[0][0] == "Lock":
                    blocked = True
                    break
                time.sleep(0.02)
            self.assertTrue(
                blocked,
                "readmit_quarantined did not block on the linked card's FOR UPDATE lock")

        # Now conn_imp has committed implicated_refs = [IMPLICATED_SEAT]!
        t.join(timeout=5.0)
        self.assertFalse(t.is_alive(), "readmit_quarantined hung after commit")
        self.assertNotIn("out", result,
                         "readmit_quarantined slipped past concurrent implication!")
        self.assertIsInstance(
            result.get("exc"), LookupError,
            f"expected uniform LookupError, got {result.get('exc')!r}")
        self.assertIsNone(
            self._own(
                "SELECT reconciled_at FROM spine.staging_quarantine "
                "WHERE tenant_id = %s AND quarantine_id = %s", T1, qid)[0][0],
            "raced readmit mutated staging_quarantine")
        self.assertEqual(
            self._own(
                "SELECT count(*) FROM spine.reports WHERE tenant_id = %s "
                "AND content_text = %s", T1, unique_text)[0][0], 0)

    # ── 4 · MULTI-TENANT ISOLATION OF IMPLICATED_REFS ────────────────────
    def test_cross_tenant_card_implication_does_not_bleed(self):
        """An implication in T2 never hides or blocks T1's unrelated rows,
        and T2's quarantine rows stay invisible to T1."""
        card_t2, _ = self._seed_card(
            tenant_id=T2, implicated_refs=[IMPLICATED_SEAT])
        qid_t1 = self._insert_quarantine({
            "staging_id": str(uuid.uuid4()), "card_id": card_t2,
            "literal": "report.received", "payload": {}},
            tenant_id=T1)
        # card_t2 belongs to T2, NOT T1 -> T1's query must scope cards by
        # tenant_id and NOT join across tenants.
        self._sign_in(IMPLICATED_SEAT)
        r = self.client.get("/api/console/quarantine")
        self.assertEqual(r.status_code, 200, r.text)
        seen = {q["quarantine_id"] for q in r.json()["quarantined"]}
        self.assertIn(qid_t1, seen)

    # ── 5 · NON-CANONICAL UUID SPELLINGS (32-HEX & BRACED) ──────────────
    def test_non_canonical_uuid_quarantine_id_and_operator_ref(self):
        """32-hex and braced UUID spellings for `quarantine_id` and
        `operator_ref` must never bypass W6-3 `quarantine.readmitted` checks
        or poison `quarantine.readmitted` payloads with non-canonical UUIDs."""
        op_uuid = self._operator_uuid(IMPLICATED_SEAT)
        card_id, _ = self._seed_card(implicated_refs=[IMPLICATED_SEAT])

        # Scrubbed already-reconciled SMS row linked ONLY via
        # `quarantine.readmitted` in `spine.event_staging`.
        qid_scrubbed = self._insert_quarantine({
            "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
            "payload": {"source_channel": "member_sms"}},
            reason="undrainable intake_overflow row: ValueError")
        self._own(
            "UPDATE spine.staging_quarantine SET reconciled_at = now(), "
            "reconciled_by = %s, reconciled_reason = 'already handled' "
            "WHERE tenant_id = %s AND quarantine_id = %s",
            BYSTANDER_SEAT, T1, qid_scrubbed)
        self._own(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
            "VALUES (%s, %s, 'quarantine.readmitted', %s::jsonb)",
            T1, card_id, json.dumps({
                "quarantine_id": qid_scrubbed,
                "readmitted_by": BYSTANDER_SEAT,
                "_actor": {"type": "human", "ref": BYSTANDER_SEAT}}))

        # 32-hex and braced quarantine_id -> uniform LookupError (NOT 409/ValueError)
        for raw_qid in (qid_scrubbed.replace("-", ""),
                        "{" + qid_scrubbed.upper() + "}"):
            with self.subTest(raw_qid=raw_qid):
                with self.assertRaises(LookupError):
                    readmit_quarantined(
                        self.app, tenant_id=T1, quarantine_id=raw_qid,
                        operator_ref=IMPLICATED_SEAT,
                        reason="non-canonical qid probe")

        # 32-hex and braced operator_ref UUID -> hidden on read & LookupError on readmit
        qid_open = self._insert_quarantine({
            "staging_id": str(uuid.uuid4()), "card_id": card_id,
            "literal": "report.received", "payload": {}})
        for raw_op in (op_uuid.replace("-", ""),
                       "{" + op_uuid.upper() + "}"):
            with self.subTest(raw_op=raw_op):
                seen = {
                    q.quarantine_id
                    for q in read_quarantine(
                        self.app, tenant_id=T1, operator_ref=raw_op).quarantined
                }
                self.assertNotIn(qid_open, seen)
                with self.assertRaises(LookupError):
                    readmit_quarantined(
                        self.app, tenant_id=T1, quarantine_id=qid_open,
                        operator_ref=raw_op,
                        reason="non-canonical operator_ref probe")

        # Direct re-admission with 32-hex quarantine_id by bystander ->
        # sealed `quarantine.readmitted` payload & return dict use canonical UUID.
        qid_admit = self._insert_quarantine({
            "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
            "payload": {
                "source_channel": "member_web",
                "reporter_ref": "canonical-seal@example.edu",
                "verification_tier": "unverified",
                "content_text": f"Fictional canonical seal {uuid.uuid4().hex}.",
                "provenance": {"source": "member_web", "chain": "direct"},
            }},
            reason="undrainable intake_overflow row: ValueError")
        with mock.patch.dict(damper.ADMISSION,
                             {"unverified_per_window": 10_000}):
            out = readmit_quarantined(
                self.app, tenant_id=T1,
                quarantine_id=qid_admit.replace("-", ""),
                operator_ref=BYSTANDER_SEAT,
                reason="direct readmit with 32-hex id")
        self.assertEqual(out["disposition"], "admitted")
        self.assertEqual(out["quarantine_id"], qid_admit)
        [(sealed_qid,)] = self._own(
            "SELECT payload->>'quarantine_id' FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s "
            "AND literal = 'quarantine.readmitted'",
            T1, out["card_id"])
        self.assertEqual(sealed_qid, qid_admit)

    # ── 6 · TAB / NEWLINE PADDING IN IMPLICATED_REFS AND LINKAGE IDS ─────
    def test_tab_and_newline_padded_implicated_refs_and_links(self):
        """Tab/newline-padded `implicated_refs` and linkage IDs must be
        stripped in SQL identically to Python `.strip()` (not only ASCII space)."""
        card_id, report_id = self._seed_card(
            implicated_refs=[f"\t{IMPLICATED_SEAT.upper()}\r\n"])
        qid_card = self._insert_quarantine({
            "staging_id": str(uuid.uuid4()),
            "card_id": f"\t{card_id}\n",
            "literal": "report.received", "payload": {}})
        qid_report = self._insert_quarantine({
            "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
            "payload": {
                "source_channel": "member_web",
                "queued_report_id": f"\n\t{report_id}\r ",
            }},
            reason="undrainable intake_overflow row: ValueError")

        self._sign_in(IMPLICATED_SEAT)
        r_imp = self.client.get("/api/console/quarantine")
        self.assertEqual(r_imp.status_code, 200, r_imp.text)
        seen_imp = {q["quarantine_id"] for q in r_imp.json()["quarantined"]}
        self.assertNotIn(qid_card, seen_imp)
        self.assertNotIn(qid_report, seen_imp)

        for qid in (qid_card, qid_report):
            r = self.client.post(
                f"/api/console/quarantine/{qid}/readmit",
                json={"reason": "tab/newline probe"})
            self.assertEqual(r.status_code, 404, r.text)
            self.assertEqual(r.json(), {"detail": _FLAT_MISS_QUARANTINE})

        self._sign_in(BYSTANDER_SEAT)
        r_by = self.client.get("/api/console/quarantine")
        self.assertEqual(r_by.status_code, 200, r_by.text)
        seen_by = {q["quarantine_id"] for q in r_by.json()["quarantined"]}
        self.assertIn(qid_card, seen_by)
        self.assertIn(qid_report, seen_by)

    # ── 7 · SIDE-KICK R1 LIVE WITNESSES (C1a/b/c, C2a/b/c, C3) ──────────
    def test_sidekick_r1_non_canonical_uuid_nbsp_and_appeal_id_witnesses(self):
        """Live PG18 regression covering every Side-Kick Round-1 bypass:
        - C1a: 32-hex UUID in `spine.cards.implicated_refs`
        - C1b: `{braced}` uppercase UUID (and `urn:uuid:`) in `implicated_refs`
        - C1c: NBSP (`U+00A0`) padded handle in `implicated_refs`
        - C2a: 32-hex `staging_row.card_id`
        - C2b: `{braced}` uppercase `staging_row.payload.queued_report_id`
        - C2c: `staging_row.payload.appeal.appeal_id` (canonical + 32-hex)
        - C3: pre-existing `quarantine.readmitted` event with 32-hex /
              `{braced}` / `urn:uuid:` / NBSP `payload.quarantine_id`
              returning flat 404 (never 409)
        - Plus handle non-collision (`deanrivera` != `dean-rivera`) and
          malformed non-UUID strings never throwing 22P02."""
        op_uuid = self._operator_uuid(IMPLICATED_SEAT)

        # C1a / C1b / C1b-urn / C1c cards
        card_c1a, _ = self._seed_card(implicated_refs=[op_uuid.replace("-", "")])
        card_c1b, _ = self._seed_card(implicated_refs=["{" + op_uuid.upper() + "}"])
        card_c1b_urn, _ = self._seed_card(implicated_refs=[f"URN:UUID:{op_uuid.upper()}"])
        card_c1c, _ = self._seed_card(implicated_refs=[f"\u00a0{IMPLICATED_SEAT}\u00a0"])

        # C2a / C2b / C2c / C3 card
        card_main, report_main = self._seed_card(implicated_refs=[IMPLICATED_SEAT])
        [(appeal_main,)] = self._own(
            "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, concerns) "
            "VALUES (%s, %s, 'appellant-r1@example.edu', '{\"text\":\"contest\"}'::jsonb) "
            "RETURNING appeal_id::text", T1, card_main)

        # Non-collision card: `deanrivera` (without hyphen) must NOT hide from `dean-rivera`
        card_no_hyphen, _ = self._seed_card(implicated_refs=["deanrivera"])

        hidden_open = {
            "C1a_32hex_implicated_ref": self._insert_quarantine({
                "staging_id": str(uuid.uuid4()), "card_id": card_c1a,
                "literal": "report.received", "payload": {}}),
            "C1b_braced_implicated_ref": self._insert_quarantine({
                "staging_id": str(uuid.uuid4()), "card_id": card_c1b,
                "literal": "report.received", "payload": {}}),
            "C1b_urn_implicated_ref": self._insert_quarantine({
                "staging_id": str(uuid.uuid4()), "card_id": card_c1b_urn,
                "literal": "report.received", "payload": {}}),
            "C1c_nbsp_implicated_ref": self._insert_quarantine({
                "staging_id": str(uuid.uuid4()), "card_id": card_c1c,
                "literal": "report.received", "payload": {}}),
            "C2a_32hex_card_id": self._insert_quarantine({
                "staging_id": str(uuid.uuid4()),
                "card_id": card_main.replace("-", ""),
                "literal": "report.received", "payload": {}}),
            "C2b_braced_queued_report_id": self._insert_quarantine({
                "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
                "payload": {
                    "source_channel": "member_web",
                    "queued_report_id": "{" + report_main.upper() + "}",
                }},
                reason="undrainable intake_overflow row: ValueError"),
            "C2c_nested_appeal_id": self._insert_quarantine({
                "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
                "payload": {
                    "source_channel": "member_web",
                    "appeal": {"appeal_id": f"\u00a0{appeal_main.replace('-', '')}\u00a0"},
                }},
                reason="undrainable intake_overflow row: ValueError"),
        }

        visible_open = {
            "non_colliding_handle": self._insert_quarantine({
                "staging_id": str(uuid.uuid4()), "card_id": card_no_hyphen,
                "literal": "report.received", "payload": {}}),
            "malformed_non_uuid": self._insert_quarantine({
                "staging_id": "not-a-uuid", "card_id": "{bad-uuid}",
                "literal": "report.received",
                "payload": {"report_id": "urn:uuid:bogus", "appeal_id": "123"}}),
        }

        # C3: pre-existing reconciled scrubbed rows whose `quarantine.readmitted`
        # events hold 32-hex / {braced} / urn:uuid / NBSP `payload.quarantine_id`
        c3_qids = {}
        for label, fmt in (
            ("32hex", lambda q: q.replace("-", "")),
            ("braced", lambda q: "{" + q.upper() + "}"),
            ("urn_nbsp", lambda q: f"\u00a0URN:UUID:{q.upper()}\u00a0"),
        ):
            qid = self._insert_quarantine({
                "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
                "payload": {"source_channel": "member_sms"}},
                reason="undrainable intake_overflow row: ValueError")
            self._own(
                "UPDATE spine.staging_quarantine SET reconciled_at = now(), "
                "reconciled_by = %s, reconciled_reason = 'pre-existing' "
                "WHERE tenant_id = %s AND quarantine_id = %s",
                BYSTANDER_SEAT, T1, qid)
            self._own(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'quarantine.readmitted', %s::jsonb)",
                T1, card_main, json.dumps({
                    "quarantine_id": fmt(qid),
                    "readmitted_by": BYSTANDER_SEAT,
                    "_actor": {"type": "human", "ref": BYSTANDER_SEAT}}))
            c3_qids[label] = qid

        # Implicated seat: GET hides ALL C1/C2 rows, keeps non-colliding + malformed;
        # POST /readmit returns flat 404 (never 409) for ALL C1/C2/C3 rows!
        self._sign_in(IMPLICATED_SEAT)
        r_get = self.client.get("/api/console/quarantine")
        self.assertEqual(r_get.status_code, 200, r_get.text)
        seen_imp = {q["quarantine_id"] for q in r_get.json()["quarantined"]}
        for label, qid in hidden_open.items():
            self.assertNotIn(qid, seen_imp, f"{label} leaked via GET /quarantine")
        for label, qid in visible_open.items():
            self.assertIn(qid, seen_imp, f"{label} wrongly hidden via GET /quarantine")

        for label, qid in {**hidden_open, **c3_qids}.items():
            with self.subTest(seat=IMPLICATED_SEAT, case=label):
                r_post = self.client.post(
                    f"/api/console/quarantine/{qid}/readmit",
                    json={"reason": "side-kick r1 probe"})
                self.assertEqual(
                    r_post.status_code, 404,
                    f"{label}: expected flat 404, got {r_post.status_code} ({r_post.text})")
                self.assertEqual(r_post.json(), {"detail": _FLAT_MISS_QUARANTINE})

        # Bystander seat: sees ALL open rows and gets genuine 409 on C3 rows
        self._sign_in(BYSTANDER_SEAT)
        r_by = self.client.get("/api/console/quarantine")
        self.assertEqual(r_by.status_code, 200, r_by.text)
        seen_by = {q["quarantine_id"] for q in r_by.json()["quarantined"]}
        for label, qid in {**hidden_open, **visible_open}.items():
            self.assertIn(qid, seen_by, f"bystander lost {label}")
        for label, qid in c3_qids.items():
            with self.subTest(seat=BYSTANDER_SEAT, case=label):
                r_by_post = self.client.post(
                    f"/api/console/quarantine/{qid}/readmit",
                    json={"reason": "bystander C3 duplicate check"})
                self.assertEqual(r_by_post.status_code, 409, r_by_post.text)
                self.assertIn(BYSTANDER_SEAT, r_by_post.json()["detail"])

    # ── 8 · SIDE-KICK R2 [P0-1]: ZERO AB-BA DEADLOCK WITH SUBMIT_APPEAL ──
    def test_concurrent_readmit_and_emergency_appeal_never_deadlock(self):
        """Synchronized 2-thread barrier under restricted `spine_app`:
        `readmit_quarantined` on a `member_web` anchored-appeal row runs
        concurrently with `appeal.submit_appeal` on an emergency appeal for
        the SAME card. Because `readmit_quarantined` acquires
        `pg_advisory_xact_lock(T:member_web)` BEFORE locking `staging_quarantine`
        or `spine.cards`, zero `DeadlockDetected` (`40P01`) can occur."""
        card_id, report_id = self._seed_card(
            implicated_refs=None, shield_level="default")
        tok = receipt_door.token(T1, report_id)

        for i in range(6):
            qid = self._insert_quarantine({
                "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
                "payload": {
                    "source_channel": "member_web",
                    "reporter_ref": f"deadlock-r-{i}@example.edu",
                    "verification_tier": "unverified",
                    "content_text": f"Fictional barrier readmit {i} {uuid.uuid4().hex}.",
                    "provenance": {"source": "member_web", "chain": "direct"},
                    "appeal": {"report_id": report_id},
                }},
                reason="undrainable intake_overflow row: ValueError")

            c1 = psycopg.connect(self.app_dsn, autocommit=True)
            c2 = psycopg.connect(self.app_dsn, autocommit=True)
            c1.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            c2.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            barrier = threading.Barrier(2)
            errors: list[BaseException] = []

            def run_readmit(_c=c1, _q=qid):
                try:
                    barrier.wait(timeout=5.0)
                    readmit_quarantined(
                        _c, tenant_id=T1, quarantine_id=_q,
                        operator_ref=BYSTANDER_SEAT,
                        reason="deadlock barrier readmit")
                except BaseException as exc:
                    errors.append(exc)

            def run_appeal(_c=c2, _i=i):
                try:
                    barrier.wait(timeout=5.0)
                    spine_appeal.submit_appeal(
                        _c, tenant_id=T1,
                        by=f"deadlock-a-{_i}@example.edu",
                        words="There is smoke in the east stairwell.",
                        provenance={"source": "member_web", "chain": "direct"},
                        receipt=tok)
                except BaseException as exc:
                    errors.append(exc)

            try:
                with mock.patch.dict(damper.ADMISSION,
                                     {"unverified_per_window": 10_000}):
                    t1 = threading.Thread(target=run_readmit, daemon=True)
                    t2 = threading.Thread(target=run_appeal, daemon=True)
                    t1.start()
                    t2.start()
                    t1.join(timeout=10.0)
                    t2.join(timeout=10.0)
                    self.assertFalse(t1.is_alive() or t2.is_alive(),
                                     "concurrent readmit/appeal thread hung")
            finally:
                c1.close()
                c2.close()

            deadlocks = [e for e in errors
                         if isinstance(e, psycopg.errors.DeadlockDetected)]
            self.assertEqual(deadlocks, [],
                             f"iteration {i}: AB-BA deadlock occurred: {deadlocks}")
            self.assertEqual(errors, [], f"iteration {i}: unexpected errors: {errors}")

    # ── 9 · SIDE-KICK R2 [P0-2]: ALL 29 WHITESPACE + ALL UUID FORMS ──────
    def test_all_29_whitespace_and_all_uuid_wrapper_forms_in_live_pg18(self):
        """Every one of Python's 29 `str.isspace()` code points (including
        U+001C..U+001F) and every UUID wrapper form (`{urn:uuid:...}`,
        `uuid:...`, `urn:...`, `urn:uuid:urn:uuid:...`) must trim and
        canonicalize identically in live PG18 SQL and Python — hiding on
        GET and returning flat 404 (never 409) on POST /readmit."""
        op_uuid = self._operator_uuid(IMPLICATED_SEAT)
        all_ws = [chr(i) for i in range(0x110000) if chr(i).isspace()]
        self.assertEqual(len(all_ws), 29)

        # Verify SQL trim matches Python on all 29 str.isspace() code points
        ws_pattern = (
            r"^[\t\n\v\f\r \u001c-\u001f\u0085\u00a0\u1680\u2000-\u200a"
            r"\u2028\u2029\u202f\u205f\u3000]+|[\t\n\v\f\r \u001c-\u001f"
            r"\u0085\u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]+$"
        )
        for ch in all_ws:
            [(trimmed,)] = self._own(
                "SELECT regexp_replace(%s, %s, '', 'g')",
                f"{ch}{IMPLICATED_SEAT}{ch}", ws_pattern)
            self.assertEqual(
                trimmed, IMPLICATED_SEAT,
                f"PG18 SQL failed to trim U+{ord(ch):04X}")

        # Seed implicated cards for \x1f and all 4 previously-diverging UUID forms
        cards = {
            "x1f_handle": self._seed_card(
                implicated_refs=[f"\x1f{IMPLICATED_SEAT}\x1f"])[0],
            "braced_urn_uuid": self._seed_card(
                implicated_refs=["{" + f"urn:uuid:{op_uuid}" + "}"])[0],
            "bare_uuid": self._seed_card(
                implicated_refs=[f"uuid:{op_uuid}"])[0],
            "bare_urn": self._seed_card(
                implicated_refs=[f"urn:{op_uuid}"])[0],
            "double_urn_uuid": self._seed_card(
                implicated_refs=[f"urn:uuid:urn:uuid:{op_uuid}"])[0],
        }
        qids_open = {
            label: self._insert_quarantine({
                "staging_id": str(uuid.uuid4()), "card_id": cid,
                "literal": "report.received", "payload": {}})
            for label, cid in cards.items()
        }

        # Reconciled scrubbed rows with \x1f and {urn:uuid:...} payload.quarantine_id
        card_c3, _ = self._seed_card(implicated_refs=[IMPLICATED_SEAT])
        qids_c3 = {}
        for label, fmt in (
            ("x1f_qid", lambda q: f"\x1f{q}\x1f"),
            ("braced_urn_qid", lambda q: "{" + f"urn:uuid:{q}" + "}"),
        ):
            qid = self._insert_quarantine({
                "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
                "payload": {"source_channel": "member_sms"}},
                reason="undrainable intake_overflow row: ValueError")
            self._own(
                "UPDATE spine.staging_quarantine SET reconciled_at = now(), "
                "reconciled_by = %s, reconciled_reason = 'scrubbed' "
                "WHERE tenant_id = %s AND quarantine_id = %s",
                BYSTANDER_SEAT, T1, qid)
            self._own(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'quarantine.readmitted', %s::jsonb)",
                T1, card_c3, json.dumps({
                    "quarantine_id": fmt(qid),
                    "readmitted_by": BYSTANDER_SEAT,
                    "_actor": {"type": "human", "ref": BYSTANDER_SEAT}}))
            qids_c3[label] = qid

        self._sign_in(IMPLICATED_SEAT)
        r_get = self.client.get("/api/console/quarantine")
        self.assertEqual(r_get.status_code, 200, r_get.text)
        seen = {q["quarantine_id"] for q in r_get.json()["quarantined"]}
        for label, qid in qids_open.items():
            self.assertNotIn(qid, seen, f"{label} leaked on GET /quarantine")
        for label, qid in {**qids_open, **qids_c3}.items():
            with self.subTest(case=label):
                r_post = self.client.post(
                    f"/api/console/quarantine/{qid}/readmit",
                    json={"reason": "r2 parity probe"})
                self.assertEqual(
                    r_post.status_code, 404,
                    f"{label}: got {r_post.status_code} ({r_post.text}) instead of 404")
                self.assertEqual(r_post.json(), {"detail": _FLAT_MISS_QUARANTINE})

    # ── 10 · SIDE-KICK R2 [P1-1]: POST-READMIT PROPAGATION ONTO C_NEW ────
    def test_bystander_readmit_propagates_implicated_refs_and_shield_to_new_card(self):
        """When a bystander readmits a quarantined anchored appeal targeting
        an elevated+implicated card `C_orig`, `C_new` inherits `implicated_refs`
        and `R_new` inherits `shield_level = 'elevated'` atomically — so
        `dean-rivera` STILL gets flat 404 on `POST /readmit` (never 409),
        `GET /api/console/queue` withholds the verbatim words, and
        `console.queue` with `app.reader_seat = dean-rivera` hides `C_new`."""
        card_orig, report_orig = self._seed_card(
            implicated_refs=[IMPLICATED_SEAT], shield_level="elevated")
        appeal_words = f"Fictional sensitive appeal words {uuid.uuid4().hex}."
        qid = self._insert_quarantine({
            "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
            "payload": {
                "source_channel": "member_web",
                "reporter_ref": "anchored-p1@example.edu",
                "verification_tier": "unverified",
                "content_text": appeal_words,
                "provenance": {"source": "member_web", "chain": "direct"},
                "appeal": {"report_id": report_orig},
            }},
            reason="undrainable intake_overflow row: ValueError")

        # Before readmit: implicated seat gets flat 404
        self._sign_in(IMPLICATED_SEAT)
        r_before = self.client.post(
            f"/api/console/quarantine/{qid}/readmit",
            json={"reason": "before readmit"})
        self.assertEqual(r_before.status_code, 404)
        self.assertEqual(r_before.json(), {"detail": _FLAT_MISS_QUARANTINE})

        # Bystander readmits -> 200 admitted, minting C_new / R_new
        self._sign_in(BYSTANDER_SEAT)
        with mock.patch.dict(damper.ADMISSION,
                             {"unverified_per_window": 10_000}):
            r_ok = self.client.post(
                f"/api/console/quarantine/{qid}/readmit",
                json={"reason": "bystander readmits anchored appeal"})
        self.assertEqual(r_ok.status_code, 200, r_ok.text)
        body = r_ok.json()
        self.assertEqual(body["disposition"], "admitted")
        c_new = body["card_id"]
        r_new = body["report_id"]
        self.assertNotEqual(c_new, card_orig)

        # Verify propagated implicated_refs and elevated shield on C_new / R_new
        [(new_refs,)] = self._own(
            "SELECT implicated_refs FROM spine.cards "
            "WHERE tenant_id = %s AND card_id = %s", T1, c_new)
        self.assertIn(IMPLICATED_SEAT, new_refs or [])
        [(new_shield,)] = self._own(
            "SELECT shield_level FROM spine.reports "
            "WHERE tenant_id = %s AND report_id = %s", T1, r_new)
        self.assertEqual(new_shield, "elevated")

        # After readmit: implicated seat STILL gets flat 404 (NEVER 409!)
        self._sign_in(IMPLICATED_SEAT)
        r_after = self.client.post(
            f"/api/console/quarantine/{qid}/readmit",
            json={"reason": "after readmit"})
        self.assertEqual(
            r_after.status_code, 404,
            f"post-readmit 409 oracle reopened: {r_after.status_code} ({r_after.text})")
        self.assertEqual(r_after.json(), {"detail": _FLAT_MISS_QUARANTINE})

        # Queue words are withheld (`content_withheld=True`, `content_text=None`)
        r_q = self.client.get("/api/console/queue")
        self.assertEqual(r_q.status_code, 200, r_q.text)
        self.assertNotIn(appeal_words, r_q.text)
        matching = [row for row in r_q.json()["rows"] if row["card_id"] == c_new]
        if matching:
            self.assertTrue(matching[0]["content_withheld"])
            self.assertIsNone(matching[0]["content_text"])

        # Under console.queue with app.reader_seat = IMPLICATED_SEAT, C_new is hidden
        with psycopg.connect(db_util.DSN, autocommit=True) as reader_conn:
            with reader_conn.transaction():
                with reader_conn.cursor() as cur:
                    cur.execute(f"SET LOCAL ROLE {READER_ROLE}")
                    cur.execute("SELECT set_config('app.tenant_id', %s, true)", (T1,))
                    cur.execute("SELECT set_config('app.reader_seat', %s, true)",
                                (IMPLICATED_SEAT,))
                    cur.execute("SELECT card_id::text FROM console.queue")
                    queue_ids = {r[0] for r in cur.fetchall()}
        self.assertNotIn(c_new, queue_ids,
                         "C_new leaked into console.queue for implicated reader_seat")

    # ── 11 · SIDE-KICK R2 [P2]: SECONDARY LINKAGE HARDENING ──────────────
    def test_secondary_linkages_subjects_emergency_and_provenance_contest(self):
        """Card-free `access.member_view` (`payload.subjects.card` array),
        `payload.emergency.{card_id,report_id}`, and
        `payload.provenance.contest.{appeal_id,report_id}` are all shielded on
        GET and POST /readmit (and non-array `subjects.card` never errors)."""
        card_id, report_id = self._seed_card(implicated_refs=[IMPLICATED_SEAT])
        [(appeal_id,)] = self._own(
            "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, concerns) "
            "VALUES (%s, %s, 'appellant-p2@example.edu', '{\"text\":\"contest\"}'::jsonb) "
            "RETURNING appeal_id::text", T1, card_id)

        hidden = {
            "subjects_card_array": self._insert_quarantine({
                "staging_id": str(uuid.uuid4()), "card_id": None,
                "literal": "access.member_view",
                "payload": {"subjects": {"card": [str(uuid.uuid4()), card_id]}}}),
            "emergency_card_id": self._insert_quarantine({
                "staging_id": str(uuid.uuid4()), "card_id": None,
                "literal": "report.received",
                "payload": {"emergency": {"card_id": card_id}}}),
            "emergency_report_id": self._insert_quarantine({
                "staging_id": str(uuid.uuid4()), "card_id": None,
                "literal": "report.received",
                "payload": {"emergency": {"report_id": report_id}}}),
            "provenance_contest_appeal_id": self._insert_quarantine({
                "staging_id": str(uuid.uuid4()), "card_id": None,
                "literal": "report.received",
                "payload": {"provenance": {"contest": {"appeal_id": appeal_id}}}}),
            "provenance_contest_report_id": self._insert_quarantine({
                "staging_id": str(uuid.uuid4()), "card_id": None,
                "literal": "report.received",
                "payload": {"provenance": {"contest": {"report_id": report_id}}}}),
        }
        non_array_subjects = self._insert_quarantine({
            "staging_id": str(uuid.uuid4()), "card_id": None,
            "literal": "access.member_view",
            "payload": {"subjects": {"card": "not-an-array"}}})

        self._sign_in(IMPLICATED_SEAT)
        r_get = self.client.get("/api/console/quarantine")
        self.assertEqual(r_get.status_code, 200, r_get.text)
        seen = {q["quarantine_id"] for q in r_get.json()["quarantined"]}
        self.assertIn(non_array_subjects, seen)
        for label, qid in hidden.items():
            self.assertNotIn(qid, seen, f"{label} leaked on GET /quarantine")
            r_post = self.client.post(
                f"/api/console/quarantine/{qid}/readmit",
                json={"reason": "p2 secondary link probe"})
            self.assertEqual(r_post.status_code, 404, r_post.text)
            self.assertEqual(r_post.json(), {"detail": _FLAT_MISS_QUARANTINE})

    # ── 12 · SIDE-KICK R3 [P0-1]: OVERFLOWED READMIT -> DRAIN PROPAGATION ─
    def test_overflowed_bystander_readmit_propagates_w6_3_shield_across_drain(
            self):
        """Saturate `ADMISSION['unverified_per_window']` (20) on `member_web`,
        have bystander `ops-lead` readmit a quarantined unverified anchored
        appeal linked to elevated+implicated `C_orig` -> `disposition ==
        'overflowed'`, then `drain_overflow()` mints `C_new`/`R_new` WITH
        `implicated_refs` containing `dean-rivera`, `shield_level == 'elevated'`,
        ZERO `_w6_3_shield` leak in `provenance`/`events`/scrubbed overflow,
        `C_new` hidden from `dean-rivera` in `console.queue`, verbatim words
        withheld on `GET /api/console/queue`, and flat 404 on `POST /readmit`."""
        card_orig, report_orig = self._seed_card(
            implicated_refs=[IMPLICATED_SEAT], shield_level="elevated")
        appeal_words = f"Fictional saturated overflow appeal {uuid.uuid4().hex}."
        qid = self._insert_quarantine({
            "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
            "payload": {
                "source_channel": "member_web",
                "reporter_ref": "overflow-r3@example.edu",
                "verification_tier": "unverified",
                "content_text": appeal_words,
                "provenance": {"source": "member_web", "chain": "direct"},
                "appeal": {"report_id": report_orig},
            }},
            reason="undrainable intake_overflow row: ValueError")

        # Saturate `member_web` at the real cap (`ADMISSION['unverified_per_window']` == 20)
        cap = damper.ADMISSION["unverified_per_window"]
        i = 0
        while (damper.window_counts(
                self.app, tenant_id=T1, source_channel="member_web")[0] < cap):
            damper.submit_report(
                self.app, tenant_id=T1, source_channel="member_web",
                reporter_ref=f"sat-fill-{i}@example.edu",
                verification_tier="unverified",
                content_text=f"Fictional saturation filler {i} {uuid.uuid4().hex}.",
                provenance={"source": "member_web", "chain": "direct"})
            i += 1
        self.assertGreaterEqual(
            damper.window_counts(
                self.app, tenant_id=T1, source_channel="member_web")[0],
            cap)

        # Bystander readmits -> MUST overflow under saturated window
        self._sign_in(BYSTANDER_SEAT)
        r_ovf = self.client.post(
            f"/api/console/quarantine/{qid}/readmit",
            json={"reason": "bystander readmit into saturated window"})
        self.assertEqual(r_ovf.status_code, 200, r_ovf.text)
        body = r_ovf.json()
        self.assertEqual(body["disposition"], "overflowed", body)
        overflow_id = body["overflow_id"]

        # While still queued in intake_overflow, dean-rivera gets flat 404
        self._sign_in(IMPLICATED_SEAT)
        r_mid = self.client.post(
            f"/api/console/quarantine/{qid}/readmit",
            json={"reason": "implicated probe while overflowed"})
        self.assertEqual(r_mid.status_code, 404, r_mid.text)
        self.assertEqual(r_mid.json(), {"detail": _FLAT_MISS_QUARANTINE})

        # Drain `member_web` overflow as restricted `spine_app`
        drained = damper.drain_overflow(
            self.app, tenant_id=T1, source_channel="member_web", limit=cap + 10)
        mine = [d for d in drained if d["overflow_id"] == overflow_id]
        self.assertEqual(len(mine), 1, f"expected overflow row {overflow_id} drained: {drained}")
        c_new = mine[0]["card_id"]
        r_new = mine[0]["report_id"]
        self.assertNotEqual(c_new, card_orig)

        # Verify W6-3 inheritance on C_new / R_new
        [(new_refs,)] = self._own(
            "SELECT implicated_refs FROM spine.cards "
            "WHERE tenant_id = %s AND card_id = %s", T1, c_new)
        self.assertIn(IMPLICATED_SEAT, new_refs or [])
        [(new_shield, new_prov)] = self._own(
            "SELECT shield_level, provenance FROM spine.reports "
            "WHERE tenant_id = %s AND report_id = %s", T1, r_new)
        self.assertEqual(new_shield, "elevated")
        self.assertNotIn(damper._W6_3_SHIELD_KEY, json.dumps(new_prov))

        # Verify internal `_w6_3_shield` key NEVER leaked into event_staging or scrubbed overflow
        staged_rows = self._own(
            "SELECT payload::text FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s", T1, c_new)
        self.assertTrue(staged_rows)
        for (payload_text,) in staged_rows:
            self.assertNotIn(damper._W6_3_SHIELD_KEY, payload_text)
        [(ovf_payload_text,)] = self._own(
            "SELECT payload::text FROM spine.intake_overflow "
            "WHERE tenant_id = %s AND overflow_id = %s", T1, overflow_id)
        self.assertNotIn(damper._W6_3_SHIELD_KEY, ovf_payload_text)

        # Verify verbatim words are withheld on GET /api/console/queue
        r_q = self.client.get("/api/console/queue")
        self.assertEqual(r_q.status_code, 200, r_q.text)
        self.assertNotIn(appeal_words, r_q.text)
        matched = [row for row in r_q.json()["rows"] if row["card_id"] == c_new]
        if matched:
            self.assertTrue(matched[0]["content_withheld"])
            self.assertIsNone(matched[0]["content_text"])

        # Verify C_new is hidden from implicated seat in console.queue
        with psycopg.connect(db_util.DSN, autocommit=True) as reader_conn:
            with reader_conn.transaction():
                with reader_conn.cursor() as cur:
                    cur.execute(f"SET LOCAL ROLE {READER_ROLE}")
                    cur.execute("SELECT set_config('app.tenant_id', %s, true)", (T1,))
                    cur.execute("SELECT set_config('app.reader_seat', %s, true)",
                                (IMPLICATED_SEAT,))
                    cur.execute("SELECT card_id::text FROM console.queue")
                    queue_ids = {r[0] for r in cur.fetchall()}
        self.assertNotIn(c_new, queue_ids,
                         "drained C_new leaked into console.queue for implicated reader_seat")

        # Implicated seat STILL gets flat 404 on POST /readmit after drain
        r_after = self.client.post(
            f"/api/console/quarantine/{qid}/readmit",
            json={"reason": "implicated probe after drain"})
        self.assertEqual(r_after.status_code, 404, r_after.text)
        self.assertEqual(r_after.json(), {"detail": _FLAT_MISS_QUARANTINE})

    def test_overflowed_readmit_late_implication_before_drain_shields_new_card(
            self):
        """Late implication between overflowed readmit enqueue and
        `drain_overflow()`: `C_late` starts unimplicated/default at readmit
        time, gets elevated + implicates `dean-rivera` BEFORE `drain_overflow()`
        runs -> `drain_overflow()` re-checks live `linked_card_ids` and
        shields `C_new`/`R_new` atomically."""
        card_late, report_late = self._seed_card(
            implicated_refs=None, shield_level="default")
        late_words = f"Fictional late-implicated overflow {uuid.uuid4().hex}."
        qid = self._insert_quarantine({
            "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
            "payload": {
                "source_channel": "member_web",
                "reporter_ref": "late-ovf@example.edu",
                "verification_tier": "unverified",
                "content_text": late_words,
                "provenance": {"source": "member_web", "chain": "direct"},
                "appeal": {"report_id": report_late},
            }},
            reason="undrainable intake_overflow row: ValueError")

        # Force overflow while C_late is still default / unimplicated
        self._sign_in(BYSTANDER_SEAT)
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            r_ovf = self.client.post(
                f"/api/console/quarantine/{qid}/readmit",
                json={"reason": "readmit before late implication"})
        self.assertEqual(r_ovf.status_code, 200, r_ovf.text)
        self.assertEqual(r_ovf.json()["disposition"], "overflowed")
        overflow_id = r_ovf.json()["overflow_id"]

        # LATE IMPLICATION happens AFTER enqueue and BEFORE drain_overflow()
        self._own(
            "UPDATE spine.cards SET implicated_refs = %s::text[] "
            "WHERE tenant_id = %s AND card_id = %s",
            [IMPLICATED_SEAT], T1, card_late)
        self._own(
            "UPDATE spine.reports SET shield_level = 'elevated' "
            "WHERE tenant_id = %s AND report_id = %s",
            T1, report_late)

        drained = damper.drain_overflow(
            self.app, tenant_id=T1, source_channel="member_web", limit=10)
        mine = [d for d in drained if d["overflow_id"] == overflow_id]
        self.assertEqual(len(mine), 1)
        c_new = mine[0]["card_id"]
        r_new = mine[0]["report_id"]

        [(new_refs,)] = self._own(
            "SELECT implicated_refs FROM spine.cards "
            "WHERE tenant_id = %s AND card_id = %s", T1, c_new)
        self.assertIn(IMPLICATED_SEAT, new_refs or [],
                      "late implication before drain was not propagated to C_new")
        [(new_shield, new_prov)] = self._own(
            "SELECT shield_level, provenance FROM spine.reports "
            "WHERE tenant_id = %s AND report_id = %s", T1, r_new)
        self.assertEqual(new_shield, "elevated")
        self.assertNotIn(damper._W6_3_SHIELD_KEY, json.dumps(new_prov))

        # C_new is hidden from dean-rivera in console.queue
        with psycopg.connect(db_util.DSN, autocommit=True) as reader_conn:
            with reader_conn.transaction():
                with reader_conn.cursor() as cur:
                    cur.execute(f"SET LOCAL ROLE {READER_ROLE}")
                    cur.execute("SELECT set_config('app.tenant_id', %s, true)", (T1,))
                    cur.execute("SELECT set_config('app.reader_seat', %s, true)",
                                (IMPLICATED_SEAT,))
                    cur.execute("SELECT card_id::text FROM console.queue")
                    queue_ids = {r[0] for r in cur.fetchall()}
        self.assertNotIn(c_new, queue_ids)

    # ── 13 · PR #2233 ROUND-1 LIVE PG18 REGRESSIONS (ALL 8 FINDINGS) ─────
    def test_pr2233_r1_unhashable_channel_cf_nfkc_casefold_and_subjects(self):
        """Live PG18 + HTTP under `spine_app` witnessing:
        - [P0-1] Array `source_channel` (`['member_web']`) dead-lettered by
                 `sweep_unchanneled` returns flat 404 (never 500) to implicated
                 `dean-rivera`;
        - [P0-2] All 13 Cf/NFKC/spaced HTTP bypass vectors + Cf/NFKC
                 `operator_ref` (including `\u200bdean-rivera`, fullwidth,
                 `{ <uuid> }`, interior ZWSP/SHY/ZWJ/RLO/LRI) are blocked on
                 both GET and POST /readmit;
        - [P0-3] `İ-seat` vs `i-seat` and `AΣ` vs `aς` have 100% SQL/Python
                 casefold parity;
        - [P1-2] Card-free `access.member_view` rows with `subjects.report`
                 and `subjects.appeal` are hidden on GET and 404 on POST."""
        op_uuid = self._operator_uuid(IMPLICATED_SEAT)
        fw = lambda s: "".join(
            chr(ord(c) + 0xFEE0) if 0x21 <= ord(c) <= 0x7E else c for c in s)

        # [P0-1] Array source_channel via real sweep_unchanneled
        card_arr, rep_arr = self._seed_card(
            implicated_refs=[IMPLICATED_SEAT], shield_level="elevated")
        self._own(
            "INSERT INTO spine.intake_overflow (tenant_id, payload, priority) "
            "VALUES (%s, %s::jsonb, 'normal')",
            T1, json.dumps({
                "source_channel": ["member_web"],
                "verification_tier": {"bad": True},
                "content_text": "Fictional malformed array channel.",
                "appeal": {"report_id": rep_arr},
            }))
        damper.sweep_unchanneled(self.app, tenant_id=T1, limit=5)
        [(qid_arr,)] = self._own(
            "SELECT quarantine_id::text FROM spine.staging_quarantine "
            "WHERE tenant_id = %s AND reason = 'queue row names no usable source_channel' "
            "ORDER BY created_at DESC LIMIT 1", T1)

        # [P0-2] 13 Cf / NFKC / spaced HTTP bypasses
        card_base, rep_base = self._seed_card(
            implicated_refs=[IMPLICATED_SEAT], shield_level="elevated")
        [(appeal_base,)] = self._own(
            "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, concerns) "
            "VALUES (%s, %s, 'r1-p12@example.edu', '{\"text\":\"contest\"}'::jsonb) "
            "RETURNING appeal_id::text", T1, card_base)

        imp_variants = {
            "bom_imp": f"\ufeff{IMPLICATED_SEAT}",
            "zwsp_mid_imp": "dean\u200b-rivera",
            "shy_mid_imp": "dean\u00ad-rivera",
            "zwj_mid_imp": "dean\u200d-rivera",
            "rlo_imp": f"\u202e{IMPLICATED_SEAT}",
            "lri_imp": f"\u2066{IMPLICATED_SEAT}",
            "fullwidth_imp": fw(IMPLICATED_SEAT),
            "zwsp_uuid_imp": f"\u200b{op_uuid}",
            "fullwidth_uuid_imp": fw(op_uuid),
            "spaced_brace_uuid_imp": f"{{ {op_uuid} }}",
        }
        r1_hidden: dict[str, str] = {"p0_1_array_channel": qid_arr}
        for label, ref_val in imp_variants.items():
            cid, _ = self._seed_card(
                implicated_refs=[ref_val], shield_level="elevated")
            r1_hidden[label] = self._insert_quarantine({
                "staging_id": str(uuid.uuid4()), "card_id": cid,
                "literal": "report.received", "payload": {}})

        for label, cid_val in (
            ("bom_link_card_id", f"\ufeff{card_base}"),
            ("zwsp_link_card_id", f"\u200b{card_base}"),
            ("fullwidth_link_card_id", fw(card_base)),
        ):
            r1_hidden[label] = self._insert_quarantine({
                "staging_id": str(uuid.uuid4()), "card_id": cid_val,
                "literal": "report.received", "payload": {}})

        # [P1-2] Card-free access.member_view subjects.report & subjects.appeal
        r1_hidden["p1_2_subjects_report"] = self._insert_quarantine({
            "staging_id": str(uuid.uuid4()), "card_id": None,
            "literal": "access.member_view",
            "payload": {"subjects": {"report": [rep_base]}}})
        r1_hidden["p1_2_subjects_appeal"] = self._insert_quarantine({
            "staging_id": str(uuid.uuid4()), "card_id": None,
            "literal": "access.member_view",
            "payload": {"subjects": {"appeal": [appeal_base]}}})

        self._sign_in(IMPLICATED_SEAT)
        r_get = self.client.get("/api/console/quarantine")
        self.assertEqual(r_get.status_code, 200, r_get.text)
        seen_imp = {q["quarantine_id"] for q in r_get.json()["quarantined"]}
        for label, qid in r1_hidden.items():
            self.assertNotIn(qid, seen_imp, f"{label} leaked on GET /quarantine")
            r_post = self.client.post(
                f"/api/console/quarantine/{qid}/readmit",
                json={"reason": "pr2233 r1 probe"})
            self.assertEqual(
                r_post.status_code, 404,
                f"{label}: expected 404, got {r_post.status_code} ({r_post.text})")
            self.assertEqual(r_post.json(), {"detail": _FLAT_MISS_QUARANTINE})

        # [P0-2] Direct library call with Cf/NFKC operator_ref against clean ASCII implicated_refs
        qid_clean = self._insert_quarantine({
            "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
            "payload": {
                "source_channel": "member_web",
                "reporter_ref": "cf-op@example.edu",
                "verification_tier": "unverified",
                "content_text": f"Fictional Cf operator test {uuid.uuid4().hex}.",
                "provenance": {"source": "member_web", "chain": "direct"},
                "appeal": {"report_id": rep_base},
            }},
            reason="undrainable intake_overflow row: ValueError")
        for op_variant in (
            f"\u200b{IMPLICATED_SEAT}", f"\ufeff{IMPLICATED_SEAT}",
            "dean\u200b-rivera", fw(IMPLICATED_SEAT),
        ):
            seen_direct = {
                q.quarantine_id
                for q in read_quarantine(
                    self.app, tenant_id=T1, operator_ref=op_variant).quarantined
            }
            self.assertNotIn(qid_clean, seen_direct, f"direct read leaked for {op_variant!r}")
            with self.assertRaises(LookupError):
                readmit_quarantined(
                    self.app, tenant_id=T1, quarantine_id=qid_clean,
                    operator_ref=op_variant, reason="cf operator_ref probe")

        # [P0-3] Live PG18 casefold parity on `İ-seat` vs `i-seat` and `AΣ` vs `aς`
        card_dot_i, _ = self._seed_card(
            implicated_refs=["\u0130-seat"], shield_level="elevated")
        qid_dot_i = self._insert_quarantine({
            "staging_id": str(uuid.uuid4()), "card_id": card_dot_i,
            "literal": "report.received", "payload": {}})
        # `İ-seat` hides its own exact literal on BOTH read and readmit!
        seen_self = {
            q.quarantine_id
            for q in read_quarantine(
                self.app, tenant_id=T1, operator_ref="\u0130-seat").quarantined
        }
        self.assertNotIn(qid_dot_i, seen_self, "İ-seat leaked its own literal")
        with self.assertRaises(LookupError):
            readmit_quarantined(
                self.app, tenant_id=T1, quarantine_id=qid_dot_i,
                operator_ref="\u0130-seat", reason="dot-I self probe")
        # Plain ASCII `i-seat` sees `İ-seat` consistently on BOTH read and readmit (no split-brain)
        seen_ascii = {
            q.quarantine_id
            for q in read_quarantine(
                self.app, tenant_id=T1, operator_ref="i-seat").quarantined
        }
        self.assertIn(qid_dot_i, seen_ascii)
        with self.assertRaises(ValueError):
            readmit_quarantined(
                self.app, tenant_id=T1, quarantine_id=qid_dot_i,
                operator_ref="i-seat", reason="ascii i-seat non-implicated")
        # Greek sigma `AΣ` == `aς` under Unicode 16.0 casefold on BOTH read and readmit
        card_sigma, _ = self._seed_card(
            implicated_refs=["A\u03a3"], shield_level="elevated")
        qid_sigma = self._insert_quarantine({
            "staging_id": str(uuid.uuid4()), "card_id": card_sigma,
            "literal": "report.received", "payload": {}})
        seen_sigma = {
            q.quarantine_id
            for q in read_quarantine(
                self.app, tenant_id=T1, operator_ref="a\u03c2").quarantined
        }
        self.assertNotIn(qid_sigma, seen_sigma)
        with self.assertRaises(LookupError):
            readmit_quarantined(
                self.app, tenant_id=T1, quarantine_id=qid_sigma,
                operator_ref="a\u03c2", reason="sigma casefold probe")

    def test_pr2233_r1_propagation_keeps_exact_handle_and_sms_overflow_backlink(
            self):
        """Live PG18 under `spine_app` witnessing:
        - [P0-4] `implicated_refs = ['  DEAN-RIVERA  ', 'dean-rivera']`
                 propagated on BOTH `admitted` AND `overflow_drain` preserves
                 exact `'dean-rivera'` so `console.queue` hides `C_new`;
        - [P1-3] Unlinked `member_sms` row readmitted while saturated
                 (`overflowed`) -> `drain_overflow()` mints `C_new` and
                 backlinks `readmitted_card_id` onto `Q1` -> post-drain
                 implication of `C_new` returns flat 404 (NEVER 409 naming
                 `reconciled_by`) on `POST /api/console/quarantine/{Q1}/readmit`."""
        # [P0-4] Both admitted and overflowed->drained preserve exact 'dean-rivera'
        card_orig, rep_orig = self._seed_card(
            implicated_refs=["  DEAN-RIVERA  ", IMPLICATED_SEAT],
            shield_level="elevated")
        for mode in ("admitted", "overflowed"):
            with self.subTest(p0_4_mode=mode):
                qid = self._insert_quarantine({
                    "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
                    "payload": {
                        "source_channel": "member_web",
                        "reporter_ref": f"p04-{mode}@example.edu",
                        "verification_tier": "unverified",
                        "content_text": f"Fictional p04 {mode} {uuid.uuid4().hex}.",
                        "provenance": {"source": "member_web", "chain": "direct"},
                        "appeal": {"report_id": rep_orig},
                    }},
                    reason="undrainable intake_overflow row: ValueError")
                self._sign_in(BYSTANDER_SEAT)
                cap_val = 10_000 if mode == "admitted" else 0
                with mock.patch.dict(damper.ADMISSION,
                                     {"unverified_per_window": cap_val}):
                    r = self.client.post(
                        f"/api/console/quarantine/{qid}/readmit",
                        json={"reason": f"p04 {mode}"})
                self.assertEqual(r.status_code, 200, r.text)
                body = r.json()
                if mode == "admitted":
                    c_new = body["card_id"]
                else:
                    drained = damper.drain_overflow(
                        self.app, tenant_id=T1, source_channel="member_web",
                        limit=20)
                    c_new = [d["card_id"] for d in drained
                             if d["overflow_id"] == body["overflow_id"]][0]
                [(new_refs,)] = self._own(
                    "SELECT implicated_refs FROM spine.cards "
                    "WHERE tenant_id = %s AND card_id = %s", T1, c_new)
                self.assertIn(IMPLICATED_SEAT, new_refs or [],
                              f"{mode}: exact handle dropped during propagation")
                with psycopg.connect(db_util.DSN, autocommit=True) as rc:
                    with rc.transaction():
                        with rc.cursor() as cur:
                            cur.execute(f"SET LOCAL ROLE {READER_ROLE}")
                            cur.execute(
                                "SELECT set_config('app.tenant_id', %s, true)",
                                (T1,))
                            cur.execute(
                                "SELECT set_config('app.reader_seat', %s, true)",
                                (IMPLICATED_SEAT,))
                            cur.execute("SELECT card_id::text FROM console.queue")
                            q_ids = {row[0] for row in cur.fetchall()}
                self.assertNotIn(c_new, q_ids,
                                 f"{mode}: C_new leaked into console.queue!")

        # [P1-3] Unlinked member_sms overflowed readmit -> drain -> late implication -> 404
        qid_sms = self._insert_quarantine({
            "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
            "payload": {
                "source_channel": "member_sms",
                "reporter_ref": "r-sms-p13@example.edu",
                "verification_tier": "unverified",
                "content_text": f"Fictional SMS p13 {uuid.uuid4().hex}.",
                "provenance": {"source": "member_sms", "chain": "twilio"},
            }},
            reason="undrainable intake_overflow row: ValueError")
        self._sign_in(BYSTANDER_SEAT)
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            r_sms = self.client.post(
                f"/api/console/quarantine/{qid_sms}/readmit",
                json={"reason": "sms saturated readmit"})
        self.assertEqual(r_sms.status_code, 200, r_sms.text)
        self.assertEqual(r_sms.json()["disposition"], "overflowed")
        ovf_sms = r_sms.json()["overflow_id"]
        drained_sms = damper.drain_overflow(
            self.app, tenant_id=T1, source_channel="member_sms", limit=10)
        c_sms = [d["card_id"] for d in drained_sms
                 if d["overflow_id"] == ovf_sms][0]
        # Post-drain implication of C_new
        self._own(
            "UPDATE spine.cards SET implicated_refs = %s::text[] "
            "WHERE tenant_id = %s AND card_id = %s",
            [IMPLICATED_SEAT], T1, c_sms)
        self._sign_in(IMPLICATED_SEAT)
        r_probe = self.client.post(
            f"/api/console/quarantine/{qid_sms}/readmit",
            json={"reason": "implicated post-drain SMS probe"})
        self.assertEqual(
            r_probe.status_code, 404,
            f"P1-3 409 oracle: got {r_probe.status_code} ({r_probe.text})")
        self.assertEqual(r_probe.json(), {"detail": _FLAT_MISS_QUARANTINE})

    def test_pr2233_r1_cross_channel_concurrent_readmit_never_deadlocks(self):
        """[P1-1] Live PG18 2-thread synchronized barrier under `spine_app`:
        concurrent `member_web` readmit (holding C_high) vs `member_sms`
        readmit (holding C_low) with pending `_w6_3_shield` overflow rows
        referencing the opposite cards must NEVER hit `DeadlockDetected`
        (`40P01`) because `readmit_quarantined` disables opportunistic drain."""
        c1, r1 = self._seed_card(implicated_refs=None, shield_level="default")
        c2, r2 = self._seed_card(implicated_refs=None, shield_level="default")
        c_low, r_low, c_high, r_high = (
            (c1, r1, c2, r2) if c1 < c2 else (c2, r2, c1, r1))

        for i in range(4):
            # Seed pending overflow rows referencing opposite cards
            self._own(
                "INSERT INTO spine.intake_overflow (tenant_id, payload, priority) "
                "VALUES (%s, %s::jsonb, 'normal'), (%s, %s::jsonb, 'normal')",
                T1, json.dumps({
                    "source_channel": "member_web",
                    "reporter_ref": f"xch-w-ovf-{i}@example.edu",
                    "verification_tier": "unverified",
                    "content_text": f"Fictional web ovf {i} {uuid.uuid4().hex}.",
                    "provenance": {"source": "member_web", "chain": "direct"},
                    damper._W6_3_SHIELD_KEY: {
                        "implicated_refs": [], "any_elevated": False,
                        "linked_card_ids": [c_low]},
                }),
                T1, json.dumps({
                    "source_channel": "member_sms",
                    "reporter_ref": "r-sms-xch-ovf@example.edu",
                    "verification_tier": "unverified",
                    "content_text": f"Fictional sms ovf {i} {uuid.uuid4().hex}.",
                    "provenance": {"source": "member_sms", "chain": "twilio"},
                    damper._W6_3_SHIELD_KEY: {
                        "implicated_refs": [], "any_elevated": False,
                        "linked_card_ids": [c_high]},
                }))
            q_web = self._insert_quarantine({
                "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
                "payload": {
                    "source_channel": "member_web",
                    "reporter_ref": f"xch-w-{i}@example.edu",
                    "verification_tier": "unverified",
                    "content_text": f"Fictional web readmit {i} {uuid.uuid4().hex}.",
                    "provenance": {"source": "member_web", "chain": "direct"},
                    "appeal": {"report_id": r_high},
                }},
                reason="undrainable intake_overflow row: ValueError")
            q_sms = self._insert_quarantine({
                "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
                "payload": {
                    "source_channel": "member_sms",
                    "reporter_ref": "r-sms-xch-readmit@example.edu",
                    "verification_tier": "unverified",
                    "content_text": f"Fictional sms readmit {i} {uuid.uuid4().hex}.",
                    "provenance": {"source": "member_sms", "chain": "twilio"},
                    "appeal": {"report_id": r_low},
                }},
                reason="undrainable intake_overflow row: ValueError")

            conn_w = psycopg.connect(self.app_dsn, autocommit=True)
            conn_s = psycopg.connect(self.app_dsn, autocommit=True)
            conn_w.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            conn_s.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            barrier = threading.Barrier(2)
            errors: list[BaseException] = []

            def run_w(_c=conn_w, _q=q_web):
                try:
                    barrier.wait(timeout=5.0)
                    readmit_quarantined(
                        _c, tenant_id=T1, quarantine_id=_q,
                        operator_ref=BYSTANDER_SEAT, reason="xch web")
                except BaseException as exc:
                    errors.append(exc)

            def run_s(_c=conn_s, _q=q_sms):
                try:
                    barrier.wait(timeout=5.0)
                    readmit_quarantined(
                        _c, tenant_id=T1, quarantine_id=_q,
                        operator_ref=BYSTANDER_SEAT, reason="xch sms")
                except BaseException as exc:
                    errors.append(exc)

            try:
                with mock.patch.dict(damper.ADMISSION,
                                     {"unverified_per_window": 10_000}):
                    tw = threading.Thread(target=run_w, daemon=True)
                    ts = threading.Thread(target=run_s, daemon=True)
                    tw.start()
                    ts.start()
                    tw.join(timeout=10.0)
                    ts.join(timeout=10.0)
                    self.assertFalse(tw.is_alive() or ts.is_alive())
            finally:
                conn_w.close()
                conn_s.close()

            self.assertEqual(errors, [], f"iteration {i}: cross-channel deadlock/error: {errors}")

    def test_pr2233_r2_submit_report_opportunistic_drain_vs_multicard_readmit_no_deadlock(
            self):
        """[P1-1] Live PG18 deterministic AB-BA deadlock regression under
        `spine_app`: `submit_report(..., _drain=True)` draining O1 (linked to
        C_high) then O2 (linked to C_low < C_high) concurrently with
        `readmit_quarantined` on a multi-card `access.member_view` row
        referencing `[C_low, C_high]` must NEVER hit `DeadlockDetected`
        (`SQLSTATE 40P01`) in EITHER idle mode (per-row top-level txs) OR
        `INTRANS` mode (`POST /api/reports`'s enclosing tx, pre-locking
        `[C_low, C_high]` ascending BEFORE landing O1), while still draining
        BOTH O1 and O2 in one arrival."""
        c1, _ = self._seed_card(implicated_refs=None, shield_level="default")
        c2, _ = self._seed_card(implicated_refs=None, shield_level="default")
        c_low, c_high = (c1, c2) if c1 < c2 else (c2, c1)
        q_mv = self._insert_quarantine({
            "staging_id": str(uuid.uuid4()),
            "card_id": None,
            "literal": "access.member_view",
            "payload": {"subjects": {"card": [c_low, c_high]}},
        })

        for mode in ("idle", "intrans"):
            with self.subTest(mode=mode):
                tag = uuid.uuid4().hex
                # Queue O1 (earlier enqueued_at, linked to C_high) then O2 (linked to C_low)
                self._own(
                    "INSERT INTO spine.intake_overflow "
                    "(tenant_id, payload, priority, enqueued_at) "
                    "VALUES (%s, %s::jsonb, 'normal', now() - interval '10 seconds'), "
                    "(%s, %s::jsonb, 'normal', now() - interval '5 seconds')",
                    T1, json.dumps({
                        "source_channel": "member_web",
                        "reporter_ref": f"p11-{mode}-o1@example.edu",
                        "verification_tier": "unverified",
                        "content_text": f"Fictional p11 {mode} O1 {tag}.",
                        "provenance": {"source": "member_web", "chain": "direct"},
                        damper._W6_3_SHIELD_KEY: {
                            "implicated_refs": [], "any_elevated": False,
                            "linked_card_ids": [c_high]},
                    }),
                    T1, json.dumps({
                        "source_channel": "member_web",
                        "reporter_ref": f"p11-{mode}-o2@example.edu",
                        "verification_tier": "unverified",
                        "content_text": f"Fictional p11 {mode} O2 {tag}.",
                        "provenance": {"source": "member_web", "chain": "direct"},
                        damper._W6_3_SHIELD_KEY: {
                            "implicated_refs": [], "any_elevated": False,
                            "linked_card_ids": [c_low]},
                    }))

                o1_locked_c_high = threading.Event()
                readmit_started = threading.Event()
                real_intake = damper.intake_report
                o1_seen = []

                def synchronized_intake(conn, _seen=o1_seen, _t=tag,
                                        _ev1=o1_locked_c_high,
                                        _ev2=readmit_started, **kw):
                    res = real_intake(conn, **kw)
                    if not _seen and f"O1 {_t}" in (kw.get("content_text") or ""):
                        _seen.append(True)
                        _ev1.set()
                        _ev2.wait(timeout=3.0)
                        time.sleep(0.25)
                    return res

                conn_a = psycopg.connect(self.app_dsn, autocommit=True)
                conn_b = psycopg.connect(self.app_dsn, autocommit=True)
                conn_a.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                conn_b.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                errors_a: list[BaseException] = []
                errors_b: list[BaseException] = []

                def run_submit(_m=mode, _ca=conn_a, _ea=errors_a, _t=tag):
                    try:
                        if _m == "intrans":
                            with _ca.transaction():
                                damper.submit_report(
                                    _ca, tenant_id=T1,
                                    source_channel="member_web",
                                    reporter_ref="p11-arriver@example.edu",
                                    verification_tier="unverified",
                                    content_text=f"Fictional p11 {_m} arrival {_t}.",
                                    provenance={"source": "member_web",
                                                "chain": "direct"},
                                    _drain=True)
                        else:
                            damper.submit_report(
                                _ca, tenant_id=T1, source_channel="member_web",
                                reporter_ref="p11-arriver@example.edu",
                                verification_tier="unverified",
                                content_text=f"Fictional p11 {_m} arrival {_t}.",
                                provenance={"source": "member_web",
                                            "chain": "direct"},
                                _drain=True)
                    except BaseException as exc:
                        _ea.append(exc)

                def run_readmit(_cb=conn_b, _eb=errors_b,
                                _ev1=o1_locked_c_high, _ev2=readmit_started):
                    try:
                        if not _ev1.wait(timeout=5.0):
                            return
                        _ev2.set()
                        try:
                            readmit_quarantined(
                                _cb, tenant_id=T1, quarantine_id=q_mv,
                                operator_ref=BYSTANDER_SEAT,
                                reason="p11 multi-card readmit")
                        except ValueError:
                            pass
                    except BaseException as exc:
                        _eb.append(exc)

                try:
                    with (
                        mock.patch.dict(damper.ADMISSION,
                                        {"unverified_per_window": 10_000}),
                        mock.patch.object(damper, "intake_report",
                                          side_effect=synchronized_intake),
                    ):
                        ta = threading.Thread(target=run_submit, daemon=True)
                        tb = threading.Thread(target=run_readmit, daemon=True)
                        ta.start()
                        tb.start()
                        ta.join(timeout=10.0)
                        tb.join(timeout=10.0)
                        self.assertFalse(
                            ta.is_alive() or tb.is_alive(),
                            f"{mode}: threads hung during concurrent drain/readmit")
                finally:
                    conn_a.close()
                    conn_b.close()

                self.assertEqual(
                    errors_a, [],
                    f"[P1-1] {mode} submit_report failed/deadlocked: {errors_a}")
                self.assertEqual(
                    errors_b, [],
                    f"[P1-1] {mode} readmit_quarantined failed/deadlocked: {errors_b}")
                [(remaining,)] = self._own(
                    "SELECT count(*) FROM spine.intake_overflow "
                    "WHERE tenant_id = %s AND drained_at IS NULL", T1)
                self.assertEqual(
                    remaining, 0,
                    f"[P1-1] {mode}: both O1 and O2 must drain in one arrival")

    def test_pr2233_r2_real_escalations_and_resolve_member_view_w6_3_shielded(
            self):
        """[P1-2] Live PG18 under `spine_app`: real card-free
        `access.member_view` rows emitted by `GET /api/console/escalations` and
        `POST /api/console/escalations/{task_id}/resolve` (`subjects.notice` /
        `subjects.task`), plus `subjects.task` (`escalation_tasks`),
        `subjects.page`, `subjects.assignment`, and `subjects.episode`, are
        ALL withheld from an implicated seat on `GET /api/console/quarantine`
        and return flat `404` on `POST /api/console/quarantine/{id}/readmit`."""
        card_esc, _ = self._seed_card(
            implicated_refs=[IMPLICATED_SEAT], shield_level="elevated")
        # Real audience + notice + restore_reach_task for `card_esc`
        self._own(
            "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
            "VALUES (%s, %s, 0, 'unserved')", T1, card_esc)
        [(notice_id,)] = self._own(
            "INSERT INTO spine.notices "
            "(tenant_id, card_id, audience_idx, state, owner_ref) "
            "VALUES (%s, %s, 0, 'draft', %s) RETURNING notice_id::text",
            T1, card_esc, BYSTANDER_SEAT)
        [(rr_task_id,)] = self._own(
            "INSERT INTO spine.restore_reach_tasks "
            "(tenant_id, notice_id, member_ref, reason, high_need) "
            "VALUES (%s, %s, 'unreached-p12@example.edu', 'unreached_timeout', true) "
            "RETURNING task_id::text", T1, notice_id)

        # Also seed escalation_tasks, pages, assignments, emergency_handoffs
        [(esc_task_id,)] = self._own(
            "INSERT INTO spine.escalation_tasks (tenant_id, card_id, kind) "
            "VALUES (%s, %s, 'triage_stale') RETURNING task_id::text",
            T1, card_esc)
        [(page_id,)] = self._own(
            "INSERT INTO spine.pages "
            "(tenant_id, subject_kind, subject_id, card_id, contact_ref, "
            "channel, ack_deadline) "
            "VALUES (%s, 'escalation_task', %s, %s, 'oncall-p12@example.edu', "
            "'sms', now() + interval '15 minutes') RETURNING page_id::text",
            T1, esc_task_id, card_esc)
        [(assign_id,)] = self._own(
            "INSERT INTO spine.assignment_states "
            "(tenant_id, card_id, state, assignee_ref, assigned_by, assigned_at, "
            "ack_deadline) "
            "VALUES (%s, %s, 'assigned', 'facilities-oncall', %s, now(), "
            "now() + interval '15 minutes') RETURNING assignment_id::text",
            T1, card_esc, BYSTANDER_SEAT)
        [(episode_id,)] = self._own(
            "INSERT INTO spine.emergency_handoffs "
            "(tenant_id, card_id, origin_at, origin_basis, phase) "
            "VALUES (%s, %s, now(), 'discovery_only', 'waiting_proof') "
            "RETURNING episode_id::text", T1, card_esc)

        # Drive the REAL routes as bystander so real `access.member_view` rows
        # are staged with `card_id IS NULL` and `subjects = {notice, task}`.
        self._sign_in(BYSTANDER_SEAT)
        before_sids = {
            r[0] for r in self._own(
                "SELECT staging_id::text FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'access.member_view'", T1)
        }
        r_list = self.client.get("/api/console/escalations")
        self.assertEqual(r_list.status_code, 200, r_list.text)
        self.assertIn(rr_task_id, {e["task_id"] for e in r_list.json()["escalations"]})

        list_mv = [
            (sid, cid, payload) for sid, cid, payload in self._own(
                "SELECT staging_id::text, card_id::text, payload "
                "FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'access.member_view'", T1)
            if sid not in before_sids
        ]
        self.assertEqual(len(list_mv), 1, list_mv)
        _, list_cid, list_payload = list_mv[0]
        self.assertIsNone(list_cid)
        self.assertIn(notice_id, list_payload["subjects"].get("notice", []))
        self.assertIn(rr_task_id, list_payload["subjects"].get("task", []))

        before_resolve_sids = before_sids | {list_mv[0][0]}
        r_res = self.client.post(
            f"/api/console/escalations/{rr_task_id}/resolve",
            json={"reason": "fictional manual reach verified"})
        self.assertEqual(r_res.status_code, 200, r_res.text)
        res_mv = [
            (sid, cid, payload) for sid, cid, payload in self._own(
                "SELECT staging_id::text, card_id::text, payload "
                "FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'access.member_view'", T1)
            if sid not in before_resolve_sids
        ]
        self.assertEqual(len(res_mv), 1, res_mv)
        _, res_cid, res_payload = res_mv[0]
        self.assertIsNone(res_cid)
        self.assertEqual(res_payload["subjects"],
                         {"notice": [notice_id], "task": [rr_task_id]})

        # Quarantine copies using fresh staging_ids (so linkage MUST resolve
        # through `subjects.*`, NOT `event_staging.card_id`).
        hidden = {
            "real_get_escalations": self._insert_quarantine({
                "staging_id": str(uuid.uuid4()), "card_id": None,
                "literal": "access.member_view", "payload": list_payload}),
            "real_resolve_escalation": self._insert_quarantine({
                "staging_id": str(uuid.uuid4()), "card_id": None,
                "literal": "access.member_view", "payload": res_payload}),
            "task_only_restore_reach": self._insert_quarantine({
                "staging_id": str(uuid.uuid4()), "card_id": None,
                "literal": "access.member_view",
                "payload": {"subjects": {"task": [rr_task_id]}}}),
            "notice_only": self._insert_quarantine({
                "staging_id": str(uuid.uuid4()), "card_id": None,
                "literal": "access.member_view",
                "payload": {"subjects": {"notice": [notice_id]}}}),
            "escalation_task_only": self._insert_quarantine({
                "staging_id": str(uuid.uuid4()), "card_id": None,
                "literal": "access.member_view",
                "payload": {"subjects": {"task": [esc_task_id]}}}),
            "page_only": self._insert_quarantine({
                "staging_id": str(uuid.uuid4()), "card_id": None,
                "literal": "access.member_view",
                "payload": {"subjects": {"page": [page_id]}}}),
            "assignment_only": self._insert_quarantine({
                "staging_id": str(uuid.uuid4()), "card_id": None,
                "literal": "access.member_view",
                "payload": {"subjects": {"assignment": [assign_id]}}}),
            "episode_only": self._insert_quarantine({
                "staging_id": str(uuid.uuid4()), "card_id": None,
                "literal": "access.member_view",
                "payload": {"subjects": {"episode": [episode_id]}}}),
        }
        # Malformed non-array subjects row must stay visible and NEVER crash (22023)
        malformed_qid = self._insert_quarantine({
            "staging_id": str(uuid.uuid4()), "card_id": None,
            "literal": "access.member_view",
            "payload": {"subjects": {
                "notice": "scalar-not-array", "task": 999,
                "page": True, "assignment": {}, "episode": None}}})

        # Implicated seat: ALL 8 hidden on GET /quarantine AND flat 404 on POST /readmit
        self._sign_in(IMPLICATED_SEAT)
        r_q = self.client.get("/api/console/quarantine")
        self.assertEqual(r_q.status_code, 200, r_q.text)
        seen_imp = {q["quarantine_id"] for q in r_q.json()["quarantined"]}
        self.assertIn(malformed_qid, seen_imp)
        for label, qid in hidden.items():
            with self.subTest(implicated_hidden=label):
                self.assertNotIn(qid, seen_imp,
                                 f"[P1-2] {label} leaked on GET /quarantine")
                r_p = self.client.post(
                    f"/api/console/quarantine/{qid}/readmit",
                    json={"reason": f"p12 probe {label}"})
                self.assertEqual(
                    r_p.status_code, 404,
                    f"[P1-2] {label} leaked {r_p.status_code} ({r_p.text}) on POST /readmit")
                self.assertEqual(r_p.json(), {"detail": _FLAT_MISS_QUARANTINE})

        # Bystander still sees all 8 and receives genuine 409 on readmit
        self._sign_in(BYSTANDER_SEAT)
        r_qb = self.client.get("/api/console/quarantine")
        self.assertEqual(r_qb.status_code, 200, r_qb.text)
        seen_by = {q["quarantine_id"] for q in r_qb.json()["quarantined"]}
        for label, qid in hidden.items():
            with self.subTest(bystander_sees=label):
                self.assertIn(qid, seen_by)
                r_pb = self.client.post(
                    f"/api/console/quarantine/{qid}/readmit",
                    json={"reason": f"p12 bystander {label}"})
                self.assertEqual(r_pb.status_code, 409, r_pb.text)

    def test_pr2233_r2_second_cycle_sms_dead_letter_preserves_q1_backlink(self):
        """[P2-1] Live PG18 under `spine_app`: 2nd-cycle SMS dead-letter
        (`Q1 -> O2 -> Q2 -> C_new`) preserves `Q1`'s `source_quarantine_id`
        backlink onto `C_new` in BOTH landing modes (direct `admitted` from
        `Q2`, AND `Q2 -> O3 -> drain_overflow()`), so post-landing implication
        on `C_new` returns flat `404` for BOTH `Q1` and `Q2`."""
        for second_mode in ("direct_admit", "second_overflow_drain"):
            with self.subTest(second_mode=second_mode):
                tag = uuid.uuid4().hex
                q1 = self._insert_quarantine({
                    "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
                    "payload": {
                        "source_channel": "member_sms",
                        "reporter_ref": f"r-p21-{tag[:6]}@example.edu",
                        "verification_tier": "unverified",
                        "content_text": f"Fictional 2nd-cycle SMS {tag}.",
                        "provenance": {"source": "member_sms", "chain": "twilio"},
                    }},
                    reason="undrainable intake_overflow row: ValueError")
                # Cycle 1: bystander readmits Q1 while saturated -> O2
                self._sign_in(BYSTANDER_SEAT)
                with mock.patch.dict(damper.ADMISSION,
                                     {"unverified_per_window": 0}):
                    r1 = self.client.post(
                        f"/api/console/quarantine/{q1}/readmit",
                        json={"reason": "cycle 1 saturated readmit"})
                self.assertEqual(r1.status_code, 200, r1.text)
                self.assertEqual(r1.json()["disposition"], "overflowed")
                o2_id = r1.json()["overflow_id"]

                # O2 fails during drain_overflow -> dead-letters into Q2
                real_intake = damper.intake_report

                def fail_o2(conn, **kw):
                    if tag in (kw.get("content_text") or ""):
                        raise ValueError("fictional 2nd-cycle drain failure")
                    return real_intake(conn, **kw)

                with mock.patch.object(damper, "intake_report", side_effect=fail_o2):
                    damper.drain_overflow(
                        self.app, tenant_id=T1, source_channel="member_sms",
                        limit=10)
                [(q2,)] = self._own(
                    "SELECT quarantine_id::text FROM spine.staging_quarantine "
                    "WHERE tenant_id = %s AND reconciled_at IS NULL "
                    "  AND staging_row->>'overflow_id' = %s",
                    T1, o2_id)

                # Cycle 2: bystander readmits Q2 (direct admit OR overflow -> drain)
                cap_val = 10_000 if second_mode == "direct_admit" else 0
                with mock.patch.dict(damper.ADMISSION,
                                     {"unverified_per_window": cap_val}):
                    r2 = self.client.post(
                        f"/api/console/quarantine/{q2}/readmit",
                        json={"reason": f"cycle 2 {second_mode}"})
                self.assertEqual(r2.status_code, 200, r2.text)
                body2 = r2.json()
                if second_mode == "direct_admit":
                    self.assertEqual(body2["disposition"], "admitted")
                    c_new = body2["card_id"]
                else:
                    self.assertEqual(body2["disposition"], "overflowed")
                    o3_id = body2["overflow_id"]
                    drained = damper.drain_overflow(
                        self.app, tenant_id=T1, source_channel="member_sms",
                        limit=10)
                    c_new = [d["card_id"] for d in drained
                             if d["overflow_id"] == o3_id][0]

                # Post-landing implication on C_new MUST hide BOTH Q1 and Q2 (flat 404)
                self._own(
                    "UPDATE spine.cards SET implicated_refs = %s::text[] "
                    "WHERE tenant_id = %s AND card_id = %s",
                    [IMPLICATED_SEAT], T1, c_new)
                self._sign_in(IMPLICATED_SEAT)
                for label, qid in (("Q1", q1), ("Q2", q2)):
                    r_probe = self.client.post(
                        f"/api/console/quarantine/{qid}/readmit",
                        json={"reason": f"p21 probe {label}"})
                    self.assertEqual(
                        r_probe.status_code, 404,
                        f"[P2-1] {second_mode} {label} leaked {r_probe.status_code}: {r_probe.text}")
                    self.assertEqual(r_probe.json(),
                                     {"detail": _FLAT_MISS_QUARANTINE})

    def test_pr2233_r3_prepush_ascending_q_lock_order_and_direct_shield_read(
            self):
        """Live PG18 under `spine_app` witnessing pre-push Round-3 audit cures:
        - [P1-1] `readmit_quarantined(Q2)` with ancestor `Q1 < Q2` acquires
                 `[Q1, Q2]` in ascending `quarantine_id` order (matching
                 `_drain_one_locked`), NEVER deadlocking against a concurrent
                 transaction locking `Q1` then `Q2` (`FOR UPDATE`);
        - [P2-1a] An open quarantine row carrying `_w6_3_shield.implicated_refs`
                  with `linked_card_ids = []` is hidden from the implicated seat
                  on BOTH `GET /api/console/quarantine` AND `POST /readmit`
                  (flat `404`), while a malformed non-array `implicated_refs`
                  never crashes `GET /api/console/quarantine`."""
        # ── [P1-1] Deterministic Q1 < Q2 lock-order deadlock test ──
        q_a = str(uuid.uuid4())
        q_b = str(uuid.uuid4())
        q1_id, q2_id = (q_a, q_b) if q_a < q_b else (q_b, q_a)
        self._own(
            "INSERT INTO spine.staging_quarantine "
            "(quarantine_id, tenant_id, staging_row, reason, "
            " reconciled_at, reconciled_by, reconciled_reason) "
            "VALUES (%s, %s, %s::jsonb, 'undrainable intake_overflow row: ValueError', "
            " now(), %s, 'cycle 1')",
            q1_id, T1, json.dumps({
                "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
                "payload": {"source_channel": "member_sms"}}),
            BYSTANDER_SEAT)
        self._own(
            "INSERT INTO spine.staging_quarantine "
            "(quarantine_id, tenant_id, staging_row, reason) "
            "VALUES (%s, %s, %s::jsonb, 'undrainable intake_overflow row: ValueError')",
            q2_id, T1, json.dumps({
                "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
                "payload": {
                    "source_channel": "member_sms",
                    "reporter_ref": "r-p11-r3@example.edu",
                    "verification_tier": "unverified",
                    "content_text": f"Fictional R3 Q2 {uuid.uuid4().hex}.",
                    "provenance": {"source": "member_sms", "chain": "twilio"},
                    damper._W6_3_SHIELD_KEY: {
                        "implicated_refs": [], "any_elevated": False,
                        "linked_card_ids": [],
                        "source_quarantine_id": q1_id,
                        "source_quarantine_ids": [q1_id],
                    },
                }}))

        b_holds_q1 = threading.Event()
        errors_a: list[BaseException] = []
        errors_b: list[BaseException] = []
        conn_a = psycopg.connect(self.app_dsn, autocommit=True)
        conn_b = psycopg.connect(self.app_dsn, autocommit=True)
        conn_a.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        conn_b.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        def holder_b():
            try:
                with conn_b.transaction():
                    with conn_b.cursor() as cur:
                        cur.execute(
                            "SELECT 1 FROM spine.staging_quarantine "
                            "WHERE tenant_id = %s AND quarantine_id = %s "
                            "FOR UPDATE", (T1, q1_id))
                        b_holds_q1.set()
                        time.sleep(0.25)
                        cur.execute(
                            "SELECT 1 FROM spine.staging_quarantine "
                            "WHERE tenant_id = %s AND quarantine_id = %s "
                            "FOR UPDATE", (T1, q2_id))
            except BaseException as exc:
                errors_b.append(exc)

        def readmitter_a():
            try:
                if not b_holds_q1.wait(timeout=5.0):
                    return
                readmit_quarantined(
                    conn_a, tenant_id=T1, quarantine_id=q2_id,
                    operator_ref=BYSTANDER_SEAT,
                    reason="r3 ascending lock order")
            except BaseException as exc:
                errors_a.append(exc)

        try:
            with mock.patch.dict(damper.ADMISSION,
                                 {"unverified_per_window": 10_000}):
                tb = threading.Thread(target=holder_b, daemon=True)
                ta = threading.Thread(target=readmitter_a, daemon=True)
                tb.start()
                ta.start()
                tb.join(timeout=10.0)
                ta.join(timeout=10.0)
                self.assertFalse(ta.is_alive() or tb.is_alive())
        finally:
            conn_a.close()
            conn_b.close()

        self.assertEqual(errors_a, [], f"[P1-1] readmit_quarantined(Q2) deadlocked: {errors_a}")
        self.assertEqual(errors_b, [], f"[P1-1] ascending holder(Q1->Q2) deadlocked: {errors_b}")

        # ── [P2-1a] Direct _w6_3_shield.implicated_refs hidden on GET /quarantine ──
        q_direct = self._insert_quarantine({
            "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
            "payload": {
                "source_channel": "member_sms",
                "reporter_ref": "r-p21a@example.edu",
                "verification_tier": "unverified",
                "content_text": f"Fictional P2-1a {uuid.uuid4().hex}.",
                "provenance": {"source": "member_sms", "chain": "twilio"},
                damper._W6_3_SHIELD_KEY: {
                    "implicated_refs": [f"  {IMPLICATED_SEAT.upper()}  "],
                    "any_elevated": True,
                    "linked_card_ids": [],
                },
            }},
            reason="undrainable intake_overflow row: ValueError")
        q_bad_shield = self._insert_quarantine({
            "source": INTAKE_SOURCE, "overflow_id": str(uuid.uuid4()),
            "payload": {
                "source_channel": "member_sms",
                damper._W6_3_SHIELD_KEY: {
                    "implicated_refs": "scalar-not-array",
                    "any_elevated": True,
                    "linked_card_ids": [],
                },
            }},
            reason="undrainable intake_overflow row: ValueError")

        self._sign_in(IMPLICATED_SEAT)
        r_list = self.client.get("/api/console/quarantine")
        self.assertEqual(r_list.status_code, 200, r_list.text)
        seen_imp = {q["quarantine_id"] for q in r_list.json()["quarantined"]}
        self.assertNotIn(
            q_direct, seen_imp,
            "[P2-1a] _w6_3_shield.implicated_refs leaked on GET /api/console/quarantine")
        self.assertIn(q_bad_shield, seen_imp)
        r_readmit = self.client.post(
            f"/api/console/quarantine/{q_direct}/readmit",
            json={"reason": "p21a implicated probe"})
        self.assertEqual(r_readmit.status_code, 404, r_readmit.text)
        self.assertEqual(r_readmit.json(), {"detail": _FLAT_MISS_QUARANTINE})

        self._sign_in(BYSTANDER_SEAT)
        r_list_b = self.client.get("/api/console/quarantine")
        self.assertEqual(r_list_b.status_code, 200, r_list_b.text)
        seen_by = {q["quarantine_id"] for q in r_list_b.json()["quarantined"]}
        self.assertIn(q_direct, seen_by)


if __name__ == "__main__":
    unittest.main()
