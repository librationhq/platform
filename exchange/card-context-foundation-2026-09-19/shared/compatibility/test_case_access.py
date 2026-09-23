"""Independent private case-access integration contracts; preparation only.

Real selected identity, opening, target, grant, responsibility and fence modules.
No import-time run. Fictional source assessments qualify no real protected store.
"""
from __future__ import annotations
from dataclasses import asdict, dataclass, field, fields
from datetime import timedelta
import hashlib
import json
import os
import secrets
import threading
import time
import unittest
from unittest.mock import patch
from urllib.parse import parse_qsl, urlparse
from uuid import UUID, uuid4

import psycopg
from psycopg import sql
from psycopg.pq import TransactionStatus
from psycopg.types.json import Jsonb
from fastapi import HTTPException

import appeal_case_access as case
import appeal_explicit_grants as grants
import appeal_member_targets as targets
import appeal_responsibility as responsibility
import appeal_security_fence as fence
import member_opening_candidate as opening
from packages.spine.api import member_session, session
from packages.spine.store import envelope
from packages.spine.tenancy import tenant_transaction

_CONFIG = None
_DEFAULT = object()
RAW = 'Fictional protected source must never appear in case metadata.'
CONCERN = 'fictional:opaque-unvalidated-case-concern'
GRAPH = 'meridian-ridge-graph/v0'
ONTOLOGY = 'synthetic-campus-ontology/v0'
UNAVAILABLE = 'Case access is unavailable.'


def configure(*, admin_dsn, app_dsn):
    global _CONFIG
    for dsn, user, password in ((admin_dsn, 'postgres', 'test'),
            (app_dsn, 'case_access_candidate', 'fictional-case-access')):
        value = urlparse(dsn)
        if (value.scheme not in {'postgres', 'postgresql'} or value.hostname != '127.0.0.1'
                or value.port != 9873 or value.path != '/postgres' or value.username != user
                or value.password != password or value.fragment
                or any(k != 'connect_timeout' or v != '3'
                    for k, v in parse_qsl(value.query, keep_blank_values=True))):
            raise ValueError('Use only the separately reviewed loopback9873 and explicit fictional roles.')
    _CONFIG = admin_dsn, app_dsn


@dataclass(frozen=True)
class Actor:
    operator: UUID
    token: str = field(repr=False)


@dataclass(frozen=True)
class Member:
    member: UUID
    session: UUID
    token: str = field(repr=False)


@dataclass(frozen=True)
class Report:
    report: UUID
    receipt: UUID
    card: UUID
    dek: UUID


class RollbackFixture(Exception):
    pass


class DatabaseJob:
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
        self.thread = threading.Thread(target=run, name='fictional-case-access', daemon=False)
        self.thread.start()


class CaseAccessContracts(unittest.TestCase):
    def setUp(self):
        if _CONFIG is None:
            raise RuntimeError('Use a separately reviewed future runtime; none is qualified by this file.')
        self.admin_dsn, self.app_dsn = _CONFIG
        self.jobs = []
        for name, dsn in (('admin', self.admin_dsn), ('observer', self.admin_dsn), ('app', self.app_dsn)):
            conn = self.connect(dsn)
            setattr(self, name, conn)
            self.addCleanup(conn.close)
        self.assertEqual(self.app.execute('SELECT current_user,rolsuper,rolbypassrls,rolinherit '
            'FROM pg_roles WHERE rolname=current_user').fetchone(), ('case_access_candidate', False, False, False))
        self.tenant = self.new_tenant()
        setting = patch.dict(os.environ, {'SPINE_TENANT_ID': self.tenant})
        setting.start()
        self.addCleanup(setting.stop)
        self.addCleanup(self.cleanup_jobs)  # Before tenant restoration and connection close.
        self.member = self.new_member()
        self.actor, self.destination, self.other = self.new_actor(), self.new_actor(), self.new_actor()
        self.graph()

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
        self.assertEqual(alive, [], 'Owned connections did not finish after cancellation.')

    def start(self, operation, *, admin=False):
        job = DatabaseJob(self.connect, self.admin_dsn if admin else self.app_dsn, operation)
        self.jobs.append(job)
        self.assertTrue(job.ready.wait(timeout=3))
        self.assertIsNotNone(job.pid)
        return job

    def finish(self, job, *, exception=None):
        self.assertTrue(job.done.wait(timeout=4), 'Operation did not finish after blocker release.')
        job.thread.join(timeout=1)
        if exception is not None:
            self.assertIsInstance(job.error, exception)
            if exception is case.CaseUnavailable:
                self.assertEqual(str(job.error), UNAVAILABLE)
            if exception is HTTPException:
                self.assertEqual(job.error.status_code, 401)
        elif job.error is not None:
            raise job.error
        return job.result

    def blocked(self, job, blocker):
        deadline, throttle = time.monotonic()+3, threading.Event()
        while time.monotonic() < deadline:
            if self.observer.execute('SELECT %s=ANY(pg_blocking_pids(%s))',
                    (blocker.info.backend_pid, job.pid)).fetchone()[0]:
                return
            self.assertFalse(job.done.is_set(), 'Expected actual PostgreSQL wait was not observed.')
            throttle.wait(.02)
        self.fail('Expected blocker was not identified by PostgreSQL.')

    def owned(self, conn, operation, *, tenant=None):
        with tenant_transaction(conn, tenant_id=tenant or self.tenant):
            return operation(conn)

    def new_tenant(self, *, synthetic=True):
        tenant = str(uuid4())
        with tenant_transaction(self.admin, tenant_id=tenant):
            self.admin.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) '
                "VALUES(%s,%s,'Fictional case campus',%s)", (tenant, 'case-'+UUID(tenant).hex, synthetic))
            self.admin.execute('INSERT INTO spine.case_security_fences VALUES(%s)', (tenant,))
        return tenant

    def new_member(self):
        member, token = uuid4(), secrets.token_urlsafe(32)
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            self.admin.execute('INSERT INTO spine.members(tenant_id,member_id,identity_namespace,subject,handle,display_name) '
                "VALUES(%s,%s,'synthetic-local',%s,%s,'Fictional member')",
                (self.tenant, member, 'fictional:'+member.hex, 'member-'+member.hex))
            sid = self.admin.execute('INSERT INTO spine.member_sessions(tenant_id,member_id,token_digest,expires_at) '
                "VALUES(%s,%s,%s,clock_timestamp()+interval '1 hour') RETURNING session_id",
                (self.tenant, member, member_session._digest(token))).fetchone()[0]
        return Member(member, sid, token)

    def new_actor(self):
        operator = uuid4()
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            self.admin.execute('INSERT INTO spine.operators(tenant_id,operator_id,handle,display_name,password_hash) '
                "VALUES(%s,%s,%s,'Fictional case operator',crypt('fictional-only',gen_salt('bf')))",
                (self.tenant, operator, 'operator-'+operator.hex))
        return Actor(operator, session.mint_token(str(operator), self.tenant))

    def node(self, conn, name, kind='duty_seat', *, release=GRAPH, epistemic='asserted_fact'):
        conn.execute('INSERT INTO spine.graph_nodes(tenant_id,release_id,ontology_release,node_id,node_type,label,'
            'epistemic_class,provenance) VALUES(%s,%s,%s,%s,%s,%s,%s,%s)',
            (self.tenant, release, ONTOLOGY, name, kind, 'Fictional '+name, epistemic,
             Jsonb({'fixture': 'unqualified case source'})))

    def edge(self, conn, source, kind, destination, *, release=GRAPH, epistemic='asserted_fact'):
        conn.execute('INSERT INTO spine.graph_edges(tenant_id,release_id,ontology_release,src_node,edge_type,dst_node,'
            'epistemic_class,provenance) VALUES(%s,%s,%s,%s,%s,%s,%s,%s)',
            (self.tenant, release, ONTOLOGY, source, kind, destination, epistemic,
             Jsonb({'fixture': 'unqualified case edge'})))

    def graph(self, *, release=GRAPH):
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            fence.enter_source_write(self.admin, tenant_id=self.tenant)
            self.admin.execute('INSERT INTO spine.graph_releases(tenant_id,release_id,ontology_release,compiled_from) '
                'VALUES(%s,%s,%s,%s)', (self.tenant, release, ONTOLOGY, Jsonb({'fixture': 'unqualified'})))
            for node, kind in (('campus','campus'),('building','building'),('outside','building'),
                    ('actor','duty_seat'),('destination','duty_seat'),('other','duty_seat'),
                    ('implicated','duty_seat'),('extra','duty_seat')):
                self.node(self.admin, node, kind, release=release)
            self.edge(self.admin, 'campus','contains','building', release=release)

    def report(self, *, card=None):
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            fence.enter_source_write(self.admin, tenant_id=self.tenant)
            card = card or self.admin.execute('INSERT INTO spine.cards(tenant_id) VALUES(%s) RETURNING card_id',
                                               (self.tenant,)).fetchone()[0]
            now = self.admin.execute('SELECT clock_timestamp()').fetchone()[0]
            provenance = {'source':'member_web','chain':'direct','time':now.isoformat(),
                          'report_session_scope':self.tenant+'/'+str(self.member.session)}
            receipt = self.admin.execute('INSERT INTO spine.intake_receipts(tenant_id,source_channel,input_format,'
                'normalizer_version,decision_generation,accepted_at,affirmative_request,lexical_hit,lexicon_version,'
                "attention_priority) VALUES(%s,'member_web','r3-intake-input/v1','fictional-case/v1',"
                "'r3-receipt-entry/v1',%s,false,false,'fictional-case/v1','normal') RETURNING receipt_id",
                (self.tenant,now)).fetchone()[0]
            payload = {'source_channel':'member_web','reporter_ref':str(self.member.member),
                'verification_tier':'authenticated_member','content_text':RAW,'occurred_at':None,'provenance':provenance}
            overflow = self.admin.execute('INSERT INTO spine.intake_overflow(tenant_id,payload,priority,'
                "intake_receipt_id,admission_pending) VALUES(%s,%s,'normal',%s,true) RETURNING overflow_id",
                (self.tenant,Jsonb(payload),receipt)).fetchone()[0]
            report = self.admin.execute('INSERT INTO spine.reports(tenant_id,card_id,source_channel,reporter_ref,'
                'verification_tier,content_text,provenance,intake_receipt_id,source_overflow_id,intake_priority) '
                "VALUES(%s,%s,'member_web',%s,'authenticated_member',%s,%s,%s,%s,'normal') RETURNING report_id",
                (self.tenant,card,str(self.member.member),RAW,Jsonb(provenance),receipt,overflow)).fetchone()[0]
            self.admin.execute('DELETE FROM spine.intake_overflow WHERE tenant_id=%s AND overflow_id=%s',
                               (self.tenant,overflow))
            dek,_ = envelope.ensure_envelope(self.admin,tenant_id=self.tenant,person_ref=str(self.member.member),
                                             data_class='report_content',card_id=str(card))
        return Report(report,receipt,card,UUID(dek))

    def event(self, card, *, literal='report.dispositioned', payload=None):
        event = uuid4()
        canonical = ('FICTIONAL UNQUALIFIED EVENT '+str(event)).encode()
        digest = hashlib.sha256(canonical).digest()
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            sequence = self.admin.execute('SELECT coalesce(max(seq),0)+1 FROM spine.events WHERE tenant_id=%s',
                                          (self.tenant,)).fetchone()[0]
            self.admin.execute('INSERT INTO spine.events(tenant_id,event_id,seq,card_id,literal,actor_type,actor_ref,'
                "payload,canonical_bytes,row_hash) VALUES(%s,%s,%s,%s,%s,'human','fictional-fixture',%s,%s,%s)",
                (self.tenant,event,sequence,card,literal,Jsonb(payload or {'disposition':'not_campus','reason':RAW}),canonical,digest))
        return event

    def notice(self, report=None, *, card=None):
        card = card or report.card
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            fence.enter_source_write(self.admin, tenant_id=self.tenant)
            self.admin.execute('INSERT INTO spine.audiences(tenant_id,card_id,audience_idx) VALUES(%s,%s,0) '
                               'ON CONFLICT DO NOTHING', (self.tenant,card))
            notice = self.admin.execute('INSERT INTO spine.notices(tenant_id,card_id,audience_idx,state,owner_ref) '
                "VALUES(%s,%s,0,'rejected','fictional-owner') RETURNING notice_id", (self.tenant,card)).fetchone()[0]
            self.admin.execute('INSERT INTO spine.delivery_projections(tenant_id,notice_id,recipient_ref,channel,state) '
                "VALUES(%s,%s,%s,'sms','endpoint_suppressed')",
                (self.tenant,notice,str(self.member.member)))
        return notice

    def open(self, kind='report', *, report=None):
        if kind == 'unanchored':
            target, sources = targets.UnanchoredTarget(), set()
        else:
            report = report or self.report()
            sources = {('card',report.card),('report',report.report),('receipt',report.receipt),('dek',report.dek)}
            if kind == 'report':
                target = targets.ReportTarget(report.report)
            elif kind == 'origin_card':
                target = targets.OriginCardTarget(report.report,report.card)
            elif kind == 'disposition':
                target = targets.DispositionTarget(report.report,self.event(report.card))
            elif kind == 'notice':
                notice = self.notice(report)
                target = targets.NoticeTarget(notice)
                sources.add(('notice',notice))
            else:
                raise ValueError('Unknown test target kind.')
        with tenant_transaction(self.admin,tenant_id=self.tenant):
            result = opening.append_member_opening(self.admin,tenant_id=self.tenant,token=self.member.token,
                request_id=uuid4(),target=target,concern_ref=CONCERN)
        return result, sources, report

    def grant(self, conn, appeal, actor, action, *, decision='allow', valid_until=None):
        row = conn.execute('SELECT revision FROM spine.appeal_permission_heads WHERE tenant_id=%s',
                           (self.tenant,)).fetchone()
        start = conn.execute('SELECT clock_timestamp()').fetchone()[0]-timedelta(hours=1)
        return grants.append_explicit_appeal_grant(conn,tenant_id=self.tenant,operator_id=actor.operator,
            appeal_id=appeal,action=action,decision=decision,valid_from=start if decision=='allow' else None,
            valid_until=valid_until if decision=='allow' else None,issuer_ref='fictional:unqualified-issuer',
            basis_ref='fictional:unqualified-grant-basis',expected_permission_revision=row[0] if row else 0)

    def all_grants(self, appeal):
        with tenant_transaction(self.admin,tenant_id=self.tenant):
            for actor,action in ((self.actor,'read'),(self.actor,'route_answer'),
                                 (self.destination,'read'),(self.destination,'answer')):
                self.grant(self.admin,appeal,actor,action)

    def publish(self, appeals, *, seats=None, scope='building', release=GRAPH, valid_until=None, conn=None):
        conn = conn or self.admin
        seats = seats if seats is not None else [
            (self.actor.operator,'actor','campus','ordinary',None),
            (self.destination.operator,'destination','campus','ordinary',None),
            (self.other.operator,'other','campus','shield_officer',None)]
        with tenant_transaction(conn,tenant_id=self.tenant):
            fence.enter_source_write(conn,tenant_id=self.tenant)
            conn.execute('INSERT INTO spine.case_security_config_heads VALUES(%s,0) ON CONFLICT DO NOTHING',
                               (self.tenant,))
            revision = conn.execute('SELECT revision FROM spine.case_security_config_heads '
                'WHERE tenant_id=%s FOR UPDATE',(self.tenant,)).fetchone()[0]+1
            now = conn.execute('SELECT clock_timestamp()').fetchone()[0]
            conn.execute('INSERT INTO spine.case_security_configs(tenant_id,revision,graph_release_id,'
                'valid_from,valid_until,route_policy_ref) VALUES(%s,%s,%s,%s,%s,%s)',
                (self.tenant,revision,release,now-timedelta(hours=1),valid_until or now+timedelta(hours=1),
                 'fictional:unqualified-route-policy'))
            for operator,seat,seat_scope,capacity,backup in seats:
                conn.execute('INSERT INTO spine.case_security_seats(tenant_id,config_revision,graph_release_id,'
                    'operator_id,seat_node_id,scope_node_id,capacity,backup_for_operator_id) VALUES(%s,%s,%s,%s,%s,%s,%s,%s)',
                    (self.tenant,revision,release,operator,seat,seat_scope,capacity,backup))
            for appeal in appeals:
                conn.execute('INSERT INTO spine.case_security_jurisdictions '
                    '(tenant_id,config_revision,graph_release_id,appeal_id,scope_node_id) VALUES(%s,%s,%s,%s,%s)',
                    (self.tenant,revision,release,appeal,scope))
            conn.execute('UPDATE spine.case_security_config_heads SET revision=%s WHERE tenant_id=%s',
                               (revision,self.tenant))
        return revision

    def assess(self, appeal, sources, *, concern='ordinary', source='ordinary', implicated=(), valid_until=None):
        # The independent oracle is the explicit set created by these fixtures,
        # never candidate._source_set or a copied traversal implementation.
        with tenant_transaction(self.admin,tenant_id=self.tenant):
            fence.enter_source_write(self.admin,tenant_id=self.tenant)
            revision = self.admin.execute('SELECT coalesce(max(revision),0)+1 FROM spine.case_security_assessments '
                'WHERE tenant_id=%s AND appeal_id=%s',(self.tenant,appeal)).fetchone()[0]
            config,release = self.admin.execute('SELECT h.revision,c.graph_release_id FROM spine.case_security_config_heads h '
                'JOIN spine.case_security_configs c ON c.tenant_id=h.tenant_id AND c.revision=h.revision '
                'WHERE h.tenant_id=%s',(self.tenant,)).fetchone()
            now = self.admin.execute('SELECT clock_timestamp()').fetchone()[0]
            self.admin.execute('INSERT INTO spine.case_security_assessments(tenant_id,appeal_id,revision,config_revision,'
                'concern_status,source_status,valid_from,valid_until) VALUES(%s,%s,%s,%s,%s,%s,%s,%s)',
                (self.tenant,appeal,revision,config,concern,source,now-timedelta(hours=1),valid_until or now+timedelta(hours=1)))
            for kind,source_id in sorted(sources,key=lambda item:(item[0],str(item[1]))):
                version = self.admin.execute('SELECT revision,live FROM spine.case_security_source_versions '
                    'WHERE tenant_id=%s AND source_kind=%s AND source_id=%s',(self.tenant,kind,source_id)).fetchone()
                self.assertIsNotNone(version,'Fixture source was not witnessed by the actual SQL guard.')
                self.admin.execute('INSERT INTO spine.case_security_assessment_sources VALUES(%s,%s,%s,%s,%s,%s)',
                    (self.tenant,appeal,revision,kind,source_id,version[0]))
            for seat in implicated:
                self.admin.execute('INSERT INTO spine.case_security_assessment_implicated_seats VALUES(%s,%s,%s,%s,%s)',
                    (self.tenant,appeal,revision,release,seat))
        return revision

    def prepare(self, kind='report', *, seats=None, concern='ordinary', implicated=(), scope='building'):
        opened,sources,report = self.open(kind)
        self.publish([opened.appeal_id],seats=seats,scope=scope)
        self.all_grants(opened.appeal_id)
        self.assess(opened.appeal_id,sources,concern=concern,implicated=implicated)
        return opened,sources,report

    def read(self, appeal, *, conn=None, token=None):
        return self.owned(conn or self.app,lambda c:case.read_case_metadata(c,tenant_id=self.tenant,
            session=token or self.actor.token,appeal_id=appeal))

    def versions(self, appeal):
        return (self.observer.execute("SELECT revision FROM spine.appeal_responsibility_revisions WHERE tenant_id=%s "
                    "AND appeal_id=%s AND duty_kind='answer' ORDER BY revision DESC LIMIT 1",(self.tenant,appeal)).fetchone(),
                self.observer.execute('SELECT revision FROM spine.case_security_config_heads WHERE tenant_id=%s',
                    (self.tenant,)).fetchone(),
                self.observer.execute('SELECT revision FROM spine.appeal_permission_heads WHERE tenant_id=%s',
                    (self.tenant,)).fetchone())

    def route_call(self, conn, appeal, *, expected, token=None, destination=None):
        return case.route_answer(conn,tenant_id=self.tenant,session=token or self.actor.token,appeal_id=appeal,
            destination_operator_id=destination or self.destination.operator,expected_answer_revision=expected[0],
            expected_config_revision=expected[1],expected_permission_revision=expected[2])

    def expected(self, appeal):
        # An explicit observer is test evidence, not a client authority claim.
        return tuple(row[0] for row in self.versions(appeal))

    def route(self, appeal, *, expected=None, conn=None, **kwargs):
        expected = expected if expected is not None else self.expected(appeal)
        return self.owned(conn or self.app,lambda c:self.route_call(c,appeal,expected=expected,**kwargs))

    def unavailable(self, operation):
        with self.assertRaises(case.CaseUnavailable) as caught:
            operation()
        self.assertEqual(str(caught.exception),UNAVAILABLE)

    def counts(self, appeal):
        return (self.observer.execute('SELECT state,routed_to FROM spine.appeals WHERE tenant_id=%s AND appeal_id=%s',
                    (self.tenant,appeal)).fetchone(),
                self.observer.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s "
                    "AND literal='appeal.routed' AND payload->>'appeal_id'=%s",(self.tenant,str(appeal))).fetchone()[0],
                self.observer.execute('SELECT count(*) FROM spine.appeal_responsibility_revisions '
                    'WHERE tenant_id=%s AND appeal_id=%s',(self.tenant,appeal)).fetchone()[0])

    def assert_metadata(self, value, opened, *, state='opened', revision=1, owner=None):
        self.assertIsInstance(value,case.CaseMetadata)
        self.assertEqual({f.name for f in fields(value)}, {'appeal_id','state','answer_revision','phase',
            'recorded_owner_operator_id','waiting_since','clock_configured','due_at','config_revision','permission_revision',
            'recorded_owner_eligibility','qualification','protected_reference_validation','proof_status',
            'producer_completion','public_acceptance'})
        self.assertEqual((value.appeal_id,value.state,value.answer_revision,value.phase,value.recorded_owner_operator_id,
                          value.waiting_since),(opened.appeal_id,state,revision,'awaiting_action',owner,opened.created_at))
        self.assertEqual((value.recorded_owner_eligibility,value.qualification,value.protected_reference_validation,
                          value.proof_status,value.producer_completion,value.public_acceptance),
                         ('not_evaluated','synthetic_fixture_only','not_evaluated','not_evaluated',False,False))
        if revision == 1:
            self.assertEqual((value.clock_configured,value.due_at),(False,None))
        encoded=json.dumps(asdict(value),default=str)
        for forbidden in (RAW,CONCERN,str(self.member.member),str(self.member.session),self.member.token,self.actor.token):
            self.assertNotIn(forbidden,encoded)

    def assert_route(self, result, opened, *, revision=2):
        self.assertIsInstance(result,case.RouteResult)
        self.assert_metadata(result.metadata,opened,state='routed',revision=revision,owner=self.destination.operator)
        self.assertEqual(result.destination_eligibility,'evaluated_synthetic_fixture')
        staged=self.observer.execute('SELECT card_id,literal,payload FROM spine.event_staging '
            'WHERE tenant_id=%s AND staging_id=%s',(self.tenant,result.staging_id)).fetchone()
        self.assertEqual(staged[1],'appeal.routed')
        self.assertEqual(staged[2]['_actor'],{'type':'human','ref':str(self.actor.operator)})
        self.assertEqual(staged[2]['to'],str(self.destination.operator))
        self.assertNotIn(RAW,json.dumps(staged[2]))
        self.assertNotIn(CONCERN,json.dumps(staged[2]))
        self.assertNotIn(str(self.member.member),json.dumps(staged[2]))
        retained=self.observer.execute("SELECT waiting_since,origin_staging_id,phase,recorded_by_operator_id,action_staging_id "
            "FROM spine.appeal_responsibility_revisions WHERE tenant_id=%s AND appeal_id=%s AND duty_kind='answer' "
            'AND revision=%s',(self.tenant,opened.appeal_id,revision)).fetchone()
        self.assertEqual(retained,(opened.created_at,opened.opening_staging_id,'awaiting_action',None,None))

    def test_all_five_actual_opening_kinds_read_and_route_without_exposing_sources(self):
        for kind in ('unanchored','report','origin_card','disposition','notice'):
            with self.subTest(kind=kind):
                opened,sources,report=self.prepare(kind)
                before=self.versions(opened.appeal_id)
                self.assert_metadata(self.read(opened.appeal_id),opened)
                self.assertEqual(self.versions(opened.appeal_id),before)
                result=self.route(opened.appeal_id)
                self.assert_route(result,opened)
                self.assertEqual(self.counts(opened.appeal_id),(('routed',str(self.destination.operator)),1,2))
                encoded=json.dumps(asdict(result.metadata),default=str)
                for _,source in sources:
                    self.assertNotIn(str(source),encoded)
                anchor=self.observer.execute('SELECT card_id FROM spine.appeals WHERE tenant_id=%s AND appeal_id=%s',
                    (self.tenant,opened.appeal_id)).fetchone()[0]
                self.assertEqual(anchor,report.card if kind=='origin_card' else None)

    def test_route_requires_actor_read_route_and_destination_read_answer_independently(self):
        opened,_,_=self.prepare()
        for actor,action in ((self.actor,'read'),(self.actor,'route_answer'),
                             (self.destination,'read'),(self.destination,'answer')):
            with self.subTest(operator=actor.operator,action=action):
                self.owned(self.admin,lambda conn:self.grant(conn,opened.appeal_id,actor,action,decision='deny'))
                before=self.counts(opened.appeal_id)
                self.unavailable(lambda:self.route(opened.appeal_id))
                self.assertEqual(self.counts(opened.appeal_id),before)
                self.owned(self.admin,lambda conn:self.grant(conn,opened.appeal_id,actor,action))
        self.assert_route(self.route(opened.appeal_id),opened)

    def test_missing_unknown_and_stale_latest_assessments_never_fall_back(self):
        opened,sources,_=self.open('report')
        self.publish([opened.appeal_id]); self.all_grants(opened.appeal_id)
        self.unavailable(lambda:self.read(opened.appeal_id))
        self.assess(opened.appeal_id,sources)
        self.assert_metadata(self.read(opened.appeal_id),opened)
        self.assess(opened.appeal_id,sources,concern='unknown')
        self.unavailable(lambda:self.read(opened.appeal_id))
        self.assess(opened.appeal_id,sources)
        self.publish([opened.appeal_id])
        self.unavailable(lambda:self.read(opened.appeal_id))
        self.assess(opened.appeal_id,sources)
        self.assert_metadata(self.read(opened.appeal_id),opened)

    def test_scope_and_every_actor_membership_remain_binding(self):
        opened,sources,_=self.prepare()
        seats=[(self.actor.operator,'actor','outside','ordinary',None),
               (self.destination.operator,'destination','campus','ordinary',None)]
        self.publish([opened.appeal_id],seats=seats); self.assess(opened.appeal_id,sources)
        self.unavailable(lambda:self.read(opened.appeal_id))
        seats=[(self.actor.operator,'actor','campus','shield_officer',None),
               (self.actor.operator,'extra','campus','ordinary',None),
               (self.destination.operator,'destination','campus','shield_officer',None)]
        self.publish([opened.appeal_id],seats=seats)
        self.assess(opened.appeal_id,sources,concern='elevated',implicated=('extra',))
        self.unavailable(lambda:self.route(opened.appeal_id))
        self.assess(opened.appeal_id,sources,concern='elevated',implicated=('destination',))
        self.assert_metadata(self.read(opened.appeal_id),opened)
        self.unavailable(lambda:self.route(opened.appeal_id))

    def test_elevated_backup_needs_named_officer_and_exact_graph_edge(self):
        seats=[(self.actor.operator,'actor','campus','shield_officer',None),
               (self.other.operator,'other','campus','shield_officer',None),
               (self.destination.operator,'destination','campus','shield_backup',self.other.operator)]
        opened,sources,_=self.prepare(seats=seats,concern='elevated')
        self.owned(self.admin,lambda conn:self.edge(conn,'actor','backup_to','destination'))
        self.unavailable(lambda:self.route(opened.appeal_id))
        self.owned(self.admin,lambda conn:self.edge(conn,'other','backup_to','destination'))
        self.assert_route(self.route(opened.appeal_id),opened)

    def test_fresh_same_release_chain_insert_and_new_current_release_refuse_old_access(self):
        opened,sources,_=self.prepare(implicated=('implicated',))
        self.assert_metadata(self.read(opened.appeal_id),opened)
        with tenant_transaction(self.admin,tenant_id=self.tenant):
            fence.enter_source_write(self.admin,tenant_id=self.tenant)
            self.edge(self.admin,'implicated','escalates_to','actor')
            job=self.start(lambda conn:self.read(opened.appeal_id,conn=conn))
            self.blocked(job,self.admin)
        self.finish(job,exception=case.CaseUnavailable)
        # A fresh assessment without that implicated chain still has to bind the
        # actual newest release; merely sharing node names is insufficient.
        self.assess(opened.appeal_id,sources)
        self.assert_metadata(self.read(opened.appeal_id),opened)
        release='fictional-case-graph/'+uuid4().hex
        self.admin.execute("INSERT INTO spine.releases(release_id,kind,ratified_by,ratified_at,note) "
            "VALUES(%s,'graph','fictional-unqualified','2090-01-01','Fictional ordering fixture')",(release,))
        self.graph(release=release)
        self.unavailable(lambda:self.read(opened.appeal_id))

    def test_exact_source_growth_aba_and_original_card_lineage_require_current_evidence(self):
        opened,sources,report=self.prepare('origin_card')
        additional=self.report(card=report.card)
        self.unavailable(lambda:self.read(opened.appeal_id))
        sources |= {('report',additional.report),('receipt',additional.receipt),('dek',additional.dek)}
        self.assess(opened.appeal_id,sources)
        self.assert_metadata(self.read(opened.appeal_id),opened)
        # Returning to the same visible shield value must not revive revision1.
        with tenant_transaction(self.admin,tenant_id=self.tenant):
            fence.enter_source_write(self.admin,tenant_id=self.tenant)
            for level in ('elevated','default'):
                self.admin.execute('UPDATE spine.reports SET shield_level=%s WHERE tenant_id=%s AND report_id=%s',
                    (level,self.tenant,report.report))
        self.unavailable(lambda:self.read(opened.appeal_id))
        self.assess(opened.appeal_id,sources)
        self.assert_metadata(self.read(opened.appeal_id),opened)
        with tenant_transaction(self.admin,tenant_id=self.tenant):
            fence.enter_source_write(self.admin,tenant_id=self.tenant)
            self.admin.execute("UPDATE spine.reports SET shield_level='elevated' WHERE tenant_id=%s AND report_id=%s",
                (self.tenant,report.report))
        self.assess(opened.appeal_id,sources,source='ordinary')
        self.unavailable(lambda:self.read(opened.appeal_id))  # Current source beats an ordinary fixture label.
        with tenant_transaction(self.admin,tenant_id=self.tenant):
            fence.enter_source_write(self.admin,tenant_id=self.tenant)
            self.admin.execute("UPDATE spine.reports SET shield_level='default' WHERE tenant_id=%s AND report_id=%s",
                (self.tenant,report.report))
        self.assess(opened.appeal_id,sources)
        with tenant_transaction(self.admin,tenant_id=self.tenant):
            fence.enter_source_write(self.admin,tenant_id=self.tenant)
            moved=self.admin.execute('INSERT INTO spine.cards(tenant_id) VALUES(%s) RETURNING card_id',
                                    (self.tenant,)).fetchone()[0]
            self.admin.execute('UPDATE spine.reports SET card_id=%s WHERE tenant_id=%s AND report_id=%s',
                               (moved,self.tenant,report.report))
        self.unavailable(lambda:self.read(opened.appeal_id))
        sources.add(('card',moved))
        self.assess(opened.appeal_id,sources)
        self.assert_route(self.route(opened.appeal_id),opened)
        row=self.observer.execute('SELECT anchor_card_id,original_card_id FROM spine.member_appeal_openings '
            'WHERE tenant_id=%s AND appeal_id=%s',(self.tenant,opened.appeal_id)).fetchone()
        self.assertEqual(row,(report.card,report.card))
        # Actual0038 column is text[], so use lawful stored unknown/malformed
        # context rather than an impossible JSON object assignment.
        for refs in (['fictional-unknown-duty-seat'],[None]):
            with self.subTest(implicated_refs=refs):
                with tenant_transaction(self.admin,tenant_id=self.tenant):
                    fence.enter_source_write(self.admin,tenant_id=self.tenant)
                    self.admin.execute('UPDATE spine.cards SET implicated_refs=%s::text[] WHERE tenant_id=%s AND card_id=%s',
                                       (refs,self.tenant,moved))
                self.assess(opened.appeal_id,sources)
                self.unavailable(lambda:self.read(opened.appeal_id))

    def test_actual_scrub_before_admission_refuses_and_after_admission_waits(self):
        for writer_first in (True,False):
            with self.subTest(writer_first=writer_first):
                opened,_,report=self.prepare()
                def scrub(conn):
                    return self.owned(conn,lambda c:envelope.shred_envelope(c,tenant_id=self.tenant,dek_id=str(report.dek)))
                if writer_first:
                    with tenant_transaction(self.admin,tenant_id=self.tenant):
                        envelope.shred_envelope(self.admin,tenant_id=self.tenant,dek_id=str(report.dek))
                        reader=self.start(lambda conn:self.read(opened.appeal_id,conn=conn))
                        self.blocked(reader,self.admin)
                    self.finish(reader,exception=case.CaseUnavailable)
                else:
                    with tenant_transaction(self.app,tenant_id=self.tenant):
                        value=case.read_case_metadata(self.app,tenant_id=self.tenant,
                            session=self.actor.token,appeal_id=opened.appeal_id)
                        self.assert_metadata(value,opened)
                        writer=self.start(scrub,admin=True)
                        self.blocked(writer,self.app)
                        self.assertEqual(self.observer.execute('SELECT content_text FROM spine.reports '
                            'WHERE tenant_id=%s AND report_id=%s',(self.tenant,report.report)).fetchone()[0],RAW)
                    self.finish(writer)
                self.assertEqual(self.observer.execute('SELECT content_text FROM spine.reports '
                    'WHERE tenant_id=%s AND report_id=%s',(self.tenant,report.report)).fetchone()[0],'')
                self.assertIsNotNone(self.observer.execute('SELECT shredded_at FROM spine.dek_registry '
                    'WHERE tenant_id=%s AND dek_id=%s',(self.tenant,report.dek)).fetchone()[0])
                self.unavailable(lambda:self.read(opened.appeal_id))

    def test_grant_revocation_obeys_both_real_transaction_orders(self):
        for writer_first in (True,False):
            with self.subTest(writer_first=writer_first):
                opened,_,_=self.prepare('unanchored')
                expected=self.expected(opened.appeal_id)
                def revoke(conn):
                    return self.owned(conn,lambda c:self.grant(c,opened.appeal_id,self.destination,'answer',decision='deny'))
                if writer_first:
                    with tenant_transaction(self.admin,tenant_id=self.tenant):
                        self.grant(self.admin,opened.appeal_id,self.destination,'answer',decision='deny')
                        request=self.start(lambda conn:self.route(opened.appeal_id,conn=conn,expected=expected))
                        self.blocked(request,self.admin)
                    self.finish(request,exception=case.CaseUnavailable)
                    self.assertEqual(self.counts(opened.appeal_id),(('opened',None),0,1))
                else:
                    with tenant_transaction(self.app,tenant_id=self.tenant):
                        result=self.route_call(self.app,opened.appeal_id,expected=expected)
                        writer=self.start(revoke,admin=True)
                        self.blocked(writer,self.app)
                        # No local helper commits the successful route.
                        self.assertEqual(self.counts(opened.appeal_id),(('opened',None),0,1))
                    self.finish(writer)
                    self.assert_route(result,opened)
                    self.unavailable(lambda:self.route(opened.appeal_id))
                    # Assignment is explicitly not current eligibility.
                    self.assert_metadata(self.read(opened.appeal_id),opened,state='routed',revision=2,
                                         owner=self.destination.operator)

    def test_actor_and_destination_disablement_obey_both_orders(self):
        for target in ('actor','destination'):
            for writer_first in (True,False):
                with self.subTest(target=target,writer_first=writer_first):
                    opened,_,_=self.prepare('unanchored')
                    selected=getattr(self,target)
                    expected=self.expected(opened.appeal_id)
                    def disable(conn):
                        return self.owned(conn,lambda c:c.execute('UPDATE spine.operators SET active=false '
                            'WHERE tenant_id=%s AND operator_id=%s',(self.tenant,selected.operator)))
                    if writer_first:
                        with tenant_transaction(self.admin,tenant_id=self.tenant):
                            self.admin.execute('UPDATE spine.operators SET active=false WHERE tenant_id=%s '
                                'AND operator_id=%s',(self.tenant,selected.operator))
                            job=self.start(lambda conn:self.route(opened.appeal_id,expected=expected,conn=conn))
                            self.blocked(job,self.admin)
                        self.finish(job,exception=HTTPException if target=='actor' else case.CaseUnavailable)
                        self.assertEqual(self.counts(opened.appeal_id),(('opened',None),0,1))
                    else:
                        with tenant_transaction(self.app,tenant_id=self.tenant):
                            result=self.route_call(self.app,opened.appeal_id,expected=expected)
                            writer=self.start(disable,admin=True)
                            self.blocked(writer,self.app)
                        self.finish(writer)
                        self.assert_route(result,opened)
                        if target=='actor':
                            with self.assertRaises(HTTPException) as caught:
                                self.read(opened.appeal_id)
                            self.assertEqual(caught.exception.status_code,401)
                        else:
                            self.unavailable(lambda:self.route(opened.appeal_id))
                    self.owned(self.admin,lambda c:c.execute('UPDATE spine.operators SET active=true '
                        'WHERE tenant_id=%s AND operator_id=%s',(self.tenant,selected.operator)))

    def test_all_validity_intervals_are_rechecked_after_downstream_write_wait(self):
        # Four distinct real expiry boundaries; no clock or identity mock.
        # Each short interval starts after its case fixture is prepared.
        for boundary in ('cookie','destination_grant','configuration','assessment'):
            with self.subTest(boundary=boundary):
                opened,sources,_=self.prepare('unanchored')
                deadline=int(time.time())+5
                cutoff=self.observer.execute('SELECT to_timestamp(%s)',(deadline,)).fetchone()[0]
                token=self.actor.token
                if boundary=='cookie':
                    token=session.mint_token(str(self.actor.operator),self.tenant,
                        now=deadline-session.SESSION_TTL_SECONDS)
                elif boundary=='destination_grant':
                    self.owned(self.admin,lambda c:self.grant(c,opened.appeal_id,self.destination,'answer',valid_until=cutoff))
                elif boundary=='configuration':
                    self.publish([opened.appeal_id],valid_until=cutoff)
                    self.assess(opened.appeal_id,sources)
                else:
                    self.assess(opened.appeal_id,sources,valid_until=cutoff)
                expected=self.expected(opened.appeal_id)
                before=self.counts(opened.appeal_id)
                def attempted(conn):
                    with tenant_transaction(conn,tenant_id=self.tenant):
                        try:
                            self.route_call(conn,opened.appeal_id,expected=expected,token=token)
                        except (HTTPException,case.CaseUnavailable) as exc:
                            # Caller catches the refusal and can commit unrelated work;
                            # the unit's earlier UPDATE/INSERTs must already be gone.
                            self.assertEqual(conn.execute('SELECT 17').fetchone()[0],17)
                            return exc
                        self.fail('A boundary expired during the observed write wait but routing succeeded.')
                with self.admin.transaction():
                    self.admin.execute('LOCK TABLE spine.event_staging IN ACCESS EXCLUSIVE MODE')
                    job=self.start(attempted)
                    self.blocked(job,self.admin)
                    relation_wait=self.observer.execute("SELECT EXISTS(SELECT 1 FROM pg_locks WHERE pid=%s "
                        "AND relation='spine.event_staging'::regclass AND mode='RowExclusiveLock' AND NOT granted)",
                        (job.pid,)).fetchone()[0]
                    self.assertTrue(relation_wait,'The wait must be the downstream staging INSERT.')
                    threading.Event().wait(max(0,deadline+.15-time.time()))
                error=self.finish(job)
                self.assertIsInstance(error,HTTPException if boundary=='cookie' else case.CaseUnavailable)
                if boundary=='cookie':
                    self.assertEqual(error.status_code,401)
                else:
                    self.assertEqual(str(error),UNAVAILABLE)
                self.assertEqual(self.counts(opened.appeal_id),before)

    def test_stale_compare_and_swap_is_visible_only_to_current_authority(self):
        opened,_,_=self.prepare('unanchored')
        current=self.expected(opened.appeal_id)
        for index in range(3):
            expected=list(current); expected[index]-=1
            before=self.counts(opened.appeal_id)
            with self.subTest(stale_field=index),self.assertRaises(case.CaseConflict) as caught:
                self.route(opened.appeal_id,expected=tuple(expected))
            self.assertEqual(str(caught.exception),'Case responsibility or configuration changed; review and retry.')
            self.assertEqual(self.counts(opened.appeal_id),before)
        self.owned(self.admin,lambda c:self.grant(c,opened.appeal_id,self.actor,'read',decision='deny'))
        self.unavailable(lambda:self.route(opened.appeal_id,expected=(0,0,0)))

    def test_fault_at_each_write_boundary_rolls_back_the_complete_unit(self):
        opened,_,_=self.prepare('unanchored')
        for relation,predicate in (
                ('appeals',sql.SQL("appeal_id<>{}::uuid OR state<>'routed'").format(sql.Literal(str(opened.appeal_id)))),
                ('event_staging',sql.SQL("payload->>'appeal_id'<>{} OR literal<>'appeal.routed'").format(sql.Literal(str(opened.appeal_id)))),
                ('appeal_responsibility_revisions',sql.SQL('appeal_id<>{}::uuid OR revision<=1').format(sql.Literal(str(opened.appeal_id))))):
            with self.subTest(boundary=relation):
                name='fictional_case_fault_'+uuid4().hex
                constraint=sql.SQL('ALTER TABLE spine.{} ADD CONSTRAINT {} CHECK({}) NOT VALID').format(
                    sql.Identifier(relation),sql.Identifier(name),predicate)
                self.admin.execute(constraint)
                try:
                    before=self.counts(opened.appeal_id)
                    with tenant_transaction(self.app,tenant_id=self.tenant):
                        with self.assertRaises(psycopg.errors.CheckViolation) as caught:
                            self.route_call(self.app,opened.appeal_id,expected=self.expected(opened.appeal_id))
                        self.assertEqual(caught.exception.diag.constraint_name,name)
                        self.assertEqual(self.app.execute('SELECT 23').fetchone()[0],23)
                    self.assertEqual(self.counts(opened.appeal_id),before)
                finally:
                    self.admin.execute(sql.SQL('ALTER TABLE spine.{} DROP CONSTRAINT {}').format(
                        sql.Identifier(relation),sql.Identifier(name)))
        self.assert_route(self.route(opened.appeal_id),opened)

    def test_containing_rollback_discards_writes_and_locks_then_requires_fresh_admission(self):
        opened,_,_=self.prepare('unanchored')
        expected=self.expected(opened.appeal_id)
        with tenant_transaction(self.app,tenant_id=self.tenant):
            try:
                with self.app.transaction():
                    first=self.route_call(self.app,opened.appeal_id,expected=expected)
                    self.assertEqual(self.counts(opened.appeal_id),(('opened',None),0,1))
                    raise RollbackFixture()
            except RollbackFixture:
                pass
            self.assertEqual(self.app.execute('SELECT state FROM spine.appeals WHERE tenant_id=%s AND appeal_id=%s',
                (self.tenant,opened.appeal_id)).fetchone()[0],'opened')
            # Rollback released the helper's source lock and its actual operator/
            # permission/parent locks. Another transaction can now revoke.
            writer=self.start(lambda conn:self.owned(conn,lambda c:self.grant(
                c,opened.appeal_id,self.destination,'answer',decision='deny')),admin=True)
            self.finish(writer)
            self.unavailable(lambda:self.route_call(self.app,opened.appeal_id,expected=expected))
            self.assertEqual(self.app.execute('SELECT 31').fetchone()[0],31)
        self.assertEqual(self.counts(opened.appeal_id),(('opened',None),0,1))
        self.assertIsNotNone(first.staging_id)  # Historical return is no capability.

    def ai_copy(self, card, source_report):
        # Actual immutable row/guards; explicitly no model call, real producer,
        # prompt qualification or source-content proof is claimed.
        with tenant_transaction(self.admin,tenant_id=self.tenant):
            fence.enter_source_write(self.admin,tenant_id=self.tenant)
            return self.admin.execute('INSERT INTO spine.ai_runs(tenant_id,card_id,step,model_id,model_version,'
                'prompt_hash,input_refs,output,source_refs) '
                "VALUES(%s,%s,'u1','fictional-model','unqualified',%s,%s,%s,%s) RETURNING run_id",
                (self.tenant,card,b'fictional-prompt-marker',Jsonb([]),Jsonb({'fictional':RAW}),
                 Jsonb(['report:'+str(source_report)]))).fetchone()[0]

    def test_copied_reference_cannot_supply_a_bare_notice_cards_missing_report_relation(self):
        source=self.report()
        with tenant_transaction(self.admin,tenant_id=self.tenant):
            fence.enter_source_write(self.admin,tenant_id=self.tenant)
            bare=self.admin.execute('INSERT INTO spine.cards(tenant_id) VALUES(%s) RETURNING card_id',
                                    (self.tenant,)).fetchone()[0]
        notice=self.notice(card=bare)
        run=self.ai_copy(bare,source.report)
        opened=self.owned(self.admin,lambda c:opening.append_member_opening(c,tenant_id=self.tenant,
            token=self.member.token,request_id=uuid4(),target=targets.NoticeTarget(notice),concern_ref=CONCERN))
        self.publish([opened.appeal_id]); self.all_grants(opened.appeal_id)
        alleged={('card',bare),('notice',notice),('ai_run',run),('card',source.card),
                 ('report',source.report),('receipt',source.receipt),('dek',source.dek)}
        self.assess(opened.appeal_id,alleged)
        before=self.counts(opened.appeal_id)
        self.unavailable(lambda:self.read(opened.appeal_id))
        self.unavailable(lambda:self.route(opened.appeal_id))
        self.assertEqual(self.counts(opened.appeal_id),before)

    def test_valid_copied_expansion_is_complete_and_deleted_retained_report_is_unknown(self):
        opened,sources,first=self.prepare('notice')
        second=self.report()
        run=self.ai_copy(first.card,second.report)
        self.unavailable(lambda:self.read(opened.appeal_id))
        sources |= {('ai_run',run),('card',second.card),('report',second.report),
                    ('receipt',second.receipt),('dek',second.dek)}
        self.assess(opened.appeal_id,sources)
        self.assert_metadata(self.read(opened.appeal_id),opened)
        self.assert_route(self.route(opened.appeal_id),opened)
        with tenant_transaction(self.admin,tenant_id=self.tenant):
            fence.enter_source_write(self.admin,tenant_id=self.tenant)
            self.admin.execute('DELETE FROM spine.reports WHERE tenant_id=%s AND report_id=%s',
                (self.tenant,second.report))
        self.assertTrue(self.observer.execute('SELECT EXISTS(SELECT 1 FROM spine.report_card_ancestry '
            'WHERE tenant_id=%s AND report_id=%s)',(self.tenant,second.report)).fetchone()[0])
        self.unavailable(lambda:self.read(opened.appeal_id))
        # No invented later-card fixture bypasses the real ancestry INSERT guard:
        # lawful observations already prove the report/card relation. Actual
        # deletion is the meaningful later-discovery uncertainty schedule.

    def test_existing_clock_origin_and_outstanding_debt_survive_rerouting(self):
        opened,_,_=self.prepare('unanchored')
        due=opened.created_at+timedelta(days=1)
        clock='fictional:clock-provenance-not-ratification'
        with tenant_transaction(self.admin,tenant_id=self.tenant):
            duty=responsibility.Duty(str(self.other.operator),clock,due,'fictional:previous-route')
            metadata=responsibility.transition_metadata(kind='routed',expected_revisions={'answer':1},
                duties={'answer':duty})
            stage=uuid4()
            payload={'appeal_id':str(opened.appeal_id),'to':str(self.other.operator),
                '_actor':{'type':'human','ref':str(self.actor.operator)},
                'scope':{'appeal_id':str(opened.appeal_id)},'responsibility':metadata}
            self.admin.execute("UPDATE spine.appeals SET state='routed',routed_to=%s "
                'WHERE tenant_id=%s AND appeal_id=%s',(str(self.other.operator),self.tenant,opened.appeal_id))
            self.admin.execute("INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload) "
                "VALUES(%s,%s,NULL,'appeal.routed',%s)",(stage,self.tenant,Jsonb(payload)))
            responsibility.append_responsibility_transition(self.admin,tenant_id=self.tenant,
                appeal_id=opened.appeal_id,revision_staging_id=stage,kind='routed',
                expected_revisions={'answer':1},duties={'answer':duty})
        result=self.route(opened.appeal_id)
        self.assert_route(result,opened,revision=3)
        self.assertEqual((result.metadata.clock_configured,result.metadata.due_at),(True,due))
        self.assertEqual(self.observer.execute('SELECT clock_policy_ref,due_at,waiting_since,origin_staging_id '
            "FROM spine.appeal_responsibility_revisions WHERE tenant_id=%s AND appeal_id=%s AND duty_kind='answer' "
            'AND revision=3',(self.tenant,opened.appeal_id)).fetchone(),
            (clock,due,opened.created_at,opened.opening_staging_id))
        rows=self.owned(self.admin,lambda c:responsibility.read_responsibility(c,tenant_id=self.tenant,
            appeal_id=opened.appeal_id))
        self.assertEqual(len(rows),1)
        self.assertEqual((rows[0]['outstanding'],rows[0]['proof_status'],rows[0]['phase']),
                         (True,'not_evaluated','awaiting_action'))

    def test_real_role_has_metadata_projection_only_and_cannot_mint_authority(self):
        opened,_,_=self.prepare()
        # The negative DB checks are not simulated API denials. They run as the
        # same ordinary role that must succeed at the actual private read/route.
        with tenant_transaction(self.app,tenant_id=self.tenant):
            for table,column in (('reports','content_text'),('events','payload'),('ai_runs','output'),
                    ('approvals','artifact'),('appeals','concerns'),('appeals','opened_by'),('event_staging','payload')):
                with self.subTest(table=table,column=column):
                    self.assertFalse(self.app.execute('SELECT has_column_privilege(current_user,%s,%s,%s)',
                        ('spine.'+table,column,'SELECT')).fetchone()[0])
                    with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                        with self.app.transaction():
                            self.app.execute(sql.SQL('SELECT {} FROM spine.{} LIMIT 1').format(
                                sql.Identifier(column),sql.Identifier(table))).fetchall()
            for relation in ('case_security_source_versions','case_security_configs','case_security_seats',
                    'case_security_assessments','case_security_assessment_sources','appeal_grant_revisions'):
                for operation in ('INSERT','UPDATE','DELETE'):
                    self.assertFalse(self.app.execute('SELECT has_table_privilege(current_user,%s,%s)',
                        ('spine.'+relation,operation)).fetchone()[0])
            for head in ('appeal_permission_heads','case_security_config_heads'):
                self.assertFalse(self.app.execute('SELECT has_column_privilege(current_user,%s,%s,%s)',
                    ('spine.'+head,'revision','UPDATE')).fetchone()[0])
                with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                    with self.app.transaction():
                        self.app.execute(sql.SQL('UPDATE spine.{} SET revision=revision+1 WHERE tenant_id=%s').format(
                            sql.Identifier(head)),(self.tenant,))
            self.assertFalse(self.app.execute("SELECT pg_has_role(current_user,'case_source_witness_writer','MEMBER')").fetchone()[0])
            self.assertFalse(self.app.execute("SELECT pg_has_role(current_user,'case_event_metadata_reader','MEMBER')").fetchone()[0])
        self.assert_metadata(self.read(opened.appeal_id),opened)
        self.assert_route(self.route(opened.appeal_id),opened)

    def test_absent_foreign_unconfigured_and_nonsynthetic_refuse_without_case_disclosure(self):
        opened,_,_=self.prepare('unanchored')
        unconfigured,_,_=self.open('unanchored')
        self.all_grants(unconfigured.appeal_id)
        self.assess(unconfigured.appeal_id,set())
        self.unavailable(lambda:self.read(unconfigured.appeal_id))  # No jurisdiction in current config.
        other=self.new_tenant()
        foreign=uuid4()
        with tenant_transaction(self.admin,tenant_id=other):
            self.admin.execute("INSERT INTO spine.appeals(tenant_id,appeal_id,opened_by,concerns) VALUES(%s,%s,'fictional',%s)",
                (other,foreign,Jsonb({'reference':'fictional:foreign'})))
        for appeal in (foreign,uuid4()):
            with self.subTest(appeal=appeal):
                self.unavailable(lambda:self.read(appeal))
        with tenant_transaction(self.app,tenant_id=self.tenant):
            self.assertEqual(self.app.execute('SELECT appeal_id FROM spine.member_appeal_openings '
                'WHERE tenant_id=%s',(other,)).fetchall(),[])
        self.admin.execute('UPDATE spine.tenants SET synthetic=false WHERE tenant_id=%s',(self.tenant,))
        self.unavailable(lambda:self.read(opened.appeal_id))
        self.admin.execute('UPDATE spine.tenants SET synthetic=true WHERE tenant_id=%s',(self.tenant,))
        self.assert_metadata(self.read(opened.appeal_id),opened)
        # No caller transaction means no admission, even with an otherwise valid cookie.
        with self.assertRaises(ValueError):
            case.read_case_metadata(self.app,tenant_id=self.tenant,session=self.actor.token,appeal_id=opened.appeal_id)
        self.assertEqual(self.app.info.transaction_status,TransactionStatus.IDLE)

    def test_config_publication_obeys_both_orders_and_never_reuses_old_assessment(self):
        opened,sources,_=self.prepare('unanchored')
        with tenant_transaction(self.admin,tenant_id=self.tenant):
            fence.enter_source_write(self.admin,tenant_id=self.tenant)
            old=self.admin.execute('SELECT revision FROM spine.case_security_config_heads '
                'WHERE tenant_id=%s FOR UPDATE',(self.tenant,)).fetchone()[0]
            new=old+1
            self.admin.execute('INSERT INTO spine.case_security_configs '
                '(tenant_id,revision,graph_release_id,valid_from,valid_until,route_policy_ref) '
                'SELECT tenant_id,%s,graph_release_id,valid_from,valid_until,route_policy_ref '
                'FROM spine.case_security_configs WHERE tenant_id=%s AND revision=%s',(new,self.tenant,old))
            self.admin.execute('INSERT INTO spine.case_security_seats '
                '(tenant_id,config_revision,graph_release_id,operator_id,seat_node_id,scope_node_id,capacity,backup_for_operator_id) '
                'SELECT tenant_id,%s,graph_release_id,operator_id,seat_node_id,scope_node_id,capacity,backup_for_operator_id '
                'FROM spine.case_security_seats WHERE tenant_id=%s AND config_revision=%s',(new,self.tenant,old))
            self.admin.execute('INSERT INTO spine.case_security_jurisdictions '
                'SELECT tenant_id,%s,graph_release_id,appeal_id,scope_node_id FROM spine.case_security_jurisdictions '
                'WHERE tenant_id=%s AND config_revision=%s',(new,self.tenant,old))
            self.admin.execute('UPDATE spine.case_security_config_heads SET revision=%s WHERE tenant_id=%s',(new,self.tenant))
            reader=self.start(lambda conn:self.read(opened.appeal_id,conn=conn))
            self.blocked(reader,self.admin)
        self.finish(reader,exception=case.CaseUnavailable)
        self.assess(opened.appeal_id,sources)
        with tenant_transaction(self.app,tenant_id=self.tenant):
            value=case.read_case_metadata(self.app,tenant_id=self.tenant,session=self.actor.token,appeal_id=opened.appeal_id)
            self.assert_metadata(value,opened)
            writer=self.start(lambda conn:self.publish([opened.appeal_id],conn=conn),admin=True)
            self.blocked(writer,self.app)
        self.finish(writer)
        self.unavailable(lambda:self.read(opened.appeal_id))
        self.assess(opened.appeal_id,sources)
        self.assert_metadata(self.read(opened.appeal_id),opened)
