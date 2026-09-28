"""PR81 Cut A: real authenticated standing-artifact producer, before product.

The first assertion on the new route must fail at HTTP404 on76ba, after a
successful incumbent sandbox login. Future table reads run only after201;
no future imports, SQL-seeded authority, mock route or missing-import credit.
This owner-connected fixture alone does not establish spine_app privileges,
institutional ratification, folded proof or any handoff delivery.
"""
import importlib
import json
import os
import unittest
from unittest.mock import patch
from uuid import UUID, uuid4

import psycopg
from fastapi.testclient import TestClient

from packages.spine.tests import db_util


class GovernedHandoffProducer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def setUp(self):
        env = patch.dict(os.environ, SPINE_DATABASE_URL=db_util.DSN,
                         SPINE_TENANT_ID=db_util.TENANT,
                         SPINE_SESSION_SECRET="fictional-handoff-cut-a-key")
        env.start()
        self.addCleanup(env.stop)
        self.client = TestClient(self.api.app)
        self.addCleanup(self.client.close)
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.conn.close)
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)",
                          (db_util.TENANT,))

    def test_cut_a_authenticated_artifact_is_committed_with_named_proof(self):
        login = self.client.post("/api/console/session/login", json={
            "handle": "dean-rivera", "password": "meridian-sandbox"})
        self.assertEqual(login.status_code, 200, login.text)
        who = self.client.get("/api/console/session/whoami")
        self.assertEqual(who.status_code, 200, who.text)
        self.assertEqual(who.json()["handle"], "dean-rivera")
        request_id = str(uuid4())
        body = {
            "request_id": request_id,
            "replaces_artifact_id": None,
            "reason": "Fictional campus approves its simulated safety ladder.",
            "owner_handle": "dean-rivera",
            "contacts": [{"contact_ref": "fictional-safety-desk",
                          "endpoint": "555-0142"}],
            "template_id": "fictional_referral_v1",
            "mode": "fake_auto",
        }
        response = self.client.post(
            "/api/console/emergency-handoff/artifacts", json=body)
        print("GOVERNED_HANDOFF_CUT_A", json.dumps({
            "login_status": login.status_code,
            "witnessed_handle": who.json()["handle"],
            "request": body, "status": response.status_code,
            "response": response.json()}), flush=True)
        self.assertEqual(response.status_code, 201, response.text)
        artifact = response.json()
        self.assertEqual(artifact["request_id"], request_id)
        self.assertEqual(artifact["class"], "emergency_handoff")
        self.assertIs(artifact["simulation"], True)
        self.assertEqual(artifact["mode"], "fake_auto")
        self.assertEqual(artifact["ratified_by"], "dean-rivera")
        self.assertEqual(artifact["owner_handle"], "dean-rivera")
        self.assertEqual(str(UUID(artifact["artifact_id"])),
                         artifact["artifact_id"])
        self.assertRegex(artifact["artifact_sha256"], r"^[0-9a-f]{64}$")
        # Independent connection: response must mean committed, not a savepoint.
        rows = self.conn.execute(
            "SELECT to_jsonb(a) FROM spine.emergency_handoff_artifacts a "
            "WHERE tenant_id=%s AND artifact_id=%s",
            (db_util.TENANT, artifact["artifact_id"])).fetchall()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][0]["request_id"], request_id)
        self.assertEqual(rows[0][0]["artifact_sha256"],
                         artifact["artifact_sha256"])
        facts = self.conn.execute(
            "SELECT card_id,payload FROM spine.event_staging "
            "WHERE tenant_id=%s AND literal=%s AND payload->>'request_id'=%s",
            (db_util.TENANT, "emergency_handoff.artifact_ratified",
             request_id)).fetchall()
        self.assertEqual(len(facts), 1)
        card, proof = facts[0]
        self.assertIsNone(card)
        self.assertEqual(proof["schema"], "emergency-handoff/v1")
        self.assertEqual(proof["scope"], "tenant")
        self.assertIs(proof["simulation"], True)
        self.assertEqual(proof["artifact_id"], artifact["artifact_id"])
        self.assertEqual(proof["artifact_sha256"],
                         artifact["artifact_sha256"])
        self.assertEqual(proof["_actor"],
                         {"type": "human", "ref": "dean-rivera"})
        self.assertEqual(proof["reason"], body["reason"])


# Cut-A observation correction (PR82): the original docstring predicted404.
# The actual authenticated POST reached assert201 and returned405 because the
# mounted GET-only SPA catchall was a PARTIAL method match. A private omission
# of only that catchall yielded404. Preserve the prediction and actual failure;
# no assertion or product routing was changed. Post201 SQL stayed unexecuted.

# PR87 scratch witness additions only. No project import or execution performed.
import hashlib
import base64
import sqlite3
import tempfile
import time
from contextlib import contextmanager, closing
from datetime import datetime, timezone
from pathlib import Path
from psycopg.conninfo import make_conninfo


def handoff_bytes(value):
    """Independent canonical oracle; never call the proposed producer encoder."""
    return json.dumps(value, sort_keys=True, separators=(',', ':'),
                      ensure_ascii=True, allow_nan=False).encode('utf-8')


def handoff_fixture(case):
    """Owned class DB; each test's IDs are fresh, artifact head read explicitly.

    Class lifecycle discards its whole fictional database. No immutable-row
    deletion, trigger disablement or inherited seed work from another class.
    Seed Meridian graph/operator are real migration seeds, not ratification SQL.
    """
    env = patch.dict(os.environ, SPINE_DATABASE_URL=db_util.DSN,
                     SPINE_TENANT_ID=db_util.TENANT,
                     SPINE_SESSION_SECRET='fictional-cut-b-secret')
    env.start()
    case.addCleanup(env.stop)
    case.client = TestClient(case.api.app, raise_server_exceptions=False)
    case.addCleanup(case.client.close)
    case.conn = psycopg.connect(db_util.DSN, autocommit=True)
    case.addCleanup(case.conn.close)
    case.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (db_util.TENANT,))


def handoff_login(case):
    response = case.client.post('/api/console/session/login', json={
        'handle': 'dean-rivera', 'password': 'meridian-sandbox'})
    case.assertEqual(response.status_code, 200, response.text)
    who = case.client.get('/api/console/session/whoami')
    case.assertEqual(who.status_code, 200, who.text)
    case.assertEqual(who.json()['handle'], 'dean-rivera')


def handoff_body(case):
    row = case.conn.execute('SELECT artifact_id FROM spine.emergency_handoff_heads '
                           'WHERE tenant_id=%s', (db_util.TENANT,)).fetchone()
    return {'request_id': str(uuid4()), 'replaces_artifact_id': str(row[0]) if row else None,
            'reason': 'Fictional safety exercise.', 'owner_handle': 'dean-rivera',
            'contacts': [{'contact_ref': 'fictional-safety-desk', 'endpoint': '555-0142'}],
            'template_id': 'fictional_referral_v1', 'mode': 'fake_auto'}


def handoff_ratify(case):
    handoff_login(case)
    body = handoff_body(case)
    response = case.client.post('/api/console/emergency-handoff/artifacts', json=body)
    case.assertEqual(response.status_code, 201, response.text)
    return body, response.json()


def handoff_fold(case):
    from packages.spine.store.fold import fold_staging
    out = fold_staging(case.conn, tenant_id=db_util.TENANT)
    return out


def handoff_chain(case, literal, *, card=None, artifact=None):
    query = ('SELECT seq,card_id,actor_type,actor_ref,payload,canonical_bytes,'
             'prev_hash,row_hash FROM spine.events WHERE tenant_id=%s AND literal=%s')
    args = [db_util.TENANT, literal]
    if card is not None:
        query += ' AND card_id=%s'; args.append(card)
    if artifact is not None:
        query += " AND payload->>'artifact_id'=%s"; args.append(artifact)
    rows = case.conn.execute(query + ' ORDER BY seq', args).fetchall()
    case.assertTrue(rows, (literal, card, artifact))
    for seq, cid, typ, ref, payload, raw, previous, digest in rows:
        envelope = {'tenant_id': db_util.TENANT, 'seq': seq,
                    'card_id': str(cid) if cid else None, 'literal': literal,
                    'actor': {'type': typ, 'ref': ref}, 'payload': payload}
        canonical = handoff_bytes(envelope)
        case.assertEqual(bytes(raw), canonical)
        case.assertEqual(bytes(digest), hashlib.sha256(
            (bytes(previous) if previous else b'') + canonical).digest())
        prior = case.conn.execute('SELECT row_hash FROM spine.events WHERE tenant_id=%s '
                                 'AND seq=%s', (db_util.TENANT, seq-1)).fetchone()
        case.assertEqual(bytes(previous) if previous else b'', bytes(prior[0]) if prior else b'')
    return rows


def handoff_web(case):
    # Alphabetic suffix avoids accidental digits tripping unrelated input guards.
    label = uuid4().hex.translate(str.maketrans('0123456789', 'ghijklmnop'))
    response = case.client.post('/api/reports', json={
        'content_text': 'There is a fire near the fictional library ' + label})
    case.assertEqual(response.status_code, 200, response.text)
    data = response.json()
    case.assertEqual(data['disposition'], 'admitted')
    case.assertIs(data['emergency_redirect'], True)
    report, card = data['report_id'], data['card_id']
    rendered = case.client.post('/api/reports/' + report + '/deflection-rendered')
    case.assertEqual(rendered.status_code, 200, rendered.text)
    case.assertEqual(rendered.json(), {'sealed': True, 'already_sealed': False})
    return report, card


def handoff_owned_fake(case):
    from packages.spine.triage.handoff_fake import initialize_fake_store, GovernedHandoffFake
    tmp = tempfile.TemporaryDirectory(prefix='fictional-handoff-')
    case.addCleanup(tmp.cleanup)
    folder = Path(tmp.name).resolve()
    store = str(uuid4())
    path = initialize_fake_store(folder, store_uuid=store)
    return path, GovernedHandoffFake(path, store_uuid=store)


@contextmanager
def handoff_named(case, constraint, state='23514'):
    # Savepoint only to isolate an expected rejection, never suppress setup error.
    with case.assertRaises(psycopg.Error) as got:
        with case.conn.transaction():
            yield
            case.conn.execute('SET CONSTRAINTS ALL IMMEDIATE')
    case.assertEqual(got.exception.sqlstate, state)
    case.assertEqual(got.exception.diag.constraint_name, constraint)


class GovernedHandoffCutBProducer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        handoff_fixture(self)

    _login_handoff = handoff_login
    _handoff_body = handoff_body
    _ratify_handoff = handoff_ratify

    def test_z_strict_body_refusals_are_not_artifacts(self):
        self._login_handoff()
        with self.conn.cursor() as cur:
            cur.execute('SELECT count(*) FROM spine.emergency_handoff_artifacts WHERE tenant_id=%s', (db_util.TENANT,))
            before = cur.fetchone()[0]
        body = self._handoff_body()
        malformed = [b'[]', b'null', b'{"request_id":"a","request_id":"b"}',
                     b'{"mode":NaN}', b'{"mode":Infinity}', b'{"mode":-Infinity}',
                     b'{"mode":1.25}', b'{"x":"\\ud800"}', b'{"x":"\\u0000"}', b'{' ]
        for raw in malformed:
            with self.subTest(raw=raw):
                response = self.client.post('/api/console/emergency-handoff/artifacts', content=raw,
                                            headers={'content-type': 'application/json'})
                self.assertEqual(response.status_code, 422, response.text)
        for key, bad in [('request_id', True), ('contacts', {}), ('contacts', []),
                         ('mode', 'real'), ('mode', True), ('template_id', 'freeform'),
                         ('owner_handle', ''), ('reason', '\u200b'), ('reason', ' '*10)]:
            with self.subTest(key=key, bad=bad):
                response = self.client.post('/api/console/emergency-handoff/artifacts', json={**body,key:bad})
                self.assertEqual(response.status_code, 422, response.text)
        with self.conn.cursor() as cur:
            cur.execute('SELECT count(*) FROM spine.emergency_handoff_artifacts WHERE tenant_id=%s', (db_util.TENANT,))
            self.assertEqual(cur.fetchone()[0], before)

    def test_z_all_new_routes_require_actual_session(self):
        self.client.cookies.clear()
        aid = str(uuid4())
        for method,path in [('post','/emergency-handoff/artifacts'),
            ('get',f'/emergency-handoff/artifacts/{aid}'),
            ('post',f'/emergency-handoff/artifacts/{aid}/revoke'),
            ('get','/emergency-handoffs'),('get',f'/cards/{aid}/emergency-handoff'),
            ('post',f'/emergency-handoffs/{aid}/claim')]:
            with self.subTest(path=path):
                response = getattr(self.client,method)('/api/console'+path)
                self.assertEqual(response.status_code,401,response.text)

    def test_z_saved_artifact_waits_for_actual_fold_and_independent_chain_binding(self):
        import hashlib
        from packages.spine.store.fold import fold_staging
        from packages.spine.triage.handoff import load_authority, HandoffRefused
        body, result = self._ratify_handoff()
        aid = result['artifact_id']
        self.assertNotIn('proof_status', result)  # PR85: POST fields conserved.
        read = self.client.get('/api/console/emergency-handoff/artifacts/'+aid)
        self.assertEqual(read.status_code,200,read.text)
        self.assertEqual(read.json()['effective_status'],'valid')
        self.assertEqual(read.json()['proof_status'],'pending')
        with self.assertRaises(HandoffRefused) as pending:
            load_authority(self.conn,tenant_id=db_util.TENANT,artifact_id=aid)
        self.assertEqual(pending.exception.code,'artifact_proof_pending')
        folded = fold_staging(self.conn, tenant_id=db_util.TENANT)
        self.assertGreater(folded['sealed'],0)
        with self.conn.cursor() as cur:
            cur.execute('SELECT to_jsonb(a) FROM spine.emergency_handoff_artifacts a WHERE tenant_id=%s AND artifact_id=%s', (db_util.TENANT,aid))
            artifact = cur.fetchone()[0]
            cur.execute("SELECT seq,card_id,actor_type,actor_ref,payload,canonical_bytes,prev_hash,row_hash FROM spine.events WHERE tenant_id=%s AND literal='emergency_handoff.artifact_ratified' AND payload->>'artifact_id'=%s", (db_util.TENANT,aid))
            rows = cur.fetchall()
        self.assertEqual(len(rows),1)
        seq,card,typ,ref,payload,raw,previous,digest = rows[0]
        self.assertIsNone(card)
        self.assertEqual((typ,ref),('human','dean-rivera'))
        self.assertEqual(payload,{k:v for k,v in artifact['ratification_proof'].items() if k!='_actor'})
        envelope={'tenant_id':db_util.TENANT,'seq':seq,'card_id':None,
                  'literal':'emergency_handoff.artifact_ratified',
                  'actor':{'type':typ,'ref':ref},'payload':payload}
        independent=json.dumps(envelope,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
        self.assertEqual(bytes(raw),independent)
        self.assertEqual(bytes(digest),hashlib.sha256((bytes(previous) if previous else b'')+independent).digest())
        authority=load_authority(self.conn,tenant_id=db_util.TENANT,artifact_id=aid)
        self.assertEqual(authority.artifact_id,aid)
        self.assertEqual(self.client.get('/api/console/emergency-handoff/artifacts/'+aid).json()['proof_status'],'sealed')
        # These are local-chain facts; this witness creates no external anchor.

    def test_z_replay_is_original_committed_response_even_after_revocation(self):
        body,result=self._ratify_handoff()
        aid=result['artifact_id']
        replay=self.client.post('/api/console/emergency-handoff/artifacts',json=body)
        self.assertEqual(replay.status_code,200,replay.text)
        self.assertEqual(replay.json(),result)
        changed=self.client.post('/api/console/emergency-handoff/artifacts',json={**body,'reason':'Different fictional act.'})
        self.assertEqual(changed.status_code,409,changed.text)
        self.assertEqual(changed.json()['detail']['code'],'request_conflict')
        request={'request_id':str(uuid4()),'reason':'End this fictional exercise.'}
        revoked=self.client.post('/api/console/emergency-handoff/artifacts/'+aid+'/revoke',json=request)
        self.assertEqual(revoked.status_code,200,revoked.text)
        repeated=self.client.post('/api/console/emergency-handoff/artifacts/'+aid+'/revoke',json=request)
        self.assertEqual(repeated.status_code,200,repeated.text)
        self.assertTrue(repeated.json()['already_recorded'])
        self.assertEqual(repeated.json()['revoked_at'],revoked.json()['revoked_at'])
        replay=self.client.post('/api/console/emergency-handoff/artifacts',json=body)
        self.assertEqual(replay.status_code,200,replay.text)
        self.assertEqual(replay.json(),result)
        self.assertEqual(self.client.get('/api/console/emergency-handoff/artifacts/'+aid).json()['effective_status'],'revoked')

    def test_z_app_role_refuses_missing_actor_and_preserves_immutable_artifact(self):
        body,result=self._ratify_handoff()
        aid=result['artifact_id']
        with self.conn.transaction(),self.conn.cursor() as cur:
            cur.execute('SET LOCAL ROLE spine_app')
            with self.assertRaises(psycopg.errors.CheckViolation) as immutable:
                with self.conn.transaction():
                    cur.execute('UPDATE spine.emergency_handoff_artifacts SET owner_handle=%s WHERE tenant_id=%s AND artifact_id=%s', ('machine',db_util.TENANT,aid))
            self.assertEqual(immutable.exception.diag.constraint_name,'eh_immutable')
            fresh=self._handoff_body()
            request={'action':'ratify','tenant_id':db_util.TENANT,'actor_id':str(uuid4()),'body':fresh,
                     'graph_release_ref': result['graph_release_ref']}
            with self.assertRaises(psycopg.errors.CheckViolation) as absent:
                with self.conn.transaction():
                    cur.execute("SELECT set_config('app.handoff_actor_id','',true)")
                    cur.execute('INSERT INTO spine.emergency_handoff_artifacts(tenant_id,request_id,request_snapshot) VALUES(%s,%s,%s)',(db_util.TENANT,fresh['request_id'],json.dumps(request)))
            self.assertEqual(absent.exception.diag.constraint_name,'eh_actor')
            cur.execute('SELECT owner_handle FROM spine.emergency_handoff_artifacts WHERE tenant_id=%s AND artifact_id=%s',(db_util.TENANT,aid))
            self.assertEqual(cur.fetchone()[0],'dean-rivera')

    def test_z_loader_refuses_an_explicit_machine_counterexample_after_folding(self):
        from packages.spine.store.fold import fold_staging
        from packages.spine.triage.handoff import load_authority,HandoffRefused
        _,result=self._ratify_handoff()
        aid=result['artifact_id']
        with self.conn.cursor() as cur:
            cur.execute('SELECT ratification_proof FROM spine.emergency_handoff_artifacts WHERE tenant_id=%s AND artifact_id=%s',(db_util.TENANT,aid))
            forged={**cur.fetchone()[0],'_actor':{'type':'system_job','ref':'fictional-counterexample'}}
            cur.execute("INSERT INTO spine.event_staging(tenant_id,literal,payload) VALUES(%s,'emergency_handoff.artifact_ratified',%s)",(db_util.TENANT,json.dumps(forged)))
        fold_staging(self.conn,tenant_id=db_util.TENANT)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.events WHERE tenant_id=%s AND literal='emergency_handoff.artifact_ratified' AND actor_type='system_job' AND payload->>'artifact_id'=%s",(db_util.TENANT,aid))
            self.assertEqual(cur.fetchone()[0],1)
        with self.assertRaises(HandoffRefused) as refused:
            load_authority(self.conn,tenant_id=db_util.TENANT,artifact_id=aid)
        self.assertEqual(refused.exception.code,'artifact_proof_refused')

    def test_z_nested_transaction_refusal_does_not_commit_callers_work(self):
        from packages.spine.triage.handoff import load_authority,HandoffRefused
        _,result=self._ratify_handoff()
        with self.conn.transaction():
            with self.assertRaises(HandoffRefused) as refused:
                load_authority(self.conn,tenant_id=db_util.TENANT,artifact_id=result['artifact_id'])
            self.assertEqual(refused.exception.code,'connection_contract')
            self.assertEqual(self.conn.info.transaction_status,psycopg.pq.TransactionStatus.INTRANS)

    def test_z_actual_app_role_can_commit_route_artifact_and_read_its_pending_proof(self):
        from psycopg.conninfo import make_conninfo
        restricted = make_conninfo(db_util.DSN, options='-c role=spine_app')
        with patch.dict(os.environ, SPINE_DATABASE_URL=restricted):
            body,result=self._ratify_handoff()
            read=self.client.get('/api/console/emergency-handoff/artifacts/'+result['artifact_id'])
            self.assertEqual(read.status_code,200,read.text)
            self.assertEqual(read.json()['proof_status'],'pending')
        with psycopg.connect(restricted,autocommit=True) as observer:
            observer.execute("SELECT set_config('app.tenant_id',%s,false)",(db_util.TENANT,))
            role=observer.execute('SELECT current_user').fetchone()[0]
            self.assertEqual(role,'spine_app')
            count=observer.execute('SELECT count(*) FROM spine.emergency_handoff_artifacts WHERE tenant_id=%s AND artifact_id=%s',(db_util.TENANT,result['artifact_id'])).fetchone()[0]
            self.assertEqual(count,1)
            observer.execute("SELECT set_config('app.tenant_id',%s,false)",(str(uuid4()),))
            count=observer.execute('SELECT count(*) FROM spine.emergency_handoff_artifacts WHERE artifact_id=%s',(result['artifact_id'],)).fetchone()[0]
            self.assertEqual(count,0)

    def test_z_independent_canonical_snapshot_and_unicode_request(self):
        import hashlib
        self._login_handoff()
        body=self._handoff_body()
        body['reason']='Fictional café and lantern \U0001f3ee exercise.'
        response=self.client.post('/api/console/emergency-handoff/artifacts',json=body)
        self.assertEqual(response.status_code,201,response.text)
        aid=response.json()['artifact_id']
        with self.conn.cursor() as cur:
            cur.execute('SELECT artifact_snapshot,artifact_canonical_hex,artifact_sha256,request_snapshot,request_canonical_hex,graph_release_ref FROM spine.emergency_handoff_artifacts WHERE tenant_id=%s AND artifact_id=%s',(db_util.TENANT,aid))
            snap,hexed,digest,request,request_hex,graph=cur.fetchone()
        encode=lambda value: json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()
        self.assertEqual(bytes.fromhex(hexed),encode(snap))
        self.assertEqual(digest,hashlib.sha256(encode(snap)).hexdigest())
        self.assertEqual(bytes.fromhex(request_hex),encode(request))
        self.assertEqual(request['graph_release_ref'],graph)
        self.assertEqual(request['body'],body)

    def test_z_settings_are_exact_immutable_global_data_and_tenant_relations_force_rls(self):
        wanted={'first_deadline_seconds':60,'next_contact_seconds':60,'artifact_validity_seconds':604800,
                'lease_seconds':10,'permit_entry_seconds':10,'callback_budget_ms':1000,
                'queue_age_seconds':60,'rolling_window_seconds':60,'reservation_horizon_seconds':70,
                'max_starts':10,'batch_limit':20,'lock_timeout_ms':250,'statement_timeout_ms':2000,'fake_busy_timeout_ms':100}
        tables=['emergency_handoff_artifacts','emergency_handoff_heads','emergency_handoff_revocations',
                'emergency_handoffs','emergency_handoff_attempts','emergency_handoff_outbox','emergency_handoff_permits']
        with self.conn.cursor() as cur:
            cur.execute('SELECT version,provisional,settings FROM spine.emergency_handoff_settings')
            settings_rows=cur.fetchall()
            self.assertEqual(settings_rows,[(1,True,wanted)])
            self.assertTrue(all(type(value) is int for value in settings_rows[0][2].values()))
            cur.execute("SELECT relname,relrowsecurity,relforcerowsecurity FROM pg_class WHERE relnamespace='spine'::regnamespace AND relname=ANY(%s)",(tables,))
            rows=cur.fetchall()
            self.assertEqual({row[0] for row in rows},set(tables))
            self.assertTrue(all(row[1] and row[2] for row in rows))
            for sql in ['UPDATE spine.emergency_handoff_settings SET provisional=false WHERE version=1',
                        'DELETE FROM spine.emergency_handoff_settings WHERE version=1']:
                with self.subTest(sql=sql):
                    with self.assertRaises(psycopg.errors.CheckViolation) as refused:
                        with self.conn.transaction():cur.execute(sql)
                    self.assertEqual(refused.exception.diag.constraint_name,'eh_immutable')

    def test_body_uuid_spelling_is_canonical_before_replay(self):
        self._login_handoff()
        body = self._handoff_body()
        body['request_id'] = 'abcdefab-cdef-4abc-8def-abcdefabcdef'
        for alternate in (body['request_id'].upper(), UUID(body['request_id']).hex,
                          '{' + body['request_id'] + '}'):
            with self.subTest(alternate=alternate):
                self.assertNotEqual(alternate, body['request_id'])
                r = self.client.post('/api/console/emergency-handoff/artifacts',
                                     json={**body, 'request_id': alternate})
                self.assertEqual(r.status_code, 422, r.text)
        good = self.client.post('/api/console/emergency-handoff/artifacts', json=body)
        self.assertEqual(good.status_code, 201, good.text)
        next_body = self._handoff_body()
        for alternate in (UUID(next_body['replaces_artifact_id']).hex,
                          '{' + next_body['replaces_artifact_id'] + '}'):
            r = self.client.post('/api/console/emergency-handoff/artifacts',
                                 json={**next_body, 'replaces_artifact_id': alternate})
            self.assertEqual(r.status_code, 422, r.text)
        self.assertEqual(self.client.post('/api/console/emergency-handoff/artifacts',
                         json=next_body).status_code, 201)

    def test_extra_actor_tenant_and_nested_duplicate_keys_refuse(self):
        self._login_handoff()
        body = self._handoff_body()
        for extra in ({'tenant_id': str(uuid4())}, {'actor': 'dean-rivera'},
                      {'ratified_by': 'dean-rivera'}, {'graph_release_ref': 'caller-graph'}):
            r = self.client.post('/api/console/emergency-handoff/artifacts', json={**body, **extra})
            self.assertEqual(r.status_code, 422, r.text)
        raw = handoff_bytes(body).replace(b'"endpoint":"555-0142"',
                 b'"endpoint":"555-0142","endpoint":"555-0143"')
        self.assertNotEqual(raw, handoff_bytes(body))
        self.assertEqual(self.client.post('/api/console/emergency-handoff/artifacts',
            content=raw, headers={'content-type': 'application/json'}).status_code, 422)
        self.assertEqual(self.client.post('/api/console/emergency-handoff/artifacts',
                                         json=body).status_code, 201)

    def test_strict_contact_template_and_reason_boundaries(self):
        self._login_handoff()
        body = self._handoff_body()
        bads = [{'contacts': [{'contact_ref': 'fictional-desk', 'endpoint': 5550142}]},
                {'contacts': [{'contact_ref': 'fictional-desk', 'endpoint': True}]},
                {'contacts': [{'contact_ref': 'fictional-desk', 'endpoint': '555-0142', 'extra': 1}]},
                {'contacts': body['contacts'] * 2}, {'contacts': body['contacts'] * 5},
                {'template_id': 'fictional_referral_v2'}, {'reason': 'x' * 513},
                {'reason': None}, {'reason': '\u200b'}, {'mode': 1.0}]
        for bad in bads:
            with self.subTest(bad=bad):
                r = self.client.post('/api/console/emergency-handoff/artifacts', json={**body, **bad})
                self.assertEqual(r.status_code, 422, r.text)
        r = self.client.post('/api/console/emergency-handoff/artifacts', json={**body, 'reason': 'x'*512})
        self.assertEqual(r.status_code, 201, r.text)

    def test_disabled_session_and_unavailable_owner_do_not_ratify(self):
        self._login_handoff()
        body = self._handoff_body()
        with self.conn.transaction():
            self.conn.execute('UPDATE spine.operators SET active=false WHERE tenant_id=%s AND handle=%s',
                              (db_util.TENANT, 'dean-rivera'))
        try:
            r = self.client.post('/api/console/emergency-handoff/artifacts', json=body)
            self.assertEqual(r.status_code, 401, r.text)
        finally:
            self.conn.execute('UPDATE spine.operators SET active=true WHERE tenant_id=%s AND handle=%s',
                              (db_util.TENANT, 'dean-rivera'))
        self._login_handoff()
        r = self.client.post('/api/console/emergency-handoff/artifacts',
                             json={**body, 'owner_handle': 'fictional-nobody'})
        self.assertEqual(r.status_code, 409, r.text)
        self.assertEqual(r.json()['detail']['code'], 'owner_unavailable')
        self.assertEqual(self.client.post('/api/console/emergency-handoff/artifacts', json=body).status_code, 201)

    def test_stale_head_conflict_leaves_original_head_and_proof(self):
        _, first = self._ratify_handoff()
        stale = self._handoff_body()
        _, second = self._ratify_handoff()
        r = self.client.post('/api/console/emergency-handoff/artifacts', json=stale)
        self.assertEqual(r.status_code, 409, r.text)
        self.assertEqual(r.json()['detail']['code'], 'artifact_head_changed')
        head = self.conn.execute('SELECT artifact_id FROM spine.emergency_handoff_heads WHERE tenant_id=%s',
                                 (db_util.TENANT,)).fetchone()[0]
        self.assertEqual(str(head), second['artifact_id'])
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s "
            "AND payload->>'request_id'=%s", (db_util.TENANT, stale['request_id'])).fetchone()[0], 0)
        self.assertEqual(self.client.get('/api/console/emergency-handoff/artifacts/'+first['artifact_id']).status_code, 200)

    def test_unknown_ids_and_invalid_list_selection_are_typed(self):
        self._login_handoff()
        for path in ('/emergency-handoff/artifacts/', '/cards/'):
            suffix = '/emergency-handoff' if path == '/cards/' else ''
            r = self.client.get('/api/console'+path+str(uuid4())+suffix)
            self.assertEqual(r.status_code, 404, r.text)
            self.assertEqual(r.json()['detail']['code'], 'not_found')
        for query in ('limit=0', 'limit=101', 'limit=true', 'limit=1.0', 'limit=01',
                      'scope=secret', 'cursor=!!!'):
            r = self.client.get('/api/console/emergency-handoffs?'+query)
            self.assertEqual(r.status_code, 422, r.text)
        r = self.client.get('/api/console/emergency-handoffs?scope=all&limit=1')
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(set(r.json()), {'items', 'next_cursor'})

    def test_acquisition_failure_is_typed_separately_from_body_sql_failure(self):
        # Isolated fault injection, not evidence for real network unavailability.
        from packages.spine.api import console_api
        self._login_handoff()
        body = self._handoff_body()
        class AcquisitionFailure:
            def __enter__(self):
                raise psycopg.OperationalError('fictional acquisition')
            def __exit__(self, *args):
                return False
        # Target this route's connection boundary, not the shared psycopg module:
        # session authentication must still obtain its own ordinary connection.
        with patch.object(console_api, '_conn', return_value=AcquisitionFailure()):
            r = self.client.post('/api/console/emergency-handoff/artifacts', json=body)
        self.assertEqual(r.status_code, 503, r.text)
        self.assertEqual(r.json()['detail']['code'], 'temporarily_unavailable')
        self.assertNotIn('nothing was written', r.text.lower())
        def actual_statement_error(conn, **unused):
            conn.execute("DO $$ BEGIN RAISE EXCEPTION USING ERRCODE='57014', MESSAGE='fictional bounded cancellation'; END $$")
        with patch.object(console_api.governed_handoff, 'ratify_artifact', side_effect=actual_statement_error):
            r = self.client.post('/api/console/emergency-handoff/artifacts', json=body)
        self.assertEqual(r.status_code, 503, r.text)
        self.assertEqual(r.json()['detail']['code'], 'temporarily_unavailable')
        self.assertEqual(self.client.post('/api/console/emergency-handoff/artifacts', json=body).status_code, 201)

    def test_app_actor_absent_disabled_wrong_tenant_and_machine_are_named(self):
        _, valid = self._ratify_handoff()
        actor = self.conn.execute('SELECT operator_id FROM spine.operators WHERE tenant_id=%s AND handle=%s',
                                  (db_util.TENANT, 'dean-rivera')).fetchone()[0]
        disabled, foreign_tenant, foreign = str(uuid4()), str(uuid4()), str(uuid4())
        self.conn.execute('INSERT INTO spine.operators(tenant_id,operator_id,handle,display_name,password_hash,active) '
            "VALUES(%s,%s,%s,'Fictional Disabled Operator',crypt('meridian-sandbox',gen_salt('bf')),false)",
            (db_util.TENANT,disabled,'fictional-disabled-'+uuid4().hex[:8]))
        self.conn.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) '
            "VALUES(%s,%s,'Fictional Foreign Campus',true)",
            (foreign_tenant,'fictional-foreign-'+uuid4().hex[:8]))
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)",(foreign_tenant,))
        try:
            self.conn.execute('INSERT INTO spine.operators(tenant_id,operator_id,handle,display_name,password_hash) '
                "VALUES(%s,%s,%s,'Fictional Foreign Operator',crypt('meridian-sandbox',gen_salt('bf')))",
                (foreign_tenant,foreign,'fictional-foreign-'+uuid4().hex[:8]))
            self.assertEqual(self.conn.execute('SELECT active FROM spine.operators WHERE operator_id=%s',
                                               (foreign,)).fetchone()[0],True)
        finally:
            self.conn.execute("SELECT set_config('app.tenant_id',%s,false)",(db_util.TENANT,))
        self.assertEqual(self.conn.execute('SELECT active FROM spine.operators WHERE operator_id=%s',
                                           (disabled,)).fetchone()[0],False)
        for declared in ('', 'system_job/emergency_handoff_worker', str(uuid4()), disabled, foreign):
            with self.subTest(declared=declared), self.conn.transaction():
                self.conn.execute('SET LOCAL ROLE spine_app')
                self.conn.execute("SELECT set_config('app.handoff_actor_id',%s,true)", (declared,))
                body = self._handoff_body()
                request = {'action':'ratify','tenant_id':db_util.TENANT,'actor_id':str(actor),
                           'body':body,'graph_release_ref':valid['graph_release_ref']}
                with handoff_named(self, 'eh_actor'):
                    self.conn.execute('INSERT INTO spine.emergency_handoff_artifacts '
                        '(tenant_id,request_id,request_snapshot) VALUES(%s,%s,%s)',
                        (db_util.TENANT, body['request_id'], json.dumps(request)))
        # No claim that a copied real active actor ID is cryptographic HTTP proof.
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            self.conn.execute("SELECT set_config('app.handoff_actor_id',%s,true)", (str(actor),))
            body = self._handoff_body()
            request = {'action':'ratify','tenant_id':db_util.TENANT,'actor_id':str(actor),
                       'body':body,'graph_release_ref':valid['graph_release_ref']}
            row = self.conn.execute('INSERT INTO spine.emergency_handoff_artifacts '
                '(tenant_id,request_id,request_snapshot) VALUES(%s,%s,%s) RETURNING ratified_by',
                (db_util.TENANT, body['request_id'], json.dumps(request))).fetchone()
            self.assertEqual(row[0], 'dean-rivera')
        # This is a valid direct SQL declaration control, expressly NOT human authentication evidence.

    def test_missing_actor_quarantines_explicit_machine_folds_and_read_refuses(self):
        _, result = self._ratify_handoff()
        aid = result['artifact_id']
        proof = self.conn.execute('SELECT ratification_proof FROM spine.emergency_handoff_artifacts '
            'WHERE tenant_id=%s AND artifact_id=%s', (db_util.TENANT, aid)).fetchone()[0]
        absent = {k:v for k,v in proof.items() if k != '_actor'}
        sid = self.conn.execute('INSERT INTO spine.event_staging(tenant_id,literal,payload) '
            "VALUES(%s,'emergency_handoff.artifact_ratified',%s) RETURNING staging_id",
            (db_util.TENANT, json.dumps(absent))).fetchone()[0]
        handoff_fold(self)
        q = self.conn.execute("SELECT count(*) FROM spine.staging_quarantine WHERE tenant_id=%s "
            "AND staging_row->>'staging_id'=%s", (db_util.TENANT, str(sid))).fetchone()[0]
        self.assertEqual(q, 1)
        read = self.client.get('/api/console/emergency-handoff/artifacts/'+aid)
        self.assertEqual(read.status_code, 200, read.text)
        self.assertEqual(read.json()['proof_status'], 'refused')

    def test_connection_modes_refuse_without_changing_caller_transaction(self):
        from packages.spine.triage.handoff import load_authority, HandoffRefused
        _, result = self._ratify_handoff()
        for isolation in ('REPEATABLE READ', 'SERIALIZABLE'):
            with self.subTest(isolation=isolation), psycopg.connect(db_util.DSN, autocommit=True) as conn:
                conn.execute("SELECT set_config('app.tenant_id',%s,false)", (db_util.TENANT,))
                conn.execute('SET default_transaction_isolation TO '+"'"+isolation+"'")
                with self.assertRaises(HandoffRefused) as got:
                    load_authority(conn, tenant_id=db_util.TENANT, artifact_id=result['artifact_id'])
                self.assertEqual(got.exception.code, 'connection_contract')
                self.assertEqual(conn.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)
        with psycopg.connect(db_util.DSN, autocommit=False) as conn:
            with self.assertRaises(HandoffRefused) as got:
                load_authority(conn, tenant_id=db_util.TENANT, artifact_id=result['artifact_id'])
            self.assertEqual(got.exception.code, 'connection_contract')
            self.assertEqual(conn.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)


class GovernedHandoffCutBWalking(unittest.TestCase):
    """One fresh class, one selected walking RED after B prerequisites pass.

    Worker signature is incumbent. No future sweep API. Until product B is
    present, failed setup/import/authority/fake checks are NOT the target RED.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        handoff_fixture(self)

    def test_cut_b_ready_folded_authority_requires_first_fake_receipt(self):
        from packages.spine.worker import beat
        from packages.spine.triage.handoff import load_authority
        # Fresh class fixture: ordinary rail traffic cannot explain fake activity.
        for table in ('notices', 'outbox', 'emergency_handoff_attempts'):
            self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.'+table+
                ' WHERE tenant_id=%s', (db_util.TENANT,)).fetchone()[0], 0, table)
        report, card = handoff_web(self)
        stage = self.conn.execute("SELECT staging_id,staging_seq,created_at,payload FROM spine.event_staging "
            "WHERE tenant_id=%s AND card_id=%s AND literal='redirect.contact_attempted'",
            (db_util.TENANT, card)).fetchall()
        self.assertEqual(len(stage), 1)
        self.assertEqual(stage[0][3], {'surface':'member_web','report_ref':report,
            '_actor':{'type':'system_job','ref':'member_web_surface'}})
        handoff_fold(self)
        predecessor = handoff_chain(self, 'redirect.contact_attempted', card=card)
        deflection = handoff_chain(self, 'redirect.deflection_sealed', card=card)
        self.assertEqual(len(predecessor), 1)
        self.assertEqual(predecessor[0][2:5], ('system_job','member_web_surface',
                                            {'surface':'member_web','report_ref':report}))
        self.assertLess(deflection[0][0], predecessor[0][0])
        self.assertEqual(self.conn.execute('SELECT source_channel FROM spine.reports WHERE tenant_id=%s '
            'AND card_id=%s AND report_id=%s', (db_util.TENANT, card, report)).fetchone()[0], 'member_web')
        _, artifact = handoff_ratify(self)
        before = self.client.get('/api/console/emergency-handoff/artifacts/'+artifact['artifact_id'])
        self.assertEqual(before.json()['proof_status'], 'pending')
        handoff_fold(self)
        proof = handoff_chain(self, 'emergency_handoff.artifact_ratified', artifact=artifact['artifact_id'])
        self.assertEqual(len(proof), 1)
        self.assertIsNone(proof[0][1])
        self.assertEqual(proof[0][2:4], ('human','dean-rivera'))
        self.assertEqual(proof[0][4]['artifact_sha256'], artifact['artifact_sha256'])
        ready = self.client.get('/api/console/emergency-handoff/artifacts/'+artifact['artifact_id'])
        self.assertEqual(ready.status_code, 200, ready.text)
        self.assertEqual((ready.json()['effective_status'],ready.json()['proof_status']), ('valid','sealed'))
        authority = load_authority(self.conn, tenant_id=db_util.TENANT, artifact_id=artifact['artifact_id'])
        self.assertEqual(authority.artifact_id, artifact['artifact_id'])
        path, fake = handoff_owned_fake(self)
        with closing(sqlite3.Connection(path)) as observer:
            self.assertEqual(observer.execute('SELECT count(*) FROM receipts').fetchone()[0], 0)
            self.assertEqual(observer.execute('SELECT count(*) FROM calls').fetchone()[0], 0)
        result = beat(self.conn, tenant_id=db_util.TENANT, adapter=fake,
                      claimant='fictional-handoff-walking')
        self.assertEqual(result['errors'], {}, result)
        self.assertIn('unconfigured', result['understanding'])
        self.assertIn('unconfigured', result['page'])
        self.assertIn('chain', result)  # folds even with sign=None
        with closing(sqlite3.Connection(path)) as observer:
            rows = observer.execute('SELECT attempt_id,request,receipt FROM receipts WHERE tenant_id=?',
                                    (db_util.TENANT,)).fetchall()
            calls = observer.execute("SELECT count(*) FROM calls WHERE observation='accepted'").fetchone()[0]
        print('CUT_B_BEFORE_TARGET_ASSERTION', json.dumps({
            'authority_ready':True,'predecessor_seq':predecessor[0][0],
            'worker_result':result,'receipt_count':len(rows),'accepted_calls':calls}, default=str), flush=True)
        # Meaningful B RED target: actual incumbent beat ran, ready setup held,
        # no ordinary work was present; it produced zero governed acceptances.
        self.assertEqual(len(rows), 1, 'Ready governed work needs its first durable fake receipt')
        self.assertEqual(calls, 1)
        attempt_id, request_bytes, receipt_bytes = rows[0]
        request, receipt = json.loads(request_bytes), json.loads(receipt_bytes)
        self.assertEqual(request['artifact_id'], artifact['artifact_id'])
        self.assertEqual(request['artifact_sha256'], artifact['artifact_sha256'])
        self.assertEqual(request['rendered_text'], f'Fictional emergency handoff for card {card}; report {report}. Use the campus manual safety protocol.')
        self.assertEqual(receipt['outcome'], 'accepted')
        self.assertEqual(receipt['receipt_sha256'], hashlib.sha256(handoff_bytes(
            {k:v for k,v in receipt.items() if k!='receipt_sha256'})).hexdigest())
        governed = self.conn.execute("SELECT payload FROM spine.event_staging WHERE tenant_id=%s "
            "AND card_id=%s AND literal='redirect.contact_attempted' AND payload->>'variant'='governed_staff_fake'",
            (db_util.TENANT, card)).fetchall()
        self.assertEqual(len(governed), 1)
        payload = governed[0][0]
        self.assertEqual(payload['attempt_id'], attempt_id)
        self.assertEqual(payload['receipt_sha256'], receipt['receipt_sha256'])
        self.assertEqual(payload['predecessor_seq'], predecessor[0][0])
        self.assertEqual(payload['predecessor_row_hash'], bytes(predecessor[0][7]).hex())
        self.assertNotIn('surface', payload)
        self.assertEqual(self.conn.execute('SELECT overlay FROM spine.cards WHERE tenant_id=%s AND card_id=%s',
            (db_util.TENANT, card)).fetchone()[0], 'contact_attempted')
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.notices WHERE tenant_id=%s',
            (db_util.TENANT,)).fetchone()[0], 0)
