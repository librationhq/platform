"""Independent prospective tenant source-fence contracts; no import-time run.

Real selected SQL, actual owned transaction and captured canonical writers.
Only fictional local data; not operator authority or protected-store acceptance.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import threading
import time
import unittest
from urllib.parse import parse_qsl, urlparse
from uuid import UUID, uuid4

import psycopg
from psycopg import sql
from psycopg.pq import TransactionStatus
from psycopg.types.json import Jsonb

import appeal_security_fence as fence
from packages.spine.intake import intake
from packages.spine.store import envelope
from packages.spine.route import apply as route_apply
from packages.spine.triage import ratify as triage
from packages.spine.tenancy import tenant_transaction

_CONFIG = None
RAW = "Fictional condition fixture with ordinary equipment maintenance."
ONTOLOGY = "synthetic-campus-ontology/v0"
GRAPH = "meridian-ridge-graph/v0"


def configure(*, admin_dsn, app_dsn):
    global _CONFIG
    for dsn, username in ((admin_dsn, "postgres"), (app_dsn, "source_fence_candidate")):
        value = urlparse(dsn)
        if (value.scheme not in {"postgres", "postgresql"} or value.hostname != "127.0.0.1"
                or value.port != 9842 or value.username != username or value.path != "/postgres"
                or value.fragment or any(k != "connect_timeout" or v != "3"
                    for k, v in parse_qsl(value.query, keep_blank_values=True))):
            raise ValueError("Use only root-owned worker4341/9842 and the named local roles.")
        if username == "source_fence_candidate" and value.password != "fictional-source-fence":
            raise ValueError("Use the explicitly fictional local password.")
    _CONFIG = admin_dsn, app_dsn


class RollbackFixture(Exception):
    pass


class DatabaseJob:
    """The thread owns creation, use, transaction context and connection close."""
    def __init__(self, connect, dsn, operation):
        self.ready, self.done = threading.Event(), threading.Event()
        self.connection = self.pid = self.result = self.error = None

        def run():
            try:
                self.connection = connect(dsn)
                self.pid = self.connection.info.backend_pid
                self.ready.set()
                self.result = operation(self.connection)
            except BaseException as exc:
                self.error = exc
            finally:
                self.ready.set()
                if self.connection is not None:
                    self.connection.close()
                self.done.set()

        self.thread = threading.Thread(target=run, name="fictional-source-fence", daemon=False)
        self.thread.start()


class SourceFenceContracts(unittest.TestCase):
    def setUp(self):
        if _CONFIG is None:
            raise RuntimeError("Use the separately reviewed finite PostgreSQL harness.")
        self.admin_dsn, self.app_dsn = _CONFIG
        self.jobs = []
        for name, dsn in (("admin", self.admin_dsn), ("observer", self.admin_dsn), ("app", self.app_dsn)):
            conn = self.connect(dsn)
            setattr(self, name, conn)
            self.addCleanup(conn.close)
        self.addCleanup(self.cleanup_jobs)
        self.assertEqual(self.app.execute(
            "SELECT current_user,rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user"
        ).fetchone(), ("source_fence_candidate", False, False))
        self.tenant = self.new_tenant()

    @staticmethod
    def connect(dsn):
        conn = psycopg.connect(dsn, autocommit=True, connect_timeout=3)
        try:
            conn.execute("SET statement_timeout='16s'")
            conn.execute("SET lock_timeout='13s'")
            return conn
        except BaseException:
            conn.close()
            raise

    def cleanup_jobs(self):
        alive = []
        for job in self.jobs:
            job.thread.join(timeout=2)
            if job.thread.is_alive() and job.connection is not None:
                try:
                    job.connection.cancel()
                except psycopg.Error:
                    pass
                job.thread.join(timeout=3)
            if job.thread.is_alive():
                alive.append(job.pid)
        self.assertEqual(alive, [], "Owned database threads did not finish after cancellation.")

    def start(self, operation, *, app=False):
        job = DatabaseJob(self.connect, self.app_dsn if app else self.admin_dsn, operation)
        self.jobs.append(job)
        self.assertTrue(job.ready.wait(timeout=3))
        self.assertIsNotNone(job.pid, "Connection failed before obtaining its owned backend.")
        return job

    def finish(self, job, *, exception=None):
        self.assertTrue(job.done.wait(timeout=4), "Operation did not finish after blocker release.")
        job.thread.join(timeout=1)
        if exception is not None:
            self.assertIsInstance(job.error, exception)
        elif job.error is not None:
            raise job.error
        return job.result

    def wait_blocked(self, job, blocker):
        deadline, throttle = time.monotonic() + 3, threading.Event()
        while time.monotonic() < deadline:
            if self.observer.execute("SELECT %s=ANY(pg_blocking_pids(%s))",
                                     (blocker.info.backend_pid, job.pid)).fetchone()[0]:
                return
            self.assertFalse(job.done.is_set(), "Required PostgreSQL lock wait was not observed.")
            throttle.wait(.02)
        self.fail("PostgreSQL did not identify the required blocker.")

    def new_tenant(self, *, bootstrap=True):
        tenant = str(uuid4())
        with tenant_transaction(self.admin, tenant_id=tenant):
            self.admin.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) "
                "VALUES(%s,%s,'Fictional source-fence campus',true)",
                (tenant, "source-fence-" + UUID(tenant).hex))
            if bootstrap:
                self.admin.execute("INSERT INTO spine.case_security_fences(tenant_id) VALUES(%s)", (tenant,))
        return tenant

    def owned(self, conn, operation, *, tenant=None):
        with tenant_transaction(conn, tenant_id=tenant or self.tenant):
            return operation(conn)

    def intake(self, conn, *, tenant=None):
        tenant = tenant or self.tenant
        return intake.intake_report(conn, tenant_id=tenant, source_channel="outage_page",
            reporter_ref=None, verification_tier="unverified", content_text=RAW,
            provenance={"source": "fictional-source-fence", "chain": "direct"}, intake_priority="normal")

    def new_report(self, *, tenant=None):
        return self.owned(self.admin, lambda conn: self.intake(conn, tenant=tenant), tenant=tenant)

    def new_receipt_report(self):
        """Actual receipt/overflow transfer, not R3 Python/fold or auth proof."""
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            fence.enter_source_write(self.admin, tenant_id=self.tenant)
            card = self.admin.execute("INSERT INTO spine.cards(tenant_id) VALUES(%s) RETURNING card_id",
                                      (self.tenant,)).fetchone()[0]
            provenance = {"source": "fictional-source-fence", "chain": "direct"}
            payload = {"source_channel": "outage_page", "reporter_ref": None,
                       "verification_tier": "unverified", "content_text": RAW,
                       "occurred_at": None, "provenance": provenance}
            receipt = self.admin.execute(
                "INSERT INTO spine.intake_receipts(tenant_id,source_channel,input_format,normalizer_version,"
                "decision_generation,accepted_at,affirmative_request,lexical_hit,lexicon_version,attention_priority) "
                "VALUES(%s,'outage_page','r3-intake-input/v1','fictional-source-fence/v1',"
                "'r3-receipt-entry/v1',clock_timestamp(),false,false,'fictional-source-fence/v1','normal') "
                "RETURNING receipt_id", (self.tenant,)).fetchone()[0]
            overflow = self.admin.execute("INSERT INTO spine.intake_overflow(tenant_id,payload,priority,"
                "intake_receipt_id,admission_pending) VALUES(%s,%s,'normal',%s,true) RETURNING overflow_id",
                (self.tenant, Jsonb(payload), receipt)).fetchone()[0]
            report = self.admin.execute("INSERT INTO spine.reports(tenant_id,card_id,source_channel,"
                "reporter_ref,verification_tier,content_text,provenance,intake_receipt_id,source_overflow_id,"
                "intake_priority) VALUES(%s,%s,'outage_page',NULL,'unverified',%s,%s,%s,%s,'normal') "
                "RETURNING report_id", (self.tenant, card, RAW, Jsonb(provenance), receipt, overflow)).fetchone()[0]
            self.admin.execute("DELETE FROM spine.intake_overflow WHERE tenant_id=%s AND overflow_id=%s",
                               (self.tenant, overflow))
            dek, _ = envelope.ensure_envelope(self.admin, tenant_id=self.tenant, person_ref="anonymous",
                                               data_class="report_content", card_id=str(card))
        return {"report_id": report, "card_id": card, "receipt_id": receipt, "dek_id": dek}

    def graph(self, conn, *, tenant=None, release=GRAPH):
        tenant = tenant or self.tenant
        conn.execute("INSERT INTO spine.graph_releases(tenant_id,release_id,ontology_release,compiled_from) "
                     "VALUES(%s,%s,%s,%s)", (tenant, release, ONTOLOGY,
                     Jsonb({"source": "fictional-source-fence-fixture", "qualified": False})))
        for node, kind in (("fictional-campus", "campus"), ("fictional-building", "building"),
                           ("fictional-asset", "asset")):
            self.node(conn, node, kind=kind, tenant=tenant, release=release)
        return release

    def node(self, conn, node, *, kind="building", tenant=None, release=GRAPH):
        conn.execute("INSERT INTO spine.graph_nodes(tenant_id,release_id,ontology_release,node_id,node_type,"
                     "label,epistemic_class,provenance) VALUES(%s,%s,%s,%s,%s,%s,'asserted_fact',%s)",
                     (tenant or self.tenant, release, ONTOLOGY, node, kind, "Fictional node " + node,
                      Jsonb({"source": "fictional-source-fence-fixture"})))

    def edge(self, conn, *, tenant=None, release=GRAPH):
        conn.execute("INSERT INTO spine.graph_edges(tenant_id,release_id,ontology_release,edge_type,src_node,"
                     "dst_node,epistemic_class,provenance) VALUES(%s,%s,%s,'contains','fictional-campus',"
                     "'fictional-building','asserted_fact',%s)",
                     (tenant or self.tenant, release, ONTOLOGY, Jsonb({"source": "fictional-source-fence-fixture"})))

    def sql_refusal(self, conn, statement, params=(), *, code, message=None):
        with self.assertRaises(psycopg.Error) as caught:
            with conn.transaction():
                conn.execute(statement, params)
        self.assertEqual(caught.exception.sqlstate, code)
        if message is not None:
            self.assertEqual(caught.exception.diag.message_primary, message)

    def read_report(self, report):
        return self.observer.execute("SELECT shield_level,content_text,card_id FROM spine.reports "
            "WHERE tenant_id=%s AND report_id=%s", (self.tenant, report["report_id"])).fetchone()

    def count(self, table, *, conn=None, tenant=None):
        return (conn or self.observer).execute(sql.SQL("SELECT count(*) FROM spine.{} WHERE tenant_id=%s")
            .format(sql.Identifier(table)), (tenant or self.tenant,)).fetchone()[0]
    def mode(self, conn, tenant=None):
        return conn.execute("SELECT spine.case_source_fence_mode(%s::uuid)",
                            (tenant or self.tenant,)).fetchone()[0]

    def test_writer_modes_are_parallel_and_other_tenants_are_unaffected(self):
        other = self.new_tenant()
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            self.assertIsNone(fence.enter_source_write(self.admin, tenant_id=self.tenant))
            job = self.start(lambda conn: self.owned(conn, lambda c: self.intake(c)), app=True)
            report = self.finish(job)
            self.assertEqual(self.read_report(report)[1], RAW)
            self.assertEqual(self.mode(self.admin), "write")
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            fence.enter_security_admission(self.admin, tenant_id=self.tenant)
            writer = self.start(lambda conn: self.owned(conn, lambda c: self.intake(c, tenant=other), tenant=other), app=True)
            self.finish(writer)
            admission = self.start(lambda conn: self.owned(conn,
                lambda c: fence.enter_security_admission(c, tenant_id=other), tenant=other), app=True)
            self.finish(admission)
            self.assertEqual(self.count("reports", tenant=other), 1)

    def test_admission_first_blocks_actual_intake_before_any_domain_write(self):
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            fence.enter_security_admission(self.admin, tenant_id=self.tenant)
            writer = self.start(lambda conn: self.owned(conn, lambda c: self.intake(c)), app=True)
            self.wait_blocked(writer, self.admin)
            self.assertEqual(self.count("cards"), 0)
            self.assertEqual(self.count("reports"), 0)
            self.assertEqual(self.count("dek_registry"), 0)
            self.assertEqual(self.count("event_staging"), 0)
        report = self.finish(writer)
        self.assertEqual(self.read_report(report)[1], RAW)
        self.assertEqual(self.count("event_staging"), 1)

    def test_writer_first_waits_then_admission_reads_current_committed_state(self):
        report = self.new_report()
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            fence.enter_source_write(self.admin, tenant_id=self.tenant)
            self.admin.execute("UPDATE spine.reports SET shield_level='elevated' WHERE tenant_id=%s AND report_id=%s",
                               (self.tenant, report["report_id"]))
            def read(conn):
                fence.enter_security_admission(conn, tenant_id=self.tenant)
                return conn.execute("SELECT shield_level FROM spine.reports WHERE tenant_id=%s AND report_id=%s",
                                    (self.tenant, report["report_id"])).fetchone()[0]
            admission = self.start(lambda conn: self.owned(conn, read), app=True)
            self.wait_blocked(admission, self.admin)
            self.assertEqual(self.read_report(report)[0], "default")
        self.assertEqual(self.finish(admission), "elevated")

    def test_backstop_plain_update_fences_before_report_row_lock(self):
        report = self.new_report()
        def write(conn):
            # No Python fence entry: the actual BEFORE STATEMENT guard is the
            # subject. This does not qualify callers that pre-lock other rows.
            conn.execute("UPDATE spine.reports SET shield_level='elevated' WHERE tenant_id=%s AND report_id=%s",
                         (self.tenant, report["report_id"]))
            return self.mode(conn)
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            fence.enter_security_admission(self.admin, tenant_id=self.tenant)
            writer = self.start(lambda conn: self.owned(conn, write), app=True)
            self.wait_blocked(writer, self.admin)
            self.assertEqual(self.admin.execute("SELECT report_id FROM spine.reports WHERE tenant_id=%s "
                "AND report_id=%s FOR UPDATE NOWAIT", (self.tenant, report["report_id"])).fetchone()[0],
                UUID(report["report_id"]))
        self.assertEqual(self.finish(writer), "write")
        self.assertEqual(self.read_report(report)[0], "elevated")

    def test_existing_release_node_edge_and_new_release_inserts_are_fenced(self):
        self.owned(self.admin, lambda conn: self.graph(conn))
        new_release = "fictional-source-graph/" + uuid4().hex
        self.admin.execute("INSERT INTO spine.releases(release_id,kind,ratified_by,ratified_at,note) "
                           "VALUES(%s,'graph','fictional-fixture','2026-09-19','Unqualified fictional fixture')",
                           (new_release,))
        operations = (
            ("graph_nodes", lambda conn: self.node(conn, "fictional-new-building")),
            ("graph_edges", lambda conn: self.edge(conn)),
            ("graph_releases", lambda conn: conn.execute("INSERT INTO spine.graph_releases(tenant_id,release_id,"
                "ontology_release,compiled_from) VALUES(%s,%s,%s,%s)",
                (self.tenant, new_release, ONTOLOGY, Jsonb({"source": "fictional-publication"}))).rowcount))
        for relation, operation in operations:
            with self.subTest(relation=relation):
                before = self.count(relation)
                with tenant_transaction(self.admin, tenant_id=self.tenant):
                    fence.enter_security_admission(self.admin, tenant_id=self.tenant)
                    writer = self.start(lambda conn: self.owned(conn, operation), app=True)
                    self.wait_blocked(writer, self.admin)
                    self.assertEqual(self.count(relation), before)
                self.finish(writer)
                self.assertEqual(self.count(relation), before + 1)

    def test_new_related_report_phantom_and_receipt_ancestry_mutation_are_fenced(self):
        legacy = self.new_report()
        def insert_sibling(conn):
            return conn.execute("INSERT INTO spine.reports(tenant_id,card_id,source_channel,verification_tier,"
                "content_text,provenance,intake_priority) VALUES(%s,%s,'outage_page','unverified',%s,%s,'normal') "
                "RETURNING report_id", (self.tenant, legacy["card_id"], RAW,
                Jsonb({"source": "fictional-sibling", "chain": "direct"}))).fetchone()[0]
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            fence.enter_security_admission(self.admin, tenant_id=self.tenant)
            before = self.count("reports")
            writer = self.start(lambda conn: self.owned(conn, insert_sibling), app=True)
            self.wait_blocked(writer, self.admin)
            self.assertEqual(self.count("reports"), before)
        self.finish(writer)
        self.assertEqual(self.count("reports"), before + 1)
        receipt = self.new_receipt_report()
        moved = self.new_report()["card_id"]
        def move(conn):
            conn.execute("UPDATE spine.reports SET card_id=%s WHERE tenant_id=%s AND report_id=%s",
                         (moved, self.tenant, receipt["report_id"]))
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            fence.enter_security_admission(self.admin, tenant_id=self.tenant)
            writer = self.start(lambda conn: self.owned(conn, move), app=True)
            self.wait_blocked(writer, self.admin)
            self.assertEqual(self.read_report(receipt)[2], receipt["card_id"])
        self.finish(writer)
        self.assertEqual(self.read_report(receipt)[2], UUID(moved))
        self.assertEqual(set(r[0] for r in self.observer.execute(
            "SELECT card_id FROM spine.report_card_ancestry WHERE tenant_id=%s AND report_id=%s",
            (self.tenant, receipt["report_id"])).fetchall()), {receipt["card_id"], UUID(moved)})

    def test_actual_shred_waits_before_dek_and_scrubs_receipt_bound_content(self):
        report = self.new_receipt_report()
        def shred(conn):
            return envelope.shred_envelope(conn, tenant_id=self.tenant, dek_id=report["dek_id"])
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            fence.enter_security_admission(self.admin, tenant_id=self.tenant)
            writer = self.start(lambda conn: self.owned(conn, shred), app=True)
            self.wait_blocked(writer, self.admin)
            self.admin.execute("SELECT dek_id FROM spine.dek_registry WHERE tenant_id=%s AND dek_id=%s "
                               "FOR UPDATE NOWAIT", (self.tenant, report["dek_id"])).fetchone()
            self.assertEqual(self.read_report(report)[1], RAW)
        self.finish(writer)
        self.assertEqual(self.read_report(report)[1], "")
        self.assertEqual(self.observer.execute("SELECT wrapped_dek,shredded_at IS NOT NULL FROM spine.dek_registry "
            "WHERE tenant_id=%s AND dek_id=%s", (self.tenant, report["dek_id"])).fetchone(), (b"", True))
        self.assertFalse(self.observer.execute("SELECT comparison_available FROM spine.intake_receipts "
            "WHERE tenant_id=%s AND receipt_id=%s", (self.tenant, report["receipt_id"])).fetchone()[0])
        # This is the actual primitive's scrub, not a protected-storage or
        # retention-proof seal. It stages no new retention event itself.
        self.assertEqual(self.count("event_staging"), 0)

    def test_actual_route_enters_exclusively_before_graph_and_reads_published_graph(self):
        report = self.new_report()
        self.owned(self.admin, lambda conn: conn.execute("UPDATE spine.cards SET base='triaged' "
            "WHERE tenant_id=%s AND card_id=%s", (self.tenant, report["card_id"])))
        def route(conn):
            result = route_apply.route_card(conn, tenant_id=self.tenant, card_id=report["card_id"],
                issue_class="condition.pest", entities=["fictional-asset"], urgency="normal",
                calendar_window="business_hours", now=datetime.now(timezone.utc))
            return result, self.mode(conn)
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            fence.enter_source_write(self.admin, tenant_id=self.tenant)
            # New graph is not committed when the real route entry arrives.
            self.graph(self.admin)
            caller = self.start(lambda conn: self.owned(conn, route), app=True)
            self.wait_blocked(caller, self.admin)
            self.admin.execute("SELECT card_id FROM spine.cards WHERE tenant_id=%s AND card_id=%s "
                               "FOR UPDATE NOWAIT", (self.tenant, report["card_id"])).fetchone()
        result, mode = self.finish(caller)
        self.assertIsInstance(result, route_apply.RoutingException)
        self.assertEqual((result.release_id, mode), (GRAPH, "admission"))
        self.assertEqual(self.observer.execute("SELECT base FROM spine.cards WHERE tenant_id=%s AND card_id=%s",
            (self.tenant, report["card_id"])).fetchone(), ("routing_exception",))
        self.assertEqual(self.observer.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s "
            "AND literal='route.exception'", (self.tenant,)).fetchone(), (1,))

    def test_actual_triage_entry_and_pure_commit_have_distinct_modes(self):
        report = self.new_report()
        self.owned(self.admin, lambda conn: conn.execute("UPDATE spine.cards SET base='triage_review' "
            "WHERE tenant_id=%s AND card_id=%s", (self.tenant, report["card_id"])))
        def ratify(conn):
            triage.ratify(conn, tenant_id=self.tenant, card_id=report["card_id"], issue_class="condition.pest",
                entity_ref="fictional-asset", urgency="routine", safety_adjacent=False,
                actor_ref="fictional-operator", reason="Fictional structural test")
            return self.mode(conn)
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            fence.enter_source_write(self.admin, tenant_id=self.tenant)
            caller = self.start(lambda conn: self.owned(conn, ratify), app=True)
            self.wait_blocked(caller, self.admin)
            self.admin.execute("SELECT card_id FROM spine.cards WHERE tenant_id=%s AND card_id=%s "
                               "FOR UPDATE NOWAIT", (self.tenant, report["card_id"])).fetchone()
        self.assertEqual(self.finish(caller), "admission")
        other = self.new_report()
        def commit(conn):
            route_apply.commit_action(conn, self.tenant, other["card_id"], "early_not_campus",
                {"disposition": "not_campus", "_actor": {"type": "human", "ref": "fictional-operator"}},
                expect_base="received")
            return self.mode(conn)
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            fence.enter_source_write(self.admin, tenant_id=self.tenant)
            writer = self.start(lambda conn: self.owned(conn, commit), app=True)
            self.assertEqual(self.finish(writer), "write")

    def test_shared_to_exclusive_refuses_without_waiting_for_other_shared_holder(self):
        def attempt(conn):
            fence.enter_source_write(conn, tenant_id=self.tenant)
            fence.enter_security_admission(conn, tenant_id=self.tenant)
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            fence.enter_source_write(self.admin, tenant_id=self.tenant)
            job = self.start(lambda conn: self.owned(conn, attempt), app=True)
            self.finish(job, exception=fence.SourceFenceModeError)
            # Completion while the other KEY SHARE remains held distinguishes
            # explicit refusal from a lock-upgrade wait or lock-timeout cure.
            self.assertEqual(self.mode(self.admin), "write")
        with tenant_transaction(self.app, tenant_id=self.tenant):
            fence.enter_source_write(self.app, tenant_id=self.tenant)
            with self.assertRaises(fence.SourceFenceModeError):
                fence.enter_security_admission(self.app, tenant_id=self.tenant)
            self.assertEqual((self.mode(self.app), self.app.info.transaction_status),
                             ("write", TransactionStatus.INTRANS))

    def test_release_keeps_admission_and_reentrant_write_never_downgrades_it(self):
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            with self.admin.transaction():
                fence.enter_security_admission(self.admin, tenant_id=self.tenant)
                fence.enter_source_write(self.admin, tenant_id=self.tenant)
            self.assertEqual(self.mode(self.admin), "admission")
            caller = self.start(lambda conn: self.owned(conn,
                lambda c: fence.enter_source_write(c, tenant_id=self.tenant)), app=True)
            self.wait_blocked(caller, self.admin)
            fence.enter_security_admission(self.admin, tenant_id=self.tenant)
        self.finish(caller)

    def test_containing_rollback_releases_mode_and_lock_then_readmission_waits_fresh(self):
        with tenant_transaction(self.app, tenant_id=self.tenant):
            with self.assertRaises(RollbackFixture):
                with self.app.transaction():
                    fence.enter_security_admission(self.app, tenant_id=self.tenant)
                    raise RollbackFixture()
            self.assertEqual(self.mode(self.app), "none")
            with tenant_transaction(self.admin, tenant_id=self.tenant):
                fence.enter_source_write(self.admin, tenant_id=self.tenant)
                # A separate exclusive admission must now wait on the new real
                # writer; a stale cached mode cannot make it pass.
                caller = self.start(lambda conn: self.owned(conn,
                    lambda c: fence.enter_security_admission(c, tenant_id=self.tenant)), app=True)
                self.wait_blocked(caller, self.admin)
            self.finish(caller)
            fence.enter_security_admission(self.app, tenant_id=self.tenant)
            self.assertEqual(self.mode(self.app), "admission")

    def test_scoped_marker_alone_is_not_a_lock_witness(self):
        def marked_admission(conn):
            conn.execute("SELECT set_config('app.case_source_fence', "
                         "current_setting('app.tenant_transaction')||':'||%s||':admission',true)", (self.tenant,))
            fence.enter_security_admission(conn, tenant_id=self.tenant)
            return self.mode(conn)
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            fence.enter_security_admission(self.admin, tenant_id=self.tenant)
            caller = self.start(lambda conn: self.owned(conn, marked_admission), app=True)
            self.wait_blocked(caller, self.admin)
        self.assertEqual(self.finish(caller), "admission")

    def test_missing_or_stale_context_refuses_without_poisoning_owned_transaction(self):
        absent = self.new_tenant(bootstrap=False)
        for entry in (fence.enter_source_write, fence.enter_security_admission):
            with self.subTest(entry=entry.__name__):
                with self.assertRaises(ValueError):
                    entry(self.app, tenant_id=self.tenant)
                with tenant_transaction(self.app, tenant_id=absent):
                    with self.assertRaises(fence.SourceFenceUnavailable):
                        entry(self.app, tenant_id=absent)
                    self.assertEqual(self.app.info.transaction_status, TransactionStatus.INTRANS)
                with tenant_transaction(self.app, tenant_id=self.tenant):
                    for marker in ("malformed", str(uuid4())+":"+self.tenant+":admission"):
                        with self.subTest(marker_shape=marker.split(':')[-1]):
                            with self.app.transaction():
                                self.app.execute("SELECT set_config('app.case_source_fence',%s,true)", (marker,))
                                with self.assertRaises(fence.SourceFenceStateError):
                                    entry(self.app, tenant_id=self.tenant)
                                self.assertEqual(self.app.info.transaction_status, TransactionStatus.INTRANS)
                                self.app.execute("SELECT set_config('app.case_source_fence','',true)")
                    with self.assertRaises(ValueError):
                        entry(self.app, tenant_id=absent)
                    self.assertEqual(self.mode(self.app), "none")
        with self.app.transaction():
            self.app.execute("SELECT set_config('app.tenant_id',%s,true)", (self.tenant,))
            with self.assertRaises(ValueError):
                fence.enter_source_write(self.app, tenant_id=self.tenant)

    def test_no_implicit_commit_or_head_revision_and_outer_rollback_is_clean(self):
        before = self.observer.execute("SELECT tenant_id,xmin::text FROM spine.case_security_fences "
                                       "WHERE tenant_id=%s", (self.tenant,)).fetchone()
        with self.assertRaises(RollbackFixture):
            with tenant_transaction(self.app, tenant_id=self.tenant):
                fence.enter_security_admission(self.app, tenant_id=self.tenant)
                fence.enter_source_write(self.app, tenant_id=self.tenant)
                self.intake(self.app)
                self.assertEqual(self.app.info.transaction_status, TransactionStatus.INTRANS)
                self.assertEqual(self.count("reports", conn=self.app), 1)
                self.assertEqual(self.count("reports"), 0)
                raise RollbackFixture()
        for table in ("reports", "cards", "dek_registry", "event_staging", "report_card_ancestry"):
            self.assertEqual(self.count(table), 0)
        self.assertEqual(self.observer.execute("SELECT tenant_id,xmin::text FROM spine.case_security_fences "
            "WHERE tenant_id=%s", (self.tenant,)).fetchone(), before)
        self.owned(self.app, lambda conn: fence.enter_security_admission(conn, tenant_id=self.tenant))
        self.assertEqual(self.observer.execute("SELECT tenant_id,xmin::text FROM spine.case_security_fences "
            "WHERE tenant_id=%s", (self.tenant,)).fetchone(), before)
    def test_eight_statement_guards_require_context_and_always_triggers_remain_enabled(self):
        relations = ("reports", "intake_receipts", "report_card_ancestry", "cards", "dek_registry",
                     "graph_releases", "graph_nodes", "graph_edges")
        for relation in relations:
            with self.subTest(relation=relation):
                observed = self.admin.execute("SELECT tgname,tgenabled FROM pg_trigger "
                    "WHERE tgrelid=%s::regclass AND tgname=ANY(%s) ORDER BY tgname",
                    ("spine." + relation, ["aa_source_write_fence", "aa_source_write_tenant",
                                          "aa_source_write_no_truncate"])).fetchall()
                self.assertEqual(observed, [("aa_source_write_fence", "A"),
                    ("aa_source_write_no_truncate", "A"), ("aa_source_write_tenant", "A")])
                # Admin privilege avoids confusing missing table UPDATE grants
                # with the real BEFORE STATEMENT guard. No rows are changed.
                with self.admin.transaction():
                    self.admin.execute("SELECT set_config('app.tenant_id',%s,true)", (self.tenant,))
                    self.admin.execute("SELECT set_config('app.tenant_transaction','',true)")
                    self.sql_refusal(self.admin, sql.SQL("UPDATE spine.{} SET tenant_id=tenant_id WHERE false")
                        .format(sql.Identifier(relation)), code="PFS03")
        absent = self.new_tenant(bootstrap=False)
        with tenant_transaction(self.app, tenant_id=absent):
            self.sql_refusal(self.app, "INSERT INTO spine.cards(tenant_id) VALUES(%s)", (absent,), code="PFS02")
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            self.sql_refusal(self.admin, "TRUNCATE spine.dek_registry", code="P0001",
                             message="A tenant source fence cannot admit TRUNCATE")

    def test_tenant_rls_row_coherence_and_fence_key_privileges_are_distinct(self):
        foreign = self.new_tenant()
        foreign_report = self.new_report(tenant=foreign)
        with tenant_transaction(self.app, tenant_id=self.tenant):
            self.assertEqual(self.app.execute("SELECT tenant_id FROM spine.case_security_fences").fetchall(),
                             [(UUID(self.tenant),)])
            self.assertEqual(self.app.execute("SELECT report_id FROM spine.reports WHERE report_id=%s",
                                              (foreign_report["report_id"],)).fetchall(), [])
            self.assertEqual(self.app.execute("UPDATE spine.reports SET shield_level='elevated' WHERE report_id=%s",
                                             (foreign_report["report_id"],)).rowcount, 0)
            self.sql_refusal(self.app, "INSERT INTO spine.case_security_fences(tenant_id) VALUES(%s)",
                             (str(uuid4()),), code="42501")
            self.sql_refusal(self.app, "UPDATE spine.case_security_fences SET tenant_id=tenant_id "
                             "WHERE tenant_id=%s", (self.tenant,), code="P0001")
            self.sql_refusal(self.app, "DELETE FROM spine.case_security_fences WHERE tenant_id=%s",
                             (self.tenant,), code="42501")
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            # The row coherence guard is tested with a real RLS-bypassing
            # fixture actor; it is distinct from the ordinary-role zero above.
            self.sql_refusal(self.admin, "UPDATE spine.reports SET shield_level='elevated' "
                "WHERE tenant_id=%s AND report_id=%s", (foreign, foreign_report["report_id"]), code="PFS03")
            self.sql_refusal(self.admin, "DELETE FROM spine.case_security_fences WHERE tenant_id=%s",
                             (self.tenant,), code="P0001")
            self.sql_refusal(self.admin, "TRUNCATE spine.case_security_fences", code="P0001")
        self.assertEqual(self.observer.execute("SELECT shield_level FROM spine.reports WHERE tenant_id=%s "
            "AND report_id=%s", (foreign, foreign_report["report_id"])).fetchone(), ("default",))
        for privilege in ("SELECT", "INSERT", "UPDATE", "DELETE", "TRUNCATE"):
            self.assertFalse(self.admin.execute("SELECT has_table_privilege('spine_app',"
                "'spine.case_security_fences',%s)", (privilege,)).fetchone()[0])
        for function in ("case_source_fence_mode", "enter_case_source_write", "enter_case_security_admission"):
            self.assertFalse(self.admin.execute("SELECT has_function_privilege('spine_app',%s,'EXECUTE')",
                ("spine." + function + "(uuid)",)).fetchone()[0])

    def test_unrelated_database_failure_remains_database_failure_and_local_unit_recovers(self):
        def time_out(conn):
            conn.execute("SET LOCAL lock_timeout='100ms'")
            with self.assertRaises(psycopg.Error) as caught:
                fence.enter_security_admission(conn, tenant_id=self.tenant)
            self.assertEqual(caught.exception.sqlstate, "55P03")
            self.assertEqual(self.mode(conn), "none")
            self.assertEqual(conn.info.transaction_status, TransactionStatus.INTRANS)
            return conn.execute("SELECT 1").fetchone()
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            fence.enter_security_admission(self.admin, tenant_id=self.tenant)
            caller = self.start(lambda conn: self.owned(conn, time_out), app=True)
            self.assertEqual(self.finish(caller), (1,))
        self.owned(self.app, lambda conn: fence.enter_security_admission(conn, tenant_id=self.tenant))
