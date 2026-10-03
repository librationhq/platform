"""Independent OV1b witness; SOURCE ONLY / UNRUN.

No setup error is an intended behavioral red. The existing db_util harness,
actual runtime-role/import closure, exclusive worker allocation and migrations
require separate source/runtime dispatch. Never execute this file to prepare it.
The composed physical contract is independently qualified. CASE-MAP.md retains
exact integration/source qualifications; source presence proves no behavior.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import sys
import time
import traceback
import unittest
import uuid
from datetime import datetime, timezone, timedelta
from contextlib import contextmanager
from functools import partial
from decimal import Decimal
from unittest import mock

# Explicit later candidate root; no default to the record checkout. This is a
# fixture locator, not evidence that the selected root/imports are qualified.
_candidate = os.environ.get("OV1B_CANDIDATE_ROOT")
if not _candidate:
    raise RuntimeError("OV1B_READINESS: qualified candidate root is required")
sys.path.insert(0, str(Path(_candidate).resolve()))
import psycopg
from psycopg.conninfo import make_conninfo
from psycopg import sql
from packages.spine.tests import db_util
from packages.spine.intake import damper, worker
from packages.spine.intake.intake import intake_report
from packages.spine.intake import intake as intake_module
from packages.spine.store import envelope as envelope_module
from packages.spine.store.envelope import ensure_envelope, shred_envelope
from packages.spine import paging

CAP = damper.ADMISSION["unverified_per_window"]
APP_ROLE = ("spine_app", False, False)
WHO = ("SELECT current_user,r.rolsuper,r.rolbypassrls FROM pg_roles r "
       "WHERE r.rolname=current_user")
FINAL = ("a finished queue row does not change: its words are gone and "
         "what it became is its record")
NULL_CHANNEL_REASON = "queue row names no usable source_channel"
REF = "member-ov1b@example.edu"
TEXT = "The west access ramp is obstructed by a fictional crate."
SOURCE = "member_web"
CLAIM_FIELDS = ("claim_id", "tenant_id", "overflow_id", "payload", "priority",
                "enqueued_at", "not_before", "source_channel")
OUTCOME_FIELDS = ("tenant_id", "overflow_id", "claim_id", "binding_version",
                  "kind", "card_id", "dek_id", "report_id",
                  "received_staging_id", "quarantine_id")
STATE_IDS = {
    "CLAIMED": (False, False, False, False, False),
    "CARD_READY": (True, False, False, False, False),
    "ENVELOPE_READY": (True, True, False, False, False),
    "REPORT_READY": (True, True, True, False, False),
    "RECEIVED_READY": (True, True, True, True, False),
    "FINISHED_REPORT": (True, True, True, True, False),
    "FINISHED_DEAD_LETTER": (False, False, False, False, True),
}


def words(*, channel=SOURCE, text=TEXT, ref=REF):
    return {"source_channel": channel, "reporter_ref": ref,
            "verification_tier": "unverified", "content_text": text,
            "provenance": {"source": SOURCE, "chain": "direct"},
            "occurred_at": None}


def assert_transport_invalid(case, invoke, *, forbidden=()):
    with case.assertRaises(Exception) as caught:
        invoke()
    error=caught.exception
    case.assertEqual(type(error).__name__,"OverflowTransportError")
    case.assertNotIsInstance(error,psycopg.Error)
    case.assertEqual(str(error),"OV_TRANSPORT_INVALID")
    # Public chain messages/notes only: limit=0 removes traceback frames/source
    # lines and capture_locals=False excludes incidental test-source sentinels.
    public="".join(traceback.TracebackException.from_exception(
        error,limit=0,capture_locals=False).format(chain=True))
    for marker in forbidden:
        case.assertNotIn(marker,public)
    pending=[error];seen=set()
    while pending:
        item=pending.pop()
        if id(item) in seen:continue
        seen.add(id(item))
        for value in (str(item),repr(item),repr(item.args),
                      repr(getattr(item,"__notes__",()))):
            for marker in forbidden:
                case.assertNotIn(marker,value)
        # Even suppressed chain objects remain exposed public attributes.
        pending.extend(x for x in (item.__cause__,item.__context__) if x is not None)
    return error


class OverflowFixture(unittest.TestCase):
    """Existing-interface effects; no simulated protected SQL implementation."""

    @classmethod
    def setUpClass(cls):
        # Exact resource absence/custody is a later runtime precondition. Reuse
        # the incumbent harness only; these fictional credentials/grants exist
        # solely inside the future exclusively owned local fixture database.
        if not os.environ.get("SPINE_TEST_WORKER"):
            raise RuntimeError("OV1B_READINESS: exclusive worker allocation required")
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.runtime_login = "ov1b_w_" + uuid.uuid4().hex
        fictional_password = "fictional-ov1b-" + uuid.uuid4().hex
        with psycopg.connect(db_util.DSN, autocommit=True) as owner:
            if owner.execute("SELECT oid FROM pg_roles WHERE rolname=%s",
                             (cls.runtime_login,)).fetchone() is not None:
                raise RuntimeError("OV1B_READINESS: fixture login already exists")
            owner.execute(sql.SQL("CREATE ROLE {} LOGIN NOINHERIT NOSUPERUSER "
                "NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS PASSWORD {}").format(
                sql.Identifier(cls.runtime_login), sql.Literal(fictional_password)))
            cls.runtime_login_oid = owner.execute(
                "SELECT oid FROM pg_roles WHERE rolname=%s",
                (cls.runtime_login,)).fetchone()[0]
            cls.addClassCleanup(cls.drop_runtime_login)
            owner.execute(sql.SQL("GRANT spine_app TO {}").format(
                sql.Identifier(cls.runtime_login)))
        cls.runtime_dsn = make_conninfo(db_util.DSN, user=cls.runtime_login,
            password=fictional_password, options="-c role=spine_app")

    @classmethod
    def drop_runtime_login(cls):
        # Only our successfully created login; no DROP OWNED or foreign reuse.
        # Method connection cleanups precede class cleanup. A cleanup failure is
        # reported, while the separate registered owned-DB cleanup still runs.
        with psycopg.connect(db_util.DSN, autocommit=True) as owner:
            actual = owner.execute("SELECT oid FROM pg_roles WHERE rolname=%s",
                                   (cls.runtime_login,)).fetchone()
            if actual != (cls.runtime_login_oid,):
                raise RuntimeError("OV1B_READINESS: owned login identity changed")
            owner.execute(sql.SQL("DROP ROLE {}").format(sql.Identifier(cls.runtime_login)))

    def assert_runtime_principal(self, conn):
        # A superuser session merely selecting spine_app cannot pass this.
        self.assertEqual(conn.execute(WHO).fetchone(), APP_ROLE)
        session = conn.execute("SELECT session_user,r.rolsuper,r.rolbypassrls,"
            "r.rolcreaterole,r.rolcreatedb,r.rolreplication,r.rolinherit "
            "FROM pg_roles r WHERE r.rolname=session_user").fetchone()
        self.assertEqual(session,(self.runtime_login,False,False,False,False,False,False))
        effective = conn.execute("SELECT r.rolsuper,r.rolbypassrls,r.rolcreaterole,"
            "r.rolcreatedb,r.rolreplication FROM pg_roles r WHERE r.rolname=current_user").fetchone()
        self.assertEqual(effective,(False,False,False,False,False))
        reachable = conn.execute("SELECT rolname FROM pg_roles WHERE "
            "pg_has_role(session_user,oid,'MEMBER') ORDER BY rolname").fetchall()
        self.assertEqual(reachable,sorted([(self.runtime_login,),('spine_app',)]))

    def setUp(self):
        # New fictional tenant for every method prevents notice/queue barriers
        # or cardinality assertions from collecting other methods' fixtures.
        self.tenant = str(uuid.uuid4())
        self.owner = psycopg.connect(db_util.DSN, autocommit=True)
        self.owner.execute("SELECT set_config('app.tenant_id', %s, false)",
                           (self.tenant,))
        self.owner.execute(
            "INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) "
            "VALUES (%s,%s,'Fictional OV1b witness campus',true)",
            (self.tenant, "ov1b-" + self.tenant))
        self.app = self.app_connection()
        self.addCleanup(self.app.close)
        self.addCleanup(self.owner.close)

    def app_connection(self, tenant=None):
        conn = psycopg.connect(self.runtime_dsn, autocommit=True)
        try:
            conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (tenant or self.tenant,))
            self.assert_runtime_principal(conn)
            self.assertEqual(conn.info.transaction_status,
                             psycopg.pq.TransactionStatus.IDLE)
            return conn
        except BaseException:
            conn.close()
            raise

    def row(self, oid, conn=None):
        return (conn or self.app).execute(
            "SELECT payload,priority,enqueued_at,not_before,drained_at,report_id "
            "FROM spine.intake_overflow WHERE tenant_id=%s AND overflow_id=%s",
            (self.tenant, oid)).fetchone()

    def counts(self):
        # Each query is tenant-scoped; no global aggregate is proof of isolation.
        tables = ("cards", "reports", "dek_registry", "event_staging",
                  "staging_quarantine", "intake_overflow")
        return tuple(self.app.execute(
            "SELECT count(*) FROM spine." + table + " WHERE tenant_id=%s",
            (self.tenant,)).fetchone()[0] for table in tables)

    def queue_fixture(self, payload, *, priority="normal", not_before=None,
                      enqueued_at=None):
        # Privileged fixture insertion of an ACTIVE row only. It is explicitly
        # not an ordinary producer/admission positive or a protected finish.
        version_present = self.owner.execute(
            "SELECT EXISTS(SELECT 1 FROM information_schema.columns WHERE "
            "table_schema='spine' AND table_name='intake_overflow' "
            "AND column_name='binding_version')").fetchone()[0]
        # Fixture-only schema compatibility. Acceptance predicates never branch.
        columns = ",binding_version" if version_present else ""
        values = ",2" if version_present else ""
        return self.owner.execute(
            "INSERT INTO spine.intake_overflow "
            "(tenant_id,payload,priority,enqueued_at,not_before"+columns+") "
            "VALUES(%s,%s,%s,COALESCE(%s,now()),%s"+values+") RETURNING overflow_id",
            (self.tenant, json.dumps(payload), priority, enqueued_at,
             not_before)).fetchone()[0]

    def submit(self, text=TEXT, ref=REF):
        return damper.submit_report(
            self.app, tenant_id=self.tenant, source_channel=SOURCE,
            reporter_ref=ref, verification_tier="unverified",
            content_text=text, provenance={"source": SOURCE, "chain": "direct"},
            occurred_at=None)

    def real_overflow(self, text=TEXT, ref=REF):
        for i in range(CAP):
            result = self.submit("Fictional access observation %d." % i)
            self.assertEqual(result["disposition"], "admitted")
        result = self.submit(text, ref)
        self.assertEqual(result["disposition"], "overflowed")
        oid = uuid.UUID(result["overflow_id"])
        self.assertEqual(self.row(oid)[0]["content_text"], text)
        return oid

    def wait_full_headroom(self):
        # Preserve the original real 75s monotonic / 1s polling contract.
        # No backdated receipts, fake clock, reduced CAP or window shortcut.
        deadline = time.monotonic() + 75
        while time.monotonic() < deadline:
            if damper.headroom(self.app, tenant_id=self.tenant,
                               source_channel=SOURCE) >= CAP:
                return
            time.sleep(1)
        self.fail("real full CAP headroom was not observed within 75 seconds")

    @contextmanager
    def refused(self, conn, *, fixed=None, privilege=False, guard_or_privilege=False):
        # The savepoint rollback preserves the surrounding live transaction.
        # Setup/connection/schema errors never satisfy a protection assertion.
        errors = (psycopg.errors.InsufficientPrivilege,) if privilege else (
            psycopg.errors.CheckViolation, psycopg.errors.RaiseException)
        if guard_or_privilege:
            errors=errors+(psycopg.errors.InsufficientPrivilege,)
        with self.assertRaises(errors) as caught:
            with conn.transaction():
                yield
        if fixed is not None:
            self.assertIn(fixed, str(caught.exception))
        if privilege:
            self.assertEqual(caught.exception.sqlstate, "42501")

    def dead_letter(self, oid):
        rows = self.app.execute(
            "SELECT quarantine_id,staging_row,reason,reconciled_at,paged_at "
            "FROM spine.staging_quarantine WHERE tenant_id=%s "
            "AND staging_row->>'overflow_id'=%s", (self.tenant,str(oid))).fetchall()
        self.assertEqual(len(rows), 1)
        return rows[0]

    def assert_finished(self, oid, *, report_id):
        row = self.row(oid)
        self.assertEqual(row[0], {})
        self.assertIsNotNone(row[4])
        self.assertEqual(row[5], report_id)
        self.assertIsNone(self.app.execute(
            "SELECT source_channel FROM spine.intake_overflow "
            "WHERE tenant_id=%s AND overflow_id=%s",
            (self.tenant, oid)).fetchone()[0])


class OverflowBindingWitness(OverflowFixture):
    def test_real_report_words_normalization_salt_and_neighbor(self):
        """F1/F6/F9: genuine capped producer and real drain; actual bytes/IDs."""
        oid = self.real_overflow(ref="  " + REF + "  ")
        neighbor = self.queue_fixture(words(text="Neighbor words remain."),
            not_before=datetime.now(timezone.utc) + timedelta(days=1))
        before_neighbor = self.row(neighbor)
        original = self.row(oid)
        self.wait_full_headroom()
        result = damper.drain_overflow(self.app, tenant_id=self.tenant,
                                       source_channel=SOURCE, limit=1)
        self.assertEqual(len(result), 1)
        rid, cid = uuid.UUID(result[0]["report_id"]), uuid.UUID(result[0]["card_id"])
        self.assert_finished(oid, report_id=rid)
        self.assertEqual(self.row(neighbor), before_neighbor)
        report = self.app.execute(
            "SELECT card_id,source_channel,reporter_ref,verification_tier,"
            "content_text,occurred_at,provenance,intake_priority,received_at "
            "FROM spine.reports WHERE tenant_id=%s AND report_id=%s",
            (self.tenant,rid)).fetchone()
        self.assertEqual(report[:6],(cid,SOURCE,REF,"unverified",TEXT,None))
        expected_provenance=dict(original[0]["provenance"])
        expected_provenance.setdefault("time", original[2].isoformat())
        self.assertEqual(report[6],expected_provenance)
        self.assertEqual(report[7],"normal")
        self.assertGreaterEqual(report[8],original[2])
        envelope=self.app.execute(
            "SELECT dek_id,person_ref,data_class,wrapped_dek,salt_commitment,"
            "hold_scoped_rewrap,shredded_at FROM spine.dek_registry "
            "WHERE tenant_id=%s AND card_id=%s",(self.tenant,cid)).fetchall()
        self.assertEqual(len(envelope),1)
        dek,person,kind,salt,commit,rewrap,shredded=envelope[0]
        salt=bytes(salt)
        self.assertEqual((person,kind,len(salt),rewrap,shredded),
                         (REF,"report_content",32,False,None))
        self.assertEqual(bytes(commit),hashlib.sha256(salt).digest())
        received=self.app.execute(
            "SELECT payload FROM spine.event_staging WHERE tenant_id=%s "
            "AND card_id=%s AND literal='report.received'",
            (self.tenant,cid)).fetchall()
        self.assertEqual(len(received),1)
        self.assertEqual(received[0][0]["content_commitment"],{
            "alg":"sha256-salted-v1", "dek_ref":str(dek),
            "hex":hashlib.sha256(salt+TEXT.encode("utf-8")).hexdigest()})
        self.assertEqual(received[0][0]["_actor"],{"type":"human","ref":REF})

    def test_active_input_mutation_refused_with_original_intact(self):
        """F7: actual runtime UPDATE; historical allowed update is a real red."""
        oid=self.queue_fixture(words())
        initial=self.row(oid)
        foreign=uuid.uuid4()
        self.owner.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) "
            "VALUES(%s,%s,'Fictional foreign witness campus',true)",
            (foreign,"ov1b-foreign-"+str(foreign)))
        mutations=(
            ("payload",json.dumps(words(text="Changed fictional words."))),
            ("priority","lep_low_confidence"),
            ("enqueued_at",initial[2]-timedelta(seconds=1)),
            ("not_before",initial[2]+timedelta(days=1)),
            ("overflow_id",uuid.uuid4()), ("tenant_id",foreign))
        for column,value in mutations:
            with self.subTest(column=column):
                with self.refused(self.app,guard_or_privilege=True):
                    self.app.execute("UPDATE spine.intake_overflow SET "+column+
                        "=%s WHERE tenant_id=%s AND overflow_id=%s",
                        (value,self.tenant,oid))
                self.assertEqual(self.row(oid),initial)

    def test_poison_transfer_and_both_final_guards(self):
        """F3/F7: real poison, raw DL, terminal scrub, no report invention."""
        payload=words();del payload["provenance"]["source"]
        oid=self.queue_fixture(payload)
        before_reports=self.counts()[1]
        result=damper.drain_overflow(self.app,tenant_id=self.tenant,
                                    source_channel=SOURCE,limit=1)
        self.assertEqual(result,[])
        q=self.dead_letter(oid)
        self.assertEqual(q[1],{"source":"spine.intake_overflow",
                              "overflow_id":str(oid),"payload":payload})
        self.assertIsInstance(q[2],str);self.assertTrue(q[2])
        self.assertEqual(self.counts()[1],before_reports)
        self.assert_finished(oid,report_id=None)
        final=self.row(oid)
        for assignment in ("drained_at=NULL", "payload='{}'::jsonb"):
            with self.subTest(assignment=assignment):
                with self.refused(self.app,fixed=FINAL):
                    self.app.execute("UPDATE spine.intake_overflow SET "+assignment+
                        " WHERE tenant_id=%s AND overflow_id=%s",(self.tenant,oid))
                self.assertEqual(self.row(oid),final)
                self.assertEqual(self.dead_letter(oid),q)
        with self.refused(self.app,privilege=True):
            self.app.execute("DELETE FROM spine.intake_overflow "
                             "WHERE tenant_id=%s AND overflow_id=%s",(self.tenant,oid))
        with self.refused(self.app,privilege=True):
            self.app.execute("TRUNCATE spine.intake_overflow")
        self.assertEqual(self.row(oid),final)

    def test_null_channel_ignores_deferral_and_priority(self):
        """F3 amendment F2: deferred earliest NULL row retains enqueue order."""
        now=datetime.now(timezone.utc)
        first=words(channel=None,text="First fictional missing-channel report.")
        later=words(channel=None,text="Later fictional missing-channel report.")
        first_id=self.queue_fixture(first,priority="normal",enqueued_at=now,
                                    not_before=now+timedelta(days=1))
        later_id=self.queue_fixture(later,priority="tripwire_lexicon",
                                    enqueued_at=now+timedelta(seconds=1))
        self.assertEqual(damper.sweep_unchanneled(
            self.app,tenant_id=self.tenant,limit=1),1)
        q=self.dead_letter(first_id)
        self.assertEqual(q[1],{"source":"spine.intake_overflow",
                               "overflow_id":str(first_id),"payload":first})
        self.assertEqual(q[2],NULL_CHANNEL_REASON)
        self.assert_finished(first_id,report_id=None)
        self.assertIsNone(self.row(later_id)[4])
        self.assertEqual(self.app.execute(
            "SELECT count(*) FROM spine.reports WHERE tenant_id=%s",
            (self.tenant,)).fetchone()[0],0)
        self.assertEqual(damper.sweep_unchanneled(
            self.app,tenant_id=self.tenant,limit=1),1)
        self.assertEqual(damper.sweep_unchanneled(
            self.app,tenant_id=self.tenant,limit=1),0)

    def test_quarantine_insert_failure_is_atomic(self):
        """Actual INSERT fault, including SECURITY DEFINER writers; not a fake DL."""
        payload=words(channel=None)
        oid=self.queue_fixture(payload);initial=self.row(oid);counts=self.counts()
        # Fixture-only failure injection in the exclusive fictional database.
        # A revoked app INSERT grant cannot fault a separately owned definer.
        name="ov1b_fail_quarantine_"+uuid.uuid4().hex
        self.owner.execute(sql.SQL("CREATE FUNCTION pg_temp.{}() RETURNS trigger "
            "LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION "
            "'FIXTURE_QUARANTINE_WRITE_FAILURE' USING ERRCODE='23514'; END $$").format(
                sql.Identifier(name)))
        self.owner.execute(sql.SQL("CREATE TRIGGER {} BEFORE INSERT ON "
            "spine.staging_quarantine FOR EACH ROW EXECUTE FUNCTION pg_temp.{}()").format(
                sql.Identifier(name),sql.Identifier(name)))
        try:
            with self.assertRaises(psycopg.errors.CheckViolation) as caught:
                damper.sweep_unchanneled(self.app,tenant_id=self.tenant,limit=1)
            self.assertIn("FIXTURE_QUARANTINE_WRITE_FAILURE",str(caught.exception))
            self.assertEqual(self.row(oid),initial);self.assertEqual(self.counts(),counts)
        finally:
            self.owner.execute(sql.SQL("DROP TRIGGER {} ON spine.staging_quarantine").format(
                sql.Identifier(name)))
        self.assertEqual(damper.sweep_unchanneled(self.app,tenant_id=self.tenant,limit=1),1)
        self.assert_finished(oid,report_id=None)

    def test_standalone_page_marker_refused_then_real_three_writes(self):
        """F8/F3: no copied paging implementation; real _page supplies relation."""
        oid=self.queue_fixture(words(channel=None))
        self.assertEqual(damper.sweep_unchanneled(
            self.app,tenant_id=self.tenant,limit=1),1)
        q=self.dead_letter(oid);qid=q[0]
        with self.refused(self.app,guard_or_privilege=True):
            self.app.execute("UPDATE spine.staging_quarantine SET paged_at=now() "
                "WHERE tenant_id=%s AND quarantine_id=%s",(self.tenant,qid))
        self.assertEqual(self.dead_letter(oid),q)
        with self.app.cursor() as cur:
            ack_minutes=paging._ack_minutes(cur)
        args=dict(tenant_id=self.tenant,subject_kind="fold_quarantine",
                  subject_id=str(qid),card_id=None,contact_ref="desk@example.edu",
                  channel="email",ack_minutes=ack_minutes,extra={},mark_quarantine=True)
        # Read the incumbent seated policy; no invented fixture clock or limit.
        self.assertEqual(paging._page(self.app,**args),1)
        marked=self.dead_letter(oid)
        self.assertIsNotNone(marked[4])
        page=self.app.execute("SELECT page_id FROM spine.pages WHERE tenant_id=%s "
            "AND subject_kind='fold_quarantine' AND subject_id=%s",
            (self.tenant,str(qid))).fetchall()
        self.assertEqual(len(page),1)
        stage=self.app.execute("SELECT payload FROM spine.event_staging "
            "WHERE tenant_id=%s AND literal='page.sent' AND payload->>'subject_id'=%s",
            (self.tenant,str(qid))).fetchall()
        self.assertEqual(len(stage),1)
        self.assertEqual(stage[0][0]["page_id"],str(page[0][0]))
        self.assertEqual(paging._page(self.app,**args),0)
        self.assertEqual(self.dead_letter(oid),marked)
        self.assertEqual(self.app.execute("SELECT count(*) FROM spine.event_staging "
            "WHERE tenant_id=%s AND literal='page.sent' AND payload->>'subject_id'=%s",
            (self.tenant,str(qid))).fetchone()[0],1)

    def test_wrong_same_tenant_report_cannot_finish_queue(self):
        """F2/F7 original destructive id-only bug, reached by real runtime SQL."""
        oid=self.queue_fixture(words())
        wrong=intake_report(self.app,tenant_id=self.tenant,source_channel=SOURCE,
            reporter_ref=REF,verification_tier="unverified",
            content_text="A different fictional access report.",
            provenance={"source":SOURCE,"chain":"direct"},intake_priority="normal")
        initial=self.row(oid);counts=self.counts()
        with self.refused(self.app,guard_or_privilege=True):
            self.app.execute("UPDATE spine.intake_overflow SET drained_at=now(),"
                "payload='{}'::jsonb,report_id=%s WHERE tenant_id=%s AND overflow_id=%s",
                (wrong["report_id"],self.tenant,oid))
        self.assertEqual(self.row(oid),initial)
        self.assertEqual(self.counts(),counts)

    def test_born_finished_report_row_cannot_claim_an_existing_report(self):
        """F7: fresh report from actual intake, never owner-born finish positive."""
        wrong=intake_report(self.app,tenant_id=self.tenant,source_channel=SOURCE,
            reporter_ref=REF,verification_tier="unverified",content_text=TEXT,
            provenance={"source":SOURCE,"chain":"direct"},intake_priority="normal")
        counts=self.counts()
        with self.refused(self.app,guard_or_privilege=True):
            self.app.execute("INSERT INTO spine.intake_overflow "
                "(tenant_id,payload,priority,drained_at,report_id) "
                "VALUES(%s,'{}'::jsonb,'normal',now(),%s)",
                (self.tenant,wrong["report_id"]))
        self.assertEqual(self.counts(),counts)

    def test_bound_dead_letter_source_and_reason_cannot_change(self):
        """F3/F7/F8: real NULL-channel outcome followed by ordinary alterations."""
        oid=self.queue_fixture(words(channel=None))
        self.assertEqual(damper.sweep_unchanneled(
            self.app,tenant_id=self.tenant,limit=1),1)
        before=self.dead_letter(oid)
        updates=(("reason","changed machine cause"),
                 ("staging_row",json.dumps({"source":"unrelated",
                                             "overflow_id":str(oid),"payload":{}})),
                 ("quarantine_id",uuid.uuid4()))
        for column,value in updates:
            with self.subTest(column=column):
                with self.refused(self.app,guard_or_privilege=True):
                    self.app.execute("UPDATE spine.staging_quarantine SET "+column+
                        "=%s WHERE tenant_id=%s AND quarantine_id=%s",
                        (value,self.tenant,before[0]))
                self.assertEqual(self.dead_letter(oid),before)

    def test_real_slice_shred_then_repeat_records_operation_time(self):
        """F8: incumbent nonqueued lawful slice, no claimed bound-outcome coverage."""
        report=intake_report(self.app,tenant_id=self.tenant,source_channel=SOURCE,
            reporter_ref=REF,verification_tier="unverified",content_text=TEXT,
            provenance={"source":SOURCE,"chain":"direct"},intake_priority="normal")
        cid=report["card_id"]
        dek,salt=ensure_envelope(self.app,tenant_id=self.tenant,person_ref=REF,
                                 data_class="report_content",card_id=cid)
        receipt_before=self.app.execute("SELECT payload FROM spine.event_staging "
            "WHERE tenant_id=%s AND card_id=%s AND literal='report.received'",
            (self.tenant,cid)).fetchall()
        with self.app.transaction():
            first_time=self.app.execute("SELECT now()").fetchone()[0]
            shred_envelope(self.app,tenant_id=self.tenant,dek_id=dek)
        first=self.app.execute("SELECT wrapped_dek,shredded_at FROM spine.dek_registry "
            "WHERE tenant_id=%s AND dek_id=%s",(self.tenant,dek)).fetchone()
        self.assertEqual((bytes(first[0]),first[1]),(b"",first_time))
        self.assertEqual(self.app.execute("SELECT content_text FROM spine.reports "
            "WHERE tenant_id=%s AND report_id=%s",(self.tenant,report["report_id"])).fetchone(),("",))
        with self.app.transaction():
            second_time=self.app.execute("SELECT now()").fetchone()[0]
            shred_envelope(self.app,tenant_id=self.tenant,dek_id=dek)
        second=self.app.execute("SELECT wrapped_dek,shredded_at FROM spine.dek_registry "
            "WHERE tenant_id=%s AND dek_id=%s",(self.tenant,dek)).fetchone()
        self.assertEqual((bytes(second[0]),second[1]),(b"",second_time))
        self.assertGreaterEqual(second_time,first_time)
        self.assertEqual(self.app.execute("SELECT payload FROM spine.event_staging "
            "WHERE tenant_id=%s AND card_id=%s AND literal='report.received'",
            (self.tenant,cid)).fetchall(),receipt_before)

    def test_nonqueued_envelope_reuse_falsy_content_and_cardless_refusal(self):
        """F8/F6 compatibility: real incumbent creator/scrubber, actual row counts."""
        report=intake_report(self.app,tenant_id=self.tenant,source_channel=SOURCE,
            reporter_ref=REF,verification_tier="unverified",content_text=TEXT,
            provenance={"source":SOURCE,"chain":"direct"},intake_priority="normal")
        cid=report["card_id"]
        first=ensure_envelope(self.app,tenant_id=self.tenant,person_ref=REF,
                               data_class="report_content",card_id=cid)
        second=ensure_envelope(self.app,tenant_id=self.tenant,person_ref=REF,
                                data_class="report_content",card_id=cid)
        self.assertEqual(first,second)
        empty=intake_report(self.app,tenant_id=self.tenant,source_channel=SOURCE,
            reporter_ref=None,verification_tier="unverified",content_text=None,
            provenance={"source":SOURCE,"chain":"direct"},intake_priority="normal")
        self.assertEqual(self.app.execute("SELECT count(*) FROM spine.dek_registry "
            "WHERE tenant_id=%s AND card_id=%s",(self.tenant,empty["card_id"])).fetchone()[0],0)
        orphan=ensure_envelope(self.app,tenant_id=self.tenant,person_ref=REF,
                               data_class="report_content",card_id=None)
        before=self.app.execute("SELECT wrapped_dek,shredded_at FROM spine.dek_registry "
            "WHERE tenant_id=%s AND dek_id=%s",(self.tenant,orphan[0])).fetchone()
        with self.assertRaises(ValueError):
            shred_envelope(self.app,tenant_id=self.tenant,dek_id=orphan[0])
        self.assertEqual(self.app.execute("SELECT wrapped_dek,shredded_at FROM spine.dek_registry "
            "WHERE tenant_id=%s AND dek_id=%s",(self.tenant,orphan[0])).fetchone(),before)


    def test_two_real_drains_then_next_admission_keep_neighbor(self):
        first=self.real_overflow(text="First queued fictional access observation.")
        second=self.submit("Second queued fictional access observation.")
        self.assertEqual(second["disposition"],"overflowed")
        second_id=uuid.UUID(second["overflow_id"])
        neighbor=self.queue_fixture(words(text="Deferred fictional neighbor."),
            not_before=datetime.now(timezone.utc)+timedelta(days=1))
        untouched=self.row(neighbor);before=self.counts()
        self.wait_full_headroom()
        ids=[]
        for oid in (first,second_id):
            result=damper.drain_overflow(self.app,tenant_id=self.tenant,
                                        source_channel=SOURCE,limit=1)
            self.assertEqual(len(result),1)
            rid=uuid.UUID(result[0]["report_id"]);ids.append(rid)
            self.assert_finished(oid,report_id=rid)
            self.assertEqual(self.row(neighbor),untouched)
        self.assertNotEqual(*ids)
        self.assertEqual(damper.drain_overflow(self.app,tenant_id=self.tenant,
                                             source_channel=SOURCE,limit=1),[])
        self.assertEqual(self.counts()[1],before[1]+2)
        next_arrival=self.submit("Fresh fictional admission after the two drains.")
        self.assertEqual(next_arrival["disposition"],"admitted")
        self.assertEqual(self.counts()[1],before[1]+3)
        self.assertEqual(self.row(neighbor),untouched)

    def test_other_queue_report_and_foreign_report_cannot_finish_active_words(self):
        target=self.queue_fixture(words(text="Target words must remain."))
        other=self.queue_fixture(words(text="Different queue words."))
        # Real ordinary intake establishes distinct actual artifact identities;
        # neither a same-campus FK nor a foreign report is custody authority.
        good=intake_report(self.app,tenant_id=self.tenant,source_channel=SOURCE,
            reporter_ref=REF,verification_tier="unverified",content_text=TEXT,
            provenance={"source":SOURCE,"chain":"direct"},intake_priority="normal")
        foreign=str(uuid.uuid4())
        self.owner.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) "
            "VALUES(%s,%s,'Fictional other campus',true)",(foreign,"ov1b-other-"+foreign))
        foreign_conn=self.app_connection(foreign);self.addCleanup(foreign_conn.close)
        foreign_result=intake_report(foreign_conn,tenant_id=foreign,source_channel=SOURCE,
            reporter_ref=REF,verification_tier="unverified",content_text=TEXT,
            provenance={"source":SOURCE,"chain":"direct"},intake_priority="normal")
        original=self.row(target);other_before=self.row(other);counts=self.counts()
        for label,rid in (("same_campus_unrelated",good["report_id"]),
                          ("foreign_campus",foreign_result["report_id"])):
            with self.subTest(report_scope=label):
                with self.refused(self.app,guard_or_privilege=True):
                    self.app.execute("UPDATE spine.intake_overflow SET payload='{}'::jsonb,"
                        "drained_at=now(),report_id=%s WHERE tenant_id=%s AND overflow_id=%s",
                        (rid,self.tenant,target))
                self.assertEqual(self.row(target),original)
                self.assertEqual(self.row(other),other_before);self.assertEqual(self.counts(),counts)
        # A genuine other-queue producer, rather than an unrelated ordinary row.
        result=damper.drain_overflow(self.app,tenant_id=self.tenant,source_channel=SOURCE,limit=1)
        self.assertEqual(len(result),1)
        self.assert_finished(target,report_id=uuid.UUID(result[0]["report_id"]))
        other_original=self.row(other)
        with self.refused(self.app,guard_or_privilege=True):
            self.app.execute("UPDATE spine.intake_overflow SET payload='{}'::jsonb,"
                "drained_at=now(),report_id=%s WHERE tenant_id=%s AND overflow_id=%s",
                (result[0]["report_id"],self.tenant,other))
        self.assertEqual(self.row(other),other_original)


    def test_unrelated_programming_error_never_becomes_poison(self):
        # Existing validator does not type-check reporter_ref; actual .strip
        # failure must roll back, not cause catch-all destructive quarantine.
        payload=words(ref=7);oid=self.queue_fixture(payload)
        original=self.row(oid);counts=self.counts()
        with self.assertRaises(AttributeError):
            damper.drain_overflow(self.app,tenant_id=self.tenant,source_channel=SOURCE,limit=1)
        self.assertEqual(self.row(oid),original);self.assertEqual(self.counts(),counts)
        self.assertEqual(self.app.execute("SELECT count(*) FROM spine.staging_quarantine "
            "WHERE tenant_id=%s AND staging_row->>'overflow_id'=%s",
            (self.tenant,str(oid))).fetchone()[0],0)


# No unittest.main(): runtime is a separately selected normal unittest entry.
# No contract-dependent placeholder tests, skips, xfails or permissive decoder.
# CASE-MAP.md separates executable controls from named integration obligations.


class ProbeRollback(Exception):
    """Intentional rollback of a live observed fixture; never an expected red."""


class OverflowContractWitness(OverflowFixture):
    """Literal proposed API controls; missing API/schema is READINESS failure."""

    @classmethod
    def setUpClass(cls):
        required = {
            damper: ("claim_overflow", "claim_unchanneled_overflow",
                     "reclaim_overflow_for_dead_letter", "finish_overflow_report",
                     "finish_overflow_dead_letter", "overflow_outcome"),
            intake_module: ("overflow_create_card", "overflow_record_report",
                            "overflow_record_received"),
            envelope_module: ("overflow_create_envelope", "shred_bound_slice",
                              "_overflow_sql_result"),
        }
        missing = [module.__name__+"."+name for module,names in required.items()
                   for name in names if not callable(getattr(module,name,None))]
        if missing:
            raise RuntimeError("OV1B_READINESS: proposed interface is unavailable: "+
                               ", ".join(missing))
        super().setUpClass()

    @contextmanager
    def rollback_probe(self, conn=None):
        try:
            with (conn or self.app).transaction():
                yield
                raise ProbeRollback()
        except ProbeRollback:
            pass

    def claim(self, oid, *, conn=None, unchanneled=False):
        conn=conn or self.app
        before=self.row(oid,conn)
        result=(damper.claim_unchanneled_overflow(conn,tenant_id=self.tenant)
                if unchanneled else damper.claim_overflow(
                    conn,tenant_id=self.tenant,source_channel=SOURCE))
        self.assertEqual(set(result),{"status","claim","outcome"})
        self.assertEqual(result["status"],"CLAIMED")
        self.assertIsNone(result["outcome"])
        c=result["claim"]
        self.assertIs(type(c),tuple);self.assertEqual(len(c),8)
        for value in c[:3]:
            self.assertIs(type(value),str)
            self.assertEqual(str(uuid.UUID(value)),value)
        self.assertEqual(c[1:3],(self.tenant,str(oid)))
        self.assertEqual(c[3:7],before[:4])
        self.assertEqual(c[7],before[0].get("source_channel") if isinstance(before[0],dict) else None)
        self.assertIs(type(c[5]),datetime);self.assertIsNotNone(c[5].utcoffset())
        if c[6] is not None:
            self.assertIs(type(c[6]),datetime);self.assertIsNotNone(c[6].utcoffset())
        return c

    def transfer(self,oid,conn=None):
        return (conn or self.app).execute(
            "SELECT tenant_id,overflow_id,claim_id,binding_version,state,"
            "owner_xid::text,owner_backend_pid,card_id,dek_id,report_id,"
            "received_staging_id,quarantine_id FROM spine.overflow_transfers "
            "WHERE tenant_id=%s AND overflow_id=%s",(self.tenant,oid)).fetchone()

    def assert_state(self,oid,state,conn=None):
        conn=conn or self.app;t=self.transfer(oid,conn)
        self.assertIsNotNone(t)
        self.assertEqual((str(t[0]),str(t[1]),t[3],t[4]),
                         (self.tenant,str(oid),2,state))
        self.assertEqual(tuple(x is not None for x in t[7:]),STATE_IDS[state])
        expected_counts=STATE_IDS[state]
        tables=("cards","dek_registry","reports","event_staging","staging_quarantine")
        keys=("card_id","dek_id","report_id","staging_id","quarantine_id")
        for table,key,present,artifact in zip(tables,keys,expected_counts,t[7:]):
            rows=conn.execute("SELECT tenant_id,"+key+",overflow_claim_id,"
                "overflow_binding_version FROM spine."+table+
                " WHERE tenant_id=%s AND overflow_claim_id=%s",
                (self.tenant,t[2])).fetchall()
            self.assertEqual(len(rows),int(present))
            if present:
                self.assertEqual(rows[0],(t[0],artifact,t[2],2))
        return t

    def artifact(self,result,*,state,c,keys=None):
        expected=keys or {"status","claim_id","artifact_id"}
        self.assertEqual(set(result),expected)
        self.assertEqual((result["status"],result["claim_id"]),(state,c[0]))
        self.assertIs(type(result["artifact_id"]),str)
        self.assertEqual(str(uuid.UUID(result["artifact_id"])),result["artifact_id"])
        return result["artifact_id"]

    def advance(self,c,step,*,expected_ref=REF):
        """Call real creators only. Independent receipt bytes are an input oracle."""
        opaque={"claim_id":c[0]};p=c[3]
        cid=self.artifact(intake_module.overflow_create_card(
            self.app,overflow_claim=opaque,overlay_state="none"),state="CARD_READY",c=c)
        if step==1:return {"card":cid}
        env=envelope_module.overflow_create_envelope(self.app,overflow_claim=opaque)
        dek=self.artifact(env,state="ENVELOPE_READY",c=c,
            keys={"status","claim_id","card_id","artifact_id","salt"})
        self.assertEqual(env["card_id"],cid)
        self.assertIs(type(env["salt"]),bytes);self.assertEqual(len(env["salt"]),32)
        info={"card":cid,"dek":dek,"salt":env["salt"]}
        if step==2:return info
        provenance=dict(p["provenance"]);provenance.setdefault("time",c[5].isoformat())
        occurred=(datetime.fromisoformat(p["occurred_at"])
                  if p["occurred_at"] is not None else None)
        rid=self.artifact(intake_module.overflow_record_report(self.app,
            overflow_claim=opaque,normalized_reporter_ref=expected_ref,
            normalized_provenance=provenance,occurred_at=occurred,
            intake_priority=c[4]),state="REPORT_READY",c=c)
        info["report"]=rid
        receipt={"channel":p["source_channel"],"tier":p["verification_tier"],
            "provenance":provenance,
            "tripwire":{"version":intake_module.TRIPWIRE_VERSION,"hit":False},
            "_actor":{"type":"human","ref":expected_ref or "anonymous"},
            "content_commitment":{"alg":"sha256-salted-v1","dek_ref":dek,
                "hex":hashlib.sha256(env["salt"]+p["content_text"].encode("utf-8")).hexdigest()}}
        info["receipt_payload"]=receipt;info["provenance"]=provenance
        if step==3:return info
        sid=self.artifact(intake_module.overflow_record_received(self.app,
            overflow_claim=opaque,receipt_payload=receipt),state="RECEIVED_READY",c=c)
        info["stage"]=sid
        if step==4:return info
        finished=damper.finish_overflow_report(self.app,overflow_claim=opaque)
        self.assertEqual(self.artifact(finished,state="FINISHED_REPORT",c=c),rid)
        return info

    def committed_report(self, payload=None):
        oid=self.queue_fixture(payload or words())
        with self.app.transaction():
            c=self.claim(oid)
            report=intake_report(self.app,tenant_id=self.tenant,
                source_channel=c[7],reporter_ref=c[3]["reporter_ref"],
                verification_tier=c[3]["verification_tier"],
                content_text=c[3]["content_text"],provenance=c[3]["provenance"],
                occurred_at=c[3]["occurred_at"],intake_priority=c[4],
                arrived_at=c[5],overflow_claim={"claim_id":c[0]})
            self.assertEqual(set(report),{"card_id","report_id"})
            done=damper.finish_overflow_report(self.app,overflow_claim={"claim_id":c[0]})
            self.assertEqual(done,{"status":"FINISHED_REPORT","claim_id":c[0],
                                   "artifact_id":report["report_id"]})
            t=self.assert_state(oid,"FINISHED_REPORT")
        self.assert_finished(oid,report_id=uuid.UUID(report["report_id"]))
        return oid,c,t,report

    def outcome(self,oid,*,closed_attempt=None):
        owned=[];observed=[];real_adapter=envelope_module._overflow_sql_result
        def factory():
            conn=worker._connect(self.runtime_dsn,self.tenant)
            self.assert_runtime_principal(conn)
            self.assertEqual(conn.info.transaction_status,psycopg.pq.TransactionStatus.IDLE)
            owned.append(conn)
            return conn
        def observe_adapter(cur,*,family):
            if family=="R":
                observed.append(cur.connection.execute(
                    "SELECT current_setting('transaction_isolation'),"
                    "current_setting('transaction_read_only'),spine.current_tenant()"
                ).fetchone())
            return real_adapter(cur,family=family)
        with mock.patch.object(envelope_module,"_overflow_sql_result",
                               side_effect=observe_adapter):
            result=damper.overflow_outcome(factory,tenant_id=self.tenant,
                                          overflow_id=str(oid),closed_attempt=closed_attempt)
        self.assertEqual(len(owned),1);self.assertTrue(owned[0].closed)
        if closed_attempt is not None:self.assertIsNot(owned[0],closed_attempt)
        self.assertEqual(observed,[("repeatable read","on",uuid.UUID(self.tenant))])
        self.assertEqual(set(result),{"status","outcome"})
        return result

    def assert_outcome(self,result,t,kind="REPORT"):
        status="COMPLETED_REPORT" if kind=="REPORT" else "COMPLETED_DEAD_LETTER"
        self.assertEqual(result["status"],status)
        actual=result["outcome"]
        self.assertIs(type(actual),tuple);self.assertEqual(len(actual),10)
        expected=tuple(str(v) if isinstance(v,uuid.UUID) else v
                       for v in (t[0],t[1],t[2],t[3],kind,*t[7:]))
        self.assertEqual(actual,expected)

    def test_exact_claim_deferral_tuple_and_channel_negative_privacy(self):
        for deferral in (None,datetime.now(timezone.utc)-timedelta(days=1)):
            with self.subTest(not_before_null=deferral is None):
                oid=self.queue_fixture(words(),not_before=deferral)
                before=self.row(oid)
                with self.rollback_probe():
                    c=self.claim(oid)
                    t=self.assert_state(oid,"CLAIMED")
                    actual=self.app.execute("SELECT pg_current_xact_id()::text,"
                                            "pg_backend_pid()").fetchone()
                    self.assertEqual(t[5:7],actual)
                    self.assertEqual(c[6],before[3])
                self.assertIsNone(self.transfer(oid))
                self.assertEqual(self.row(oid),before)
                # Owner fixture cleanup only; no runtime DELETE permission proof.
                self.owner.execute("DELETE FROM spine.intake_overflow WHERE "
                                   "tenant_id=%s AND overflow_id=%s",(self.tenant,oid))
        with self.rollback_probe():
            result=damper.claim_overflow(self.app,tenant_id=self.tenant,
                                         source_channel=SOURCE)
            self.assertEqual(result,{"status":"NO_ELIGIBLE","claim":None,"outcome":None})

    def test_once_only_creators_all_pending_states_and_terminal_repeat(self):
        steps=("CLAIMED","CARD_READY","ENVELOPE_READY","REPORT_READY","RECEIVED_READY")
        for step,state in enumerate(steps):
            with self.subTest(state=state):
                oid=self.queue_fixture(words())
                before=self.counts()
                with self.rollback_probe():
                    c=self.claim(oid);opaque={"claim_id":c[0]}
                    info=self.advance(c,step) if step else {}
                    prior=self.assert_state(oid,state)
                    repeats=[lambda:intake_module.overflow_create_card(
                        self.app,overflow_claim=opaque,overlay_state="none")]
                    if step>=2:repeats.append(lambda:envelope_module.overflow_create_envelope(
                        self.app,overflow_claim=opaque))
                    if step>=3:repeats.append(lambda:intake_module.overflow_record_report(
                        self.app,overflow_claim=opaque,normalized_reporter_ref=REF,
                        normalized_provenance=info["provenance"],occurred_at=None,intake_priority="normal"))
                    if step>=4:repeats.append(lambda:intake_module.overflow_record_received(
                        self.app,overflow_claim=opaque,receipt_payload=info["receipt_payload"]))
                    # At CLAIMED card creation is lawful, so do not demand its refusal.
                    if step==0:repeats=[]
                    for repeat in repeats:
                        with self.refused(self.app,fixed="OV_STATE_INVALID"):repeat()
                        self.assertEqual(self.transfer(oid),prior)
                        self.assert_state(oid,state)
                    if step<4:
                        with self.refused(self.app,fixed="OV_STATE_INVALID"):
                            damper.finish_overflow_report(self.app,overflow_claim=opaque)
                        self.assert_state(oid,state)
                self.assertEqual(self.counts(),before)
                self.owner.execute("DELETE FROM spine.intake_overflow WHERE tenant_id=%s "
                                   "AND overflow_id=%s",(self.tenant,oid))
        oid,c,t,report=self.committed_report()
        counts=self.counts()
        with self.refused(self.app,fixed="OV_STATE_INVALID"):
            damper.finish_overflow_report(self.app,overflow_claim={"claim_id":c[0]})
        self.assertEqual(self.transfer(oid),t);self.assertEqual(self.counts(),counts)

    def test_pending_commit_refused_at_each_creator_boundary(self):
        for step,state in enumerate(("CLAIMED","CARD_READY","ENVELOPE_READY",
                                     "REPORT_READY","RECEIVED_READY")):
            with self.subTest(state=state):
                oid=self.queue_fixture(words());original=self.row(oid);counts=self.counts()
                with self.assertRaises(psycopg.errors.CheckViolation) as caught:
                    with self.app.transaction():
                        c=self.claim(oid)
                        if step:self.advance(c,step)
                        self.assert_state(oid,state)
                self.assertIn("OV_STATE_INVALID",str(caught.exception))
                self.assertIsNone(self.transfer(oid));self.assertEqual(self.row(oid),original)
                self.assertEqual(self.counts(),counts)
                self.owner.execute("DELETE FROM spine.intake_overflow WHERE tenant_id=%s "
                                   "AND overflow_id=%s",(self.tenant,oid))

    def test_wrong_claim_and_backend_then_cross_transaction_refuse(self):
        oid=self.queue_fixture(words());original=self.row(oid)
        other=self.app_connection();self.addCleanup(other.close)
        with self.rollback_probe():
            c=self.claim(oid)
            with self.refused(other,fixed="OV_BINDING_REFUSED"):
                intake_module.overflow_create_card(other,
                    overflow_claim={"claim_id":c[0]},overlay_state="none")
            self.assert_state(oid,"CLAIMED")
        with self.refused(self.app,fixed="OV_BINDING_REFUSED"):
            intake_module.overflow_create_card(self.app,
                overflow_claim={"claim_id":c[0]},overlay_state="none")
        with self.refused(self.app,fixed="OV_BINDING_REFUSED"):
            intake_module.overflow_create_card(self.app,
                overflow_claim={"claim_id":str(uuid.uuid4())},overlay_state="none")
        self.assertEqual(self.row(oid),original);self.assertIsNone(self.transfer(oid))

    def test_report_mapping_mismatches_preserve_input_and_envelope(self):
        variants=("ref","provenance","occurred","priority")
        for field in variants:
            with self.subTest(field=field):
                oid=self.queue_fixture(words());original=self.row(oid);counts=self.counts()
                with self.rollback_probe():
                    c=self.claim(oid);info=self.advance(c,2)
                    args=dict(overflow_claim={"claim_id":c[0]},normalized_reporter_ref=REF,
                        normalized_provenance={**c[3]["provenance"],"time":c[5].isoformat()},
                        occurred_at=None,intake_priority="normal")
                    if field=="ref":args["normalized_reporter_ref"]="other@example.edu"
                    elif field=="provenance":args["normalized_provenance"]["time"]="2026-01-01T00:00:00+00:00"
                    elif field=="occurred":args["occurred_at"]=datetime(2026,1,1,tzinfo=timezone.utc)
                    else:args["intake_priority"]="lep_low_confidence"
                    before=self.assert_state(oid,"ENVELOPE_READY")
                    with self.refused(self.app,fixed="OV_BINDING_REFUSED"):
                        intake_module.overflow_record_report(self.app,**args)
                    self.assertEqual(self.transfer(oid),before)
                self.assertEqual(self.row(oid),original);self.assertEqual(self.counts(),counts)
                self.owner.execute("DELETE FROM spine.intake_overflow WHERE tenant_id=%s "
                                   "AND overflow_id=%s",(self.tenant,oid))

    def test_receipt_salt_dek_and_source_mismatches_refuse(self):
        for field in ("hex","dek_ref","channel","actor","provenance"):
            with self.subTest(field=field):
                oid=self.queue_fixture(words());original=self.row(oid)
                with self.rollback_probe():
                    c=self.claim(oid);info=self.advance(c,3)
                    bad=json.loads(json.dumps(info["receipt_payload"]))
                    if field=="hex":bad["content_commitment"]["hex"]="0"*64
                    elif field=="dek_ref":bad["content_commitment"]["dek_ref"]=str(uuid.uuid4())
                    elif field=="channel":bad["channel"]="campus_email"
                    elif field=="actor":bad["_actor"]["ref"]="other@example.edu"
                    else:bad["provenance"]["chain"]="forwarded"
                    before=self.assert_state(oid,"REPORT_READY")
                    with self.refused(self.app,fixed="OV_BINDING_REFUSED"):
                        intake_module.overflow_record_received(self.app,
                            overflow_claim={"claim_id":c[0]},receipt_payload=bad)
                    self.assertEqual(self.transfer(oid),before)
                self.assertEqual(self.row(oid),original)
                self.owner.execute("DELETE FROM spine.intake_overflow WHERE tenant_id=%s "
                                   "AND overflow_id=%s",(self.tenant,oid))

    def test_bound_envelope_scope_mismatch_and_queued_repeat(self):
        oid=self.queue_fixture(words())
        with self.rollback_probe():
            c=self.claim(oid);opaque={"claim_id":c[0]}
            card=self.advance(c,1)["card"]
            good=dict(tenant_id=self.tenant,person_ref=REF,data_class="report_content",
                      card_id=card,overflow_claim=opaque)
            for field,value in (("person_ref","other@example.edu"),
                                ("data_class","ai_prose"),("card_id",str(uuid.uuid4()))):
                with self.subTest(field=field):
                    with self.refused(self.app,fixed="OV_BINDING_REFUSED"):
                        ensure_envelope(self.app,**{**good,field:value})
                    self.assert_state(oid,"CARD_READY")
            dek,salt=ensure_envelope(self.app,**good)
            self.assertIs(type(dek),str);self.assertIs(type(salt),bytes)
            self.assertEqual(len(salt),32);self.assert_state(oid,"ENVELOPE_READY")
            with self.refused(self.app,fixed="OV_STATE_INVALID"):
                ensure_envelope(self.app,**good)
            self.assert_state(oid,"ENVELOPE_READY")

    def test_owned_outputs_deny_origin_reassignment_and_runtime_transfer_forge(self):
        oid,c,t,report=self.committed_report();counts=self.counts()
        for table,key,artifact in zip(("cards","dek_registry","reports","event_staging"),
                ("card_id","dek_id","report_id","staging_id"),t[7:11]):
            for column,value in (("overflow_claim_id",uuid.uuid4()),
                                 ("overflow_binding_version",1)):
                with self.subTest(table=table,column=column):
                    with self.refused(self.app,privilege=True):
                        self.app.execute("UPDATE spine."+table+" SET "+column+
                            "=%s WHERE tenant_id=%s AND "+key+"=%s",
                            (value,self.tenant,artifact))
        with self.refused(self.app,privilege=True):
            self.app.execute("UPDATE spine.overflow_transfers SET state='CLAIMED' "
                "WHERE tenant_id=%s AND overflow_id=%s",(self.tenant,oid))
        with self.refused(self.app,privilege=True):
            self.app.execute("DELETE FROM spine.overflow_transfers WHERE "
                "tenant_id=%s AND overflow_id=%s",(self.tenant,oid))
        self.assertEqual(self.transfer(oid),t);self.assertEqual(self.counts(),counts)
        self.assert_outcome(self.outcome(oid),t)

    def test_claimed_envelope_birth_and_mutations_are_not_runtime_authority(self):
        oid,c,t,report=self.committed_report()
        before=self.app.execute("SELECT person_ref,data_class,card_id,wrapped_dek,"
            "salt_commitment,hold_scoped_rewrap,created_at,shredded_at "
            "FROM spine.dek_registry WHERE tenant_id=%s AND dek_id=%s",
            (self.tenant,t[8])).fetchone()
        # Actual ordinary birth attempt for this protected card; a different
        # data class avoids an unrelated existing uniqueness-conflict pass.
        with self.refused(self.app,guard_or_privilege=True):
            self.app.execute("INSERT INTO spine.dek_registry "
                "(tenant_id,person_ref,data_class,card_id,wrapped_dek,salt_commitment,hold_scoped_rewrap) "
                "VALUES(%s,%s,'ai_prose',%s,%s,%s,false)",
                (self.tenant,REF,t[7],b"x"*32,hashlib.sha256(b"x"*32).digest()))
        self.assertEqual(self.app.execute("SELECT count(*) FROM spine.dek_registry WHERE "
            "tenant_id=%s AND card_id=%s",(self.tenant,t[7])).fetchone()[0],1)
        columns=(("person_ref","other@example.edu"),("data_class","ai_prose"),
            ("card_id",uuid.uuid4()),("wrapped_dek",b"x"*32),
            ("salt_commitment",b"x"*32),("hold_scoped_rewrap",True),
            ("created_at",datetime(2026,1,1,tzinfo=timezone.utc)),
            ("shredded_at",datetime(2026,1,1,tzinfo=timezone.utc)))
        for column,value in columns:
            with self.subTest(column=column):
                with self.refused(self.app,guard_or_privilege=True):
                    self.app.execute("UPDATE spine.dek_registry SET "+column+
                        "=%s WHERE tenant_id=%s AND dek_id=%s",
                        (value,self.tenant,t[8]))
                self.assertEqual(self.app.execute("SELECT person_ref,data_class,card_id,"
                    "wrapped_dek,salt_commitment,hold_scoped_rewrap,created_at,shredded_at "
                    "FROM spine.dek_registry WHERE tenant_id=%s AND dek_id=%s",
                    (self.tenant,t[8])).fetchone(),before)
        with self.refused(self.app,privilege=True):
            self.app.execute("DELETE FROM spine.dek_registry WHERE tenant_id=%s AND dek_id=%s",
                             (self.tenant,t[8]))
        self.assert_outcome(self.outcome(oid),t)

    def test_fresh_recovery_completed_active_absent_and_foreign_shapes(self):
        oid,c,t,report=self.committed_report()
        self.assert_outcome(self.outcome(oid),t)
        active=self.queue_fixture(words())
        self.assertEqual(self.outcome(active),{"status":"ACTIVE","outcome":None})
        absent=uuid.uuid4()
        self.assertEqual(self.outcome(absent),{"status":"NOT_FOUND","outcome":None})
        foreign=str(uuid.uuid4())
        self.owner.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) "
            "VALUES(%s,%s,'Foreign fictional campus',true)",(foreign,"ov1b-"+foreign))
        foreign_oid=uuid.uuid4()
        self.owner.execute("INSERT INTO spine.intake_overflow "
            "(overflow_id,tenant_id,payload,priority,binding_version) "
            "VALUES(%s,%s,%s,'normal',2)",(foreign_oid,foreign,json.dumps(words())))
        self.assertEqual(self.outcome(foreign_oid),self.outcome(absent))
        self.assertEqual(self.row(active)[0],words())
        self.assertEqual(self.transfer(oid),t)

    def test_ack_lost_after_actual_commit_recovers_once_without_replay(self):
        oid=self.queue_fixture(words());conn=self.app_connection()
        # Actual outer transaction exit commits before the simulated caller
        # acknowledgement loss. No fake committed result or product substitute.
        try:
            with conn.transaction():
                c=self.claim(oid,conn=conn)
                report=intake_report(conn,tenant_id=self.tenant,source_channel=c[7],
                    reporter_ref=REF,verification_tier="unverified",content_text=TEXT,
                    provenance=c[3]["provenance"],intake_priority=c[4],
                    occurred_at=None,arrived_at=c[5],overflow_claim={"claim_id":c[0]})
                damper.finish_overflow_report(conn,overflow_claim={"claim_id":c[0]})
            raise psycopg.OperationalError("fictional acknowledgement lost after actual commit")
        except psycopg.OperationalError:
            conn.close()
        t=self.transfer(oid);self.assertEqual(t[4],"FINISHED_REPORT")
        before=self.counts()
        self.assert_outcome(self.outcome(oid,closed_attempt=conn),t)
        self.assertEqual(self.counts(),before)
        with self.app.transaction():
            retry=damper.reclaim_overflow_for_dead_letter(self.app,tenant_id=self.tenant,
                overflow_id=str(oid),expected_payload=c[3],expected_priority=c[4],
                expected_enqueued_at=c[5],expected_not_before=c[6])
            self.assertEqual(set(retry),{"status","claim","outcome"})
            self.assertEqual(retry["status"],"ALREADY_FINISHED")
            self.assertIsNone(retry["claim"])
            self.assertEqual(retry["outcome"],self.outcome(oid)["outcome"])
        self.assertEqual(self.counts(),before)

    def test_competing_lock_reclaim_busy_and_null_claim_skips(self):
        first=self.queue_fixture(words(channel=None),
            enqueued_at=datetime.now(timezone.utc)-timedelta(seconds=1),
            not_before=datetime.now(timezone.utc)+timedelta(days=1))
        later=self.queue_fixture(words(channel=None),priority="tripwire_lexicon")
        old=self.row(first)
        second=self.app_connection();self.addCleanup(second.close)
        with self.rollback_probe():
            c=self.claim(first,unchanneled=True)
            with self.rollback_probe(second):
                result=damper.reclaim_overflow_for_dead_letter(second,
                    tenant_id=self.tenant,overflow_id=str(first),expected_payload=old[0],
                    expected_priority=old[1],expected_enqueued_at=old[2],expected_not_before=old[3])
                self.assertEqual(result,{"status":"BUSY","claim":None,"outcome":None})
                other=self.claim(later,conn=second,unchanneled=True)
                self.assertNotEqual(other[0],c[0])
        self.assertEqual(self.row(first),old)
        self.assertIsNone(self.transfer(first));self.assertIsNone(self.transfer(later))

    def test_bound_slice_shred_preserves_transfer_and_received_identity(self):
        oid,c,t,report=self.committed_report()
        received=self.app.execute("SELECT staging_id,literal,payload,overflow_claim_id,"
            "overflow_binding_version FROM spine.event_staging WHERE tenant_id=%s "
            "AND staging_id=%s",(self.tenant,t[10])).fetchone()
        self.assertEqual(received[1],"report.received")
        with self.app.transaction():
            operation=self.app.execute("SELECT now()").fetchone()[0]
            self.assertIsNone(shred_envelope(self.app,tenant_id=self.tenant,dek_id=str(t[8])))
        self.assertEqual(self.app.execute("SELECT content_text FROM spine.reports WHERE "
            "tenant_id=%s AND report_id=%s",(self.tenant,t[9])).fetchone(),("",))
        self.assertEqual(self.app.execute("SELECT wrapped_dek,shredded_at FROM spine.dek_registry "
            "WHERE tenant_id=%s AND dek_id=%s",(self.tenant,t[8])).fetchone(),(b"",operation))
        self.assertEqual(self.transfer(oid),t)
        self.assertEqual(self.app.execute("SELECT staging_id,literal,payload,overflow_claim_id,"
            "overflow_binding_version FROM spine.event_staging WHERE tenant_id=%s "
            "AND staging_id=%s",(self.tenant,t[10])).fetchone(),received)
        self.assert_outcome(self.outcome(oid),t)

    def test_runtime_cannot_select_private_owner_or_replica_escape(self):
        oid=self.queue_fixture(words());before=self.row(oid)
        with self.refused(self.app,privilege=True):
            self.app.execute("SET session_replication_role=replica")
        with self.refused(self.app,privilege=True):
            self.app.execute("SET ROLE postgres")
        self.assert_runtime_principal(self.app)
        self.assertEqual(self.row(oid),before)
        for table in ("overflow_transfers","intake_overflow"):
            self.assertEqual(self.app.execute("SELECT has_table_privilege(current_user,%s,'DELETE'),"
                "has_table_privilege(current_user,%s,'TRUNCATE')",
                ("spine."+table,"spine."+table)).fetchone(),(False,False))
        # Installed private-owner membership/default grants require exact actual
        # candidate source qualification; SET ROLE postgres is not their proof.


    def test_matching_dead_letter_codes_wrong_code_and_both_arm_switches(self):
        vectors=(("empty_content",{**words(),"content_text":""},"OV_INPUT_CONTENT",
                  "undrainable intake_overflow row: ValueError",False),
                 ("missing_provenance_source",{**words(),"provenance":{"chain":"direct"}},
                  "OV_INPUT_PROVENANCE_SOURCE","undrainable intake_overflow row: ValueError",False),
                 ("unchanneled",words(channel=None),"OV_UNCHANNELED",NULL_CHANNEL_REASON,True))
        for label,payload,code,reason,unchanneled in vectors:
            with self.subTest(vector=label):
                oid=self.queue_fixture(payload);original=self.row(oid)
                with self.app.transaction():
                    c=self.claim(oid,unchanneled=unchanneled)
                    for wrong in (None,"unregistered-code","OV_INPUT_PROVENANCE_CHAIN"):
                        with self.subTest(wrong_code_null=wrong is None):
                            with self.refused(self.app,fixed="OV_BINDING_REFUSED"):
                                damper.finish_overflow_dead_letter(self.app,
                                    overflow_claim={"claim_id":c[0]},reason_code=wrong)
                            self.assert_state(oid,"CLAIMED")
                            self.assertEqual(self.row(oid),original)
                    result=damper.finish_overflow_dead_letter(self.app,
                        overflow_claim={"claim_id":c[0]},reason_code=code)
                    qid=self.artifact(result,state="FINISHED_DEAD_LETTER",c=c)
                    t=self.assert_state(oid,"FINISHED_DEAD_LETTER")
                    self.assertEqual(str(t[11]),qid)
                self.assert_finished(oid,report_id=None)
                q=self.dead_letter(oid)
                self.assertEqual(q[1],{"source":"spine.intake_overflow",
                                       "overflow_id":str(oid),"payload":payload})
                self.assertEqual(q[2],reason)
                self.assert_outcome(self.outcome(oid),t,kind="DEAD_LETTER")
                for switch in (lambda:intake_module.overflow_create_card(self.app,
                                  overflow_claim={"claim_id":c[0]},overlay_state="none"),
                               lambda:damper.finish_overflow_report(self.app,
                                  overflow_claim={"claim_id":c[0]}),
                               lambda:damper.finish_overflow_dead_letter(self.app,
                                  overflow_claim={"claim_id":c[0]},reason_code=code)):
                    with self.refused(self.app,fixed="OV_STATE_INVALID"):switch()
                    self.assertEqual(self.dead_letter(oid),q)
                    self.assertEqual(self.transfer(oid),t)
        valid=self.queue_fixture(words());before=self.row(valid)
        with self.rollback_probe():
            c=self.claim(valid)
            with self.refused(self.app,fixed="OV_BINDING_REFUSED"):
                damper.finish_overflow_dead_letter(self.app,
                    overflow_claim={"claim_id":c[0]},reason_code="OV_INPUT_CONTENT")
            self.assert_state(valid,"CLAIMED")
        self.assertEqual(self.row(valid),before)

    def test_report_arm_cannot_switch_to_dead_letter_at_any_pending_state(self):
        for step in range(1,5):
            with self.subTest(step=step):
                oid=self.queue_fixture(words())
                with self.rollback_probe():
                    c=self.claim(oid);self.advance(c,step)
                    prior=self.transfer(oid)
                    with self.refused(self.app,fixed="OV_STATE_INVALID"):
                        damper.finish_overflow_dead_letter(self.app,
                            overflow_claim={"claim_id":c[0]},reason_code="OV_INPUT_CONTENT")
                    self.assertEqual(self.transfer(oid),prior)
                self.owner.execute("DELETE FROM spine.intake_overflow WHERE tenant_id=%s "
                                   "AND overflow_id=%s",(self.tenant,oid))

    def test_json_null_is_real_unchanneled_input_not_no_eligible(self):
        # Actual generated source_channel is SQL NULL. This real flow is
        # OV_UNCHANNELED; it is NOT the valid-channel PAYLOAD_OBJECT positive.
        oid=self.queue_fixture(None)
        with self.app.transaction():
            c=self.claim(oid,unchanneled=True)
            self.assertIsNone(c[3]);self.assertIsNone(c[7])
            done=damper.finish_overflow_dead_letter(self.app,
                overflow_claim={"claim_id":c[0]},reason_code="OV_UNCHANNELED")
            self.artifact(done,state="FINISHED_DEAD_LETTER",c=c)
            t=self.assert_state(oid,"FINISHED_DEAD_LETTER")
        q=self.dead_letter(oid)
        self.assertEqual(q[1],{"source":"spine.intake_overflow",
                              "overflow_id":str(oid),"payload":None})
        self.assertEqual(q[2],NULL_CHANNEL_REASON)
        self.assert_outcome(self.outcome(oid),t,kind="DEAD_LETTER")

    def test_real_producer_interruptions_rollback_all_actual_created_rows(self):
        seams=((intake_module,"overflow_create_card"),
               (envelope_module,"overflow_create_envelope"),
               (intake_module,"overflow_record_report"),
               (intake_module,"overflow_record_received"),
               (damper,"finish_overflow_report"))
        for module,name in seams:
            with self.subTest(seam=name):
                oid=self.queue_fixture(words());original=self.row(oid);counts=self.counts()
                real=getattr(module,name);reached=[]
                def fail_after(*args,**kwargs):
                    result=real(*args,**kwargs)
                    reached.append(result["status"])
                    raise psycopg.OperationalError("fictional interruption after actual guarded write")
                with mock.patch.object(module,name,side_effect=fail_after):
                    with self.assertRaises(psycopg.OperationalError):
                        damper.drain_overflow(self.app,tenant_id=self.tenant,
                                             source_channel=SOURCE,limit=1)
                self.assertEqual(len(reached),1)
                self.assertEqual(self.row(oid),original)
                self.assertIsNone(self.transfer(oid));self.assertEqual(self.counts(),counts)
                # Success goes through the restored REAL producer and all guards.
                result=damper.drain_overflow(self.app,tenant_id=self.tenant,
                                             source_channel=SOURCE,limit=1)
                self.assertEqual(len(result),1)
                self.assert_state(oid,"FINISHED_REPORT")

    def test_rollback_before_each_boundary_reports_active_without_claim_replay(self):
        for step in range(6):
            with self.subTest(boundary=step):
                oid=self.queue_fixture(words());before=self.row(oid);counts=self.counts()
                with self.rollback_probe():
                    c=self.claim(oid)
                    if step:self.advance(c,step)
                self.assertIsNone(self.transfer(oid));self.assertEqual(self.row(oid),before)
                self.assertEqual(self.counts(),counts)
                self.assertEqual(self.outcome(oid),{"status":"ACTIVE","outcome":None})
                with self.app.transaction():
                    fresh=self.claim(oid)
                    self.assertNotEqual(fresh[0],c[0])
                    intake_report(self.app,tenant_id=self.tenant,source_channel=SOURCE,
                        reporter_ref=REF,verification_tier="unverified",content_text=TEXT,
                        provenance=fresh[3]["provenance"],occurred_at=None,
                        intake_priority="normal",arrived_at=fresh[5],
                        overflow_claim={"claim_id":fresh[0]})
                    damper.finish_overflow_report(self.app,overflow_claim={"claim_id":fresh[0]})
                t=self.assert_state(oid,"FINISHED_REPORT")
                self.assert_outcome(self.outcome(oid),t)

    def test_deterministic_two_workers_have_one_report_outcome(self):
        # No fair scheduling or sleep-based race assertion: A owns the real row
        # lock; B observes NO_ELIGIBLE; after A commit B rechecks genuine finish.
        oid=self.queue_fixture(words());before=self.row(oid)
        second=self.app_connection();self.addCleanup(second.close)
        with self.app.transaction():
            c=self.claim(oid)
            with self.rollback_probe(second):
                skipped=damper.claim_overflow(second,tenant_id=self.tenant,source_channel=SOURCE)
                self.assertEqual(skipped,{"status":"NO_ELIGIBLE","claim":None,"outcome":None})
            self.advance(c,5)
        t=self.assert_state(oid,"FINISHED_REPORT")
        counts=self.counts()
        with second.transaction():
            retry=damper.reclaim_overflow_for_dead_letter(second,
                tenant_id=self.tenant,overflow_id=str(oid),expected_payload=before[0],
                expected_priority=before[1],expected_enqueued_at=before[2],
                expected_not_before=before[3])
            self.assertEqual(retry["status"],"ALREADY_FINISHED")
            self.assertIsNone(retry["claim"])
            self.assertEqual(retry["outcome"],self.outcome(oid)["outcome"])
        self.assertEqual(self.counts(),counts)
        self.assert_outcome(self.outcome(oid),t)

    def test_invalid_human_reentry_refuses_without_reopening_finish(self):
        # Helper-level named-human/CAS witness only. The held app/operator-session
        # fixture must be qualified separately; these strings prove no session.
        payload={**words(),"provenance":{"chain":"direct"}}
        oid=self.queue_fixture(payload)
        self.assertEqual(damper.drain_overflow(self.app,tenant_id=self.tenant,
            source_channel=SOURCE,limit=1),[])
        q=self.dead_letter(oid);old_transfer=self.transfer(oid);old_queue=self.row(oid)
        # Original invalid report cannot be lawfully readmitted unchanged. A
        # named refusal preserves the whole quarantine and original completion.
        with self.assertRaises(ValueError):
            damper.readmit_quarantined(self.app,tenant_id=self.tenant,
                quarantine_id=str(q[0]),by="operator@example.edu",reason="Fictional manual review")
        self.assertEqual(self.dead_letter(oid),q)
        self.assertEqual(self.transfer(oid),old_transfer);self.assertEqual(self.row(oid),old_queue)
        # A real valid input first became a DL through its actual NULL channel.
        # Reentry must NOT silently invent a channel to make this case succeed.
        null_oid=self.queue_fixture(words(channel=None))
        self.assertEqual(damper.sweep_unchanneled(self.app,tenant_id=self.tenant,limit=1),1)
        null_q=self.dead_letter(null_oid)
        with self.assertRaises(ValueError):
            damper.readmit_quarantined(self.app,tenant_id=self.tenant,
                quarantine_id=str(null_q[0]),by="operator@example.edu",reason="Fictional manual review")
        self.assertEqual(self.dead_letter(null_oid),null_q)
        # Positive corrected-policy/actual-report reentry and authenticated HTTP
        # surface remain declared QR1/QG composition dependencies in CASE-MAP.
        # No mutated bound raw row or fabricated successful operator is used here.

    def test_finished_backlog_uses_lawful_transfers_not_owner_birth(self):
        completed=[]
        for i in range(CAP):
            oid,c,t,report=self.committed_report(words(text="Fictional finished report %d."%i))
            completed.append((oid,t))
        self.wait_full_headroom()
        self.assertEqual(damper.headroom(self.app,tenant_id=self.tenant,
                                        source_channel=SOURCE),CAP)
        tick=worker.drain_tick(self.app,tenant_id=self.tenant)
        self.assertEqual((tick["drained"],tick["swept"]),(0,0))
        arrival=self.submit("A new fictional arrival after the real window.")
        self.assertEqual(arrival["disposition"],"admitted")
        for oid,t in completed:
            self.assertEqual(self.transfer(oid),t)
            self.assert_outcome(self.outcome(oid),t)

    def test_runtime_finished_removal_refuses_and_outcome_stays_immutable(self):
        # R172 maintenance's exact grant/age/caller is an OV3 integration input.
        # Never impersonate it with the fixture owner as a lawful positive.
        oid,c,t,report=self.committed_report();before=self.counts()
        with self.refused(self.app,privilege=True):
            self.app.execute("DELETE FROM spine.intake_overflow WHERE tenant_id=%s "
                             "AND overflow_id=%s",(self.tenant,oid))
        self.assertEqual(self.counts(),before);self.assertEqual(self.transfer(oid),t)
        self.assert_outcome(self.outcome(oid),t)


    @contextmanager
    def privileged_fault(self,table):
        """Isolated negative-fixture intervention, never runtime/owner authority.

        Temporarily suspend this selected relation's actual user triggers in the
        exclusively owned fictional DB. Retain/restore every original enable
        mode exactly. No other worker is running. This is only a negative fault
        constructor for a mutation the runtime must be unable to perform.
        """
        modes=self.owner.execute("SELECT tgname,tgenabled FROM pg_trigger WHERE "
            "tgrelid=%s::regclass AND NOT tgisinternal ORDER BY tgname",
            ("spine."+table,)).fetchall()
        try:
            for name,mode in modes:
                self.owner.execute(sql.SQL("ALTER TABLE {} DISABLE TRIGGER {}").format(
                    sql.Identifier("spine",table),sql.Identifier(name)))
            yield
        finally:
            for name,mode in modes:
                operation={"O":"ENABLE TRIGGER","A":"ENABLE ALWAYS TRIGGER",
                           "R":"ENABLE REPLICA TRIGGER","D":"DISABLE TRIGGER"}[mode]
                self.owner.execute(sql.SQL("ALTER TABLE {} "+operation+" {}").format(
                    sql.Identifier("spine",table),sql.Identifier(name)))
            self.assertEqual(self.owner.execute("SELECT tgname,tgenabled FROM pg_trigger "
                "WHERE tgrelid=%s::regclass AND NOT tgisinternal ORDER BY tgname",
                ("spine."+table,)).fetchall(),modes)

    def test_post_rollback_reclaim_rechecks_all_inputs_without_echo(self):
        changes=("payload","priority","enqueued_at","not_before_null_to_value",
                 "not_before_value_to_null","not_before_value_to_other")
        for field in changes:
            with self.subTest(changed=field):
                initial_deferral=(datetime.now(timezone.utc)-timedelta(days=1)
                    if field in ("not_before_value_to_null","not_before_value_to_other") else None)
                oid=self.queue_fixture(words(),not_before=initial_deferral)
                old=self.row(oid)
                with self.rollback_probe():c=self.claim(oid)
                self.assertIsNone(self.transfer(oid))
                # A qualified fixture owner injects the exact otherwise-illegal
                # interleaving AFTER real rollback, not an ordinary writer grant.
                if field=="payload":column,value="payload",json.dumps(words(text="New fictional words."))
                elif field=="priority":column,value="priority","lep_low_confidence"
                elif field=="enqueued_at":column,value="enqueued_at",old[2]-timedelta(seconds=1)
                elif field=="not_before_value_to_null":column,value="not_before",None
                else:column,value="not_before",old[2]-timedelta(days=2)
                with self.privileged_fault("intake_overflow"):
                    self.owner.execute("UPDATE spine.intake_overflow SET "+column+
                        "=%s WHERE tenant_id=%s AND overflow_id=%s",(value,self.tenant,oid))
                changed=self.row(oid);counts=self.counts()
                with self.app.transaction():
                    result=damper.reclaim_overflow_for_dead_letter(self.app,
                        tenant_id=self.tenant,overflow_id=str(oid),expected_payload=old[0],
                        expected_priority=old[1],expected_enqueued_at=old[2],expected_not_before=old[3])
                    self.assertEqual(result,{"status":"INPUT_CHANGED","claim":None,"outcome":None})
                self.assertEqual(self.row(oid),changed)
                self.assertEqual(self.counts(),counts);self.assertIsNone(self.transfer(oid))
                with self.rollback_probe():
                    current=damper.reclaim_overflow_for_dead_letter(self.app,
                        tenant_id=self.tenant,overflow_id=str(oid),expected_payload=changed[0],
                        expected_priority=changed[1],expected_enqueued_at=changed[2],expected_not_before=changed[3])
                    self.assertEqual(current["status"],"CLAIMED")
                    self.assertNotEqual(current["claim"][0],c[0])
                self.owner.execute("DELETE FROM spine.intake_overflow WHERE tenant_id=%s "
                                   "AND overflow_id=%s",(self.tenant,oid))

    def test_unobservable_corruption_and_legacy_never_authorize_replay(self):
        oid,c,t,report=self.committed_report();counts=self.counts()
        with self.privileged_fault("intake_overflow"):
            self.owner.execute("UPDATE spine.intake_overflow SET completed_claim_id=NULL "
                "WHERE tenant_id=%s AND overflow_id=%s",(self.tenant,oid))
        self.assertEqual(self.outcome(oid),{"status":"UNOBSERVABLE","outcome":None})
        self.assertEqual(self.counts(),counts)
        with self.privileged_fault("intake_overflow"):
            self.owner.execute("UPDATE spine.intake_overflow SET completed_claim_id=%s "
                "WHERE tenant_id=%s AND overflow_id=%s",(c[0],self.tenant,oid))
        self.assert_outcome(self.outcome(oid),t)
        legacy=self.queue_fixture(words());original=self.row(legacy)
        # Only a negative historical-ambiguity fixture: never a lawful finish,
        # backlog positive, migration backfill or authenticated old origin.
        with self.privileged_fault("intake_overflow"):
            self.owner.execute("UPDATE spine.intake_overflow SET payload='{}'::jsonb,"
                "drained_at=now(),report_id=%s,binding_version=NULL,completed_claim_id=NULL "
                "WHERE tenant_id=%s AND overflow_id=%s",
                (report["report_id"],self.tenant,legacy))
        legacy_snapshot=self.row(legacy)
        self.assertEqual(self.outcome(legacy),{"status":"LEGACY_UNVERIFIED","outcome":None})
        with self.app.transaction():
            result=damper.reclaim_overflow_for_dead_letter(self.app,
                tenant_id=self.tenant,overflow_id=str(legacy),expected_payload=original[0],
                expected_priority=original[1],expected_enqueued_at=original[2],expected_not_before=original[3])
            self.assertEqual(result,{"status":"LEGACY_UNVERIFIED","claim":None,"outcome":None})
        self.assertEqual(self.row(legacy),legacy_snapshot);self.assertIsNone(self.transfer(legacy))

    def test_lookup_permission_failure_is_not_not_found_or_active(self):
        oid,c,t,report=self.committed_report()
        # Effective PUBLIC execute must already be absent; otherwise the prior
        # privilege requirement itself fails rather than a false refusal pass.
        signature="spine.overflow_outcome(uuid,uuid)"
        self.assertFalse(self.owner.execute(
            "SELECT EXISTS(SELECT 1 FROM pg_proc p, LATERAL "
            "aclexplode(COALESCE(p.proacl,acldefault('f',p.proowner))) a "
            "WHERE p.oid=%s::regprocedure AND a.grantee=0 "
            "AND a.privilege_type='EXECUTE')",(signature,)).fetchone()[0])
        self.owner.execute("REVOKE EXECUTE ON FUNCTION spine.overflow_outcome(uuid,uuid) FROM spine_app")
        owned=[]
        def factory():
            conn=worker._connect(self.runtime_dsn,self.tenant)
            try:
                self.assert_runtime_principal(conn)
            except BaseException:
                conn.close();raise
            owned.append(conn);return conn
        try:
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                damper.overflow_outcome(factory,tenant_id=self.tenant,overflow_id=str(oid))
            self.assertEqual(len(owned),1);self.assertTrue(owned[0].closed)
        finally:
            self.owner.execute("GRANT EXECUTE ON FUNCTION spine.overflow_outcome(uuid,uuid) TO spine_app")
        self.assert_outcome(self.outcome(oid),t)

    # C27 is not executable in r2: ordinary protected-card sibling birth
    # correctly refuses under C09. Both unknown-class and zero-prose adverse
    # shred obligations remain explicitly unbound in CASE-MAP/MANIFEST, with
    # predecessor range and the exact missing narrow constructor. No bypass,
    # skip, passing setup or U4 closure is asserted.

    def test_real_driver_sql_null_claimed_refuses_without_echo(self):
        # Real psycopg cursor/metadata/SQL-NULL, not the tuple-only codec fixture.
        # This does not manufacture a genuine source claim or authorize a DL.
        claimed=uuid.uuid4();overflow=uuid.uuid4()
        with self.app.cursor() as cur:
            statement=("SELECT 'CLAIMED'::text AS status,%s::uuid AS claim_id,"
                "%s::uuid AS tenant_id,%s::uuid AS overflow_id,NULL::jsonb AS payload,"
                "'normal'::text AS priority,now()::timestamptz AS enqueued_at,"
                "NULL::timestamptz AS not_before,NULL::text AS source_channel,"
                "NULL::uuid AS outcome_tenant_id,NULL::uuid AS outcome_overflow_id,"
                "NULL::uuid AS outcome_claim_id,NULL::smallint AS outcome_binding_version,"
                "NULL::text AS outcome_kind,NULL::uuid AS outcome_card_id,"
                "NULL::uuid AS outcome_dek_id,NULL::uuid AS outcome_report_id,"
                "NULL::uuid AS outcome_received_staging_id,NULL::uuid AS outcome_quarantine_id")
            cur.execute(statement,(claimed,self.tenant,overflow))
            assert_transport_invalid(self,
                lambda: envelope_module._overflow_sql_result(cur,family="A"),
                forbidden=(str(claimed),str(overflow),self.tenant,statement))
        self.assertEqual(self.counts(),(0,0,0,0,0,0))

    def test_real_wrapper_preserves_nested_null_and_exact_fraction(self):
        # Raw JSON fixture text preserves the exact numeric token. No rounded
        # float/default json.dumps or alternate production JSON loader is used.
        raw=json.dumps(words())[:-1]+',"nested":{"missing":null,"number":0.12345678901234567890123456789}}'
        oid=self.owner.execute("INSERT INTO spine.intake_overflow "
            "(tenant_id,payload,priority,binding_version) VALUES(%s,%s::jsonb,'normal',2) "
            "RETURNING overflow_id",(self.tenant,raw)).fetchone()[0]
        with self.rollback_probe():
            result=damper.claim_overflow(self.app,tenant_id=self.tenant,source_channel=SOURCE)
            self.assertEqual(result["status"],"CLAIMED")
            c=result["claim"];self.assertEqual(c[2],str(oid))
            self.assertEqual(c[3]["nested"]["missing"],None)
            self.assertIs(type(c[3]["nested"]["number"]),Decimal)
            self.assertEqual(c[3]["nested"]["number"],Decimal("0.12345678901234567890123456789"))
            # Round-trip through the actual reacquisition wrapper after rollback
            # is checked below, not accepted through a permissive fixture codec.
        with self.rollback_probe():
            current=damper.reclaim_overflow_for_dead_letter(self.app,tenant_id=self.tenant,
                overflow_id=str(oid),expected_payload=c[3],expected_priority=c[4],
                expected_enqueued_at=c[5],expected_not_before=c[6])
            self.assertEqual(current["status"],"CLAIMED")
            self.assertEqual(current["claim"][3],c[3]);self.assertNotEqual(current["claim"][0],c[0])

    def test_actual_page_stage_failure_rolls_back_page_and_marker(self):
        oid=self.queue_fixture(words(channel=None))
        self.assertEqual(damper.sweep_unchanneled(self.app,tenant_id=self.tenant,limit=1),1)
        q=self.dead_letter(oid);counts=self.counts();t=self.transfer(oid)
        with self.app.cursor() as cur:ack=paging._ack_minutes(cur)
        args=dict(tenant_id=self.tenant,subject_kind="fold_quarantine",subject_id=str(q[0]),
            card_id=None,contact_ref="desk@example.edu",channel="email",ack_minutes=ack,
            extra={},mark_quarantine=True)
        name="ov1b_fail_page_stage_"+uuid.uuid4().hex
        self.owner.execute(sql.SQL("CREATE FUNCTION pg_temp.{}() RETURNS trigger LANGUAGE plpgsql "
            "AS $$ BEGIN IF NEW.literal='page.sent' THEN RAISE EXCEPTION "
            "'FIXTURE_PAGE_STAGE_FAILURE' USING ERRCODE='23514'; END IF; RETURN NEW; END $$").format(
            sql.Identifier(name)))
        self.owner.execute(sql.SQL("CREATE TRIGGER {} BEFORE INSERT ON spine.event_staging "
            "FOR EACH ROW EXECUTE FUNCTION pg_temp.{}()").format(sql.Identifier(name),sql.Identifier(name)))
        try:
            with self.assertRaises(psycopg.errors.CheckViolation) as caught:paging._page(self.app,**args)
            self.assertIn("FIXTURE_PAGE_STAGE_FAILURE",str(caught.exception))
            self.assertEqual(self.app.execute("SELECT count(*) FROM spine.pages WHERE tenant_id=%s "
                "AND subject_kind='fold_quarantine' AND subject_id=%s",(self.tenant,str(q[0]))).fetchone()[0],0)
            self.assertEqual(self.dead_letter(oid),q);self.assertEqual(self.transfer(oid),t)
            self.assertEqual(self.counts(),counts)
        finally:
            self.owner.execute(sql.SQL("DROP TRIGGER {} ON spine.event_staging").format(sql.Identifier(name)))
        self.assertEqual(paging._page(self.app,**args),1)
        self.assertEqual(paging._page(self.app,**args),0)
        self.assert_outcome(self.outcome(oid),t,kind="DEAD_LETTER")

    def test_effective_function_owners_public_grants_and_origin_rights(self):
        signatures=("spine.claim_overflow(uuid,text)","spine.claim_unchanneled_overflow(uuid)",
            "spine.reclaim_overflow_for_dead_letter(uuid,uuid,jsonb,text,timestamptz,timestamptz)",
            "spine.overflow_create_card(uuid,text)","spine.overflow_create_envelope(uuid)",
            "spine.overflow_record_report(uuid,text,jsonb,timestamptz,text)",
            "spine.overflow_record_received(uuid,jsonb)","spine.finish_overflow_report(uuid)",
            "spine.finish_overflow_dead_letter(uuid,text)","spine.overflow_outcome(uuid,uuid)",
            "spine.shred_bound_slice(uuid,uuid)")
        for signature in signatures:
            with self.subTest(entry=signature):
                row=self.app.execute("SELECT p.prosecdef,r.rolsuper,r.rolbypassrls,"
                    "pg_has_role(current_user,p.proowner,'MEMBER'),r.rolname,"
                    "EXISTS(SELECT 1 FROM aclexplode(COALESCE(p.proacl,acldefault('f',p.proowner))) a "
                    "WHERE a.grantee=0 AND a.privilege_type='EXECUTE') "
                    "FROM pg_proc p JOIN pg_roles r ON r.oid=p.proowner "
                    "WHERE p.oid=%s::regprocedure",(signature,)).fetchone()
                self.assertIsNotNone(row)
                self.assertEqual(row[:4],(True,False,False,False));self.assertFalse(row[5])
                self.assertFalse(self.app.execute("SELECT pg_has_role(session_user,%s,'MEMBER')",
                    (row[4],)).fetchone()[0])
                with self.refused(self.app,privilege=True):
                    self.app.execute(sql.SQL("SET ROLE {}").format(sql.Identifier(row[4])))
                self.assert_runtime_principal(self.app)
        for privilege in ("INSERT","UPDATE","DELETE","TRUNCATE"):
            self.assertFalse(self.app.execute("SELECT has_table_privilege(current_user,"
                "'spine.overflow_transfers',%s)",(privilege,)).fetchone()[0])
        for table in ("cards","dek_registry","reports","event_staging","staging_quarantine"):
            for column in ("overflow_claim_id","overflow_binding_version"):
                with self.subTest(table=table,column=column):
                    self.assertFalse(self.app.execute("SELECT has_column_privilege(current_user,%s,%s,'UPDATE')",
                        ("spine."+table,column)).fetchone()[0])

    def test_valid_input_cannot_be_destroyed_by_any_dead_letter_code(self):
        codes=("OV_INPUT_PAYLOAD_OBJECT","OV_INPUT_REQUIRED_FIELD","OV_INPUT_SOURCE_CHANNEL_UNHASHABLE",
            "OV_INPUT_SOURCE_CHANNEL","OV_INPUT_VERIFICATION_TIER_UNHASHABLE","OV_INPUT_VERIFICATION_TIER",
            "OV_INPUT_CONTENT","OV_INPUT_PROVENANCE_OBJECT","OV_INPUT_PROVENANCE_SOURCE",
            "OV_INPUT_PROVENANCE_CHAIN","OV_INPUT_OCCURRED_ISO","OV_INPUT_OCCURRED_TYPE","OV_UNCHANNELED")
        oid=self.queue_fixture(words());original=self.row(oid);counts=self.counts()
        with self.rollback_probe():
            c=self.claim(oid);prior=self.transfer(oid)
            for code in codes:
                with self.subTest(code=code):
                    with self.refused(self.app,fixed="OV_BINDING_REFUSED"):
                        damper.finish_overflow_dead_letter(self.app,overflow_claim={"claim_id":c[0]},reason_code=code)
                    self.assertEqual(self.row(oid),original);self.assertEqual(self.transfer(oid),prior)
                    self.assertEqual(self.counts(),counts)
        self.assertEqual(self.row(oid),original);self.assertIsNone(self.transfer(oid))


    def test_skipped_creators_and_runtime_id_replacement_refuse(self):
        for step in range(3):
            with self.subTest(step=step):
                oid=self.queue_fixture(words());original=self.row(oid)
                with self.rollback_probe():
                    c=self.claim(oid);info=self.advance(c,step) if step else {}
                    opaque={"claim_id":c[0]};before=self.transfer(oid)
                    with self.refused(self.app,fixed="OV_STATE_INVALID"):
                        if step==0:envelope_module.overflow_create_envelope(self.app,overflow_claim=opaque)
                        elif step==1:intake_module.overflow_record_report(self.app,overflow_claim=opaque,
                            normalized_reporter_ref=REF,normalized_provenance=c[3]["provenance"],
                            occurred_at=None,intake_priority=c[4])
                        else:intake_module.overflow_record_received(self.app,overflow_claim=opaque,
                            receipt_payload={"_actor":{"type":"human","ref":REF}})
                    self.assertEqual(self.transfer(oid),before)
                    for column in ("card_id","dek_id","report_id","received_staging_id","quarantine_id"):
                        with self.subTest(replacement=column):
                            with self.refused(self.app,privilege=True):
                                self.app.execute("UPDATE spine.overflow_transfers SET "+column+
                                    "=%s WHERE tenant_id=%s AND overflow_id=%s",
                                    (uuid.uuid4(),self.tenant,oid))
                            self.assertEqual(self.transfer(oid),before)
                self.assertEqual(self.row(oid),original)
                self.owner.execute("DELETE FROM spine.intake_overflow WHERE tenant_id=%s "
                                   "AND overflow_id=%s",(self.tenant,oid))

    def test_runtime_cannot_forge_transfer_or_adopt_other_queue_origin(self):
        left=self.committed_report();right=self.committed_report()
        oid,c,t,_=left;other_oid,other_c,other_t,_=right;counts=self.counts()
        with self.refused(self.app,privilege=True):
            self.app.execute("INSERT INTO spine.overflow_transfers "
                "(tenant_id,overflow_id,claim_id,binding_version,state,owner_xid,owner_backend_pid) "
                "VALUES(%s,%s,%s,2,'CLAIMED',pg_current_xact_id(),pg_backend_pid())",
                (self.tenant,uuid.uuid4(),uuid.uuid4()))
        with self.refused(self.app,privilege=True):
            self.app.execute("UPDATE spine.reports SET overflow_claim_id=%s "
                "WHERE tenant_id=%s AND report_id=%s",(other_c[0],self.tenant,t[9]))
        with self.refused(self.app,privilege=True):
            self.app.execute("UPDATE spine.event_staging SET overflow_claim_id=%s "
                "WHERE tenant_id=%s AND staging_id=%s",(other_c[0],self.tenant,t[10]))
        self.assertEqual(self.transfer(oid),t);self.assertEqual(self.transfer(other_oid),other_t)
        self.assertEqual(self.counts(),counts)
        self.assert_outcome(self.outcome(oid),t);self.assert_outcome(self.outcome(other_oid),other_t)



class OverflowTransportWitness(unittest.TestCase):
    """Actual shared adapter, fabricated negative row metadata only.

    These are codec controls, not genuine claims/DB custody or behavioral-red
    baseline evidence. No production protection or alternate decoder is copied.
    """
    @classmethod
    def setUpClass(cls):
        if not callable(getattr(envelope_module,"_overflow_sql_result",None)):
            raise RuntimeError("OV1B_READINESS: shared transport adapter unavailable")
        if not hasattr(envelope_module,"_OV_JSON_NULL"):
            raise RuntimeError("OV1B_READINESS: private top-level JSON-null sentinel unavailable")

    class Cursor:
        def __init__(self,names,oids,rows):
            from types import SimpleNamespace
            self.description=tuple(SimpleNamespace(name=n,type_code=o) for n,o in zip(names,oids))
            self.rows=list(rows)
        def fetchone(self):return self.rows.pop(0) if self.rows else None

    A_NAMES=("status","claim_id","tenant_id","overflow_id","payload","priority",
        "enqueued_at","not_before","source_channel","outcome_tenant_id","outcome_overflow_id",
        "outcome_claim_id","outcome_binding_version","outcome_kind","outcome_card_id",
        "outcome_dek_id","outcome_report_id","outcome_received_staging_id","outcome_quarantine_id")
    A_OIDS=(25,2950,2950,2950,3802,25,1184,1184,25,2950,2950,2950,21,25,
            2950,2950,2950,2950,2950)

    def invalid(self,cursor, family="A", *, forbidden=()):
        # Snapshot the fictional malformed input before the real adapter reads.
        row_markers=tuple(str(v) for row in cursor.rows for v in row
                          if isinstance(v,uuid.UUID))
        raw_rows=repr(cursor.rows)
        raw_metadata=repr(tuple((x.name,x.type_code) for x in cursor.description))
        return assert_transport_invalid(self,
            lambda: envelope_module._overflow_sql_result(cursor,family=family),
            forbidden=(*forbidden,*row_markers,raw_rows,raw_metadata))

    def claim_row(self,payload):
        return ("CLAIMED",uuid.uuid4(),uuid.uuid4(),uuid.uuid4(),payload,"normal",
                datetime(2026,1,1,tzinfo=timezone.utc),None,None,*(None,)*10)

    def test_sql_null_refuses_while_json_null_and_nested_null_are_distinct(self):
        self.invalid(self.Cursor(self.A_NAMES,self.A_OIDS,[self.claim_row(None)]))
        sentinel=envelope_module._OV_JSON_NULL
        row=self.claim_row(sentinel)
        result=envelope_module._overflow_sql_result(self.Cursor(self.A_NAMES,self.A_OIDS,[row]),family="A")
        self.assertEqual(set(result),{"status","claim","outcome"})
        self.assertEqual(result["status"],"CLAIMED");self.assertIsNone(result["claim"][3])
        self.assertIsNone(result["outcome"])
        nested={"value":None,"fraction":Decimal("0.12345678901234567890123456789")}
        row=self.claim_row(nested)
        result=envelope_module._overflow_sql_result(self.Cursor(self.A_NAMES,self.A_OIDS,[row]),family="A")
        self.assertEqual(result["claim"][3],nested)
        self.assertIs(type(result["claim"][3]["fraction"]),Decimal)
        negative=("NO_ELIGIBLE",None,None,None,sentinel,*(None,)*14)
        self.invalid(self.Cursor(self.A_NAMES,self.A_OIDS,[negative]))

    def test_wrong_metadata_row_count_types_and_negative_echo_refuse(self):
        token="FICTIONAL_OV_TRANSPORT_PAYLOAD_SENTINEL"
        good=self.claim_row({"source_channel":"member_web","fixture_marker":token})
        self.invalid(self.Cursor(self.A_NAMES,self.A_OIDS,[]))
        self.invalid(self.Cursor(self.A_NAMES,self.A_OIDS,[good,good]),forbidden=(token,))
        column="FICTIONAL_OV_TRANSPORT_COLUMN_SENTINEL"
        names=list(self.A_NAMES);names[4]=column
        self.invalid(self.Cursor(names,self.A_OIDS,[good]),forbidden=(token,column))
        oids=list(self.A_OIDS);oids[4]=25
        self.invalid(self.Cursor(self.A_NAMES,oids,[good]),forbidden=(token,))
        for index,value in ((1,str(good[1])),(6,datetime(2026,1,1)),(0,"EMPTY")):
            with self.subTest(cell=index):
                bad=list(good);bad[index]=value
                self.invalid(self.Cursor(self.A_NAMES,self.A_OIDS,[tuple(bad)]),
                             forbidden=(token,str(good[1])))
        status="FICTIONAL_OV_TRANSPORT_STATUS_SENTINEL"
        bad=list(good);bad[0]=status
        self.invalid(self.Cursor(self.A_NAMES,self.A_OIDS,[tuple(bad)]),forbidden=(token,status))
        echo="FICTIONAL_OV_TRANSPORT_NEGATIVE_ECHO_SENTINEL"
        negative=("INPUT_CHANGED",None,None,None,{"do_not_echo":echo},*(None,)*14)
        self.invalid(self.Cursor(self.A_NAMES,self.A_OIDS,[negative]),forbidden=(echo,))

    def test_envelope_hex_memoryview_or_wrong_salt_length_refuse(self):
        names=("status","claim_id","card_id","artifact_id","salt")
        oids=(25,2950,2950,2950,17)
        good=("ENVELOPE_READY",uuid.uuid4(),uuid.uuid4(),uuid.uuid4(),b"OV_FICTIONAL_SALT_SENTINEL_BYTES")
        result=envelope_module._overflow_sql_result(self.Cursor(names,oids,[good]),family="E")
        self.assertEqual(set(result),set(names));self.assertIs(type(result["salt"]),bytes)
        for salt in (good[4].hex(),memoryview(good[4]),good[4][:-1]):
            with self.subTest(type=type(salt).__name__,length=len(salt)):
                self.invalid(self.Cursor(names,oids,[(*good[:4],salt)]),family="E",
                    forbidden=("OV_FICTIONAL_SALT_SENTINEL",good[4].hex()))
