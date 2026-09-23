"""Prepared actual-PG contracts, not executed; no worker/app import or lifecycle.

worker_draft_owner must be supplied by a reviewed future instrument extracting
only the two exact candidate functions and binding their actual dependencies.
It is not a mocked full worker. Missing dependencies fail; nothing is skipped.
"""
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from urllib.parse import urlsplit, parse_qs
from uuid import uuid4
import unittest
from unittest.mock import patch

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg.pq import TransactionStatus
import worker_draft_owner as adapter
import appeal_security_fence as fence
from packages.spine import tenancy
from packages.spine.notify.draft import assess_and_draft

TENANT = "00000000-0000-4000-8000-000000000001"
OTHER_TENANT = "00000000-0000-4000-8000-000000000002"
FAILURE_CARD = "00000000-0000-4000-8000-000000008001"
RELEASE = "worker-draft-fixture/v1"
NOW = datetime(2026, 8, 1, 4, 0, tzinfo=timezone.utc)
_CONFIG = None


def configure(admin_dsn, app_dsn):
    global _CONFIG
    admin, ordinary = urlsplit(admin_dsn), urlsplit(app_dsn)
    for item in (admin, ordinary):
        if (item.scheme != "postgresql" or item.hostname != "127.0.0.1"
                or item.port is None or item.path != "/postgres"
                or parse_qs(item.query) != {"connect_timeout": ["3"]}):
            raise ValueError("Explicit isolated loopback PostgreSQL DSNs are required.")
    if (admin.port != ordinary.port or admin.username != "postgres"
            or admin.password != "test" or ordinary.username != "spine_app"
            or ordinary.password != "fictional-worker-draft"):
        raise ValueError("Use separate fictional bootstrap and ordinary application credentials.")
    _CONFIG = (admin_dsn, app_dsn)


class WorkerDraftOwnerContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if _CONFIG is None:
            raise RuntimeError("configure(admin_dsn, app_dsn) is required.")
        cls.admin_dsn, cls.app_dsn = _CONFIG
        with psycopg.connect(cls.admin_dsn, autocommit=True) as conn:
            with tenancy.tenant_transaction(conn, tenant_id=TENANT):
                fence.enter_security_admission(conn, tenant_id=TENANT)
                ontology = conn.execute(
                    "SELECT release_id FROM spine.ontology_types "
                    "WHERE kind='edge' ORDER BY release_id LIMIT 1").fetchone()[0]
                conn.execute(
                    "INSERT INTO spine.releases(release_id,kind,ratified_by,ratified_at,note) "
                    "VALUES(%s,'graph','fictional fixture','2026-08-12',"
                    "'worker draft transaction rehearsal')", (RELEASE,))
                conn.execute(
                    "INSERT INTO spine.graph_releases(tenant_id,release_id,ontology_release,compiled_from) "
                    "VALUES(%s,%s,%s,%s)",
                    (TENANT, RELEASE, ontology,
                     '{"source":"synthetic fixture","ingestion_run":"worker-draft"}'))
                for node in ("worker-draft-populated", "worker-draft-empty"):
                    conn.execute(
                        "INSERT INTO spine.graph_nodes(tenant_id,release_id,ontology_release,node_id,"
                        "node_type,label,epistemic_class,provenance) VALUES(%s,%s,%s,%s,'space',"
                        "'Cadwell Commons','asserted_fact','{\"source_document\":\"fictional-plan.pdf\"}')",
                        (TENANT, RELEASE, ontology, node))
                for i in range(3):
                    conn.execute(
                        "INSERT INTO spine.memberships(tenant_id,member_ref,entity_ref,relation,"
                        "valid_from,source,as_of,mirrored_at) VALUES(%s,%s,'worker-draft-populated',"
                        "'residence',%s,'sis.housing',%s,%s)",
                        (TENANT, f"fictional-worker-member-{i}", NOW-timedelta(days=30),
                         NOW-timedelta(hours=1), NOW))

    def setUp(self):
        self.admin = psycopg.connect(self.admin_dsn, autocommit=True)
        self.legacy = psycopg.connect(self.app_dsn, autocommit=True)
        self.addCleanup(self.admin.close)
        self.addCleanup(self.legacy.close)
        self.legacy.execute("SELECT set_config('app.tenant_id',%s,false)", (TENANT,))
        self.assertIs(adapter.tenant_transaction, tenancy.tenant_transaction)
        self.assertIs(adapter.assert_session_tenant, tenancy.assert_session_tenant)
        self.assertIs(adapter.TenantContextError, tenancy.TenantContextError)
        self.assertIs(adapter.assess_and_draft, assess_and_draft)
        self.assertIs(adapter.psycopg, psycopg)

    def _card(self, card_id=None):
        value = card_id or str(uuid4())
        with tenancy.tenant_transaction(self.admin, tenant_id=TENANT):
            fence.enter_security_admission(self.admin, tenant_id=TENANT)
            self.admin.execute(
                "INSERT INTO spine.cards(tenant_id,card_id,base) VALUES(%s,%s,'triaged')",
                (TENANT, value))
        return value

    def _arguments(self, card, *, populated=True, owner_ref="ops-lead"):
        return {"draft_dsn": self.app_dsn, "tenant_id": TENANT, "card_id": card,
                "entities": ["worker-draft-populated" if populated else "worker-draft-empty"],
                "owner_ref": owner_ref, "now": NOW, "urgency": "routine",
                "safety_adjacent": False}

    def _snapshot(self, card):
        # Independent committed observation; this connection never joins the
        # adapter's unit and is not used inside its real-connect observation.
        with tenancy.tenant_transaction(self.admin, tenant_id=TENANT):
            counts = []
            for table in ("impact_snapshots", "audiences", "event_staging", "notices"):
                counts.append(self.admin.execute(
                    "SELECT count(*) FROM spine."+table+" WHERE tenant_id=%s AND card_id=%s",
                    (TENANT, card)).fetchone()[0])
            return tuple(counts)

    def _legacy_context(self):
        return self.legacy.execute(
            "SELECT current_setting('app.tenant_id',true), "
            "current_setting('app.tenant_transaction',true), "
            "current_setting('app.case_source_fence',true)").fetchone()

    @contextmanager
    def _observe_real_connect(self):
        # The original callable is captured before patching the module object,
        # avoiding recursion. Only the tested helper runs while observed. Every
        # call delegates to actual psycopg; no fake connection/result/error.
        actual_connect = psycopg.connect
        attempts, opened = [], []
        def observe(*args, **kwargs):
            attempts.append(True)  # No DSN or credential values in diagnostics.
            conn = actual_connect(*args, **kwargs)
            opened.append(conn)
            self.addCleanup(conn.close)
            return conn
        with patch.object(adapter.psycopg, "connect", observe):
            yield attempts, opened

    def _assert_old_preserved(self, context):
        self.assertFalse(self.legacy.closed)
        self.assertTrue(self.legacy.autocommit)
        self.assertEqual(self.legacy.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(self._legacy_context(), context)

    def test_real_ordinary_draft_commits_and_preserves_legacy_session(self):
        self.assertEqual(self.legacy.execute(
            "SELECT current_user,rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user"
        ).fetchone(), ("spine_app", False, False))
        card = self._card()
        context = self._legacy_context()
        self.assertEqual(self._snapshot(card), (0, 0, 0, 0))
        with self._observe_real_connect() as (attempts, opened):
            result = adapter._assess_and_draft_owned(self.legacy, **self._arguments(card))
        self.assertEqual(len(attempts), 1)
        self.assertEqual(len(opened), 1)
        self.assertTrue(opened[0].closed)
        self._assert_old_preserved(context)
        self.assertEqual(result["recipient_count"], 3)
        self.assertIsNotNone(result["notice_id"])
        self.assertEqual(self._snapshot(card), (1, 1, 2, 1))
        with tenancy.tenant_transaction(self.admin, tenant_id=TENANT):
            stored = self.admin.execute(
                "SELECT s.snapshot_id,s.recipient_count,n.notice_id,n.owner_ref,n.state "
                "FROM spine.impact_snapshots s JOIN spine.notices n "
                "ON n.tenant_id=s.tenant_id AND n.card_id=s.card_id "
                "WHERE s.tenant_id=%s AND s.card_id=%s", (TENANT, card)).fetchone()
        self.assertEqual((str(stored[0]), stored[1], str(stored[2]), stored[3], stored[4]),
                         (result["snapshot_id"], 3, result["notice_id"], "ops-lead", "draft"))

    def test_zero_recipient_assessment_is_committed_without_a_notice(self):
        card = self._card()
        context = self._legacy_context()
        with self._observe_real_connect() as (attempts, opened):
            result = adapter._assess_and_draft_owned(
                self.legacy, **self._arguments(card, populated=False))
        self.assertEqual(len(attempts), 1)
        self.assertTrue(opened[0].closed)
        self._assert_old_preserved(context)
        self.assertEqual(result["recipient_count"], 0)
        self.assertIsNone(result["notice_id"])
        self.assertEqual(self._snapshot(card), (1, 0, 1, 0))
        with tenancy.tenant_transaction(self.admin, tenant_id=TENANT):
            row = self.admin.execute(
                "SELECT s.recipient_count,e.literal,e.payload->>'snapshot_id',"
                "e.payload->>'recipient_count' FROM spine.impact_snapshots s "
                "JOIN spine.event_staging e ON e.tenant_id=s.tenant_id AND e.card_id=s.card_id "
                "WHERE s.tenant_id=%s AND s.card_id=%s", (TENANT, card)).fetchone()
        self.assertEqual(row, (0, "impact.assessed", result["snapshot_id"], "0"))

    def test_existing_input_transaction_is_not_committed_rolled_back_or_closed(self):
        card = self._card()
        context = self._legacy_context()
        with self.legacy.transaction():
            xid = self.legacy.execute("SELECT txid_current()").fetchone()[0]
            with self._observe_real_connect() as (attempts, opened):
                with self.assertRaises(tenancy.TenantContextError):
                    adapter._assess_and_draft_owned(self.legacy, **self._arguments(card))
            self.assertEqual(attempts, [])
            self.assertEqual(opened, [])
            self.assertFalse(self.legacy.closed)
            self.assertEqual(self.legacy.info.transaction_status, TransactionStatus.INTRANS)
            self.assertEqual(self.legacy.execute("SELECT txid_current()").fetchone()[0], xid)
        self._assert_old_preserved(context)
        # Also refuse an idle non-autocommit input without starting its unit.
        self.legacy.autocommit = False
        try:
            with self._observe_real_connect() as (attempts, opened):
                with self.assertRaises(tenancy.TenantContextError):
                    adapter._assess_and_draft_owned(self.legacy, **self._arguments(card))
            self.assertEqual(attempts, [])
            self.assertFalse(self.legacy.closed)
            self.assertFalse(self.legacy.autocommit)
            self.assertEqual(self.legacy.info.transaction_status, TransactionStatus.IDLE)
        finally:
            self.legacy.autocommit = True
        self.assertEqual(self._snapshot(card), (0, 0, 0, 0))
        self.legacy.close()
        with self._observe_real_connect() as (attempts, opened):
            with self.assertRaises(tenancy.TenantContextError):
                adapter._assess_and_draft_owned(self.legacy, **self._arguments(card))
        self.assertEqual(attempts, [])
        self.assertEqual(opened, [])
        self.assertTrue(self.legacy.closed)

    def test_missing_or_different_legacy_tenant_refuses_before_checkout(self):
        card = self._card()
        for setting in ("", OTHER_TENANT):
            with self.subTest(setting=setting):
                self.legacy.execute("SELECT set_config('app.tenant_id',%s,false)", (setting,))
                context = self._legacy_context()
                with self._observe_real_connect() as (attempts, opened):
                    with self.assertRaises(tenancy.TenantContextError):
                        adapter._assess_and_draft_owned(self.legacy, **self._arguments(card))
                self.assertEqual(attempts, [])
                self.assertEqual(opened, [])
                self._assert_old_preserved(context)
        self.assertEqual(self._snapshot(card), (0, 0, 0, 0))

    def test_missing_dsn_never_attempts_a_connection(self):
        card = self._card()
        context = self._legacy_context()
        for value in (None, "", " \t ", 3, False):
            with self.subTest(kind=type(value).__name__):
                args = self._arguments(card)
                args["draft_dsn"] = value
                with self._observe_real_connect() as (attempts, opened):
                    with self.assertRaises(ValueError) as captured:
                        adapter._assess_and_draft_owned(self.legacy, **args)
                self.assertIs(type(captured.exception), ValueError)
                self.assertEqual(str(captured.exception),
                                 "Drafting requires its explicitly configured database connection.")
                self.assertEqual(attempts, [])
                self.assertEqual(opened, [])
                self._assert_old_preserved(context)
        self.assertEqual(self._snapshot(card), (0, 0, 0, 0))

    def test_new_checkout_inherited_tenant_is_refused_even_when_it_matches(self):
        card = self._card()
        context = self._legacy_context()
        for setting in (TENANT, OTHER_TENANT):
            with self.subTest(setting=setting):
                args = self._arguments(card)
                # Derive only a GUC option from the already validated loopback
                # app DSN; no new/default host, database, role or credentials.
                args["draft_dsn"] = make_conninfo(
                    self.app_dsn, options="-c app.tenant_id="+setting)
                with self._observe_real_connect() as (attempts, opened):
                    with self.assertRaises(tenancy.TenantContextError) as captured:
                        adapter._assess_and_draft_owned(self.legacy, **args)
                self.assertEqual(str(captured.exception),
                                 "Tenant transaction refuses inherited tenant context.")
                self.assertEqual(len(attempts), 1)
                self.assertEqual(len(opened), 1)
                self.assertTrue(opened[0].closed)
                self._assert_old_preserved(context)
        self.assertEqual(self._snapshot(card), (0, 0, 0, 0))

    def test_actual_late_factory_fault_rolls_back_every_new_draft_write(self):
        card = self._card(FAILURE_CARD)
        context = self._legacy_context()
        self.assertEqual(self._snapshot(card), (0, 0, 0, 0))
        with self._observe_real_connect() as (attempts, opened):
            with self.assertRaises(psycopg.errors.RaiseException) as captured:
                adapter._assess_and_draft_owned(
                    self.legacy, **self._arguments(card, owner_ref="fictional-draft-failure"))
        self.assertEqual(captured.exception.sqlstate, "P0001")
        self.assertEqual(captured.exception.diag.message_primary,
                         "Fictional late-draft refusal after snapshot, staging and audience")
        self.assertEqual(len(attempts), 1)
        self.assertEqual(len(opened), 1)
        self.assertTrue(opened[0].closed)
        self._assert_old_preserved(context)
        self.assertEqual(self._snapshot(card), (0, 0, 0, 0))
        # The independently committed input card survives the failed unit.
        with tenancy.tenant_transaction(self.admin, tenant_id=TENANT):
            self.assertEqual(self.admin.execute(
                "SELECT base FROM spine.cards WHERE tenant_id=%s AND card_id=%s",
                (TENANT, card)).fetchone(), ("triaged",))
        # Retry here is a fixture action, not a claimed worker recovery loop.
        with self._observe_real_connect() as (attempts, opened):
            result = adapter._assess_and_draft_owned(self.legacy, **self._arguments(card))
        self.assertEqual(len(attempts), 1)
        self.assertTrue(opened[0].closed)
        self.assertIsNotNone(result["notice_id"])
        self.assertEqual(self._snapshot(card), (1, 1, 2, 1))
