"""Prepared, unexecuted contracts for actual confession SQL/auth orchestration.

Run serially in one independently owned fictional DB. The parent must first bind
the real app and selected modules; no import fallback, router stub, auth mock,
provider, fold, clock replacement or missing-dependency skip is supplied here.
"""
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
import threading
import time
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

import psycopg
from psycopg.conninfo import make_conninfo
from fastapi import HTTPException
from fastapi.testclient import TestClient

import appeal_security_fence as fence
from packages.spine.api.app import app
from packages.spine.api import session
from packages.spine.criteria.people import assert_active_card
from packages.spine.notify import confession
from packages.spine.notify.compose import artifact_hash, record_approval
from packages.spine.notify.draft import assess_and_draft
from packages.spine.notify.freeze import set_freeze
from packages.spine.tenancy import (
    TenantContextError, assert_session_tenant, assert_tenant_transaction,
    tenant_transaction)

TENANT = "00000000-0000-4000-8000-000000000001"
RELEASE = "confession-owner-fixture/v1"
NOW = datetime(2026, 8, 1, 4, 0, tzinfo=timezone.utc)
SEAT = "dean-rivera"
CORRECTOR = "fictional-correction-author"
REASON = "Fictional correction fixture: the earlier guidance was wrong."
_CONFIG = None


def configure(admin_dsn, app_dsn):
    global _CONFIG
    a, b = urlsplit(admin_dsn), urlsplit(app_dsn)
    for value in (a, b):
        if (value.scheme != "postgresql" or value.hostname != "127.0.0.1"
                or value.port is None or value.path != "/postgres" or value.fragment
                or parse_qs(value.query, keep_blank_values=True) != {"connect_timeout": ["3"]}):
            raise ValueError("Explicit isolated loopback PostgreSQL URLs are required.")
    if (a.port != b.port or (a.username, a.password) != ("postgres", "test")
            or (b.username, b.password) != ("spine_app", "fictional-confession")):
        raise ValueError("Use the distinct fictional bootstrap/application credentials.")
    _CONFIG = (admin_dsn, app_dsn)


class Job:
    def __init__(self, function):
        self.value = self.error = None
        def run():
            try:
                self.value = function()
            except BaseException as exc:
                self.error = exc
        self.thread = threading.Thread(target=run, name="confession-fixture-owned-job")
        self.thread.start()

    def result(self):
        self.thread.join(15)
        if self.thread.is_alive():
            raise AssertionError("Owned job did not finish within 15 seconds.")
        if self.error is not None:
            raise self.error
        return self.value


class ConfessionOwnerContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if _CONFIG is None:
            raise RuntimeError("The owned parent must configure this suite before running it.")
        cls.admin_dsn, cls.app_dsn = _CONFIG
        with psycopg.connect(cls.admin_dsn, autocommit=True) as conn:
            with tenant_transaction(conn, tenant_id=TENANT):
                fence.enter_security_admission(conn, tenant_id=TENANT)
                ontology = conn.execute("SELECT release_id FROM spine.ontology_types "
                                        "WHERE kind='edge' ORDER BY release_id LIMIT 1").fetchone()[0]
                conn.execute("INSERT INTO spine.releases(release_id,kind,ratified_by,ratified_at,note) "
                             "VALUES(%s,'graph','fictional fixture','2026-08-12',"
                             "'confession owner rehearsal')", (RELEASE,))
                conn.execute("INSERT INTO spine.graph_releases(tenant_id,release_id,ontology_release,"
                             "compiled_from) VALUES(%s,%s,%s,%s)",
                             (TENANT, RELEASE, ontology,
                              '{"source":"synthetic fixture","ingestion_run":"confession-owner"}'))
                conn.execute("INSERT INTO spine.graph_nodes(tenant_id,release_id,ontology_release,"
                             "node_id,node_type,label,epistemic_class,provenance) VALUES(%s,%s,%s,"
                             "'space-conf-owner','space','Fictional Confession Hall','asserted_fact',"
                             "'{\"source_document\":\"fictional-plan.pdf\"}')",
                             (TENANT, RELEASE, ontology))

    def setUp(self):
        self.admin = psycopg.connect(self.admin_dsn, autocommit=True)
        self.observer = psycopg.connect(self.admin_dsn, autocommit=True)
        self.addCleanup(self.admin.close)
        self.addCleanup(self.observer.close)
        self.app_name = "confession-owner-" + uuid4().hex
        self.options = "-c statement_timeout=12000 -c lock_timeout=10000"
        self.environment = patch.dict(os.environ, {
            "SPINE_DATABASE_URL": self._dsn(), "SPINE_TENANT_ID": TENANT,
            "SPINE_SESSION_SECRET": "fictional-confession-session-secret"})
        self.environment.start()
        self.addCleanup(self.environment.stop)
        self.jobs = []
        self.addCleanup(self._cleanup_jobs)
        with tenant_transaction(self.admin, tenant_id=TENANT):
            row = self.admin.execute("SELECT operator_id FROM spine.operators "
                                     "WHERE tenant_id=%s AND handle=%s AND active", (TENANT, SEAT)).fetchone()
            self.assertIsNotNone(row)
            self.operator_id = str(row[0])

    def _dsn(self, extra=""):
        return make_conninfo(self.app_dsn, application_name=self.app_name,
                             options=self.options + (" " + extra if extra else ""))

    def _cleanup_jobs(self):
        for job in self.jobs:
            if job.thread.is_alive():
                self.observer.execute("SELECT pg_cancel_backend(pid) FROM pg_stat_activity "
                                      "WHERE application_name=%s AND pid<>pg_backend_pid()", (self.app_name,))
                job.thread.join(15)
            self.assertFalse(job.thread.is_alive(), "An owned thread remained live.")

    def _start(self, function):
        job = Job(function)
        self.jobs.append(job)
        return job

    def _token(self, expires=None):
        issued = None if expires is None else expires-session.SESSION_TTL_SECONDS
        return session.mint_token(self.operator_id, TENANT, now=issued)

    def _case(self, *, literal="correction.issued"):
        """Actual drafting/approval; administrative structural event input.

        No fold or provenance producer is run. NULL fold origin is the selected
        0128 schema's explicit legacy shape; byte/hash fields are fictional
        structural markers, not a qualified chain or proof. Guards stay enabled.
        """
        with tenant_transaction(self.admin, tenant_id=TENANT):
            fence.enter_security_admission(self.admin, tenant_id=TENANT)
            card = str(self.admin.execute("INSERT INTO spine.cards(tenant_id,base) "
                                         "VALUES(%s,'triaged') RETURNING card_id", (TENANT,)).fetchone()[0])
            harmed = "fictional-confession-" + card
            self.admin.execute("INSERT INTO spine.memberships(tenant_id,member_ref,entity_ref,"
                               "relation,valid_from,source,as_of,mirrored_at) VALUES(%s,%s,"
                               "'space-conf-owner','residence',%s,'sis.housing',%s,%s)",
                               (TENANT, harmed, NOW-timedelta(days=30), NOW-timedelta(hours=1), NOW))
            draft = assess_and_draft(self.admin, tenant_id=TENANT, card_id=card,
                                     entities=["space-conf-owner"], owner_ref="ops-lead", now=NOW)
            notice = str(draft["notice_id"])
            approval = record_approval(self.admin, tenant_id=TENANT, notice_id=notice,
                                       approver_ref="fictional-original-approver",
                                       reason="Fictional original guidance.")
            corrected = self._structural_event(card, "notice.approved", "fictional-original-approver",
                                                {"notice_id": notice, "approval_id": str(approval)})
            if literal == "notice.approved":
                event = corrected
            elif literal == "correction.issued":
                event = self._structural_event(card, literal, CORRECTOR,
                    {"corrects_event_id": corrected, "corrects_notice_id": notice,
                     "harmed_recipients": [harmed], "reason": REASON})
            else:
                raise ValueError("This fixture prepares only the two named structural event shapes.")
        return {"card": card, "notice": notice, "event": event}

    def _structural_event(self, card, literal, actor, payload):
        # Serial administrative fixture only, inside the caller's owned transaction.
        # This does not fold staging, update a chain head, or establish provenance.
        event = str(uuid4())
        marker = json.dumps({"fixture": "structural-only-not-proof", "event_id": event,
                             "payload": payload}, sort_keys=True, separators=(",", ":")).encode()
        seq = self.admin.execute("SELECT COALESCE(MAX(seq),0)+1 FROM spine.events "
                                 "WHERE tenant_id=%s", (TENANT,)).fetchone()[0]
        self.admin.execute("INSERT INTO spine.events(event_id,tenant_id,seq,card_id,literal,"
                           "actor_type,actor_ref,payload,canonical_bytes,row_hash,fold_staging_id) "
                           "VALUES(%s,%s,%s,%s,%s,'human',%s,%s,%s,%s,NULL)",
                           (event, TENANT, seq, card, literal, actor, json.dumps(payload),
                            marker, hashlib.sha256(marker).digest()))
        return event

    def _counts(self, case):
        with tenant_transaction(self.observer, tenant_id=TENANT):
            return tuple(self.observer.execute(sql, parameters).fetchone()[0] for sql, parameters in (
                ("SELECT count(*) FROM spine.impact_snapshots WHERE tenant_id=%s AND card_id=%s "
                 "AND harm_correction", (TENANT, case["card"])),
                ("SELECT count(*) FROM spine.notices WHERE tenant_id=%s AND card_id=%s "
                 "AND harm_correction", (TENANT, case["card"])),
                ("SELECT count(*) FROM spine.approvals WHERE tenant_id=%s", (TENANT,)),
                ("SELECT count(*) FROM spine.outbox WHERE tenant_id=%s AND side_effect_type='notice.dispatch'",
                 (TENANT,))))

    def _delta(self, case, before):
        return tuple(a-b for a, b in zip(self._counts(case), before))

    def _direct(self, case, *, token=None, expiry=None, trace=None, on_check=None,
                fault="", wait_key="", spelling=False):
        token = token or self._token()
        expiry = expiry or datetime.now(timezone.utc)+timedelta(hours=1)
        with psycopg.connect(self._dsn(), autocommit=True) as conn:
            conn.execute("SELECT set_config('confession_fixture.fault',%s,false),"
                         "set_config('confession_fixture.wait_key',%s,false)", (fault, wait_key))
            calls = 0
            def current(connection):
                nonlocal calls
                person = session.operator_for_action(connection, tenant_id=TENANT, session=token)
                calls += 1
                if trace is not None:
                    txid = connection.execute("SELECT txid_current()").fetchone()[0]
                    trace.append((txid, self._counts(case), person.handle))
                if on_check is not None:
                    on_check(connection, calls)
            spell = lambda value: "{"+value.upper()+"}" if spelling else value
            return confession.authorize_confession_send(
                conn, tenant_id=spell(TENANT), card_id=spell(case["card"]),
                correction_event_id=spell(case["event"]), expiry=expiry, recheck_caller=current)

    def _http(self, case, *, token=None, expiry=None):
        client = TestClient(app)
        try:
            client.cookies.set(session.SESSION_COOKIE, token or self._token())
            return client.post(f"/api/console/cards/{case['card']}/confessions", json={
                "correction_event_id": case["event"],
                "expiry": (expiry or datetime.now(timezone.utc)+timedelta(hours=1)).isoformat()})
        finally:
            client.close()

    def _blocked(self, job, blocker, *, relation=None, advisory=False):
        deadline = time.monotonic()+5
        while time.monotonic()<deadline:
            rows = self.observer.execute(
                "SELECT a.pid FROM pg_stat_activity a WHERE a.application_name=%s "
                "AND %s=ANY(pg_blocking_pids(a.pid)) AND a.wait_event_type='Lock' "
                "AND (%s::text IS NULL OR EXISTS(SELECT 1 FROM pg_locks l WHERE l.pid=a.pid "
                "AND l.relation=%s::regclass)) AND (NOT %s OR EXISTS(SELECT 1 FROM pg_locks l "
                "WHERE l.pid=a.pid AND l.locktype='advisory' AND NOT l.granted))",
                (self.app_name, blocker, relation, relation, advisory)).fetchall()
            if rows:
                self.assertEqual(len(rows), 1)
                self.assertTrue(job.thread.is_alive())
                return rows[0][0]
            if not job.thread.is_alive():
                job.result()
                self.fail("The call completed before the intended PostgreSQL wait.")
            threading.Event().wait(0.02)
        self.fail("The intended real PostgreSQL wait was not observed.")

    def _expire(self, at):
        self.assertGreater(at-time.time(), 0.20, "The wait was not observed while still valid.")
        while time.time()<=at+0.05:
            threading.Event().wait(min(0.05, max(0.001, at+0.06-time.time())))

    @contextmanager
    def _lease(self, key):
        # Privileged read-only contention instrumentation, not an alternate writer.
        with self.admin.transaction():
            self.admin.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s,0))", (key,))
            yield self.admin.info.backend_pid

    def _assert_arm(self, case, notice, expiry=None):
        with tenant_transaction(self.observer, tenant_id=TENANT):
            row = self.observer.execute(
                "SELECT n.state,n.expiry,a.approver_ref,a.reason,n.correction_event_id::text,"
                "(SELECT count(*) FROM spine.outbox o WHERE o.tenant_id=n.tenant_id "
                "AND o.side_effect_type='notice.dispatch' AND o.payload_ref->>'notice_id'=n.notice_id::text),"
                "(SELECT count(*) FROM spine.delivery_projections d WHERE d.tenant_id=n.tenant_id "
                "AND d.notice_id=n.notice_id) FROM spine.notices n JOIN spine.approvals a "
                "ON a.tenant_id=n.tenant_id AND a.approval_id=n.approval_id "
                "WHERE n.tenant_id=%s AND n.notice_id=%s", (TENANT, notice)).fetchone()
        self.assertIsNotNone(row)
        self.assertEqual((row[0], row[2:]), ("approved", (CORRECTOR, REASON, case["event"], 1, 0)))
        if expiry is not None:
            self.assertEqual(row[1], expiry)

    def _source_origin(self, case):
        # Capture expected source identity BEFORE the producer runs. This is
        # the real original approval, not a value derived from the new artifact.
        with tenant_transaction(self.observer, tenant_id=TENANT):
            row = self.observer.execute(
                "SELECT n.notice_id::text,n.approval_id::text,"
                "a.artifact->>'snapshot_id',n.audience_idx FROM spine.notices n "
                "JOIN spine.approvals a ON a.tenant_id=n.tenant_id AND a.approval_id=n.approval_id "
                "WHERE n.tenant_id=%s AND n.card_id=%s AND n.notice_id=%s",
                (TENANT, case["card"], case["notice"])).fetchone()
        self.assertIsNotNone(row)
        return dict(zip(("source_notice_id", "source_approval_id", "source_snapshot_id",
                         "source_audience_idx"), row))

    def _assert_origins(self, case, expected, *, snapshots, approvals):
        # Read committed effects separately; no subject function is substituted.
        with tenant_transaction(self.observer, tenant_id=TENANT):
            rows = self.observer.execute(
                "SELECT snapshot_id::text,correction_source_notice_id::text,"
                "correction_source_approval_id::text,correction_source_snapshot_id::text,"
                "correction_source_audience_idx FROM spine.impact_snapshots "
                "WHERE tenant_id=%s AND card_id=%s AND harm_correction ORDER BY snapshot_id",
                (TENANT, case["card"])).fetchall()
            seals = self.observer.execute(
                "SELECT payload FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s "
                "AND literal='impact.assessed' ORDER BY staging_seq",
                (TENANT, case["card"])).fetchall()
            signed = self.observer.execute(
                "SELECT n.notice_id::text,n.audience_idx,a.artifact,a.rendering_hash "
                "FROM spine.notices n JOIN spine.approvals a "
                "ON a.tenant_id=n.tenant_id AND a.approval_id=n.approval_id "
                "WHERE n.tenant_id=%s AND n.card_id=%s AND n.harm_correction "
                "ORDER BY n.notice_id", (TENANT, case["card"])).fetchall()
        self.assertEqual(len(rows), snapshots)
        ids = {row[0] for row in rows}
        self.assertEqual(len(ids), snapshots)
        for row in rows:
            self.assertEqual(dict(zip(expected, row[1:])), expected)
        matching = [payload for (payload,) in seals if payload.get("snapshot_id") in ids]
        self.assertEqual(len(matching), snapshots)
        self.assertEqual({payload["snapshot_id"] for payload in matching}, ids)
        for payload in matching:
            self.assertEqual(payload["correction_origin"],
                             {"format": "correction-source/v1", **expected})
            self.assertEqual(payload["_actor"], {"type": "system_job", "ref": "criteria.assess"})
        self.assertEqual(len(signed), approvals)
        for notice, anchor, artifact, rendering_hash in signed:
            self.assertIn(artifact["snapshot_id"], ids)
            self.assertEqual(artifact["artifact_format"], "notice-rendering-artifact/correction-origin-v1")
            self.assertEqual(artifact["correction_origin"],
                {**expected, "anchor_card_id": case["card"], "anchor_audience_idx": anchor})
            self.assertNotEqual(anchor, expected["source_audience_idx"])
            self.assertEqual(bytes(rendering_hash), artifact_hash(artifact))
        self.assertEqual(len({row[2]["snapshot_id"] for row in signed}), approvals)
        return ids

    def test_actual_four_phase_commits_and_recorded_signer(self):
        case = self._case()
        expected_origin = self._source_origin(case)
        before, trace = self._counts(case), []
        expiry = datetime.now(timezone.utc)+timedelta(hours=2, seconds=17)
        result = self._direct(case, trace=trace, expiry=expiry)
        self.assertEqual(len(trace), 8)
        ids = [row[0] for row in trace]
        self.assertEqual(ids[::2], ids[1::2])
        self.assertEqual(len(set(ids)), 4)
        self.assertEqual({row[2] for row in trace}, {SEAT})
        relative = [tuple(a-b for a, b in zip(row[1], before)) for row in trace]
        self.assertEqual(relative, [(0,0,0,0)]*4+[(1,0,0,0)]*2+[(1,1,1,0)]*2)
        self.assertEqual(self._delta(case, before), (1,1,1,1))
        self.assertEqual(result.approved_by, CORRECTOR)
        self.assertNotEqual(result.approved_by, SEAT)
        self._assert_arm(case, result.notice_id, expiry)
        self._assert_origins(case, expected_origin, snapshots=1, approvals=1)

    def test_actual_phase_faults_preserve_only_completed_predecessors(self):
        for fault, expected in (("seal",(0,0,0,0)), ("compose",(1,0,0,0)), ("arm",(1,1,1,0))):
            with self.subTest(fault=fault):
                case = self._case()
                expected_origin = self._source_origin(case)
                before = self._counts(case)
                with self.assertRaises(psycopg.errors.RaiseException) as caught:
                    self._direct(case, fault=fault)
                self.assertEqual(caught.exception.diag.message_primary, f"Fictional confession {fault} fault")
                self.assertEqual(self._delta(case, before), expected)
                retained_ids = self._assert_origins(case, expected_origin,
                    snapshots=expected[0], approvals=expected[2])
                if fault=="arm":
                    with tenant_transaction(self.observer, tenant_id=TENANT):
                        orphan = self.observer.execute("SELECT notice_id,state,expiry FROM spine.notices "
                            "WHERE tenant_id=%s AND card_id=%s AND harm_correction", (TENANT,case["card"])).fetchone()
                    self.assertEqual(orphan[1:], ("approved",None))
                    result = self._direct(case)
                    self.assertNotEqual(result.notice_id, str(orphan[0]))
                    self.assertEqual(self._delta(case,before), (2,2,2,1))
                    self._assert_arm(case,result.notice_id)
                    retry_ids = self._assert_origins(case, expected_origin, snapshots=2, approvals=2)
                    self.assertTrue(retained_ids < retry_ids)

    def test_canonical_lease_blocks_before_source_and_outlives_all_phases(self):
        case = self._case()
        key = f"confession:{TENANT}:{case['event']}"
        before = self._counts(case)
        with self._lease(key) as blocker:
            job = self._start(lambda:self._direct(case,spelling=True))
            pid = self._blocked(job,blocker,advisory=True)
            self.assertFalse(self.observer.execute("SELECT EXISTS(SELECT 1 FROM pg_locks "
                "WHERE pid=%s AND relation='spine.case_security_fences'::regclass)",(pid,)).fetchone()[0])
            self.assertEqual(self._counts(case),before)
        result=job.result()
        self._assert_arm(case,result.notice_id)
        other=self._case()
        key=f"confession:{TENANT}:{other['event']}"
        held=[]
        def inspect_lease(_conn,_calls):
            with self.observer.transaction():
                got=self.observer.execute("SELECT pg_try_advisory_xact_lock(hashtextextended(%s,0))",(key,)).fetchone()[0]
                held.append(not got)
        self._direct(other,on_check=inspect_lease)
        self.assertEqual(held,[True]*8)
        with self.observer.transaction():
            self.assertTrue(self.observer.execute("SELECT pg_try_advisory_xact_lock(hashtextextended(%s,0))",(key,)).fetchone()[0])

    def test_source_wait_precedes_actor_fence_and_rechecks_disablement(self):
        case=self._case(); before=self._counts(case)
        try:
            with tenant_transaction(self.admin,tenant_id=TENANT):
                fence.enter_source_write(self.admin,tenant_id=TENANT)
                job=self._start(lambda:self._direct(case))
                pid=self._blocked(job,self.admin.info.backend_pid,relation="spine.case_security_fences")
                self.assertFalse(self.observer.execute("SELECT EXISTS(SELECT 1 FROM pg_locks "
                    "WHERE pid=%s AND relation='spine.operators'::regclass)",(pid,)).fetchone()[0])
                self.admin.execute("UPDATE spine.operators SET active=false WHERE tenant_id=%s AND operator_id=%s",
                                   (TENANT,self.operator_id))
            with self.assertRaises(HTTPException) as caught: job.result()
            self.assertEqual(caught.exception.status_code,401)
            self.assertEqual(self._counts(case),before)
        finally:
            self.admin.execute("UPDATE spine.operators SET active=true WHERE tenant_id=%s AND operator_id=%s",
                               (TENANT,self.operator_id))

    def test_lineage_wait_retains_source_and_actor_but_not_expired_admission(self):
        for clock in ("cookie","notice"):
            with self.subTest(clock=clock):
                case=self._case(); before=self._counts(case)
                deadline=int(time.time())+4
                token=self._token(deadline) if clock=="cookie" else self._token()
                expiry=datetime.fromtimestamp(deadline,timezone.utc) if clock=="notice" else None
                with self._lease(f"approval-lineage:v1:{TENANT}:{case['card']}:1") as blocker:
                    job=self._start(lambda:self._direct(case,token=token,expiry=expiry))
                    self._blocked(job,blocker,advisory=True)
                    for sql,parameters in (
                        ("SELECT tenant_id FROM spine.case_security_fences WHERE tenant_id=%s FOR KEY SHARE NOWAIT",(TENANT,)),
                        ("SELECT operator_id FROM spine.operators WHERE tenant_id=%s AND operator_id=%s FOR UPDATE NOWAIT",(TENANT,self.operator_id))):
                        with self.assertRaises(psycopg.errors.LockNotAvailable):
                            with self.observer.transaction(): self.observer.execute(sql,parameters)
                    self._expire(deadline)
                if clock=="cookie":
                    with self.assertRaises(HTTPException) as caught: job.result()
                    self.assertEqual(caught.exception.status_code,401)
                else:
                    with self.assertRaises(confession.ConfessionRefusal) as caught: job.result()
                    self.assertIn("expiry",str(caught.exception))
                self.assertEqual(self._counts(case),before)

    def test_c1c_post_update_wait_expiry_rolls_back_arm_not_prior_phases(self):
        for clock in ("cookie","notice"):
            with self.subTest(clock=clock):
                case=self._case(); before=self._counts(case)
                marker=uuid4().hex; deadline=int(time.time())+4
                token=self._token(deadline) if clock=="cookie" else self._token()
                expiry=datetime.fromtimestamp(deadline,timezone.utc) if clock=="notice" else None
                with self._lease("confession-fixture-wait:"+marker) as blocker:
                    job=self._start(lambda:self._direct(case,token=token,expiry=expiry,wait_key=marker))
                    self._blocked(job,blocker,advisory=True)
                    self.assertEqual(self._delta(case,before),(1,1,1,0))
                    self._expire(deadline)
                if clock=="cookie":
                    with self.assertRaises(HTTPException) as caught: job.result()
                    self.assertEqual(caught.exception.status_code,401)
                else:
                    with self.assertRaises(confession.ConfessionRefusal): job.result()
                self.assertEqual(self._delta(case,before),(1,1,1,0))
                with tenant_transaction(self.observer,tenant_id=TENANT):
                    self.assertEqual(self.observer.execute("SELECT state,expiry FROM spine.notices "
                        "WHERE tenant_id=%s AND card_id=%s AND harm_correction",(TENANT,case["card"])).fetchone(),
                        ("approved",None))

    def test_later_freeze_refusal_describes_surviving_committed_phases(self):
        for call,expected,phrase in ((5,(1,0,0,0),"earlier audience snapshot"),
                                      (7,(1,1,1,0),"approved, unarmed")):
            with self.subTest(entry_callback=call):
                case=self._case(); before=self._counts(case)
                def freeze_at_entry(_conn,n):
                    if n==call:
                        with tenant_transaction(self.observer,tenant_id=TENANT):
                            set_freeze(self.observer,tenant_id=TENANT,actor_ref="fictional-freeze-witness",
                                       reason="Fictional phase boundary test",frozen=True)
                try:
                    with self.assertRaises(confession.ConfessionRefusal) as caught:
                        self._direct(case,on_check=freeze_at_entry)
                    self.assertIn("two-person",str(caught.exception))
                    self.assertIn(phrase,str(caught.exception))
                    self.assertEqual(self._delta(case,before),expected)
                finally:
                    with tenant_transaction(self.observer,tenant_id=TENANT):
                        set_freeze(self.observer,tenant_id=TENANT,actor_ref="fictional-freeze-witness",
                                   reason="Fictional test cleanup",frozen=False)

    def test_typed_context_failures_bypass_domain_translation(self):
        token=self._token()
        for setting,guard in (("app.tenant_id",assert_session_tenant),
                              ("app.tenant_transaction",assert_tenant_transaction)):
            with self.subTest(setting=setting),psycopg.connect(self._dsn(),autocommit=True) as conn:
                calls=[]
                def current(c):
                    session.operator_for_action(c,tenant_id=TENANT,session=token); calls.append(True)
                with self.assertRaises(TenantContextError) as caught:
                    with confession._confession_phase(conn,tenant_id=TENANT,
                            expiry=datetime.now(timezone.utc)+timedelta(hours=1),recheck_caller=current):
                        conn.execute("SELECT set_config(%s,'fictional-invalid-context',true)",(setting,))
                        with conn.cursor() as cur: guard(cur,TENANT)
                self.assertNotIsInstance(caught.exception,confession.ConfessionRefusal)
                self.assertEqual(calls,[True])
                self.assertEqual(conn.info.transaction_status,psycopg.pq.TransactionStatus.IDLE)
                self.assertIn(conn.execute("SELECT current_setting('app.tenant_id',true)").fetchone()[0],(None,""))

    def test_actual_card_query_wrapper_is_not_an_absent_card_domain_refusal(self):
        case=self._case(); token=self._token()
        with psycopg.connect(self._dsn("-c lock_timeout=250"),autocommit=True) as conn:
            current=lambda c:session.operator_for_action(c,tenant_id=TENANT,session=token)
            with self.admin.transaction():
                self.admin.execute("LOCK TABLE spine.cards IN ACCESS EXCLUSIVE MODE")
                with self.assertRaises(ValueError) as caught:
                    with confession._confession_phase(conn,tenant_id=TENANT,
                            expiry=datetime.now(timezone.utc)+timedelta(hours=1),recheck_caller=current):
                        with conn.cursor() as cur: assert_active_card(cur,TENANT,case["card"])
                self.assertNotIsInstance(caught.exception,confession.ConfessionRefusal)
                self.assertIsInstance(caught.exception.__cause__,psycopg.errors.LockNotAvailable)
            calls=[]
            def counted(c):
                current(c); calls.append(True)
            with self.assertRaises(confession.ConfessionRefusal) as caught:
                with confession._confession_phase(conn,tenant_id=TENANT,
                        expiry=datetime.now(timezone.utc)+timedelta(hours=1),recheck_caller=counted):
                    with conn.cursor() as cur: assert_active_card(cur,TENANT,str(uuid4()))
            self.assertIn("does not exist",str(caught.exception))
            self.assertEqual(calls,[True,True])

    def test_actual_http_flat_misses_naive_expiry_and_domain_refusal(self):
        case=self._case(); before=self._counts(case)
        missing=dict(case,event=str(uuid4()))
        other=dict(case,card=str(uuid4()))
        wrong=self._case(literal="notice.approved")
        responses=[self._http(x) for x in (missing,other,wrong)]
        self.assertEqual([r.status_code for r in responses],[404]*3)
        self.assertEqual(responses[0].json(),responses[1].json())
        self.assertEqual(responses[0].json(),responses[2].json())
        self.assertNotIn(case["event"],responses[0].text)
        response=self._http(case,expiry=datetime.now()+timedelta(hours=1))
        self.assertEqual(response.status_code,422,response.text)
        # Creating the wrong-literal case committed one unrelated original approval.
        self.assertEqual(self._delta(case,before),(0,0,1,0))
        response=self._http(case)
        self.assertEqual(response.status_code,200,response.text)
        self.assertEqual(response.json()["approved_by"],CORRECTOR)
        self.assertEqual(response.json()["authorized_by"],SEAT)
        again=self._http(case)
        self.assertEqual(again.status_code,409,again.text)
        self.assertIn(response.json()["notice_id"],again.json()["detail"])

    def test_missing_correction_after_real_lookup_wait_prefers_current_cookie(self):
        case=self._case(); missing=dict(case,event=str(uuid4())); before=self._counts(case)
        deadline=int(time.time())+4; token=self._token(deadline)
        with self.admin.transaction():
            self.admin.execute("LOCK TABLE spine.events IN ACCESS EXCLUSIVE MODE")
            job=self._start(lambda:self._http(missing,token=token))
            self._blocked(job,self.admin.info.backend_pid,relation="spine.events")
            self._expire(deadline)
        response=job.result()
        self.assertEqual(response.status_code,401,response.text)
        self.assertEqual(self._counts(case),before)

    def test_actual_http_uses_captured_result_without_post_arm_approval_read(self):
        case=self._case()
        # Serial-suite-only privilege probe. Restore even if HTTP raises/fails.
        try:
            with patch.dict(os.environ,{"SPINE_DATABASE_URL":self._dsn(
                    "-c confession_fixture.revoke_correction="+case["event"])}):
                response=self._http(case)
            self.assertEqual(response.status_code,200,response.text)
            self.assertEqual(response.json()["approved_by"],CORRECTOR)
            self.assertEqual(response.json()["authorized_by"],SEAT)
            self._assert_arm(case,response.json()["notice_id"])
            with psycopg.connect(self._dsn(),autocommit=True) as ordinary:
                with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                    ordinary.execute("SELECT approver_ref FROM spine.approvals LIMIT 1")
        finally:
            self.admin.execute("GRANT SELECT ON spine.approvals TO spine_app")
