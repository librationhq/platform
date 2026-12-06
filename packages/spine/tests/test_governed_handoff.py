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
    rendered = case.client.post('/api/reports/' + report + '/deflection-rendered',
                                json={'render_token': data['render_token']})
    case.assertEqual(rendered.status_code, 200, rendered.text)
    case.assertEqual(rendered.json(), {'sealed': True, 'already_sealed': False})
    return report, card


def handoff_owned_fake(case):
    from packages.spine.triage.handoff_fake import initialize_fake_store, GovernedHandoffFake
    tmp = tempfile.TemporaryDirectory(prefix='fictional-handoff-')
    case.addCleanup(tmp.cleanup)
    folder = Path(tmp.name).resolve()
    held = tempfile.TemporaryDirectory(prefix='fictional-handoff-enrollment-')
    case.addCleanup(held.cleanup)
    enrollment = Path(held.name).resolve() / 'enrollment.json'
    path, store = initialize_fake_store(folder, enrollment=enrollment)
    return path, GovernedHandoffFake(path, store_uuid=store, enrollment=enrollment)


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
        # Issue 1075 (DD-021): ~~'valid'~~ while the proof is pending; the
        # runtime makes no attempt until it is sealed, and the read says so.
        self.assertEqual(read.json()['effective_status'],'artifact_proof_pending')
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

    def test_z_replay_revoked_at_is_first_response_text_on_a_trailing_zero_instant(self):
        """Door 4655's A3, witnessed by maker 4660 on 2026-09-29.

        The first revoke response formats the stored instant with isoformat()
        (six digits); a replay that returned to_jsonb's text dropped trailing
        zeros, so it differed whenever the microseconds ended in zero. The
        instant is stamped by the trigger from clock_timestamp() and cannot be
        chosen without a clock override, a trigger bypass or a database mock,
        so this loops the real route over fresh fictional revocations until the
        stored microseconds end in zero (and are not zero, where both texts
        drop the fraction). One attempt hits with p = 0.1 - 1e-6, about 0.1;
        the bound of 100 is reached with (1 - p)**100, about 0.9**100 = 2.7e-5
        (60 would leave 0.0018, a flake the oracle would own), and reaching it
        is a failure that says so, never a skip. Expected attempts are about
        10 under either bound, so the higher bound costs nothing on average.
        """
        self._login_handoff()
        for attempt in range(100):
            ratified=self.client.post('/api/console/emergency-handoff/artifacts',json=self._handoff_body())
            self.assertEqual(ratified.status_code,201,ratified.text)
            aid=ratified.json()['artifact_id']
            path='/api/console/emergency-handoff/artifacts/'+aid+'/revoke'
            request={'request_id':str(uuid4()),'reason':'End this fictional exercise.'}
            first=self.client.post(path,json=request)
            self.assertEqual(first.status_code,200,first.text)
            replay=self.client.post(path,json=request)
            self.assertEqual(replay.status_code,200,replay.text)
            stored=self.conn.execute('SELECT revoked_at FROM spine.emergency_handoff_revocations '
                                     'WHERE tenant_id=%s AND artifact_id=%s',(db_util.TENANT,aid)).fetchone()[0]
            self.assertEqual(first.json()['revoked_at'],stored.astimezone(timezone.utc).isoformat())
            self.assertIs(replay.json()['already_recorded'],True)
            self.assertEqual({**replay.json(),'already_recorded':False},first.json(),(attempt,stored))
            if stored.microsecond%10==0 and stored.microsecond:
                return
        self.fail('bound reached: 100 fictional revocations, none with trailing-zero microseconds')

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
            proof=cur.fetchone()[0]
            forged={**proof,'_actor':{'type':'system_job','ref':'fictional-counterexample'}}
            body={k:v for k,v in proof.items() if k!='_actor'}
            cur.execute('SELECT coalesce(max(seq),0)+1000 FROM spine.events WHERE tenant_id=%s',(db_util.TENANT,))
            next_seq=cur.fetchone()[0]
        # 0153 (#2177): forged machine actor is refused at both staging and sealed-event boundaries.
        with handoff_named(self,'eh_artifact_staging_guard'):
            self.conn.execute("INSERT INTO spine.event_staging(tenant_id,literal,payload) VALUES(%s,'emergency_handoff.artifact_ratified',%s)",(db_util.TENANT,json.dumps(forged)))
        with handoff_named(self,'eh_artifact_event_guard'):
            self.conn.execute(
                "INSERT INTO spine.events(tenant_id,seq,card_id,literal,actor_type,actor_ref,payload,canonical_bytes,row_hash) "
                "VALUES(%s,%s,NULL,'emergency_handoff.artifact_ratified','system_job','fictional-counterexample',%s,decode('00','hex'),decode('00','hex'))",
                (db_util.TENANT,next_seq,json.dumps(body)))
        fold_staging(self.conn,tenant_id=db_util.TENANT)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.events WHERE tenant_id=%s AND literal='emergency_handoff.artifact_ratified' AND actor_type='system_job' AND payload->>'artifact_id'=%s",(db_util.TENANT,aid))
            self.assertEqual(cur.fetchone()[0],0)
            cur.execute("SELECT staging_id FROM spine.event_staging WHERE tenant_id=%s AND literal='emergency_handoff.artifact_ratified' AND payload->>'artifact_id'=%s",(db_util.TENANT,aid))
            sid=cur.fetchone()[0]
        # Legitimate artifact remains usable (1-row DoS blocked).
        auth=load_authority(self.conn,tenant_id=db_util.TENANT,artifact_id=aid)
        self.assertEqual(auth.artifact_id,aid)
        # Quarantine reference still drives loader refusal (artifact_proof_refused).
        self.conn.execute(
            "INSERT INTO spine.staging_quarantine(tenant_id,staging_row,reason) VALUES(%s,%s::jsonb,'fictional-quarantine-witness')",
            (db_util.TENANT,json.dumps({'staging_id':str(sid),'literal':'emergency_handoff.artifact_ratified','payload':proof})))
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
        # 0153 (#2177): missing _actor on artifact_ratified is refused at staging.
        with handoff_named(self, 'eh_artifact_staging_guard'):
            self.conn.execute('INSERT INTO spine.event_staging(tenant_id,literal,payload) '
                "VALUES(%s,'emergency_handoff.artifact_ratified',%s)",
                (db_util.TENANT, json.dumps(absent)))
        handoff_fold(self)
        # Legitimate artifact stays sealed rather than DoS'd by the refused row.
        read = self.client.get('/api/console/emergency-handoff/artifacts/'+aid)
        self.assertEqual(read.status_code, 200, read.text)
        self.assertEqual(read.json()['proof_status'], 'sealed')
        # A quarantined staging reference still causes console read to report refused.
        sid = self.conn.execute("SELECT staging_id FROM spine.event_staging WHERE tenant_id=%s "
            "AND literal='emergency_handoff.artifact_ratified' AND payload->>'artifact_id'=%s",
            (db_util.TENANT, aid)).fetchone()[0]
        self.conn.execute("INSERT INTO spine.staging_quarantine(tenant_id,staging_row,reason) "
            "VALUES(%s,%s::jsonb,'fictional-quarantine-witness')",
            (db_util.TENANT, json.dumps({'staging_id': str(sid),
                                         'literal': 'emergency_handoff.artifact_ratified',
                                         'payload': proof})))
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



def handoff_isolated_store_fixture(case):
    """Independent fictional campus per store test: no inherited permits, heads,
    damper arrivals or episodes. The class still owns one real fresh database.
    Copy actual immutable migration-seeded graph rows, not an invented release.
    Runtime privileges tested later are explicit SET LOCAL ROLE spine_app.
    """
    seed=db_util.TENANT
    tenant=str(uuid4())
    label=uuid4().hex.translate(str.maketrans('0123456789','ghijklmnop'))
    with psycopg.connect(db_util.DSN,autocommit=True) as setup:
        setup.execute("SELECT set_config('app.tenant_id',%s,false)",(tenant,))
        setup.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) '
                      "VALUES(%s,%s,'Fictional Isolated Handoff Campus',true)",(tenant,'handoff-'+label))
        # Preserve every ordinary stored field; omit generated fields, which
        # PostgreSQL regenerates. Source and target are the same known tables.
        for table in ['graph_releases','graph_nodes','graph_edges']:
            columns=[row[0] for row in setup.execute("SELECT a.attname FROM pg_attribute a JOIN pg_class c ON c.oid=a.attrelid "
                "WHERE c.relnamespace='spine'::regnamespace AND c.relname=%s AND a.attnum>0 "
                "AND NOT a.attisdropped AND a.attgenerated='' ORDER BY a.attnum",(table,)).fetchall()]
            case.assertIn('tenant_id',columns)
            names=','.join('"'+c.replace('"','""')+'"' for c in columns)
            selection=','.join('%s::uuid' if c=='tenant_id' else 'g."'+c.replace('"','""')+'"' for c in columns)
            result=setup.execute('INSERT INTO spine.'+table+'('+names+') SELECT '+selection+
                                 ' FROM spine.'+table+' g WHERE tenant_id=%s',(tenant,seed))
            case.assertGreater(result.rowcount,0,table)
        result=setup.execute('INSERT INTO spine.operators(tenant_id,handle,display_name,password_hash,active) '
            'SELECT %s,handle,display_name,password_hash,true FROM spine.operators WHERE tenant_id=%s AND handle=%s',
            (tenant,seed,'dean-rivera'))
        case.assertEqual(result.rowcount,1)
    campus=patch.object(db_util,'TENANT',tenant)
    campus.start();case.addCleanup(campus.stop)
    handoff_fixture(case)
    # All fixture-dependent module lookups use the same per-test constant;
    # unittest serial execution restores it before the next class/case.


class GovernedHandoffCutBStore(unittest.TestCase):
    """Real SQL fixtures exercise structural law, NOT a future performer API.

    SOURCE INTERFACE: minimal insert/update inputs and named constraints are
    in SOURCE-INTERFACES.md. None is asserted to exist on the predecessor.
    Lookup declarations here model a trusted observer; they do not prove SQLite
    origin, worker death or HTTP authority. No guard disabling/backdating.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        handoff_isolated_store_fixture(self)

    def _row(self, table, column, value):
        # Table/column supplied only by literal test source, never HTTP input.
        row = self.conn.execute('SELECT to_jsonb(x) FROM spine.'+table+' x '
            'WHERE tenant_id=%s AND '+column+'=%s', (db_util.TENANT, value)).fetchone()
        self.assertIsNotNone(row, (table, column, value))
        return row[0]

    def _facts(self, episode):
        return [r[0] for r in self.conn.execute("SELECT payload FROM spine.event_staging "
            "WHERE tenant_id=%s AND literal='redirect.handoff_progress' "
            "AND payload->>'episode_id'=%s ORDER BY staging_seq", (db_util.TENANT, episode)).fetchall()]

    def _new_episode(self):
        _, artifact = handoff_ratify(self)
        report, card = handoff_web(self)
        handoff_fold(self)
        # This INSERT is a typed store fixture, NOT automatic discovery evidence.
        # All authority/source/origin/slot/proof outputs must be trigger-derived.
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            episode = self.conn.execute('INSERT INTO spine.emergency_handoffs(tenant_id,card_id) '
                'VALUES(%s,%s) RETURNING episode_id', (db_util.TENANT, card)).fetchone()[0]
        row = self._row('emergency_handoffs','episode_id',str(episode))
        self.assertEqual(row['phase'], 'queued')
        self.assertEqual(row['artifact_id'], artifact['artifact_id'])
        self.assertEqual(row['contact_index'], 0)
        source = self.conn.execute("SELECT created_at FROM spine.event_staging WHERE tenant_id=%s "
            "AND card_id=%s AND literal='redirect.contact_attempted' "
            "AND payload->>'surface'='member_web'", (db_util.TENANT,card)).fetchone()[0]
        self.assertEqual(datetime.fromisoformat(row['origin_at']), source)
        self.assertEqual((datetime.fromisoformat(row['first_due_at'])-source).total_seconds(),60)
        self.assertEqual(len(row['attempt_ids']),4)
        self.assertEqual(len(set(row['attempt_ids'])),4)
        return str(episode), card, report, artifact

    def _prepare(self, episode, *, extra_column='', extra_value=None):
        params = [db_util.TENANT,episode,0,str(uuid4())]
        columns = 'tenant_id,episode_id,contact_index,expected_store_uuid'
        slots = '%s,%s,%s,%s'
        if extra_column:
            columns += ','+extra_column; slots += ',%s'; params.append(extra_value)
        attempt = self.conn.execute('INSERT INTO spine.emergency_handoff_attempts('+columns+') '
            'VALUES('+slots+') RETURNING attempt_id', params).fetchone()[0]
        return str(attempt)

    def _claim(self, attempt):
        return self.conn.execute("UPDATE spine.emergency_handoff_outbox SET state='claimed',claimant=%s "
            'WHERE tenant_id=%s AND attempt_id=%s RETURNING to_jsonb(emergency_handoff_outbox)',
            ('fictional-store-claimant',db_util.TENANT,attempt)).fetchone()[0]

    def _permit(self, attempt, *, supplied_xid=None):
        if supplied_xid is None:
            sql = 'INSERT INTO spine.emergency_handoff_permits(tenant_id,attempt_id) VALUES(%s,%s)'
            params = [db_util.TENANT,attempt]
        else:
            sql = 'INSERT INTO spine.emergency_handoff_permits(tenant_id,attempt_id,issued_xid) VALUES(%s,%s,%s::xid8)'
            params = [db_util.TENANT,attempt,supplied_xid]
        return self.conn.execute(sql+' RETURNING to_jsonb(emergency_handoff_permits)',params).fetchone()[0]

    def _prepared_claim(self):
        episode,card,report,artifact = self._new_episode()
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            attempt = self._prepare(episode)
            claim = self._claim(attempt)
            permit = self._permit(attempt)
        return episode,card,attempt,claim,permit

    def _execution_uncertain(self, attempt):
        # Explicit structural declaration; no claim this test killed a worker.
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            self.conn.execute("UPDATE spine.emergency_handoff_attempts SET uncertainty_cause='callback_error' "
                              'WHERE tenant_id=%s AND attempt_id=%s',(db_util.TENANT,attempt))
        self.assertEqual(self._row('emergency_handoff_outbox','attempt_id',attempt)['state'],'reconcile')

    def _observation(self, attempt, kind):
        row=self._row('emergency_handoff_attempts','attempt_id',attempt)
        return {'kind':kind,'store_uuid':row['expected_store_uuid'],'tenant_id':db_util.TENANT,
                'attempt_id':attempt,'request_sha256':row['request_sha256'],
                'observed_at_db':None,'receipt':None}

    def _append_observation(self, attempt, observation):
        # Null observed_at_db is input-only; ALWAYS guard derives DB timestamp.
        self.conn.execute('UPDATE spine.emergency_handoff_attempts SET lookup_observations='
            'lookup_observations || %s::jsonb WHERE tenant_id=%s AND attempt_id=%s',
            (json.dumps([observation]),db_util.TENANT,attempt))

    def _wait_old_lease(self, attempt):
        # Future owned runtime uses the genuine DB clock; no timestamp mutation.
        # At most the fixed 10-second lease plus scheduling margin, not a mock clock.
        deadline=time.monotonic()+15
        while time.monotonic()<deadline:
            expired=self.conn.execute('SELECT lease_expires_at<=clock_timestamp() '
                'FROM spine.emergency_handoff_outbox WHERE tenant_id=%s AND attempt_id=%s',
                (db_util.TENANT,attempt)).fetchone()[0]
            if expired:
                return
            time.sleep(0.05)
        self.fail('The actual fixed lease did not expire within the fixture bound')

    def _settle(self, episode, card, attempt):
        self._wait_old_lease(attempt)
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            # Exclusion held through the declared observation and state change.
            self.conn.execute('SELECT card_id FROM spine.cards WHERE tenant_id=%s AND card_id=%s FOR UPDATE',
                              (db_util.TENANT,card))
            self.conn.execute('SELECT episode_id FROM spine.emergency_handoffs WHERE tenant_id=%s '
                              'AND episode_id=%s FOR UPDATE',(db_util.TENANT,episode))
            self.conn.execute('SELECT attempt_id FROM spine.emergency_handoff_outbox WHERE tenant_id=%s '
                              'AND attempt_id=%s FOR UPDATE',(db_util.TENANT,attempt))
            self._append_observation(attempt,self._observation(attempt,'not_seen'))
            self.conn.execute("UPDATE spine.emergency_handoff_outbox SET state='pending' "
                              'WHERE tenant_id=%s AND attempt_id=%s',(db_util.TENANT,attempt))
        return self._row('emergency_handoff_outbox','attempt_id',attempt)

    def test_discovery_slots_and_origin_are_derived_and_immutable(self):
        episode,card,report,artifact=self._new_episode()
        row=self._row('emergency_handoffs','episode_id',episode)
        for slot in row['attempt_ids']:
            self.assertEqual(str(UUID(slot)),slot)
        _, second_card=handoff_web(self);handoff_fold(self)
        supplied=[str(uuid4())]*4
        explicit=self.conn.execute('INSERT INTO spine.emergency_handoffs(tenant_id,card_id,attempt_ids) '
            'VALUES(%s,%s,%s) RETURNING attempt_ids',(db_util.TENANT,second_card,supplied)).fetchone()[0]
        self.assertNotEqual([str(x) for x in explicit],supplied)
        self.assertEqual(len(set(explicit)),4)

        for assignment,param in [('attempt_ids=%s', [str(uuid4())]*4),
                                 ("origin_at=origin_at+interval '1 second'",None),
                                 ('predecessor_seq=predecessor_seq+1',None)]:
            with self.subTest(assignment=assignment),handoff_named(self,'eh_episode_immutable'):
                args=([param] if param is not None else [])+[db_util.TENANT,episode]
                self.conn.execute('UPDATE spine.emergency_handoffs SET '+assignment+
                    ' WHERE tenant_id=%s AND episode_id=%s',args)
        self.assertEqual(self._row('emergency_handoffs','episode_id',episode),row)
        self.assertEqual([f['revision'] for f in self._facts(episode)],list(range(1,row['revision']+1)))

    def test_wrong_slot_refuses_and_same_slot_preparation_is_read_back(self):
        episode,*_=self._new_episode()
        slot=self._row('emergency_handoffs','episode_id',episode)['attempt_ids'][0]
        with handoff_named(self,'eh_attempt_slot'):
            self._prepare(episode,extra_column='attempt_id',extra_value=str(uuid4()))
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            attempt=self._prepare(episode,extra_column='attempt_id',extra_value=slot)
        self.assertEqual(attempt,slot)
        a=self._row('emergency_handoff_attempts','attempt_id',attempt)
        self.assertEqual(a['request_snapshot']['attempt_id'],slot)
        self.assertEqual(a['request_sha256'],hashlib.sha256(handoff_bytes(a['request_snapshot'])).hexdigest())
        self.assertEqual(self._row('emergency_handoff_outbox','attempt_id',attempt)['state'],'pending')
        with handoff_named(self,'eh_attempt_immutable'):
            self.conn.execute("UPDATE spine.emergency_handoff_attempts SET request_sha256=%s "
                              'WHERE tenant_id=%s AND attempt_id=%s',('0'*64,db_util.TENANT,attempt))

    def test_native_xid8_defaults_override_spoof_and_savepoints_keep_top_level(self):
        episode,*_=self._new_episode()
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            version,xid=self.conn.execute('SELECT current_setting(\'server_version\'),pg_current_xact_id()::text').fetchone()
            print('HANDOFF_NATIVE_XID_ACTUAL_ENGINE',version,flush=True)
            with self.conn.transaction():
                nested=self.conn.execute('SELECT pg_current_xact_id()::text').fetchone()[0]
                self.assertEqual(nested,xid)
                attempt=self._prepare(episode,extra_column='prepared_xid',extra_value='1')
                self._claim(attempt)
                permit=self._permit(attempt,supplied_xid='1')
            a=self._row('emergency_handoff_attempts','attempt_id',attempt)
            self.assertEqual(str(a['prepared_xid']),xid)
            self.assertEqual(str(permit['issued_xid']),xid)
            types=self.conn.execute("SELECT pg_typeof(prepared_xid)::text FROM spine.emergency_handoff_attempts "
                                    'WHERE attempt_id=%s',(attempt,)).fetchone()[0]
            self.assertEqual(types,'xid8')
        with psycopg.connect(make_conninfo(db_util.DSN,options='-c role=spine_app'),autocommit=True) as other:
            other.execute("SELECT set_config('app.tenant_id',%s,false)",(db_util.TENANT,))
            with other.transaction():
                actual=other.execute('SELECT pg_current_xact_id()::text').fetchone()[0]
                row=other.execute('SELECT prepared_xid::text FROM spine.emergency_handoff_attempts '
                                  'WHERE attempt_id=%s',(attempt,)).fetchone()
                self.assertEqual(row[0],xid);self.assertNotEqual(actual,xid)
        with handoff_named(self,'eh_attempt_immutable'):
            self.conn.execute("UPDATE spine.emergency_handoff_attempts SET prepared_xid='1'::xid8 "
                              'WHERE attempt_id=%s',(attempt,))
        with handoff_named(self,'eh_immutable'):
            self.conn.execute("UPDATE spine.emergency_handoff_permits SET issued_xid='1'::xid8 "
                              'WHERE permit_id=%s',(permit['permit_id'],))
        # This proves planned structural transaction separation only, never ACK.

    def test_permit_requires_current_claim_and_derives_time_settings_generation(self):
        episode,*_=self._new_episode()
        with self.conn.transaction():
            attempt=self._prepare(episode)
        with handoff_named(self,'eh_permit_claim'):
            self._permit(attempt)
        before=self.conn.execute('SELECT clock_timestamp()').fetchone()[0]
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            claim=self._claim(attempt)
            permit=self._permit(attempt)
        after=self.conn.execute('SELECT clock_timestamp()').fetchone()[0]
        self.assertEqual(claim['lease_generation'],1)
        self.assertEqual(permit['generation'],1)
        self.assertEqual(permit['settings_version'],1)
        reserved=datetime.fromisoformat(permit['reserved_at'])
        self.assertLessEqual(before,reserved);self.assertLessEqual(reserved,after)
        self.assertEqual((datetime.fromisoformat(permit['enter_before'])-reserved).total_seconds(),10)
        self.assertEqual([f['operation'] for f in self._facts(episode)][-2:],['lease_claimed','permit_reserved'])
        with handoff_named(self,'eh_immutable'):
            self.conn.execute("UPDATE spine.emergency_handoff_permits SET enter_before=enter_before+interval '1 hour' "
                              'WHERE permit_id=%s',(permit['permit_id'],))

    def test_unknown_provenance_has_no_fictitious_lookup_and_cannot_advance(self):
        episode,card,attempt,claim,permit=self._prepared_claim()
        self._execution_uncertain(attempt)
        a=self._row('emergency_handoff_attempts','attempt_id',attempt)
        e=self._row('emergency_handoffs','episode_id',episode)
        self.assertEqual(a['lookup_observations'],[])
        self.assertTrue(e['recovery_pending'])
        fact=self._facts(episode)[-1]
        self.assertEqual(fact['operation'],'outcome_observed')
        self.assertEqual(fact['data'],{'outcome':'unknown','receipt_sha256':None,
            'provenance':'execution_uncertainty','cause':'callback_error'})
        with handoff_named(self,'eh_episode_transition'):
            self.conn.execute('UPDATE spine.emergency_handoffs SET contact_index=1 '
                              'WHERE tenant_id=%s AND episode_id=%s',(db_util.TENANT,episode))
        with handoff_named(self,'eh_outbox_transition'):
            self._claim(attempt)  # no actual not_seen/exclusion yet

    def test_settlement_keeps_generation_then_reclaim_emits_historical_name(self):
        episode,card,attempt,claim,permit=self._prepared_claim()
        self._execution_uncertain(attempt)
        before=len(self._facts(episode))
        settled=self._settle(episode,card,attempt)
        self.assertEqual(settled['state'],'pending')
        self.assertEqual(settled['lease_generation'],1)
        self.assertEqual(settled['settled_generation'],1)
        self.assertIsNone(settled['claimant'])
        new=self._facts(episode)[before:]
        self.assertEqual([f['operation'] for f in new],['recovery_completed'])
        self.assertEqual(new[0]['data'],{'outcome':'not_seen'})
        self.assertEqual(settled['settled_revision'],new[0]['revision'])
        a=self._row('emergency_handoff_attempts','attempt_id',attempt)
        self.assertEqual(a['lookup_observations'][settled['settled_lookup_index']]['kind'],'not_seen')
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            # Ordinary current validation and DB clock, no old permit reuse.
            reclaim=self._claim(attempt)
            fresh=self._permit(attempt)
        self.assertEqual(reclaim['lease_generation'],2)
        self.assertIsNone(reclaim['settled_generation'])
        self.assertNotEqual(fresh['permit_id'],permit['permit_id'])
        self.assertEqual([f['operation'] for f in self._facts(episode)][-2:],['lease_reclaimed','permit_reserved'])
        self.assertEqual(self._row('emergency_handoff_permits','permit_id',permit['permit_id']),permit)
        self.assertEqual(self._row('emergency_handoff_attempts','attempt_id',attempt)['attempt_id'],attempt)

    def test_free_settlement_tuple_and_wrong_observation_refuse(self):
        episode,card,attempt,claim,permit=self._prepared_claim()
        with handoff_named(self,'eh_outbox_transition'):
            self.conn.execute("UPDATE spine.emergency_handoff_outbox SET state='pending',settled_generation=1,"
                'settled_lookup_index=0,settled_revision=1 WHERE tenant_id=%s AND attempt_id=%s',
                (db_util.TENANT,attempt))
        self._execution_uncertain(attempt)
        with handoff_named(self,'eh_outbox_transition'):
            self.conn.execute("SELECT set_config('app.not_seen','true',true)")
            self.conn.execute("UPDATE spine.emergency_handoff_outbox SET state='pending' WHERE attempt_id=%s",(attempt,))
        for key,bad in [('store_uuid',str(uuid4())),('tenant_id',str(uuid4())),
                        ('attempt_id',str(uuid4())),('request_sha256','0'*64)]:
            with self.subTest(key=key),handoff_named(self,'eh_observation_binding'):
                self._append_observation(attempt,{**self._observation(attempt,'not_seen'),key:bad})
        settled=self._settle(episode,card,attempt)
        with handoff_named(self,'eh_outbox_transition'):
            self.conn.execute('UPDATE spine.emergency_handoff_outbox SET settled_revision=settled_revision+1 '
                              'WHERE attempt_id=%s',(attempt,))
        self.assertEqual(self._row('emergency_handoff_outbox','attempt_id',attempt),settled)

    def test_pending_unavailable_is_not_possible_entry_and_repeated_read_is_noop(self):
        episode,*_=self._new_episode()
        with self.conn.transaction():attempt=self._prepare(episode)
        with self.conn.transaction():self._append_observation(attempt,self._observation(attempt,'unavailable'))
        e=self._row('emergency_handoffs','episode_id',episode)
        self.assertEqual((e['phase'],e['manual_reason'],e['recovery_pending']),('manual_required','backend_unavailable',False))
        self.assertEqual(self._row('emergency_handoff_outbox','attempt_id',attempt)['state'],'pending')
        before=self._facts(episode)
        with self.conn.transaction():self._append_observation(attempt,self._observation(attempt,'unavailable'))
        self.assertEqual(self._facts(episode),before)
        self.assertEqual(len(self._row('emergency_handoff_attempts','attempt_id',attempt)['lookup_observations']),1)

    def test_cancelled_is_terminal_after_real_revocation_of_unentered_pending(self):
        episode,card,report,artifact=self._new_episode()
        with self.conn.transaction():attempt=self._prepare(episode)
        r=self.client.post('/api/console/emergency-handoff/artifacts/'+artifact['artifact_id']+'/revoke',
            json={'request_id':str(uuid4()),'reason':'End fictional exercise.'})
        self.assertEqual(r.status_code,200,r.text)
        # Direct source transition must derive its invalid-authority reason/proof.
        with self.conn.transaction():
            self.conn.execute("UPDATE spine.emergency_handoffs SET phase='manual_required',manual_reason='artifact_revoked' "
                              'WHERE tenant_id=%s AND episode_id=%s',(db_util.TENANT,episode))
        self.assertEqual(self._row('emergency_handoff_outbox','attempt_id',attempt)['state'],'cancelled')
        for sql in ["UPDATE spine.emergency_handoff_outbox SET state='pending' WHERE attempt_id=%s",
                    "UPDATE spine.emergency_handoff_outbox SET state='claimed',claimant='fictional-late' WHERE attempt_id=%s"]:
            with handoff_named(self,'eh_outbox_transition'):self.conn.execute(sql,(attempt,))
        with handoff_named(self,'eh_permit_claim'):self._permit(attempt)

    def test_recoverable_manual_keeps_pending_and_a_later_absorbing_reason_cancels_it_proof_free(self):
        # Door 4655 A6 (i), (ii), (iv): adapter_missing is a recoverable seam
        # (TRANSITION-CORRECTION U0), so its pending row stays pending; a later
        # change to an absorbing reason cancels it (contract section 4, pending)
        # with one proof, the episode's own; the mirror's capture carries none.
        episode,card,report,artifact=self._new_episode()
        with self.conn.transaction():attempt=self._prepare(episode)
        before=self._facts(episode)
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            self.conn.execute("UPDATE spine.emergency_handoffs SET phase='manual_required',manual_reason='adapter_missing' "
                'WHERE tenant_id=%s AND episode_id=%s',(db_util.TENANT,episode))
        self.assertEqual(self._row('emergency_handoff_outbox','attempt_id',attempt)['state'],'pending')
        seam=self._facts(episode)
        self.assertEqual([f['operation'] for f in seam[len(before):]],['manual_required'])
        r=self.client.post('/api/console/emergency-handoff/artifacts/'+artifact['artifact_id']+'/revoke',
            json={'request_id':str(uuid4()),'reason':'Fictional authority withdrawn while the seam is down.'})
        self.assertEqual(r.status_code,200,r.text)
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            self.conn.execute("UPDATE spine.emergency_handoffs SET manual_reason='artifact_revoked' "
                'WHERE tenant_id=%s AND episode_id=%s',(db_util.TENANT,episode))
        box=self._row('emergency_handoff_outbox','attempt_id',attempt)
        self.assertEqual(box['state'],'cancelled')
        new=self._facts(episode)[len(seam):]
        self.assertEqual([(f['operation'],f['reason_code']) for f in new],[('manual_required','artifact_revoked')])
        capture=box['transition_snapshot']
        self.assertEqual(capture['proofs'],[])
        self.assertEqual((capture['episode_before']['revision'],capture['episode_after']['revision']),
            (new[0]['revision'],new[0]['revision']))

    def test_outbox_cancellation_while_queued_carries_the_one_manual_required_proof(self):
        # Door 4655 A6 (iii): the outbox's own cancellation under revoked authority
        # manualizes a still-queued episode; the mirror, firing on that nested
        # episode change, finds the row already cancelled. One proof in all.
        episode,card,report,artifact=self._new_episode()
        with self.conn.transaction():attempt=self._prepare(episode)
        r=self.client.post('/api/console/emergency-handoff/artifacts/'+artifact['artifact_id']+'/revoke',
            json={'request_id':str(uuid4()),'reason':'Fictional authority withdrawn before any claim.'})
        self.assertEqual(r.status_code,200,r.text)
        self.assertEqual(self._row('emergency_handoffs','episode_id',episode)['phase'],'queued')
        before=self._facts(episode)
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            self.conn.execute("UPDATE spine.emergency_handoff_outbox SET state='cancelled' WHERE tenant_id=%s AND attempt_id=%s",
                (db_util.TENANT,attempt))
        box=self._row('emergency_handoff_outbox','attempt_id',attempt)
        e=self._row('emergency_handoffs','episode_id',episode)
        self.assertEqual((box['state'],e['phase'],e['manual_reason']),('cancelled','manual_required','artifact_revoked'))
        new=self._facts(episode)[len(before):]
        self.assertEqual([f['operation'] for f in new],['manual_required'])
        self.assertEqual(box['transition_snapshot']['proofs'],new)

    def test_attempt_read_distinguishes_preparation_queue_and_destination(self):
        episode,card,attempt,claim,permit=self._prepared_claim()
        for expected in ['claimed','reconcile']:
            if expected=='reconcile':self._execution_uncertain(attempt)
            r=self.client.get('/api/console/cards/'+card+'/emergency-handoff')
            self.assertEqual(r.status_code,200,r.text)
            attempts=r.json()['episode']['attempts'];self.assertEqual(len(attempts),1)
            wire=attempts[0]
            self.assertEqual(wire['status'],'prepared')
            self.assertEqual(wire['outbox_state'],expected)
            self.assertEqual(wire['contact_ref'],'fictional-safety-desk')
            for private in ['request_snapshot','rendered_text','endpoint','lookup_observations']:
                self.assertNotIn(private,wire)
        self._settle(episode,card,attempt)
        self.assertEqual(self.client.get('/api/console/cards/'+card+'/emergency-handoff').json()['episode']['attempts'][0]['outbox_state'],'pending')

    def test_new_relations_tenant_isolation_and_global_settings_are_distinct(self):
        episode,card,attempt,claim,permit=self._prepared_claim()
        for tenant in [db_util.TENANT,str(uuid4())]:
            with self.conn.transaction():
                self.conn.execute('SET LOCAL ROLE spine_app')
                self.conn.execute("SELECT set_config('app.tenant_id',%s,true)",(tenant,))
                n=self.conn.execute('SELECT count(*) FROM spine.emergency_handoff_attempts WHERE attempt_id=%s',(attempt,)).fetchone()[0]
                self.assertEqual(n,1 if tenant==db_util.TENANT else 0)
                self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.emergency_handoff_settings WHERE version=1').fetchone()[0],1)
        snapshot=self._row('emergency_handoff_outbox','attempt_id',attempt)
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.emergency_handoff_outbox WHERE attempt_id=%s',
                                               (attempt,)).fetchone()[0],1)
            self.conn.execute("SELECT set_config('app.tenant_id','',true)")
            changed=self.conn.execute("UPDATE spine.emergency_handoff_outbox SET state='claimed',claimant='fictional-hidden' "
                'WHERE tenant_id=%s AND attempt_id=%s RETURNING attempt_id',(db_util.TENANT,attempt))
            self.assertEqual(changed.rowcount,0)
            self.assertEqual(changed.fetchall(),[])
        self.assertEqual(self._row('emergency_handoff_outbox','attempt_id',attempt),snapshot)
        # RLS hid the target: no row trigger fires, so no named trigger error is claimed.

    def test_progress_payload_corruption_and_outer_rollback_are_observable(self):
        episode,card,report,artifact=self._new_episode()
        before=self._facts(episode)
        class Rollback(Exception):pass
        try:
            with self.conn.transaction():
                attempt=self._prepare(episode)
                facts=self._facts(episode)
                self.assertEqual(facts[-1]['operation'],'attempt_prepared')
                self.assertGreater(len(facts),len(before))
                with handoff_named(self,'eh_progress_binding'):
                    self.conn.execute("UPDATE spine.event_staging SET payload=jsonb_set(payload,'{revision}','999') "
                        "WHERE tenant_id=%s AND literal='redirect.handoff_progress' AND payload->>'attempt_id'=%s",
                        (db_util.TENANT,attempt))
                raise Rollback
        except Rollback:pass
        self.assertEqual(self._facts(episode),before)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.emergency_handoff_attempts WHERE episode_id=%s',(episode,)).fetchone()[0],0)

    def test_disabled_ownership_claim_replay_and_cursor_use_real_rows(self):
        # A fresh source card with no artifact would need another tenant; use a
        # disabled real owner, a lawful unclaimable-directory case on this tenant.
        episode,card,report,artifact=self._new_episode()
        other=str(uuid4());handle='fictional-claim-'+uuid4().hex[:8]
        self.conn.execute('INSERT INTO spine.operators(tenant_id,operator_id,handle,display_name,password_hash) '
            "VALUES(%s,%s,%s,'Fictional Claimer',crypt('meridian-sandbox',gen_salt('bf')))",
            (db_util.TENANT,other,handle))
        self.conn.execute('UPDATE spine.operators SET active=false WHERE tenant_id=%s AND handle=%s',(db_util.TENANT,'dean-rivera'))
        try:
            self.client.cookies.clear()
            self.assertEqual(self.client.post('/api/console/session/login',json={'handle':handle,'password':'meridian-sandbox'}).status_code,200)
            body={'request_id':str(uuid4()),'reason':'Fictional owner accepts the task.'}
            r=self.client.post('/api/console/emergency-handoffs/'+episode+'/claim',json=body)
            self.assertEqual(r.status_code,200,r.text);self.assertEqual(r.json()['owner_operator_id'],other)
            before=self._facts(episode)
            self.assertEqual(self.client.post('/api/console/emergency-handoffs/'+episode+'/claim',json=body).json(),r.json())
            self.assertEqual(self._facts(episode),before)
            conflict=self.client.post('/api/console/emergency-handoffs/'+episode+'/claim',json={**body,'reason':'Different act.'})
            self.assertEqual(conflict.status_code,409,conflict.text)
            self.assertEqual(conflict.json()['detail']['code'],'request_conflict')
        finally:
            self.conn.execute('UPDATE spine.operators SET active=true WHERE tenant_id=%s AND handle=%s',(db_util.TENANT,'dean-rivera'))
        handoff_login(self)
        r=self.client.post('/api/console/emergency-handoffs/'+episode+'/claim',json={'request_id':str(uuid4()),'reason':'Steal active task.'})
        self.assertEqual(r.status_code,409,r.text);self.assertEqual(r.json()['detail']['code'],'already_owned')
        self._new_episode()  # two rows owned by this test; pagination never depends on test order
        first=self.client.get('/api/console/emergency-handoffs?scope=all&limit=1')
        self.assertEqual(first.status_code,200,first.text)
        page=first.json();self.assertEqual(len(page['items']),1)
        self.assertIsNotNone(page['next_cursor'])
        if page['next_cursor'] is not None:
            second=self.client.get('/api/console/emergency-handoffs',params={'scope':'all','limit':'1','cursor':page['next_cursor']})
            self.assertEqual(second.status_code,200,second.text)
            self.assertNotEqual(second.json()['items'][0]['episode_id'],page['items'][0]['episode_id'])


class GovernedHandoffCutBProofShapes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        handoff_isolated_store_fixture(self)

    # Share explicit source fixtures, never inherit another TestCase/test bodies.
    _row = GovernedHandoffCutBStore._row
    _facts = GovernedHandoffCutBStore._facts
    _new_episode = GovernedHandoffCutBStore._new_episode
    _prepare = GovernedHandoffCutBStore._prepare
    _claim = GovernedHandoffCutBStore._claim
    _permit = GovernedHandoffCutBStore._permit
    _prepared_claim = GovernedHandoffCutBStore._prepared_claim
    _execution_uncertain = GovernedHandoffCutBStore._execution_uncertain
    _observation = GovernedHandoffCutBStore._observation
    _append_observation = GovernedHandoffCutBStore._append_observation
    _wait_old_lease = GovernedHandoffCutBStore._wait_old_lease
    _settle = GovernedHandoffCutBStore._settle

    def test_settled_pending_backend_loss_does_not_reopen_uncertainty(self):
        episode,card,attempt,claim,permit=self._prepared_claim()
        self._execution_uncertain(attempt)
        settled=self._settle(episode,card,attempt)
        with self.conn.transaction():
            self._append_observation(attempt,self._observation(attempt,'unavailable'))
        after=self._row('emergency_handoff_outbox','attempt_id',attempt)
        for k in ['settled_generation','settled_lookup_index','settled_revision','lease_generation','attempt_id']:
            self.assertEqual(after[k],settled[k],k)
        e=self._row('emergency_handoffs','episode_id',episode)
        self.assertEqual((e['phase'],e['manual_reason'],e['recovery_pending']),('manual_required','backend_unavailable',False))
        facts=self._facts(episode)
        with self.conn.transaction():self._append_observation(attempt,self._observation(attempt,'unavailable'))
        self.assertEqual(self._facts(episode),facts)
        with self.conn.transaction():
            # Declared actual not_seen at the same pinned store. Source fixture,
            # not a claim that a future performer performed this external read.
            self._append_observation(attempt,self._observation(attempt,'not_seen'))
            self.conn.execute("UPDATE spine.emergency_handoffs SET phase='queued',manual_reason=NULL "
                              'WHERE tenant_id=%s AND episode_id=%s',(db_util.TENANT,episode))
        self.assertEqual(self._facts(episode)[-1]['operation'],'seam_restored')
        self.assertEqual(self._facts(episode)[-1]['data'],{
            'from_reason':'backend_unavailable','restored_phase':'queued','resolution':'not_seen'})
        self.assertEqual(sum(f['operation']=='recovery_completed' for f in self._facts(episode)),1)
        with self.conn.transaction():
            reclaimed=self._claim(attempt);fresh=self._permit(attempt)
        self.assertEqual(reclaimed['lease_generation'],2)
        self.assertEqual(self._facts(episode)[-2]['operation'],'lease_reclaimed')

    def test_actual_declared_conflict_is_absorbing_and_not_seen_cancels(self):
        episode,card,attempt,claim,permit=self._prepared_claim()
        self._execution_uncertain(attempt)
        with self.conn.transaction():self._append_observation(attempt,self._observation(attempt,'conflict'))
        e=self._row('emergency_handoffs','episode_id',episode)
        self.assertEqual((e['phase'],e['manual_reason'],e['recovery_pending']),('manual_required','outcome_unknown',True))
        self._wait_old_lease(attempt)
        with self.conn.transaction():
            self.conn.execute('SELECT card_id FROM spine.cards WHERE card_id=%s FOR UPDATE',(card,))
            self.conn.execute('SELECT attempt_id FROM spine.emergency_handoff_outbox WHERE attempt_id=%s FOR UPDATE',(attempt,))
            self._append_observation(attempt,self._observation(attempt,'not_seen'))
            self.conn.execute("UPDATE spine.emergency_handoff_outbox SET state='cancelled' WHERE attempt_id=%s",(attempt,))
        self.assertFalse(self._row('emergency_handoffs','episode_id',episode)['recovery_pending'])
        with handoff_named(self,'eh_episode_transition'):
            self.conn.execute("UPDATE spine.emergency_handoffs SET phase='queued',manual_reason=NULL WHERE episode_id=%s",(episode,))
        with handoff_named(self,'eh_outbox_transition'):self._claim(attempt)

    def test_owner_replica_keeps_new_immutable_and_relationship_guards(self):
        episode,card,attempt,claim,permit=self._prepared_claim()
        with self.conn.transaction():
            self.conn.execute('SET LOCAL session_replication_role=replica')
            with handoff_named(self,'eh_attempt_immutable'):
                self.conn.execute('UPDATE spine.emergency_handoff_attempts SET episode_id=%s WHERE attempt_id=%s',(str(uuid4()),attempt))
            with handoff_named(self,'eh_immutable'):
                self.conn.execute('UPDATE spine.emergency_handoff_permits SET reserved_at=clock_timestamp() WHERE permit_id=%s',(permit['permit_id'],))
        # Owner replica control is separate from app privileges; no general
        # malicious-superuser guarantee, no trigger disablement.
        flags=self.conn.execute("SELECT t.tgenabled FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid "
            "WHERE c.relnamespace='spine'::regnamespace AND c.relname LIKE 'emergency_handoff%' "
            'AND NOT t.tgisinternal').fetchall()
        self.assertTrue(flags);self.assertTrue(all(v[0]=='A' for v in flags))

    def test_settings_exact_types_and_closed_keys_with_real_seed_positive(self):
        row=self.conn.execute('SELECT settings FROM spine.emergency_handoff_settings WHERE version=1').fetchone()[0]
        self.assertTrue(row);self.assertTrue(all(type(v) is int and v>0 for v in row.values()))
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            for value in [True, '60', None, 0, -1]:
                bad={**row,'first_deadline_seconds':value}
                with self.subTest(value=value),handoff_named(self,'eh_settings_shape'):
                    self.conn.execute('INSERT INTO spine.emergency_handoff_settings(version,provisional,settings) VALUES(1,true,%s)',(json.dumps(bad),))
            for bad in [{**row,'extra':1},{k:v for k,v in row.items() if k!='max_starts'}]:
                with handoff_named(self,'eh_settings_shape'):
                    self.conn.execute('INSERT INTO spine.emergency_handoff_settings(version,provisional,settings) VALUES(1,true,%s)',(json.dumps(bad),))
            with handoff_named(self,'eh_json_scalar'):
                self.conn.execute('SELECT spine.eh_canonical(%s::jsonb)',(json.dumps({**row,'first_deadline_seconds':60.0}),))
        self.assertEqual(self.conn.execute('SELECT settings FROM spine.emergency_handoff_settings WHERE version=1').fetchone()[0],row)
        # Float canonical refusal is separated from the table-shape refusal;
        # real JSON parser NaN/Infinity/duplicate cases live at the HTTP boundary.

    def test_card_free_artifact_shape_constraints_use_full_real_proof(self):
        _,artifact=handoff_ratify(self)
        payload=self.conn.execute('SELECT ratification_proof FROM spine.emergency_handoff_artifacts WHERE artifact_id=%s',
                                  (artifact['artifact_id'],)).fetchone()[0]
        payload={k:v for k,v in payload.items() if k!='_actor'}
        card=str(self.conn.execute('INSERT INTO spine.cards(tenant_id) VALUES(%s) RETURNING card_id',(db_util.TENANT,)).fetchone()[0])
        def insert(cid,body):
            return self.conn.execute('INSERT INTO spine.events(tenant_id,seq,card_id,literal,actor_type,actor_ref,payload,canonical_bytes,row_hash) '
                "VALUES(%s,127999,NULLIF(%s,'')::uuid,'emergency_handoff.artifact_ratified','human','dean-rivera',%s,decode('00','hex'),decode('00','hex')) RETURNING event_id",
                (db_util.TENANT,cid or '',json.dumps(body))).fetchone()[0]
        class Rollback(Exception):pass
        try:
            with self.conn.transaction():
                self.conn.execute('SET LOCAL ROLE spine_app')
                eid=insert(None,payload)
                self.assertIsNotNone(eid)
                raise Rollback
        except Rollback:pass
        for cid,body,name in [(None,{k:v for k,v in payload.items() if k!='scope'},'card_scope'),
                              (None,{**payload,'scope':'system'},'eh_artifact_event_shape'),
                              (card,payload,'eh_artifact_event_shape')]:
            with handoff_named(self,name):insert(cid,body)
        # Direct predicate probes, explicitly no chain/export claim for dummy bytes.

    def test_page_link_and_ack_use_existing_real_page_writes_without_confirmation(self):
        from packages.spine.paging import _page, acknowledge_page
        episode,card,report,artifact=self._new_episode()
        with self.conn.transaction():
            self.conn.execute("UPDATE spine.emergency_handoffs SET phase='manual_required',manual_reason='adapter_missing' WHERE episode_id=%s",(episode,))
        contact='fictional-handoff-oncall'
        self.conn.execute('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) VALUES(%s,%s) ON CONFLICT DO NOTHING',
                          (db_util.TENANT,contact))
        current=self.conn.execute('SELECT contact_ref FROM spine.oncall_contacts WHERE tenant_id=%s',(db_util.TENANT,)).fetchone()[0]
        minutes=self.conn.execute("SELECT (value->>'minutes')::integer FROM spine.send_policy WHERE policy_key='oncall_page_ack' ORDER BY version DESC LIMIT 1").fetchone()[0]
        count=_page(self.conn,tenant_id=db_util.TENANT,subject_kind='emergency_handoff',subject_id=episode,
                    card_id=card,contact_ref=current,channel='seam',ack_minutes=minutes,extra={})
        self.assertEqual(count,1)
        page=self.conn.execute("SELECT page_id FROM spine.pages WHERE tenant_id=%s AND subject_kind='emergency_handoff' AND subject_id=%s",
                               (db_util.TENANT,episode)).fetchone()[0]
        ep=self._row('emergency_handoffs','episode_id',episode)
        self.assertEqual(ep['page_id'],str(page));self.assertEqual(ep['page_status'],'recorded_seam')
        with handoff_named(self,'eh_page_binding'):
            self.conn.execute('UPDATE spine.emergency_handoffs SET page_id=%s WHERE episode_id=%s',(str(uuid4()),episode))
        acknowledge_page(self.conn,tenant_id=db_util.TENANT,page_id=str(page),actor_ref='dean-rivera')
        ep=self._row('emergency_handoffs','episode_id',episode)
        self.assertEqual(ep['page_status'],'acknowledged_seam')
        self.assertNotEqual(ep['phase'],'human_confirmed')
        self.assertEqual(self.conn.execute('SELECT overlay FROM spine.cards WHERE card_id=%s',(card,)).fetchone()[0],'contact_attempted')
        # Existing page helpers are explicit store/proof producers; no claim that
        # old sweep_pages discovers emergency work or is window-independent.

    def test_incumbent_manual_confirmation_without_episode_stays_named_and_atomic(self):
        report,card=handoff_web(self);handoff_login(self)
        r=self.client.post('/api/console/cards/'+card+'/handoff-confirmed',json={'reason':'Fictional named handoff verified.'})
        self.assertEqual(r.status_code,200,r.text)
        self.assertEqual(r.json()['overlay'],'handoff_confirmed')
        rows=self.conn.execute("SELECT payload FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s AND literal='redirect.handoff_confirmed'",
                               (db_util.TENANT,card)).fetchall()
        self.assertEqual(len(rows),1);self.assertEqual(rows[0][0]['_actor'],{'type':'human','ref':'dean-rivera'})
        repeat=self.client.post('/api/console/cards/'+card+'/handoff-confirmed',json={'reason':'Same fictional confirmation.'})
        self.assertEqual(repeat.status_code,409,repeat.text)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.emergency_handoffs WHERE card_id=%s',(card,)).fetchone()[0],0)
        # Existing release.py remains frozen in B; episode-aware cancellation
        # and outer confirmation rollback schedules are specifically C-only.

    def test_all_seven_tenant_relations_hide_real_rows_in_other_tenant_context(self):
        episode,card,attempt,claim,permit=self._prepared_claim()
        artifact=self._row('emergency_handoffs','episode_id',episode)['artifact_id']
        r=self.client.post('/api/console/emergency-handoff/artifacts/'+artifact+'/revoke',
            json={'request_id':str(uuid4()),'reason':'Populate lawful immutable revocation history.'})
        self.assertEqual(r.status_code,200,r.text)
        tables=['emergency_handoff_artifacts','emergency_handoff_heads','emergency_handoff_revocations',
                'emergency_handoffs','emergency_handoff_attempts','emergency_handoff_outbox','emergency_handoff_permits']
        for current in [db_util.TENANT,str(uuid4())]:
            with self.conn.transaction():
                self.conn.execute('SET LOCAL ROLE spine_app')
                self.conn.execute("SELECT set_config('app.tenant_id',%s,true)",(current,))
                for table in tables:
                    n=self.conn.execute('SELECT count(*) FROM spine.'+table+' WHERE tenant_id=%s',(db_util.TENANT,)).fetchone()[0]
                    if current==db_util.TENANT:self.assertGreater(n,0,table)
                    else:self.assertEqual(n,0,table)
        # Derive actual FK shape, not a guessed live census total.
        edges=self.conn.execute("SELECT c.relname,p.relname,ARRAY(SELECT a.attname FROM unnest(k.conkey) WITH ORDINALITY u(n,o) "
            "JOIN pg_attribute a ON a.attrelid=k.conrelid AND a.attnum=u.n ORDER BY u.o),"
            "ARRAY(SELECT a.attname FROM unnest(k.confkey) WITH ORDINALITY u(n,o) JOIN pg_attribute a "
            "ON a.attrelid=k.confrelid AND a.attnum=u.n ORDER BY u.o),k.convalidated "
            "FROM pg_constraint k JOIN pg_class c ON c.oid=k.conrelid JOIN pg_class p ON p.oid=k.confrelid "
            "WHERE k.contype='f' AND c.relnamespace='spine'::regnamespace AND c.relname=ANY(%s)",(tables,)).fetchall()
        self.assertTrue(edges)
        tenant_parents=set(tables)|{'cards','operators','graph_releases','pages','tenants'}
        for child,parent,cols,refs,valid in edges:
            self.assertTrue(valid,(child,parent))
            if parent in tenant_parents:
                self.assertIn('tenant_id',cols,(child,parent,cols))
                self.assertIn('tenant_id',refs,(child,parent,refs))
        required={('emergency_handoff_heads','emergency_handoff_artifacts'),
                  ('emergency_handoff_attempts','emergency_handoffs'),
                  ('emergency_handoff_outbox','emergency_handoff_attempts'),
                  ('emergency_handoff_permits','emergency_handoff_attempts'),
                  ('emergency_handoffs','cards')}
        self.assertTrue(required <= {(r[0],r[1]) for r in edges})
        print('HANDOFF_ACTUAL_FK_SHAPES',json.dumps(edges,default=str),flush=True)


class GovernedHandoffCutBFence(unittest.TestCase):
    """SOURCE INTERFACE REQUIRED: spine.eh_validate_entry is a proposed
    domain-specific SQL predicate boundary, not an existing/future Python worker.
    No callback or send follows this function in these B fixtures. Tests cannot
    earn RED from absent function/column/setup. See SOURCE-INTERFACES.md.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):handoff_isolated_store_fixture(self)
    _row=GovernedHandoffCutBStore._row
    _facts=GovernedHandoffCutBStore._facts
    _new_episode=GovernedHandoffCutBStore._new_episode
    _prepare=GovernedHandoffCutBStore._prepare
    _claim=GovernedHandoffCutBStore._claim
    _permit=GovernedHandoffCutBStore._permit
    _prepared_claim=GovernedHandoffCutBStore._prepared_claim
    _execution_uncertain=GovernedHandoffCutBStore._execution_uncertain
    _observation=GovernedHandoffCutBStore._observation
    _append_observation=GovernedHandoffCutBStore._append_observation
    _wait_old_lease=GovernedHandoffCutBStore._wait_old_lease
    _settle=GovernedHandoffCutBStore._settle

    def _entry(self,attempt,permit,*,claimant='fictional-store-claimant',conn=None):
        conn=conn or self.conn
        observation=self._observation(attempt,'not_seen')
        return conn.execute('SELECT spine.eh_validate_entry(%s,%s,%s,%s,%s::jsonb)',
            (db_util.TENANT,attempt,permit,claimant,json.dumps(observation))).fetchone()[0]

    def test_same_top_level_intent_and_nested_savepoint_cannot_issue_entry(self):
        episode,*_=self._new_episode()
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            with self.conn.transaction():
                attempt=self._prepare(episode);self._claim(attempt);permit=self._permit(attempt)
            with handoff_named(self,'eh_committed_intent'):
                self._entry(attempt,permit['permit_id'])
        # Lawful opposite: actual committed rows, independent top-level boundary.
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            entry=self._entry(attempt,permit['permit_id'])
            self.assertEqual(entry['permit_id'],permit['permit_id'])
            self.assertEqual(entry['lease_generation'],1)
            self.assertEqual(set(entry),{'entry_at_db','first_due_at_db','permit_id','lease_generation','entry_epoch'})
        # No fake callback: this does not witness client ACK or real transport.

    def test_committed_intent_but_new_permit_in_entry_transaction_refuses(self):
        episode,*_=self._new_episode()
        with self.conn.transaction():
            attempt=self._prepare(episode);self._claim(attempt)
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            permit=self._permit(attempt)
            with handoff_named(self,'eh_committed_permit'):
                self._entry(attempt,permit['permit_id'])
        with self.conn.transaction():
            self.assertEqual(self._entry(attempt,permit['permit_id'])['permit_id'],permit['permit_id'])

    def test_old_claimant_and_old_permit_cannot_enter_settled_or_reclaimed_work(self):
        episode,card,attempt,claim,permit=self._prepared_claim()
        self._execution_uncertain(attempt);self._settle(episode,card,attempt)
        # Both the old lease and permit may now be expired. This paired test
        # proves current-state/generation rejection, NOT isolated stale-generation
        # refusal while an old permit is still live; that concurrent C case is owed.
        with handoff_named(self,'eh_entry_claim'):
            self._entry(attempt,permit['permit_id'])
        with self.conn.transaction():
            new=self._claim(attempt);fresh=self._permit(attempt)
        self.assertEqual(new['lease_generation'],2)
        with handoff_named(self,'eh_entry_claim'):
            self._entry(attempt,permit['permit_id'])
        with handoff_named(self,'eh_entry_claim'):
            self._entry(attempt,fresh['permit_id'],claimant='fictional-old-claimant')
        with self.conn.transaction():
            self.assertEqual(self._entry(attempt,fresh['permit_id'])['lease_generation'],2)

    def test_real_freeze_and_revocation_block_current_entry_without_receipt_claim(self):
        from packages.spine.notify.freeze import set_freeze
        episode,card,attempt,claim,permit=self._prepared_claim()
        with self.conn.transaction():self._entry(attempt,permit['permit_id'])
        set_freeze(self.conn,actor_ref='dean-rivera',reason='Fictional freeze witness.',frozen=True,tenant_id=db_util.TENANT)
        try:
            with handoff_named(self,'eh_entry_authority'):self._entry(attempt,permit['permit_id'])
        finally:
            set_freeze(self.conn,actor_ref='dean-rivera',reason='End fictional freeze witness.',frozen=False,tenant_id=db_util.TENANT)
        artifact=self._row('emergency_handoffs','episode_id',episode)['artifact_id']
        r=self.client.post('/api/console/emergency-handoff/artifacts/'+artifact+'/revoke',
            json={'request_id':str(uuid4()),'reason':'Fictional current authority revoked.'})
        self.assertEqual(r.status_code,200,r.text)
        with handoff_named(self,'eh_entry_authority'):self._entry(attempt,permit['permit_id'])
        self.assertEqual(self._row('emergency_handoff_attempts','attempt_id',attempt)['outcome'],None)

    def test_direct_app_locks_include_absent_freeze_table_and_do_not_need_grant(self):
        # This is actual app permission/locking shape, not the timed two-actor race.
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            self.assertEqual(self.conn.execute('SELECT current_user').fetchone()[0],'spine_app')
            for name in ['emergency_handoff_settings','send_policy','tenant_send_freeze',
                         'releases','graph_releases','operators','tenants',
                         'emergency_handoff_heads','emergency_handoff_revocations']:
                self.conn.execute('LOCK TABLE spine.'+name+' IN SHARE MODE')
            locks=self.conn.execute("SELECT c.relname,l.mode FROM pg_locks l JOIN pg_class c ON c.oid=l.relation "
                "WHERE l.pid=pg_backend_pid() AND l.granted AND c.relname='tenant_send_freeze'").fetchall()
            self.assertIn(('tenant_send_freeze','ShareLock'),locks)
        # Actual first-freeze INSERT contender and converse serialized outcome
        # stay in the future C concurrency schedule, with bounded lock timeout.


class GovernedHandoffCutBHistory(unittest.TestCase):
    """Declared receipt models exercise SQL truth bindings only. They are not
    durable fake receipts, real callbacks or authenticated external observations.
    Concrete SQLite/worker recovery remains C-only. No guards are disabled.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api=importlib.import_module('packages.spine.api.app')

    def setUp(self):handoff_isolated_store_fixture(self)
    _row=GovernedHandoffCutBStore._row
    _facts=GovernedHandoffCutBStore._facts
    _new_episode=GovernedHandoffCutBStore._new_episode
    _prepare=GovernedHandoffCutBStore._prepare
    _claim=GovernedHandoffCutBStore._claim
    _permit=GovernedHandoffCutBStore._permit
    _prepared_claim=GovernedHandoffCutBStore._prepared_claim
    _execution_uncertain=GovernedHandoffCutBStore._execution_uncertain
    _observation=GovernedHandoffCutBStore._observation
    _entry=GovernedHandoffCutBFence._entry

    def _receipt_model(self,attempt,permit,outcome):
        a=self._row('emergency_handoff_attempts','attempt_id',attempt)
        with self.conn.transaction():entry=self._entry(attempt,permit['permit_id'])
        decided=datetime.now(timezone.utc).isoformat(timespec='microseconds').replace('+00:00','Z')
        receipt={'store_uuid':a['expected_store_uuid'],'request':a['request_snapshot'],
            'request_sha256':a['request_sha256'],'outcome':outcome,
            'accepted_at_fake':decided if outcome=='accepted' else None,
            'decided_at_fake':decided,'entry':{**entry,'backend_decided_at':decided}}
        receipt['receipt_sha256']=hashlib.sha256(handoff_bytes(receipt)).hexdigest()
        return receipt

    def _known(self,attempt,receipt):
        # Minimal source interface: receipt plus its actual declared provenance.
        # Guard independently derives canonical bytes/hash/outcome/entry mirrors.
        self.conn.execute("UPDATE spine.emergency_handoff_attempts SET receipt_snapshot=%s::jsonb,"
                          "result_provenance='lookup_result' WHERE tenant_id=%s AND attempt_id=%s",
                          (json.dumps(receipt),db_util.TENANT,attempt))

    def test_known_history_and_recovery_are_distinct_ordered_atomic_facts(self):
        for outcome in ['accepted','refused']:
            with self.subTest(outcome=outcome):
                episode,card,attempt,claim,permit=self._prepared_claim()
                receipt=self._receipt_model(attempt,permit,outcome)
                self._execution_uncertain(attempt)
                before=len(self._facts(episode))
                with self.conn.transaction():
                    self.conn.execute('SET LOCAL ROLE spine_app')
                    self._known(attempt,receipt)
                    # SOURCE INTERFACE: caller closes only the derived final
                    # projection, after the immutable known outcome exists.
                    middle=self._row('emergency_handoffs','episode_id',episode)
                    self.assertTrue(middle['recovery_pending'])
                    self.assertEqual(self._facts(episode)[-1]['operation'],'outcome_observed')
                    self.conn.execute('UPDATE spine.emergency_handoffs SET recovery_pending=false '
                                      'WHERE episode_id=%s',(episode,))
                    self.conn.execute('SET CONSTRAINTS ALL IMMEDIATE')
                facts=self._facts(episode)[before:]
                self.assertEqual([f['operation'] for f in facts],['outcome_observed','recovery_completed'])
                self.assertEqual(facts[0]['data'],{'outcome':outcome,'receipt_sha256':receipt['receipt_sha256'],'provenance':'lookup_result'})
                self.assertEqual(facts[1]['data'],{'outcome':outcome})
                self.assertEqual(facts[1]['revision'],facts[0]['revision']+1)
                known=self._row('emergency_handoff_attempts','attempt_id',attempt)
                self.assertEqual(known['receipt_snapshot'],receipt)
                self.assertEqual(known['receipt_canonical_hex'],handoff_bytes(receipt).hex())
                self.assertEqual(self._row('emergency_handoff_outbox','attempt_id',attempt)['state'],'observed')
                count=self.conn.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s "
                    "AND card_id=%s AND literal='redirect.contact_attempted' AND payload->>'variant'='governed_staff_fake'",
                    (db_util.TENANT,card)).fetchone()[0]
                self.assertEqual(count,1 if outcome=='accepted' else 0)
                # Read replay has no delta; actor/worker recovery replay still C.
                snapshot=self._facts(episode)
                r=self.client.get('/api/console/cards/'+card+'/emergency-handoff')
                self.assertEqual(r.status_code,200,r.text)
                self.assertEqual(self._facts(episode),snapshot)
                changed={**receipt,'outcome':'refused' if outcome=='accepted' else 'accepted'}
                with handoff_named(self,'eh_attempt_immutable'):self._known(attempt,changed)

    def test_incomplete_recovery_closure_refuses_outer_commit_and_rolls_back_outcome(self):
        episode,card,attempt,claim,permit=self._prepared_claim()
        receipt=self._receipt_model(attempt,permit,'accepted')
        self._execution_uncertain(attempt)
        facts=self._facts(episode)
        reached_body_end=False
        with self.assertRaises(psycopg.Error) as got:
            with self.conn.transaction():
                self._known(attempt,receipt)
                self.assertEqual(self._facts(episode)[-1]['operation'],'outcome_observed')
                # No SET CONSTRAINTS: refusal must really fire at outer COMMIT.
                reached_body_end=True
        self.assertTrue(reached_body_end,'Expected refusal at outer COMMIT, not an earlier source statement')
        self.assertEqual(got.exception.sqlstate,'23514')
        self.assertEqual(got.exception.diag.constraint_name,'eh_recovery_consistency')
        self.assertEqual(self._facts(episode),facts)
        self.assertIsNone(self._row('emergency_handoff_attempts','attempt_id',attempt)['receipt_snapshot'])

    def test_historical_known_result_after_revocation_preserves_receipt_and_no_new_permit(self):
        episode,card,attempt,claim,permit=self._prepared_claim()
        receipt=self._receipt_model(attempt,permit,'accepted')
        self._execution_uncertain(attempt)
        artifact=self._row('emergency_handoffs','episode_id',episode)['artifact_id']
        r=self.client.post('/api/console/emergency-handoff/artifacts/'+artifact+'/revoke',
            json={'request_id':str(uuid4()),'reason':'Fictional historical observation after revoke.'})
        self.assertEqual(r.status_code,200,r.text)
        before=self.conn.execute('SELECT count(*) FROM spine.emergency_handoff_permits WHERE attempt_id=%s',(attempt,)).fetchone()[0]
        with self.conn.transaction():
            self._known(attempt,receipt)
            self.conn.execute('UPDATE spine.emergency_handoffs SET recovery_pending=false WHERE episode_id=%s',(episode,))
        self.assertEqual(self._row('emergency_handoff_attempts','attempt_id',attempt)['receipt_snapshot'],receipt)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.emergency_handoff_permits WHERE attempt_id=%s',(attempt,)).fetchone()[0],before)
        # No call occurred in this declared-model test, so no 'fake accepted'
        # claim follows merely from the SQL history acceptance.

    def test_fake_wall_clock_before_db_entry_still_binds_a_lawful_receipt(self):
        # E-3 (contract §6/§7): the fake's host wall clock is labelled history,
        # never an authority input. A lawful model whose decided_at_fake precedes
        # the DB entry_at by one second binds; every DB-clock check still applies.
        from datetime import timedelta
        episode,card,attempt,claim,permit=self._prepared_claim()
        model=self._receipt_model(attempt,permit,'accepted')
        entered=datetime.fromisoformat(model['entry']['entry_at_db'].replace('Z','+00:00'))
        early=(entered-timedelta(seconds=1)).isoformat(timespec='microseconds').replace('+00:00','Z')
        receipt={**model,'accepted_at_fake':early,'decided_at_fake':early,
                 'entry':{**model['entry'],'backend_decided_at':early}}
        del receipt['receipt_sha256']
        receipt['receipt_sha256']=hashlib.sha256(handoff_bytes(receipt)).hexdigest()
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            self._known(attempt,receipt)
        known=self._row('emergency_handoff_attempts','attempt_id',attempt)
        self.assertEqual((known['status'],known['outcome'],known['receipt_snapshot']),('observed','accepted',receipt))
        self.assertEqual(datetime.fromisoformat(known['entry_at']),entered)
        self.assertEqual(self._row('emergency_handoff_outbox','attempt_id',attempt)['state'],'observed')
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s "
            "AND literal='redirect.contact_attempted' AND payload->>'variant'='governed_staff_fake'",
            (db_util.TENANT,card)).fetchone()[0],1)


class GovernedHandoffCutBOrigin(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api=importlib.import_module('packages.spine.api.app')

    def setUp(self):handoff_isolated_store_fixture(self)
    _row=GovernedHandoffCutBStore._row
    _facts=GovernedHandoffCutBStore._facts

    def test_later_visible_earlier_transaction_stage_corrects_origin_once(self):
        handoff_ratify(self);handoff_fold(self)
        r=self.client.post('/api/reports',json={'content_text':'There is a fire near the fictional library'})
        self.assertEqual(r.status_code,200,r.text)
        report,card=r.json()['report_id'],r.json()['card_id']
        with psycopg.connect(db_util.DSN,autocommit=True) as producer:
            producer.execute("SELECT set_config('app.tenant_id',%s,false)",(db_util.TENANT,))
            with producer.transaction():
                early=producer.execute('SELECT transaction_timestamp()').fetchone()[0]
                episode=str(self.conn.execute('INSERT INTO spine.emergency_handoffs(tenant_id,card_id) '
                    'VALUES(%s,%s) RETURNING episode_id',(db_util.TENANT,card)).fetchone()[0])
                before=self._row('emergency_handoffs','episode_id',episode)
                self.assertEqual(before['origin_basis'],'discovery_only')
                self.assertIsNotNone(before['origin_at']);self.assertIsNone(before['first_due_at'])
                self.assertLess(early,datetime.fromisoformat(before['origin_at']))
                @contextmanager
                def borrowed_connection():
                    yield producer
                # Actual incumbent callback writer inside a deliberately earlier
                # caller transaction. This is a timing fixture, not ordinary HTTP
                # autocommit evidence; no timestamp is edited or invented.
                with patch.object(self.api,'_conn',borrowed_connection):
                    response=self.api.deflection_rendered(
                        UUID(report), self.api.DeflectionSealIn(render_token=r.json()["render_token"]))
                self.assertTrue(response.sealed)
            source=self.conn.execute("SELECT staging_id,staging_seq,created_at FROM spine.event_staging WHERE tenant_id=%s "
                "AND card_id=%s AND literal='redirect.contact_attempted'",(db_util.TENANT,card)).fetchone()
            self.assertEqual(source[2],early)
        oldfacts=self._facts(episode)
        with self.conn.transaction():
            self.conn.execute("UPDATE spine.emergency_handoffs SET origin_at=%s,origin_basis='callback_stage',"
                "first_due_at=%s+interval '60 seconds' WHERE tenant_id=%s AND episode_id=%s",
                (early,early,db_util.TENANT,episode))
        new=self._row('emergency_handoffs','episode_id',episode)
        self.assertEqual(new['phase'],before['phase'])
        self.assertEqual(datetime.fromisoformat(new['origin_at']),early)
        fact=self._facts(episode)[len(oldfacts)]
        self.assertEqual(fact['operation'],'origin_corrected')
        self.assertEqual(fact['data']['old_origin_basis'],'discovery_only')
        self.assertEqual(fact['data']['new_origin_basis'],'callback_stage')
        self.assertEqual(fact['data']['staging_id_transport'],str(source[0]))
        self.assertEqual(fact['data']['staging_seq'],source[1])
        self.assertIsNone(fact['data']['old_first_due_at'])
        self.assertEqual(datetime.fromisoformat(fact['data']['new_origin_at']),early)
        with handoff_named(self,'eh_episode_immutable'):
            self.conn.execute("UPDATE spine.emergency_handoffs SET origin_at=origin_at+interval '1 second',"
                "first_due_at=first_due_at+interval '1 second' WHERE episode_id=%s",(episode,))
        # No assertion that this short fixture crossed the first deadline; the
        # true before/at/after and late-fold miss schedules remain C timing work.

    def test_legacy_false_sms_stage_cannot_become_web_predecessor(self):
        handoff_ratify(self);handoff_fold(self)
        card=str(self.conn.execute("INSERT INTO spine.cards(tenant_id,overlay) VALUES(%s,'contact_attempted') RETURNING card_id",
                                   (db_util.TENANT,)).fetchone()[0])
        report=str(self.conn.execute("INSERT INTO spine.reports(tenant_id,card_id,source_channel,verification_tier,content_text,provenance,intake_priority) "
            "VALUES(%s,%s,'member_sms','unverified','Fictional old incompatible source','{}','tripwire_lexicon') RETURNING report_id",
            (db_util.TENANT,card)).fetchone()[0])
        payload={'surface':'member_web','report_ref':report,'_actor':{'type':'system_job','ref':'member_web_surface'}}
        for literal in ['redirect.deflection_sealed','redirect.contact_attempted']:
            self.conn.execute('INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) VALUES(%s,%s,%s,%s)',
                              (db_util.TENANT,card,literal,json.dumps(payload)))
        handoff_fold(self)
        handoff_chain(self,'redirect.contact_attempted',card=card)
        # Explicit historical wrong-source declaration fixture, not the current
        # SMS/web producer, which already rejects this callback.
        read=self.client.get('/api/console/cards/'+card+'/emergency-handoff')
        self.assertEqual(read.status_code,200,read.text)
        self.assertEqual(read.json()['eligibility'],'source_incompatible')
        episode=str(self.conn.execute('INSERT INTO spine.emergency_handoffs(tenant_id,card_id) VALUES(%s,%s) RETURNING episode_id',
                                      (db_util.TENANT,card)).fetchone()[0])
        ep=self._row('emergency_handoffs','episode_id',episode)
        self.assertEqual((ep['phase'],ep['manual_reason']),('manual_required','source_incompatible'))
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.emergency_handoff_attempts WHERE episode_id=%s',(episode,)).fetchone()[0],0)

    def test_literal_version_and_legacy_web_shape_remain_disjoint(self):
        from packages.spine.statespec.model import CLOSED_LITERALS
        words={'emergency_handoff.artifact_ratified','emergency_handoff.artifact_revoked','redirect.handoff_progress'}
        self.assertTrue(words <= set(CLOSED_LITERALS))
        rows=self.conn.execute('SELECT literal,added_version FROM spine.event_literals WHERE literal=ANY(%s)',(list(words),)).fetchall()
        self.assertEqual({r[0] for r in rows},words)
        self.assertTrue(all(r[1]=='0127-emergency-handoff/v1' for r in rows))
        report,card=handoff_web(self);handoff_fold(self)
        row=handoff_chain(self,'redirect.contact_attempted',card=card)[0]
        self.assertEqual(row[4],{'surface':'member_web','report_ref':report})
        self.assertNotIn('variant',row[4]);self.assertNotIn('schema',row[4])
        self.assertEqual(row[2:4],('system_job','member_web_surface'))


class GovernedHandoffCutBSourceEdges(unittest.TestCase):
    """PR91 source-model boundaries, before corrected product integration.

    Declared observations/receipts test SQL consistency, not an external lookup,
    provider result, client acknowledgment or performer. These methods are not
    meaningful RED until their actual producer/schema prerequisites succeed.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        handoff_isolated_store_fixture(self)

    _row = GovernedHandoffCutBStore._row
    _facts = GovernedHandoffCutBStore._facts
    _new_episode = GovernedHandoffCutBStore._new_episode
    _prepare = GovernedHandoffCutBStore._prepare
    _claim = GovernedHandoffCutBStore._claim
    _permit = GovernedHandoffCutBStore._permit
    _prepared_claim = GovernedHandoffCutBStore._prepared_claim
    _execution_uncertain = GovernedHandoffCutBStore._execution_uncertain
    _observation = GovernedHandoffCutBStore._observation
    _append_observation = GovernedHandoffCutBStore._append_observation
    _entry = GovernedHandoffCutBFence._entry
    _receipt_model = GovernedHandoffCutBHistory._receipt_model
    _known = GovernedHandoffCutBHistory._known

    def _source_state(self, episode, card, attempt):
        """Observe source rows and ordered proof without manufacturing a state."""
        return {
            'episode': self._row('emergency_handoffs', 'episode_id', episode),
            'attempt': self._row('emergency_handoff_attempts', 'attempt_id', attempt),
            'outbox': self._row('emergency_handoff_outbox', 'attempt_id', attempt),
            'permits': self.conn.execute('SELECT to_jsonb(p) FROM spine.emergency_handoff_permits p '
                'WHERE tenant_id=%s AND attempt_id=%s ORDER BY permit_id',
                (db_util.TENANT, attempt)).fetchall(),
            'progress': self.conn.execute("SELECT card_id,payload FROM spine.event_staging "
                "WHERE tenant_id=%s AND literal='redirect.handoff_progress' "
                "AND payload->>'episode_id'=%s ORDER BY staging_seq",
                (db_util.TENANT, episode)).fetchall(),
            'contacts': self.conn.execute("SELECT card_id,payload FROM spine.event_staging "
                "WHERE tenant_id=%s AND literal='redirect.contact_attempted' "
                "AND payload->>'attempt_id'=%s ORDER BY staging_seq",
                (db_util.TENANT, attempt)).fetchall(),
            'card': self.conn.execute('SELECT overlay FROM spine.cards '
                'WHERE tenant_id=%s AND card_id=%s', (db_util.TENANT, card)).fetchone(),
        }

    def test_standalone_progress_copy_refuses_without_a_source_update(self):
        episode, card, attempt, claim, permit = self._prepared_claim()
        _, other_card = handoff_web(self)
        handoff_fold(self)
        original = self._facts(episode)[-1]
        self.assertEqual(original['operation'], 'permit_reserved')
        before = self._source_state(episode, card, attempt)
        self.assertEqual(sum(row[1] == original for row in before['progress']), 1)
        self.assertEqual(str(next(row[0] for row in before['progress'] if row[1] == original)), card)
        other_before = self.conn.execute('SELECT overlay FROM spine.cards WHERE tenant_id=%s AND card_id=%s',
            (db_util.TENANT, other_card)).fetchone()
        # Both are unsolicited duplicates. The wrong-card subcase observes
        # combined binding/uniqueness refusal; it does not isolate each guard.
        for target in [card, other_card]:
            with self.subTest(target=target), self.conn.transaction():
                self.conn.execute('SET LOCAL ROLE spine_app')
                self.assertEqual(self.conn.execute('SELECT current_user').fetchone()[0], 'spine_app')
                with handoff_named(self, 'eh_progress_binding'):
                    self.conn.execute('INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) '
                        "VALUES(%s,%s,'redirect.handoff_progress',%s::jsonb)",
                        (db_util.TENANT, target, json.dumps(original)))
            self.assertEqual(self._source_state(episode, card, attempt), before)
            self.assertEqual(self.conn.execute('SELECT overlay FROM spine.cards WHERE tenant_id=%s AND card_id=%s',
                (db_util.TENANT, other_card)).fetchone(), other_before)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.emergency_handoffs '
            'WHERE tenant_id=%s AND card_id=%s', (db_util.TENANT, other_card)).fetchone()[0], 0)

    def test_unavailable_preserves_absorbing_reason_and_identical_repeat_is_noop(self):
        for absorbing in ['outcome_unknown', 'artifact_revoked']:
            with self.subTest(absorbing=absorbing):
                episode, card, attempt, claim, permit = self._prepared_claim()
                self._execution_uncertain(attempt)
                if absorbing == 'outcome_unknown':
                    with self.conn.transaction():
                        self.conn.execute('SET LOCAL ROLE spine_app')
                        self._append_observation(attempt, self._observation(attempt, 'conflict'))
                    known = [f for f in self._facts(episode) if f['operation'] == 'outcome_observed'][-1]
                    self.assertEqual(known['data'], {'outcome': 'unknown', 'receipt_sha256': None,
                        'provenance': 'lookup_result', 'result_kind': 'conflict'})
                else:
                    artifact = self._row('emergency_handoffs', 'episode_id', episode)['artifact_id']
                    result = self.client.post('/api/console/emergency-handoff/artifacts/'+artifact+'/revoke',
                        json={'request_id': str(uuid4()), 'reason': 'Fictional authority withdrawn.'})
                    self.assertEqual(result.status_code, 200, result.text)
                    with self.conn.transaction():
                        self.conn.execute('SET LOCAL ROLE spine_app')
                        self.conn.execute("UPDATE spine.emergency_handoffs SET phase='manual_required',"
                            "manual_reason='artifact_revoked' WHERE tenant_id=%s AND episode_id=%s",
                            (db_util.TENANT, episode))
                before = self._source_state(episode, card, attempt)
                self.assertEqual((before['episode']['phase'], before['episode']['manual_reason'],
                    before['episode']['recovery_pending']), ('manual_required', absorbing, True))
                with self.conn.transaction():
                    self.conn.execute('SET LOCAL ROLE spine_app')
                    self.assertEqual(self.conn.execute('SELECT current_user').fetchone()[0], 'spine_app')
                    self._append_observation(attempt, self._observation(attempt, 'unavailable'))
                after = self._source_state(episode, card, attempt)
                self.assertEqual((after['episode']['phase'], after['episode']['manual_reason'],
                    after['episode']['recovery_pending']), ('manual_required', absorbing, True))
                for key in ['episode_id', 'card_id', 'artifact_id', 'artifact_sha256', 'attempt_ids',
                            'origin_at', 'first_due_at', 'contact_index', 'next_due_at']:
                    self.assertEqual(after['episode'][key], before['episode'][key], key)
                for key in ['attempt_id', 'request_snapshot', 'request_sha256', 'expected_store_uuid', 'status']:
                    self.assertEqual(after['attempt'][key], before['attempt'][key], key)
                self.assertEqual(after['outbox'], before['outbox'])
                self.assertEqual(after['permits'], before['permits'])
                self.assertEqual(after['contacts'], before['contacts'])
                self.assertEqual(after['card'], before['card'])
                self.assertEqual(after['progress'][:-1], before['progress'])
                last = after['progress'][-1][1]
                self.assertEqual(last['operation'], 'outcome_observed')
                self.assertEqual(last['data'], {'outcome': 'unknown', 'receipt_sha256': None,
                    'provenance': 'lookup_result', 'result_kind': 'unavailable'})
                self.assertEqual(after['episode']['revision'], before['episode']['revision']+1)
                self.assertEqual(after['attempt']['lookup_observations'][:-1], before['attempt']['lookup_observations'])
                self.assertEqual(after['attempt']['lookup_observations'][-1]['kind'], 'unavailable')
                with self.conn.transaction():
                    self.conn.execute('SET LOCAL ROLE spine_app')
                    self._append_observation(attempt, self._observation(attempt, 'unavailable'))
                self.assertEqual(self._source_state(episode, card, attempt), after)
                with self.conn.transaction():
                    self.conn.execute('SET LOCAL ROLE spine_app')
                    with handoff_named(self, 'eh_episode_transition'):
                        self.conn.execute("UPDATE spine.emergency_handoffs SET phase='queued',manual_reason=NULL "
                            'WHERE tenant_id=%s AND episode_id=%s', (db_util.TENANT, episode))
                    with handoff_named(self, 'eh_outbox_transition'):
                        self._claim(attempt)
                self.assertEqual(self._source_state(episode, card, attempt), after)

    def test_execution_uncertainty_uses_closed_nonnull_contract_causes(self):
        for cause in ['callback_error', 'outcome_commit_ack_uncertain', 'unresolved_claim_recovered']:
            with self.subTest(cause=cause):
                episode, card, attempt, claim, permit = self._prepared_claim()
                with self.conn.transaction():
                    self.conn.execute('SET LOCAL ROLE spine_app')
                    self.assertEqual(self.conn.execute('SELECT current_user').fetchone()[0], 'spine_app')
                    self.conn.execute('UPDATE spine.emergency_handoff_attempts SET uncertainty_cause=%s '
                        'WHERE tenant_id=%s AND attempt_id=%s', (cause, db_util.TENANT, attempt))
                before = self._source_state(episode, card, attempt)
                self.assertTrue(before['episode']['recovery_pending'])
                self.assertEqual(before['outbox']['state'], 'reconcile')
                self.assertEqual(before['attempt']['lookup_observations'], [])
                self.assertEqual(before['progress'][-1][1]['data'], {'outcome': 'unknown',
                    'receipt_sha256': None, 'provenance': 'execution_uncertainty', 'cause': cause})
                for bad in [None, 'commit_ack_uncertain', 'worker_lost']:
                    with self.subTest(bad=bad), self.conn.transaction():
                        self.conn.execute('SET LOCAL ROLE spine_app')
                        with handoff_named(self, 'eh_observation_binding'):
                            self.conn.execute('UPDATE spine.emergency_handoff_attempts SET uncertainty_cause=%s '
                                'WHERE tenant_id=%s AND attempt_id=%s', (bad, db_util.TENANT, attempt))
                    self.assertEqual(self._source_state(episode, card, attempt), before)

    def test_known_receipt_requires_nonnull_provenance_with_lawful_model_positive(self):
        episode, card, attempt, claim, permit = self._prepared_claim()
        # Explicit structural model: no SQLite accept or lookup occurred.
        receipt = self._receipt_model(attempt, permit, 'refused')
        before = self._source_state(episode, card, attempt)
        for bad in [None, 'provider_result']:
            with self.subTest(provenance=bad), self.conn.transaction():
                self.conn.execute('SET LOCAL ROLE spine_app')
                self.assertEqual(self.conn.execute('SELECT current_user').fetchone()[0], 'spine_app')
                with handoff_named(self, 'eh_observation_binding'):
                    self.conn.execute('UPDATE spine.emergency_handoff_attempts SET receipt_snapshot=%s::jsonb,'
                        'result_provenance=%s WHERE tenant_id=%s AND attempt_id=%s',
                        (json.dumps(receipt), bad, db_util.TENANT, attempt))
            self.assertEqual(self._source_state(episode, card, attempt), before)
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            self._known(attempt, receipt)
        after = self._source_state(episode, card, attempt)
        self.assertEqual(after['attempt']['status'], 'observed')
        self.assertEqual(after['attempt']['outcome'], 'refused')
        self.assertEqual(after['attempt']['receipt_snapshot'], receipt)
        self.assertEqual(after['outbox']['state'], 'observed')
        self.assertFalse(after['episode']['recovery_pending'])
        self.assertEqual(after['contacts'], [])
        self.assertEqual(after['progress'][-1][1]['data'], {'outcome': 'refused',
            'receipt_sha256': receipt['receipt_sha256'], 'provenance': 'lookup_result'})
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            self._known(attempt, receipt)
        self.assertEqual(self._source_state(episode, card, attempt), after)


class GovernedHandoffCutBAcceptResultEdges(unittest.TestCase):
    """Proposed source-model witnesses, before product integration; never run.

    actual_result_kind is a finite declared accept result on the attempt row.
    No SQLite operation, callback or authenticated external observation occurs.
    Each method uses its own tenant and this class directly owns its database.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        handoff_isolated_store_fixture(self)

    _row = GovernedHandoffCutBStore._row
    _facts = GovernedHandoffCutBStore._facts
    _new_episode = GovernedHandoffCutBStore._new_episode
    _prepare = GovernedHandoffCutBStore._prepare
    _claim = GovernedHandoffCutBStore._claim
    _permit = GovernedHandoffCutBStore._permit
    _prepared_claim = GovernedHandoffCutBStore._prepared_claim
    _source_state = GovernedHandoffCutBSourceEdges._source_state

    def test_declared_accept_unknown_is_not_a_lookup_and_repeat_is_noop(self):
        for kind, reason in [('unavailable', 'backend_unavailable'), ('conflict', 'outcome_unknown')]:
            with self.subTest(kind=kind):
                episode, card, attempt, claim, permit = self._prepared_claim()
                before = self._source_state(episode, card, attempt)
                with self.conn.transaction():
                    self.conn.execute('SET LOCAL ROLE spine_app')
                    self.conn.execute('UPDATE spine.emergency_handoff_attempts '
                        "SET actual_result_kind=%s,result_provenance='accept_result' "
                        'WHERE tenant_id=%s AND attempt_id=%s', (kind, db_util.TENANT, attempt))
                after = self._source_state(episode, card, attempt)
                self.assertEqual(after['attempt']['lookup_observations'], [])
                self.assertIsNone(after['attempt']['receipt_snapshot'])
                self.assertEqual(after['attempt']['actual_result_kind'], kind)
                self.assertEqual(after['outbox']['state'], 'reconcile')
                self.assertEqual((after['episode']['phase'], after['episode']['manual_reason'],
                                  after['episode']['recovery_pending']), ('manual_required', reason, True))
                new_facts = [row[1] for row in after['progress'][len(before['progress']):]]
                self.assertEqual([f['operation'] for f in new_facts], ['outcome_observed', 'manual_required'])
                self.assertEqual(new_facts[0]['data'], {'outcome': 'unknown', 'receipt_sha256': None,
                    'provenance': 'accept_result', 'result_kind': kind})
                self.assertEqual(after['contacts'], before['contacts'])
                self.assertEqual(after['permits'], before['permits'])
                with self.conn.transaction():
                    self.conn.execute('SET LOCAL ROLE spine_app')
                    self.conn.execute('UPDATE spine.emergency_handoff_attempts '
                        "SET actual_result_kind=%s,result_provenance='accept_result' "
                        'WHERE tenant_id=%s AND attempt_id=%s', (kind, db_util.TENANT, attempt))
                self.assertEqual(self._source_state(episode, card, attempt), after)
                for value, provenance in [(None, 'accept_result'), ('not_seen', 'accept_result'),
                                          ('unknown', 'accept_result'), (kind, None), (kind, 'lookup_result')]:
                    with self.subTest(value=value, provenance=provenance), self.conn.transaction():
                        self.conn.execute('SET LOCAL ROLE spine_app')
                        with handoff_named(self, 'eh_observation_binding'):
                            self.conn.execute('UPDATE spine.emergency_handoff_attempts '
                                'SET actual_result_kind=%s,result_provenance=%s WHERE tenant_id=%s AND attempt_id=%s',
                                (value, provenance, db_util.TENANT, attempt))
                    self.assertEqual(self._source_state(episode, card, attempt), after)

    def test_unconfigured_page_projection_requires_actual_absent_contact(self):
        episode, card, report, artifact = self._new_episode()
        self.assertIsNone(self.conn.execute('SELECT contact_ref FROM spine.oncall_contacts WHERE tenant_id=%s',
            (db_util.TENANT,)).fetchone())
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            self.conn.execute("UPDATE spine.emergency_handoffs SET phase='manual_required',manual_reason='adapter_missing' "
                'WHERE tenant_id=%s AND episode_id=%s', (db_util.TENANT, episode))
            self.conn.execute("UPDATE spine.emergency_handoffs SET page_status='unconfigured_contact' "
                'WHERE tenant_id=%s AND episode_id=%s', (db_util.TENANT, episode))
        self.assertEqual(self._row('emergency_handoffs', 'episode_id', episode)['page_status'], 'unconfigured_contact')
        self.assertIsNone(self._row('emergency_handoffs', 'episode_id', episode)['page_id'])
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s "
            "AND card_id=%s AND literal LIKE 'page.%%'", (db_util.TENANT, card)).fetchone()[0], 0)
        # Separate episode, actual configured contact; no artificial time reset.
        other, other_card, report, artifact = self._new_episode()
        self.conn.execute('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) VALUES(%s,%s)',
            (db_util.TENANT, 'fictional-handoff-oncall'))
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            self.conn.execute("UPDATE spine.emergency_handoffs SET phase='manual_required',manual_reason='adapter_missing' "
                'WHERE tenant_id=%s AND episode_id=%s', (db_util.TENANT, other))
            with handoff_named(self, 'eh_page_binding'):
                self.conn.execute("UPDATE spine.emergency_handoffs SET page_status='unconfigured_contact' "
                    'WHERE tenant_id=%s AND episode_id=%s', (db_util.TENANT, other))
        self.assertEqual(self._row('emergency_handoffs', 'episode_id', other)['page_status'], 'not_due')


class GovernedHandoffCutBRemaining(unittest.TestCase):
    """Finite B source witnesses, unrun. Model observations are not SQLite evidence.

    No source prerequisite, import error, permission error or unrelated refusal
    earns behavioral RED. The class owns one ordinary fixture; each method gets
    a fresh fictional tenant and registers all cleanup through existing helpers.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        handoff_isolated_store_fixture(self)

    _row = GovernedHandoffCutBStore._row
    _facts = GovernedHandoffCutBStore._facts
    _new_episode = GovernedHandoffCutBStore._new_episode
    _prepare = GovernedHandoffCutBStore._prepare
    _claim = GovernedHandoffCutBStore._claim
    _permit = GovernedHandoffCutBStore._permit
    _prepared_claim = GovernedHandoffCutBStore._prepared_claim
    _execution_uncertain = GovernedHandoffCutBStore._execution_uncertain
    _observation = GovernedHandoffCutBStore._observation
    _append_observation = GovernedHandoffCutBStore._append_observation
    _wait_old_lease = GovernedHandoffCutBStore._wait_old_lease
    _settle = GovernedHandoffCutBStore._settle
    _entry = GovernedHandoffCutBFence._entry
    _receipt_model = GovernedHandoffCutBHistory._receipt_model
    _known = GovernedHandoffCutBHistory._known
    _source_state = GovernedHandoffCutBSourceEdges._source_state

    def _app(self):
        self.conn.execute('SET LOCAL ROLE spine_app')
        self.assertEqual(self.conn.execute('SELECT current_user').fetchone()[0], 'spine_app')
        self.assertEqual(self.conn.execute("SELECT current_setting('app.tenant_id')").fetchone()[0], db_util.TENANT)

    def _public_attempt(self, episode, card, attempt, expected):
        before = self._source_state(episode, card, attempt)
        card_response = self.client.get('/api/console/cards/'+card+'/emergency-handoff')
        self.assertEqual(card_response.status_code, 200, card_response.text)
        listing = self.client.get('/api/console/emergency-handoffs?scope=all')
        self.assertEqual(listing.status_code, 200, listing.text)
        listed = [e for e in listing.json()['items'] if e['episode_id'] == episode]
        self.assertEqual(len(listed), 1)
        for item in [card_response.json()['episode'], listed[0]]:
            self.assertEqual(len(item['attempts']), 1)
            wire = item['attempts'][0]
            self.assertEqual(set(wire), {'attempt_id', 'contact_index', 'status', 'entry_at',
                'observed_at', 'outcome', 'receipt_sha256', 'outbox_state', 'contact_ref'})
            self.assertEqual((wire['attempt_id'], wire['status'], wire['outbox_state'], wire['contact_ref']),
                (attempt, 'prepared', expected, 'fictional-safety-desk'))
            for private in ['request_snapshot', 'rendered_text', 'endpoint', 'lookup_observations',
                            'settled_generation', 'settled_revision', 'transition_snapshot']:
                self.assertNotIn(private, wire)
        self.assertEqual(self._source_state(episode, card, attempt), before)

    def test_public_cancelled_and_reclaimed_rails_preserve_identity_privacy_and_read_purity(self):
        episode, card, report, artifact = self._new_episode()
        with self.conn.transaction():
            self._app(); attempt = self._prepare(episode)
        response = self.client.post('/api/console/emergency-handoff/artifacts/'+artifact['artifact_id']+'/revoke',
            json={'request_id': str(uuid4()), 'reason': 'Fictional unentered task withdrawn.'})
        self.assertEqual(response.status_code, 200, response.text)
        with self.conn.transaction():
            self._app()
            self.conn.execute("UPDATE spine.emergency_handoffs SET phase='manual_required',manual_reason='artifact_revoked' "
                'WHERE tenant_id=%s AND episode_id=%s', (db_util.TENANT, episode))
        # Existing source contract requires this mirror; an explicit extra
        # outbox cancellation here would hide a missing producer-side mirror.
        self._public_attempt(episode, card, attempt, 'cancelled')
        episode, card, attempt, claim, permit = self._prepared_claim()
        request = self._row('emergency_handoff_attempts', 'attempt_id', attempt)['request_snapshot']
        self._execution_uncertain(attempt); self._settle(episode, card, attempt)
        with self.conn.transaction():
            self._app(); current = self._claim(attempt); fresh = self._permit(attempt)
        self.assertEqual(current['lease_generation'], 2)
        self.assertEqual(self._facts(episode)[-2]['operation'], 'lease_reclaimed')
        self.assertEqual(self._row('emergency_handoff_attempts', 'attempt_id', attempt)['request_snapshot'], request)
        self._public_attempt(episode, card, attempt, 'claimed')
        # Role-specific pair; the old permit is also expired after real settlement,
        # so this is not isolated live-permit stale-generation concurrency proof.
        with self.conn.transaction():
            self._app()
            with handoff_named(self, 'eh_entry_claim'): self._entry(attempt, permit['permit_id'])
            with handoff_named(self, 'eh_entry_claim'):
                self._entry(attempt, fresh['permit_id'], claimant='fictional-old-claimant')
            self.assertEqual(self._entry(attempt, fresh['permit_id'])['lease_generation'], 2)
        # A historical reclaim must not be resealed as an initial claim. This
        # standalone source-free opposite adds to the existing duplicate case.
        wrong = {**self._facts(episode)[-2], 'operation': 'lease_claimed'}
        before = self._source_state(episode, card, attempt)
        with self.conn.transaction():
            self._app()
            with handoff_named(self, 'eh_progress_binding'):
                self.conn.execute('INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) '
                    "VALUES(%s,%s,'redirect.handoff_progress',%s::jsonb)", (db_util.TENANT, card, json.dumps(wrong)))
        self.assertEqual(self._source_state(episode, card, attempt), before)

    def test_pending_never_claimed_conflict_resolves_only_to_terminal_cancellation(self):
        episode, card, report, artifact = self._new_episode()
        with self.conn.transaction():
            self._app(); attempt = self._prepare(episode)
        before = self._row('emergency_handoff_outbox', 'attempt_id', attempt)
        self.assertEqual((before['state'], before['lease_generation']), ('pending', 0))
        self.assertIsNone(before['lease_expires_at'])
        with self.conn.transaction():
            self._app(); self._append_observation(attempt, self._observation(attempt, 'conflict'))
        self.assertEqual(self._row('emergency_handoff_outbox', 'attempt_id', attempt)['state'], 'reconcile')
        self.assertEqual(self._facts(episode)[-2]['data'], {'outcome': 'unknown', 'receipt_sha256': None,
            'provenance': 'lookup_result', 'result_kind': 'conflict'})
        with self.conn.transaction():
            self._app()
            self.conn.execute('SELECT card_id FROM spine.cards WHERE tenant_id=%s AND card_id=%s FOR UPDATE', (db_util.TENANT, card))
            self.conn.execute('SELECT attempt_id FROM spine.emergency_handoff_outbox WHERE tenant_id=%s AND attempt_id=%s FOR UPDATE', (db_util.TENANT, attempt))
            self._append_observation(attempt, self._observation(attempt, 'not_seen'))
            self.conn.execute("UPDATE spine.emergency_handoff_outbox SET state='cancelled' WHERE tenant_id=%s AND attempt_id=%s", (db_util.TENANT, attempt))
        row = self._row('emergency_handoff_outbox', 'attempt_id', attempt)
        self.assertEqual((row['state'], row['lease_generation']), ('cancelled', 0))
        ep = self._row('emergency_handoffs', 'episode_id', episode)
        self.assertEqual((ep['manual_reason'], ep['recovery_pending']), ('outcome_unknown', False))
        self.assertEqual(self._facts(episode)[-1]['operation'], 'recovery_completed')
        self.assertEqual(self._facts(episode)[-1]['data'], {'outcome': 'not_seen'})
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.emergency_handoff_permits WHERE tenant_id=%s AND attempt_id=%s', (db_util.TENANT, attempt)).fetchone()[0], 0)
        with self.conn.transaction():
            self._app()
            with handoff_named(self, 'eh_outbox_transition'): self._claim(attempt)

    def test_claimed_row_under_newly_absorbing_manualization_owes_reconcile_then_settles_cancelled(self):
        # Contract section 4, cancelled: "if an earlier possible entry exists it
        # must be reconcile instead". A claimed row may already have entered, so
        # a newly absorbing manualization owes recovery; it never stays a live claim.
        episode,card,attempt,claim,permit=self._prepared_claim()
        artifact=self._row('emergency_handoffs','episode_id',episode)['artifact_id']
        response=self.client.post('/api/console/emergency-handoff/artifacts/'+artifact+'/revoke',
            json={'request_id':str(uuid4()),'reason':'Fictional authority withdrawn during a live claim.'})
        self.assertEqual(response.status_code,200,response.text)
        before=self._source_state(episode,card,attempt)
        with self.conn.transaction():
            self._app()
            self.conn.execute("UPDATE spine.emergency_handoffs SET phase='manual_required',manual_reason='artifact_revoked' "
                'WHERE tenant_id=%s AND episode_id=%s',(db_util.TENANT,episode))
        owed=self._source_state(episode,card,attempt)
        self.assertEqual(owed['outbox']['state'],'reconcile')
        self.assertEqual((owed['episode']['phase'],owed['episode']['manual_reason'],owed['episode']['recovery_pending']),
            ('manual_required','artifact_revoked',True))
        new=[r[1]['operation'] for r in owed['progress'][len(before['progress']):]]
        self.assertEqual((new[0],new.count('manual_required')),('manual_required',1))
        self.assertEqual((owed['outbox']['claimant'],owed['outbox']['lease_generation']),
            (claim['claimant'],claim['lease_generation']))
        self.assertEqual(owed['permits'],before['permits']);self.assertEqual(owed['contacts'],[])
        self._wait_old_lease(attempt)
        with self.conn.transaction():
            self._app()
            self.conn.execute('SELECT card_id FROM spine.cards WHERE tenant_id=%s AND card_id=%s FOR UPDATE',(db_util.TENANT,card))
            self.conn.execute('SELECT episode_id FROM spine.emergency_handoffs WHERE tenant_id=%s AND episode_id=%s FOR UPDATE',
                (db_util.TENANT,episode))
            self.conn.execute('SELECT attempt_id FROM spine.emergency_handoff_outbox WHERE tenant_id=%s AND attempt_id=%s FOR UPDATE',
                (db_util.TENANT,attempt))
            self._append_observation(attempt,self._observation(attempt,'not_seen'))
            self.conn.execute("UPDATE spine.emergency_handoff_outbox SET state='cancelled' WHERE tenant_id=%s AND attempt_id=%s",
                (db_util.TENANT,attempt))
        after=self._source_state(episode,card,attempt)
        self.assertEqual(after['outbox']['state'],'cancelled')
        self.assertEqual((after['episode']['phase'],after['episode']['manual_reason'],after['episode']['recovery_pending']),
            ('manual_required','artifact_revoked',False))
        delta=[r[1] for r in after['progress'][len(owed['progress']):]]
        self.assertEqual([f['operation'] for f in delta],['recovery_completed'])
        self.assertEqual(delta[0]['data'],{'outcome':'not_seen'})
        with handoff_named(self,'eh_outbox_transition'):self._claim(attempt)

    def test_accept_unknown_then_known_history_after_real_revoke_or_manual_confirmation(self):
        for later in ['revoke', 'confirm']:
            with self.subTest(later=later):
                episode, card, attempt, claim, permit = self._prepared_claim()
                # Structural receipt model created while actual entry preflight
                # is applicable. No SQLite call or real acceptance is asserted.
                receipt = self._receipt_model(attempt, permit, 'accepted')
                with self.conn.transaction():
                    self._app()
                    self.conn.execute("UPDATE spine.emergency_handoff_attempts SET actual_result_kind='unavailable',result_provenance='accept_result' "
                        'WHERE tenant_id=%s AND attempt_id=%s', (db_util.TENANT, attempt))
                self.assertEqual(self._row('emergency_handoff_attempts', 'attempt_id', attempt)['lookup_observations'], [])
                if later == 'revoke':
                    artifact = self._row('emergency_handoffs', 'episode_id', episode)['artifact_id']
                    response = self.client.post('/api/console/emergency-handoff/artifacts/'+artifact+'/revoke',
                        json={'request_id': str(uuid4()), 'reason': 'Fictional authority withdrawn after possible entry.'})
                    self.assertEqual(response.status_code, 200, response.text)
                    with self.conn.transaction():
                        self._app()
                        self.conn.execute("UPDATE spine.emergency_handoffs SET phase='manual_required',manual_reason='artifact_revoked' WHERE tenant_id=%s AND episode_id=%s", (db_util.TENANT, episode))
                    expected = ('manual_required', 'artifact_revoked')
                else:
                    response = self.client.post('/api/console/cards/'+card+'/handoff-confirmed',
                        json={'reason': 'Fictional named human completed the handoff.'})
                    self.assertEqual(response.status_code, 200, response.text)
                    expected = ('human_confirmed', None)
                before = self._source_state(episode, card, attempt)
                self.assertTrue(before['episode']['recovery_pending'])
                with self.conn.transaction():
                    self._app(); self._known(attempt, receipt)
                    self.assertTrue(self._row('emergency_handoffs', 'episode_id', episode)['recovery_pending'])
                    self.conn.execute('UPDATE spine.emergency_handoffs SET recovery_pending=false WHERE tenant_id=%s AND episode_id=%s', (db_util.TENANT, episode))
                after = self._source_state(episode, card, attempt)
                self.assertEqual((after['episode']['phase'], after['episode']['manual_reason']), expected)
                self.assertFalse(after['episode']['recovery_pending'])
                self.assertEqual(after['attempt']['receipt_snapshot'], receipt)
                self.assertEqual(datetime.fromisoformat(after['attempt']['entry_at']), datetime.fromisoformat(receipt['entry']['entry_at_db']))
                self.assertEqual(after['permits'], before['permits'])
                delta = [r[1] for r in after['progress'][len(before['progress']):]]
                self.assertEqual([f['operation'] for f in delta], ['outcome_observed', 'recovery_completed'])
                self.assertEqual(len(after['contacts']), 1)
                with self.conn.transaction():
                    self._app(); self._known(attempt, receipt)
                self.assertEqual(self._source_state(episode, card, attempt), after)

    def test_two_proof_capture_survives_immediate_checks_and_nested_rollback(self):
        episode, card, attempt, claim, permit = self._prepared_claim()
        before = self._source_state(episode, card, attempt)
        class Undo(Exception): pass
        with self.conn.transaction():
            self._app()
            try:
                with self.conn.transaction():
                    self._append_observation(attempt, self._observation(attempt, 'conflict'))
                    facts = self._facts(episode)[len(before['progress']):]
                    self.assertEqual([f['operation'] for f in facts], ['outcome_observed', 'manual_required'])
                    self.assertEqual([f['revision'] for f in facts], [before['episode']['revision']+1, before['episode']['revision']+2])
                    capture = self._row('emergency_handoff_attempts', 'attempt_id', attempt)['transition_snapshot']
                    self.assertEqual(capture['proofs'], facts)
                    self.conn.execute('SET CONSTRAINTS ALL IMMEDIATE')
                    raise Undo
            except Undo: pass
            self.assertEqual(self._source_state(episode, card, attempt), before)
            self._append_observation(attempt, self._observation(attempt, 'unavailable'))
            exact = self._facts(episode)[len(before['progress']):]
            self.assertEqual([f['operation'] for f in exact], ['outcome_observed', 'manual_required'])
            self.assertEqual(exact[0]['data']['result_kind'], 'unavailable')
            self.conn.execute('SET CONSTRAINTS ALL IMMEDIATE')
        after = self._source_state(episode, card, attempt)
        self.assertEqual([r[1] for r in after['progress'][len(before['progress']):]], exact)
        self.assertEqual(after['episode']['revision'], before['episode']['revision']+2)
        self.assertEqual(after['episode']['manual_reason'], 'backend_unavailable')
        self.assertEqual(len(after['attempt']['lookup_observations']), 1)
        self.assertEqual(after['attempt']['lookup_observations'][0]['kind'], 'unavailable')
        self.assertEqual(after['contacts'], [])

    def test_page_source_and_proof_opposites_preserve_real_sent_and_ack_rows(self):
        from packages.spine.paging import _page, acknowledge_page
        episode, card, report, artifact = self._new_episode()
        with self.conn.transaction():
            self._app()
            self.conn.execute("UPDATE spine.emergency_handoffs SET phase='manual_required',manual_reason='adapter_missing' WHERE tenant_id=%s AND episode_id=%s", (db_util.TENANT, episode))
        self.conn.execute('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) VALUES(%s,%s)', (db_util.TENANT, 'fictional-review-oncall'))
        minutes = self.conn.execute("SELECT (value->>'minutes')::integer FROM spine.send_policy WHERE policy_key='oncall_page_ack' ORDER BY version DESC LIMIT 1").fetchone()[0]
        self.assertEqual(_page(self.conn, tenant_id=db_util.TENANT, subject_kind='emergency_handoff', subject_id=episode,
            card_id=card, contact_ref='fictional-review-oncall', channel='seam', ack_minutes=minutes, extra={}), 1)
        page = self.conn.execute("SELECT to_jsonb(p) FROM spine.pages p WHERE tenant_id=%s AND subject_kind='emergency_handoff' AND subject_id=%s", (db_util.TENANT, episode)).fetchone()[0]
        original = self.conn.execute("SELECT payload FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s AND literal='page.sent'", (db_util.TENANT, card)).fetchone()[0]
        _, other_card = handoff_web(self)
        def snapshot():
            return (self.conn.execute('SELECT to_jsonb(p) FROM spine.pages p WHERE page_id=%s', (page['page_id'],)).fetchone()[0],
                self._row('emergency_handoffs', 'episode_id', episode),
                self.conn.execute("SELECT card_id,literal,payload FROM spine.event_staging WHERE tenant_id=%s AND payload->>'page_id'=%s ORDER BY staging_seq", (db_util.TENANT, page['page_id'])).fetchall())
        before = snapshot()
        for target, body in [(other_card, original), (card, {**original, '_actor': {'type':'human','ref':'dean-rivera'}}), (card, original)]:
            with self.subTest(target=target, body=body), self.conn.transaction():
                self._app()
                with handoff_named(self, 'eh_page_binding'):
                    self.conn.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) VALUES(%s,%s,'page.sent',%s::jsonb)", (db_util.TENANT, target, json.dumps(body)))
            self.assertEqual(snapshot(), before)
        self.assertGreater(datetime.fromisoformat(page['ack_deadline']), self.conn.execute('SELECT clock_timestamp()').fetchone()[0])
        for statement in ["UPDATE spine.pages SET ack_deadline=ack_deadline+interval '1 second' WHERE page_id=%s",
                          "UPDATE spine.pages SET stale_sealed_at=clock_timestamp() WHERE page_id=%s"]:
            with self.conn.transaction():
                self._app()
                with handoff_named(self, 'eh_page_binding'): self.conn.execute(statement, (page['page_id'],))
            self.assertEqual(snapshot(), before)
        acknowledge_page(self.conn, tenant_id=db_util.TENANT, page_id=page['page_id'], actor_ref='dean-rivera')
        self.assertEqual(self._row('emergency_handoffs', 'episode_id', episode)['page_status'], 'acknowledged_seam')
        self.assertNotEqual(self._row('emergency_handoffs', 'episode_id', episode)['phase'], 'human_confirmed')
        # A lawful genuinely overdue stale emission is still a separate B clock
        # obligation; this method does not backdate or claim its positive.

    def test_awaiting_fold_then_actual_source_and_ambiguous_wrong_link_refusals(self):
        handoff_ratify(self); handoff_fold(self)
        report, card = handoff_web(self)
        source = self.conn.execute("SELECT staging_id,created_at,payload FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s AND literal='redirect.contact_attempted'", (db_util.TENANT, card)).fetchone()
        def counts():
            # Full source and fact snapshots make GET purity observable, not
            # merely absence of newly allocated attempts.
            return self._tenant_rows(db_util.TENANT)
        baseline = counts()
        response = self.client.get('/api/console/cards/'+card+'/emergency-handoff')
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()['eligibility'], 'awaiting_fold')
        self.assertEqual(counts(), baseline)
        with self.conn.transaction():
            self._app()
            episode = str(self.conn.execute('INSERT INTO spine.emergency_handoffs(tenant_id,card_id) VALUES(%s,%s) RETURNING episode_id', (db_util.TENANT, card)).fetchone()[0])
        waiting = self._row('emergency_handoffs','episode_id',episode)
        self.assertEqual(waiting['phase'],'waiting_proof')
        handoff_fold(self)
        self.assertEqual(self.client.get('/api/console/cards/'+card+'/emergency-handoff').json()['eligibility'], 'eligible')
        with self.conn.transaction():
            self._app()
            self.conn.execute("UPDATE spine.emergency_handoffs SET phase='queued',manual_reason=NULL WHERE tenant_id=%s AND episode_id=%s", (db_util.TENANT, episode))
        current = self._row('emergency_handoffs','episode_id',episode)
        self.assertEqual(current['origin_at'],waiting['origin_at'])
        self.assertEqual(current['first_due_at'],waiting['first_due_at'])
        self.assertEqual(datetime.fromisoformat(current['origin_at']),source[1])
        # Historical duplicate declaration, not a second current callback.
        self.conn.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) VALUES(%s,%s,'redirect.contact_attempted',%s::jsonb)", (db_util.TENANT,card,json.dumps(source[2])))
        baseline = counts()
        response = self.client.get('/api/console/cards/'+card+'/emergency-handoff')
        self.assertEqual(response.status_code,200,response.text)
        self.assertEqual(response.json()['eligibility'],'ambiguous_predecessor')
        self.assertEqual(counts(),baseline)
        # Wrong relationship uses two real reports/cards. The newly admitted
        # second report is never rendered; only this labeled historical model
        # falsely links the first report's source words onto its real card.
        label=uuid4().hex.translate(str.maketrans('0123456789','ghijklmnop'))
        other=self.client.post('/api/reports',json={'content_text':'There is a fire near the fictional hall '+label})
        self.assertEqual(other.status_code,200,other.text)
        other_card=other.json()['card_id']
        self.conn.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) VALUES(%s,%s,'redirect.contact_attempted',%s::jsonb)",(db_util.TENANT,other_card,json.dumps(source[2])))
        baseline=counts()
        response=self.client.get('/api/console/cards/'+other_card+'/emergency-handoff')
        self.assertEqual(response.status_code,200,response.text)
        self.assertEqual(response.json()['overlay'],'engaged')
        self.assertEqual(response.json()['eligibility'],'no_compatible_predecessor')
        self.assertEqual(counts(),baseline)
        # Engaged public reads intentionally stop before source classification.
        # Exercise the deliberately wrong relationship at both actual lower-level
        # readers without rendering, deleting history or weakening that gate.
        from packages.spine.triage.handoff import _source_read
        with self.conn.transaction(), self.conn.cursor() as cur:
            self._app()
            self.assertEqual(_source_read(cur, db_util.TENANT, other_card), ('source_incompatible', None))
            classified = cur.execute('SELECT spine.eh_predecessor(%s,%s)', (db_util.TENANT, other_card)).fetchone()[0]
            self.assertEqual(classified['status'], 'source_incompatible')
            self.assertIsNone(classified['predecessor'])
        self.assertEqual(counts(),baseline)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.emergency_handoff_attempts WHERE tenant_id=%s',(db_util.TENANT,)).fetchone()[0],0)

    def _waiting_proof_episode(self):
        _,artifact=handoff_ratify(self);handoff_fold(self)
        report,card=handoff_web(self)
        with self.conn.transaction():
            self._app()
            episode=str(self.conn.execute('INSERT INTO spine.emergency_handoffs(tenant_id,card_id) '
                'VALUES(%s,%s) RETURNING episode_id',(db_util.TENANT,card)).fetchone()[0])
        waiting=self._row('emergency_handoffs','episode_id',episode)
        self.assertEqual((waiting['phase'],waiting['artifact_id']),('waiting_proof',None))
        return episode,card,artifact

    def test_waiting_proof_whose_source_seals_under_a_revoked_head_is_manualized_as_revoked(self):
        # E-2, artifact side: discovered awaiting the fold (null artifact); the
        # head is revoked, then the source seals. Discovery would now say
        # artifact_revoked because a head exists, never artifact_missing.
        episode,card,artifact=self._waiting_proof_episode()
        response=self.client.post('/api/console/emergency-handoff/artifacts/'+artifact['artifact_id']+'/revoke',
            json={'request_id':str(uuid4()),'reason':'Fictional authority withdrawn before the source sealed.'})
        self.assertEqual(response.status_code,200,response.text)
        handoff_fold(self)
        self.assertEqual(self.client.get('/api/console/cards/'+card+'/emergency-handoff').json()['eligibility'],'eligible')
        facts=self._facts(episode)
        with self.conn.transaction():
            self._app()
            self.conn.execute("UPDATE spine.emergency_handoffs SET phase='manual_required',manual_reason='artifact_revoked' "
                'WHERE tenant_id=%s AND episode_id=%s',(db_util.TENANT,episode))
        row=self._row('emergency_handoffs','episode_id',episode)
        self.assertEqual((row['phase'],row['manual_reason'],row['artifact_id'],row['recovery_pending']),
            ('manual_required','artifact_revoked',None,False))
        new=[f['operation'] for f in self._facts(episode)[len(facts):]]
        self.assertEqual((new[0],new.count('manual_required')),('manual_required',1))
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.emergency_handoff_attempts WHERE tenant_id=%s AND episode_id=%s',
            (db_util.TENANT,episode)).fetchone()[0],0)

    def test_waiting_proof_under_a_valid_sealed_head_is_never_manualized_as_artifact_missing(self):
        # E-2's opposite: a head exists and the source seals, so artifact_missing
        # is false; the episode stays waiting_proof, still able to bind.
        episode,card,artifact=self._waiting_proof_episode()
        handoff_fold(self)
        before=self._row('emergency_handoffs','episode_id',episode)
        with self.conn.transaction():
            self._app()
            with handoff_named(self,'eh_episode_transition'):
                self.conn.execute("UPDATE spine.emergency_handoffs SET phase='manual_required',manual_reason='artifact_missing' "
                    'WHERE tenant_id=%s AND episode_id=%s',(db_util.TENANT,episode))
        self.assertEqual(self._row('emergency_handoffs','episode_id',episode),before)

    def test_later_distinct_compatible_same_card_occurrence_is_not_duplicate_ambiguity(self):
        episode, card, report, artifact = self._new_episode()
        original = self._row('emergency_handoffs','episode_id',episode)
        prior = handoff_chain(self,'redirect.contact_attempted',card=card)
        self.assertEqual(len(prior),1)
        # Historical structural model, not a new re-engagement producer. Both
        # report/card links exist and both folded words have incumbent shapes.
        later_report = str(self.conn.execute("INSERT INTO spine.reports(tenant_id,card_id,source_channel,verification_tier,content_text,provenance,intake_priority) "
            "VALUES(%s,%s,'member_web','unverified','Fictional later occurrence','{}','tripwire_lexicon') RETURNING report_id", (db_util.TENANT,card)).fetchone()[0])
        payload={'surface':'member_web','report_ref':later_report,'_actor':{'type':'system_job','ref':'member_web_surface'}}
        with self.conn.transaction():
            for literal in ['redirect.deflection_sealed','redirect.contact_attempted']:
                self.conn.execute('INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) VALUES(%s,%s,%s,%s::jsonb)',(db_util.TENANT,card,literal,json.dumps(payload)))
        handoff_fold(self)
        events=handoff_chain(self,'redirect.contact_attempted',card=card)
        self.assertEqual(len(events),2)
        self.assertEqual([r[4]['report_ref'] for r in events],[report,later_report])
        self.assertLess(events[0][0],events[1][0])
        facts=self._facts(episode)
        response=self.client.get('/api/console/cards/'+card+'/emergency-handoff')
        self.assertEqual(response.status_code,200,response.text)
        self.assertEqual(response.json()['eligibility'],'unsupported_occurrence')
        self.assertEqual(self._row('emergency_handoffs','episode_id',episode),original)
        self.assertEqual(self._facts(episode),facts)
        # The precise adopted reason must also reach the surviving episode,
        # not merely decorate GET while invalid_reason collapses it elsewhere.
        with self.conn.transaction():
            self._app()
            self.conn.execute("UPDATE spine.emergency_handoffs SET phase='manual_required',manual_reason='unsupported_occurrence' "
                'WHERE tenant_id=%s AND episode_id=%s',(db_util.TENANT,episode))
        current=self._row('emergency_handoffs','episode_id',episode)
        self.assertEqual((current['phase'],current['manual_reason']),('manual_required','unsupported_occurrence'))
        for key in ['episode_id','card_id','predecessor','predecessor_seq','artifact_id','artifact_sha256',
                    'origin_at','first_due_at','attempt_ids','contact_index']:
            self.assertEqual(current[key],original[key],key)
        self.assertEqual(self._facts(episode)[len(facts)]['operation'],'manual_required')
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.emergency_handoff_attempts WHERE tenant_id=%s',(db_util.TENANT,)).fetchone()[0],0)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.emergency_handoff_permits WHERE tenant_id=%s',(db_util.TENANT,)).fetchone()[0],0)

    def _tenant_rows(self, tenant):
        # Fixture-owner readback, expressly not evidence that RLS permitted an
        # app read. Table names are this closed literal list only.
        tables=['emergency_handoff_artifacts','emergency_handoff_heads','emergency_handoff_revocations',
            'emergency_handoffs','emergency_handoff_attempts','emergency_handoff_outbox','emergency_handoff_permits',
            'event_staging','events']
        return {name:self.conn.execute('SELECT to_jsonb(x) FROM spine.'+name+' x WHERE tenant_id=%s ORDER BY to_jsonb(x)::text',(tenant,)).fetchall() for name in tables}

    def _second_tenant(self):
        # Same real seeded graph/operator recipe as the committed isolated
        # fixture, copying only current ordinary columns and omitting generated.
        tenant=str(uuid4());label=uuid4().hex.translate(str.maketrans('0123456789','ghijklmnop'))
        self.conn.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,'Fictional Other Campus',true)",(tenant,'handoff-'+label))
        for table in ['graph_releases','graph_nodes','graph_edges']:
            columns=[r[0] for r in self.conn.execute("SELECT a.attname FROM pg_attribute a JOIN pg_class c ON c.oid=a.attrelid WHERE c.relnamespace='spine'::regnamespace AND c.relname=%s AND a.attnum>0 AND NOT a.attisdropped AND a.attgenerated='' ORDER BY a.attnum",(table,)).fetchall()]
            names=','.join('"'+c.replace('"','""')+'"' for c in columns)
            select=','.join('%s::uuid' if c=='tenant_id' else 'g."'+c.replace('"','""')+'"' for c in columns)
            self.assertGreater(self.conn.execute('INSERT INTO spine.'+table+'('+names+') SELECT '+select+' FROM spine.'+table+' g WHERE tenant_id=%s',(tenant,db_util.TENANT)).rowcount,0)
        self.assertEqual(self.conn.execute('INSERT INTO spine.operators(tenant_id,handle,display_name,password_hash,active) SELECT %s,handle,display_name,password_hash,true FROM spine.operators WHERE tenant_id=%s AND handle=%s',(tenant,db_util.TENANT,'dean-rivera')).rowcount,1)
        return tenant

    def test_all_seven_tenant_writers_have_reachable_scope_opposites(self):
        own=db_util.TENANT
        episode,card,attempt,claim,permit=self._prepared_claim()
        _,replacement=handoff_ratify(self)  # actual own head advance and revocation
        foreign=self._second_tenant()
        try:
            self.conn.execute("SELECT set_config('app.tenant_id',%s,false)",(foreign,))
            with patch.object(db_util,'TENANT',foreign),patch.dict(os.environ,SPINE_TENANT_ID=foreign):
                other_ep,other_card,other_attempt,other_claim,other_permit=self._prepared_claim()
                _,other_head=handoff_ratify(self)
        finally:
            self.conn.execute("SELECT set_config('app.tenant_id',%s,false)",(own,))
        handoff_login(self)
        expected={own:self._tenant_rows(own),foreign:self._tenant_rows(foreign)}
        for table in list(expected[foreign])[:7]:
            self.assertTrue(expected[own][table],table);self.assertTrue(expected[foreign][table],table)
            with self.conn.transaction():
                self._app()
                self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.'+table+' WHERE tenant_id=%s',(foreign,)).fetchone()[0],0)
                self.assertGreater(self.conn.execute('SELECT count(*) FROM spine.'+table+' WHERE tenant_id=%s',(own,)).fetchone()[0],0)
                sql='UPDATE spine.'+table+' SET tenant_id=tenant_id WHERE tenant_id=%s RETURNING tenant_id'
                if table in ['emergency_handoff_artifacts','emergency_handoff_revocations','emergency_handoff_permits']:
                    # Statement-level refusal is immutability, not isolated RLS.
                    with handoff_named(self,'eh_immutable'):self.conn.execute(sql,(foreign,))
                else:
                    changed=self.conn.execute(sql,(foreign,))
                    self.assertEqual(changed.rowcount,0);self.assertEqual(changed.fetchall(),[])
            self.assertEqual(self._tenant_rows(own),expected[own]);self.assertEqual(self._tenant_rows(foreign),expected[foreign])
        actor=str(self.conn.execute('SELECT operator_id FROM spine.operators WHERE tenant_id=%s AND handle=%s',(own,'dean-rivera')).fetchone()[0])
        other_actor=str(self.conn.execute('SELECT operator_id FROM spine.operators WHERE tenant_id=%s AND handle=%s',(foreign,'dean-rivera')).fetchone()[0])
        request={'action':'revoke','tenant_id':own,'actor_id':actor,'body':{'request_id':str(uuid4()),'artifact_id':other_head['artifact_id'],'reason':'Fictional wrong-campus attempt.'}}
        # Exact existing source names, not an alternative SQLSTATE catch-all.
        opposites=[
            ('eh_head','UPDATE spine.emergency_handoff_heads SET artifact_id=%s WHERE tenant_id=%s',(other_head['artifact_id'],own)),
            ('eh_revocation_request','INSERT INTO spine.emergency_handoff_revocations(tenant_id,artifact_id,request_id,request_snapshot) VALUES(%s,%s,%s,%s::jsonb)',(own,other_head['artifact_id'],request['body']['request_id'],json.dumps(request))),
            ('eh_episode_transition','INSERT INTO spine.emergency_handoffs(tenant_id,card_id) VALUES(%s,%s)',(own,other_card)),
            ('eh_attempt_slot','INSERT INTO spine.emergency_handoff_attempts(tenant_id,episode_id,contact_index,expected_store_uuid) VALUES(%s,%s,0,%s)',(own,other_ep,str(uuid4()))),
            ('eh_outbox_transition','UPDATE spine.emergency_handoff_outbox SET attempt_id=%s WHERE tenant_id=%s AND attempt_id=%s',(other_attempt,own,attempt)),
            ('eh_permit_claim','INSERT INTO spine.emergency_handoff_permits(tenant_id,attempt_id) VALUES(%s,%s)',(own,other_attempt))]
        for name,sql,args in opposites:
            with self.subTest(name=name),self.conn.transaction():
                self._app();self.conn.execute("SELECT set_config('app.handoff_actor_id',%s,true)",(actor,))
                with handoff_named(self,name):self.conn.execute(sql,args)
            self.assertEqual(self._tenant_rows(own),expected[own]);self.assertEqual(self._tenant_rows(foreign),expected[foreign])
        # Artifact constructor with a real foreign directory actor reaches eh_actor.
        body=handoff_body(self);request={'action':'ratify','tenant_id':own,'actor_id':other_actor,'body':body}
        with self.conn.transaction():
            self._app();self.conn.execute("SELECT set_config('app.handoff_actor_id',%s,true)",(other_actor,))
            with handoff_named(self,'eh_actor'):
                self.conn.execute('INSERT INTO spine.emergency_handoff_artifacts(tenant_id,request_id,request_snapshot) VALUES(%s,%s,%s::jsonb)',(own,body['request_id'],json.dumps(request)))
        self.assertEqual(self._tenant_rows(own),expected[own]);self.assertEqual(self._tenant_rows(foreign),expected[foreign])

    def test_current_permit_and_current_authority_fences_have_actual_app_role_opposites(self):
        from packages.spine.notify.freeze import set_freeze
        episode,card,report,artifact=self._new_episode()
        with self.conn.transaction():
            self._app();attempt=self._prepare(episode);self._claim(attempt)
        with self.conn.transaction():
            self._app();permit=self._permit(attempt)
            with handoff_named(self,'eh_committed_permit'):self._entry(attempt,permit['permit_id'])
        with self.conn.transaction():
            self._app();entry=self._entry(attempt,permit['permit_id'])
            self.assertEqual(entry['permit_id'],permit['permit_id'])
            print('HANDOFF_APP_ENTRY_ENGINE',self.conn.execute('SHOW server_version').fetchone()[0],flush=True)
        # Real existing freeze writer; this is sequential role coverage, not C's
        # first-insert contender or proof that locks span a real callback.
        set_freeze(self.conn,actor_ref='dean-rivera',reason='Fictional role witness.',frozen=True,tenant_id=db_util.TENANT)
        try:
            with self.conn.transaction():
                self._app()
                with handoff_named(self,'eh_entry_authority'):self._entry(attempt,permit['permit_id'])
        finally:
            set_freeze(self.conn,actor_ref='dean-rivera',reason='End fictional role witness.',frozen=False,tenant_id=db_util.TENANT)
        response=self.client.post('/api/console/emergency-handoff/artifacts/'+artifact['artifact_id']+'/revoke',json={'request_id':str(uuid4()),'reason':'Fictional authority ended.'})
        self.assertEqual(response.status_code,200,response.text)
        with self.conn.transaction():
            self._app()
            with handoff_named(self,'eh_entry_authority'):self._entry(attempt,permit['permit_id'])
        self.assertIsNone(self._row('emergency_handoff_attempts','attempt_id',attempt)['receipt_snapshot'])


    def test_disabled_ratifier_preserves_distinct_active_owner_and_allows_safe_manual_cancellation(self):
        # Real directory fixture and actual human HTTP ratification. No fake
        # callback, receipt model, claim or permit is needed for unentered work.
        owner_handle='fictional-handoff-owner'
        owner=str(self.conn.execute('INSERT INTO spine.operators(tenant_id,handle,display_name,password_hash,active) '
            "SELECT tenant_id,%s,'Fictional Duty Owner',password_hash,true FROM spine.operators "
            'WHERE tenant_id=%s AND handle=%s RETURNING operator_id',
            (owner_handle,db_util.TENANT,'dean-rivera')).fetchone()[0])
        handoff_login(self)
        body=handoff_body(self);body['owner_handle']=owner_handle
        ratified=self.client.post('/api/console/emergency-handoff/artifacts',json=body)
        self.assertEqual(ratified.status_code,201,ratified.text)
        handoff_fold(self)
        report,card=handoff_web(self);handoff_fold(self)
        with self.conn.transaction():
            self._app()
            episode=str(self.conn.execute('INSERT INTO spine.emergency_handoffs(tenant_id,card_id) '
                'VALUES(%s,%s) RETURNING episode_id',(db_util.TENANT,card)).fetchone()[0])
            attempt=self._prepare(episode)
        initial=self._row('emergency_handoffs','episode_id',episode)
        self.assertEqual(initial['owner_operator_id'],owner)
        with self.conn.transaction():
            self._app()
            epoch=self.conn.execute('SELECT spine.eh_current_epoch(%s,%s)',(db_util.TENANT,episode)).fetchone()[0]
            self.assertEqual(epoch['owner_operator_id'],owner)
            with handoff_named(self,'eh_episode_transition'):
                self.conn.execute("UPDATE spine.emergency_handoffs SET phase='manual_required',manual_reason='owner_unavailable' "
                    'WHERE tenant_id=%s AND episode_id=%s',(db_util.TENANT,episode))
        changed=self.conn.execute("UPDATE spine.operators SET active=false WHERE tenant_id=%s AND handle='dean-rivera'",
            (db_util.TENANT,))
        self.assertEqual(changed.rowcount,1)
        self.assertIs(self.conn.execute('SELECT active FROM spine.operators WHERE tenant_id=%s AND operator_id=%s',
            (db_util.TENANT,owner)).fetchone()[0],True)
        with self.conn.transaction():
            self._app()
            with handoff_named(self,'eh_entry_authority'):
                self.conn.execute('SELECT spine.eh_current_epoch(%s,%s)',(db_util.TENANT,episode))
        before=self._source_state(episode,card,attempt)
        # Positive safe-state transition is the regression: frozen r3's current
        # epoch checks ratifier activity but invalid_reason checks only episode
        # owner. A refusal here is not successful handling of invalid authority.
        with self.conn.transaction():
            self._app()
            self.conn.execute("UPDATE spine.emergency_handoffs SET phase='manual_required',manual_reason='owner_unavailable' "
                'WHERE tenant_id=%s AND episode_id=%s',(db_util.TENANT,episode))
            self.conn.execute("UPDATE spine.emergency_handoff_outbox SET state='cancelled' WHERE tenant_id=%s AND attempt_id=%s",
                (db_util.TENANT,attempt))
        after=self._source_state(episode,card,attempt)
        self.assertEqual((after['episode']['phase'],after['episode']['manual_reason']),('manual_required','owner_unavailable'))
        self.assertEqual(after['episode']['owner_operator_id'],owner)
        self.assertEqual(after['episode']['first_due_at'],before['episode']['first_due_at'])
        self.assertEqual((after['outbox']['state'],after['outbox']['lease_generation']),('cancelled',0))
        self.assertFalse(after['episode']['recovery_pending'])
        self.assertEqual(after['permits'],[]);self.assertEqual(after['contacts'],[])
        facts=[r[1] for r in after['progress'][len(before['progress']):]]
        self.assertEqual([f['operation'] for f in facts],['manual_required'])
        login=self.client.post('/api/console/session/login',json={'handle':owner_handle,'password':'meridian-sandbox'})
        self.assertEqual(login.status_code,200,login.text)
        read=self.client.get('/api/console/cards/'+card+'/emergency-handoff')
        self.assertEqual(read.status_code,200,read.text)
        public=read.json()['episode']
        self.assertEqual((public['owner_operator_id'],public['owner_handle'],public['owner_status']),(owner,owner_handle,'active'))
        self.assertEqual(public['manual_reason'],'owner_unavailable')
        self.assertEqual(public['attempts'][0]['outbox_state'],'cancelled')
        self.assertEqual(self._source_state(episode,card,attempt),after)
        # The retained active episode owner is not relabeled disabled. The
        # existing closed reason describes unavailable authority personnel; no
        # new response field, reassignment promise or institutional role exists.


class GovernedHandoffCutBExportTransport(unittest.TestCase):
    """Separately selectable B file transport, not card-free verifier COVERAGE.

    Future execution needs the ordinary owned DB and the existing local test-TSA
    recipe. No external endpoint; no fixture/checkpoint has been created here.
    The receipt remains a declared structural model, never real fake acceptance.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self): handoff_isolated_store_fixture(self)
    _row = GovernedHandoffCutBStore._row
    _facts = GovernedHandoffCutBStore._facts
    _new_episode = GovernedHandoffCutBStore._new_episode
    _prepare = GovernedHandoffCutBStore._prepare
    _claim = GovernedHandoffCutBStore._claim
    _permit = GovernedHandoffCutBStore._permit
    _prepared_claim = GovernedHandoffCutBStore._prepared_claim
    _observation = GovernedHandoffCutBStore._observation
    _entry = GovernedHandoffCutBFence._entry
    _receipt_model = GovernedHandoffCutBHistory._receipt_model
    _known = GovernedHandoffCutBHistory._known
    _source_state = GovernedHandoffCutBSourceEdges._source_state
    _app = GovernedHandoffCutBRemaining._app

    def test_folded_source_bound_variants_survive_real_file_transport(self):
        from packages.spine.tests.local_tsa import _generate_local_tsa
        from packages.spine.store.anchor import checkpoint_card, local_tsa_signer
        from packages.spine.proof.export import export_card, write_export, read_export
        episode, card, attempt, claim, permit = self._prepared_claim()
        source = handoff_chain(self, 'redirect.contact_attempted', card=card)
        self.assertEqual(len(source), 1)
        self.assertEqual(source[0][4], {'surface':'member_web',
            'report_ref':str(self.conn.execute('SELECT report_id FROM spine.reports WHERE tenant_id=%s AND card_id=%s',
                                         (db_util.TENANT,card)).fetchone()[0])})
        self.assertEqual(source[0][2:4], ('system_job','member_web_surface'))
        receipt = self._receipt_model(attempt, permit, 'accepted')
        with self.conn.transaction():
            self._app(); self._known(attempt, receipt)
        # Actual SQL transition, not a hand-authored source-proof payload.
        state = self._source_state(episode,card,attempt)
        contact = self.conn.execute("SELECT payload FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s "
            "AND literal='redirect.contact_attempted' AND payload->>'variant'='governed_staff_fake'",
            (db_util.TENANT,card)).fetchone()[0]
        self.assertEqual(contact['receipt_sha256'],receipt['receipt_sha256'])
        self.assertEqual(contact['attempt_id'],attempt)
        self.assertEqual(contact['predecessor_seq'],source[0][0])
        self.assertEqual(contact['predecessor_row_hash'],bytes(source[0][7]).hex())
        self.assertEqual(contact['_actor'],{'type':'system_job','ref':'emergency_handoff_worker'})
        # Opposites retain at least one governed marker so the exact guard is
        # reachable; stripping both would instead test legacy-literal authority.
        wrongs=[{**contact,'receipt_sha256':'0'*64},
                {**contact,'predecessor_row_hash':'0'*64},
                {**contact,'attempt_id':str(uuid4())},
                {**contact,'schema':'emergency-handoff/v2'},
                {**contact,'variant':'member_web'},
                {**contact,'_actor':{'type':'human','ref':'dean-rivera'}}]
        for body in wrongs:
            with self.subTest(body=body),self.conn.transaction():
                self._app()
                with handoff_named(self,'eh_contact_binding'):
                    self.conn.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) "
                        "VALUES(%s,%s,'redirect.contact_attempted',%s::jsonb)",
                        (db_util.TENANT,card,json.dumps(body)))
            self.assertEqual(self._source_state(episode,card,attempt),state)
        artifact_id=state['episode']['artifact_id']
        revoked=self.client.post('/api/console/emergency-handoff/artifacts/'+artifact_id+'/revoke',
            json={'request_id':str(uuid4()),'reason':'Fictional post-observation authority withdrawal.'})
        self.assertEqual(revoked.status_code,200,revoked.text)
        handoff_fold(self)
        ratifications=handoff_chain(self,'emergency_handoff.artifact_ratified',artifact=artifact_id)
        revocations=handoff_chain(self,'emergency_handoff.artifact_revoked',artifact=artifact_id)
        progress=handoff_chain(self,'redirect.handoff_progress',card=card)
        contacts=handoff_chain(self,'redirect.contact_attempted',card=card)
        self.assertEqual(len(ratifications),1);self.assertEqual(len(revocations),1)
        for rows in [ratifications,revocations]:
            self.assertIsNone(rows[0][1]);self.assertEqual(rows[0][2:4],('human','dean-rivera'))
        self.assertEqual(ratifications[0][4]['artifact_sha256'],state['attempt']['request_snapshot']['artifact_sha256'])
        self.assertEqual(len(contacts),2)
        self.assertEqual(contacts[0],source[0])
        self.assertEqual(contacts[1][4],{k:v for k,v in contact.items() if k!='_actor'})
        self.assertEqual(contacts[1][2:4],('system_job','emergency_handoff_worker'))
        self.assertTrue(any(row[4]['operation']=='outcome_observed' and row[4]['data']['outcome']=='accepted' for row in progress))
        # Preserve the four relevant families by exact tenant seq/hash/payload,
        # independently of the export reader's decoding behavior.
        expected={r[0]:r for rows in [ratifications,revocations,progress,contacts] for r in rows}
        with tempfile.TemporaryDirectory(prefix='fictional-handoff-export-') as directory:
            folder=Path(directory)
            _generate_local_tsa(directory)
            checkpoint_card(self.conn,tenant_id=db_util.TENANT,card_id=card,sign=local_tsa_signer(directory))
            original=export_card(self.conn,tenant_id=db_util.TENANT,card_id=card)
            self.assertEqual(set(original),{'format_version','events','card_merkle','checkpoints'})
            self.assertEqual((type(original['format_version']),original['format_version']),(int,2))
            self.assertTrue(original['checkpoints'])
            clean=folder/'handoff.json';write_export(clean,original)
            decoded=read_export(clean)
            self.assertEqual(set(decoded),set(original))
            self.assertEqual((type(decoded['format_version']),decoded['format_version']),(int,2))
            by_seq={e['seq']:e for e in decoded['events']}
            def assert_canonical(event):
                envelope={'tenant_id':event['tenant_id'],'seq':event['seq'],'card_id':event['card_id'],
                    'literal':event['literal'],'actor':{'type':event['actor_type'],'ref':event['actor_ref']},
                    'payload':event['payload']}
                canonical=handoff_bytes(envelope)
                self.assertEqual(event['canonical_bytes'],canonical)
                self.assertEqual(event['row_hash'],hashlib.sha256((event['prev_hash'] or b'')+canonical).digest())
            for seq,row in expected.items():
                event=by_seq[seq]
                self.assertEqual(event['tenant_id'],db_util.TENANT)
                self.assertEqual(event['card_id'],str(row[1]) if row[1] else None)
                self.assertEqual((event['actor_type'],event['actor_ref'],event['payload']),row[2:5])
                self.assertEqual(event['canonical_bytes'],bytes(row[5]))
                self.assertEqual(event['prev_hash'],bytes(row[6]) if row[6] else None)
                self.assertEqual(event['row_hash'],bytes(row[7]))
                assert_canonical(event)
            # File mutation is refused by this independent semantic assertion;
            # no claim that the held verifier accepts card-free COVERAGE.
            changed=json.loads(clean.read_text())
            target=next(e for e in changed['events'] if e['seq']==contacts[1][0])
            target['payload']['receipt_sha256']='0'*64
            tampered=folder/'tampered.json';write_export(tampered,changed)
            bad=next(e for e in read_export(tampered)['events'] if e['seq']==contacts[1][0])
            with self.assertRaises(AssertionError):assert_canonical(bad)
            self.assertEqual(read_export(clean),decoded)
        # This class neither invokes verify_export nor asserts a whole-proof
        # verdict: local card checkpoint != anchor for card-free authority facts.


class GovernedHandoffCutBFinalCases(unittest.TestCase):
    """Four finite B source commitments; all initially unrun.

    Markers/receipts are explicitly structural models, not observed backend acts.
    Actual HTTP, source, named error and clock assertions must be reached before
    a later run can claim behavioral evidence. The real page clock takes 30min.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self): handoff_isolated_store_fixture(self)
    _row = GovernedHandoffCutBStore._row
    _facts = GovernedHandoffCutBStore._facts
    _new_episode = GovernedHandoffCutBStore._new_episode
    _prepare = GovernedHandoffCutBStore._prepare
    _claim = GovernedHandoffCutBStore._claim
    _permit = GovernedHandoffCutBStore._permit
    _execution_uncertain = GovernedHandoffCutBStore._execution_uncertain
    _observation = GovernedHandoffCutBStore._observation
    _entry = GovernedHandoffCutBFence._entry
    _receipt_model = GovernedHandoffCutBHistory._receipt_model
    _source_state = GovernedHandoffCutBSourceEdges._source_state
    _tenant_rows = GovernedHandoffCutBRemaining._tenant_rows
    _app = GovernedHandoffCutBRemaining._app

    def _distinct_owner_artifact(self):
        handle='fictional-duty-owner'
        owner=str(self.conn.execute('INSERT INTO spine.operators(tenant_id,handle,display_name,password_hash,active) '
            "SELECT tenant_id,%s,'Fictional Duty Owner',password_hash,true FROM spine.operators "
            'WHERE tenant_id=%s AND handle=%s RETURNING operator_id',
            (handle,db_util.TENANT,'dean-rivera')).fetchone()[0])
        handoff_login(self)
        body=handoff_body(self);body['owner_handle']=handle
        response=self.client.post('/api/console/emergency-handoff/artifacts',json=body)
        self.assertEqual(response.status_code,201,response.text)
        artifact=response.json();handoff_fold(self)
        proof=handoff_chain(self,'emergency_handoff.artifact_ratified',artifact=artifact['artifact_id'])
        self.assertEqual(len(proof),1);self.assertEqual(proof[0][2:4],('human','dean-rivera'))
        return owner,handle,artifact

    def _discover(self,card):
        # Typed B store discovery; expressly not a future worker/discover call.
        with self.conn.transaction():
            self._app()
            return str(self.conn.execute('INSERT INTO spine.emergency_handoffs(tenant_id,card_id) '
                'VALUES(%s,%s) RETURNING episode_id',(db_util.TENANT,card)).fetchone()[0])

    def test_exact_retained_predecessor_quarantine_marker_refuses_without_rewriting_source(self):
        from packages.spine.triage.handoff import _source_read
        episode,card,report,artifact=self._new_episode()
        original=self._row('emergency_handoffs','episode_id',episode)
        chain=handoff_chain(self,'redirect.contact_attempted',card=card)
        self.assertEqual(len(chain),1)
        before=self._tenant_rows(db_util.TENANT)
        with self.conn.transaction():
            self._app()
            self.assertIs(self.conn.execute("SELECT has_table_privilege(current_user,'spine.staging_quarantine','INSERT')").fetchone()[0],True)
            version=self.conn.execute('SHOW server_version').fetchone()[0]
            triggers=self.conn.execute("SELECT count(*) FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid "
                "JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='spine' AND NOT t.tgisinternal AND t.tgenabled='A'").fetchone()[0]
            tables=self.conn.execute("SELECT count(*),count(*) FILTER (WHERE c.relrowsecurity),count(*) FILTER (WHERE c.relforcerowsecurity) "
                "FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='spine' AND c.relkind='r'").fetchone()
            print('HANDOFF_ACTUAL_CATALOGUE',json.dumps({'server_version':version,'noninternal_spine_ALWAYS':triggers,
                'spine_ordinary_tables':tables[0],'ENABLE_RLS':tables[1],'FORCE_RLS':tables[2]}),flush=True)
            with self.conn.cursor() as cur:
                status,predecessor=_source_read(cur,db_util.TENANT,card)
            sql=self.conn.execute('SELECT spine.eh_predecessor(%s,%s)',(db_util.TENANT,card)).fetchone()[0]
            self.assertEqual(status,'eligible');self.assertEqual(sql['status'],'eligible')
            self.assertEqual(predecessor,original['predecessor']);self.assertEqual(sql['predecessor'],predecessor)
        positive=self.client.get('/api/console/cards/'+card+'/emergency-handoff')
        self.assertEqual(positive.status_code,200,positive.text);self.assertEqual(positive.json()['eligibility'],'eligible')
        self.assertEqual(self._tenant_rows(db_util.TENANT),before)
        # Exact incumbent fold marker fields copied from the retained real row.
        # This models durable quarantine classification. The folder did not
        # naturally quarantine this valid source, and no source is corrupted.
        with self.conn.transaction():
            self._app()
            stage=self.conn.execute("SELECT staging_id,card_id,literal,payload FROM spine.event_staging "
                "WHERE tenant_id=%s AND card_id=%s AND literal='redirect.contact_attempted' "
                "AND payload->>'report_ref'=%s",(db_util.TENANT,card,report)).fetchall()
            self.assertEqual(len(stage),1)
            sid,cid,literal,payload=stage[0]
            marker={'staging_id':str(sid),'card_id':str(cid),'literal':literal,'payload':payload}
            quarantine=self.conn.execute('INSERT INTO spine.staging_quarantine(tenant_id,staging_row,reason) '
                'VALUES(%s,%s::jsonb,%s) RETURNING to_jsonb(staging_quarantine)',
                (db_util.TENANT,json.dumps(marker),'Fictional structural quarantine classification marker.')).fetchone()[0]
        self.assertEqual(quarantine['staging_row'],marker)
        for key in ['reconciled_at','reconciled_by','reconciled_reason','paged_at']:self.assertIsNone(quarantine[key])
        self.assertEqual(self._tenant_rows(db_util.TENANT),before)
        with self.conn.transaction():
            self._app()
            with self.conn.cursor() as cur:status,_=_source_read(cur,db_util.TENANT,card)
            sql=self.conn.execute('SELECT spine.eh_predecessor(%s,%s)',(db_util.TENANT,card)).fetchone()[0]
            self.assertEqual(status,'quarantined_predecessor');self.assertEqual(sql['status'],'quarantined_predecessor')
        refused=self.client.get('/api/console/cards/'+card+'/emergency-handoff')
        self.assertEqual(refused.status_code,200,refused.text)
        self.assertEqual(refused.json()['eligibility'],'quarantined_predecessor')
        self.assertEqual(self._row('emergency_handoffs','episode_id',episode),original)
        self.assertEqual(handoff_chain(self,'redirect.contact_attempted',card=card),chain)
        self.assertEqual(self._tenant_rows(db_util.TENANT),before)
        stored=self.conn.execute('SELECT to_jsonb(q) FROM spine.staging_quarantine q WHERE tenant_id=%s AND quarantine_id=%s',
            (db_util.TENANT,quarantine['quarantine_id'])).fetchone()[0]
        self.assertEqual(stored,quarantine)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.emergency_handoff_attempts WHERE tenant_id=%s',
            (db_util.TENANT,)).fetchone()[0],0)

    def test_waiting_proof_stage_quarantined_after_discovery_is_manualized_with_its_true_reason(self):
        # E-2, source side: discovered while its stage awaited the fold (null
        # artifact); the same marker recipe then quarantines that stage.
        # Discovery would now say quarantined_predecessor, never artifact_missing.
        handoff_ratify(self);handoff_fold(self)
        report,card=handoff_web(self)
        episode=self._discover(card)
        waiting=self._row('emergency_handoffs','episode_id',episode)
        self.assertEqual((waiting['phase'],waiting['artifact_id']),('waiting_proof',None))
        with self.conn.transaction():
            self._app()
            stage=self.conn.execute("SELECT staging_id,card_id,literal,payload FROM spine.event_staging "
                "WHERE tenant_id=%s AND card_id=%s AND literal='redirect.contact_attempted'",(db_util.TENANT,card)).fetchall()
            self.assertEqual(len(stage),1)
            sid,cid,literal,payload=stage[0]
            self.conn.execute('INSERT INTO spine.staging_quarantine(tenant_id,staging_row,reason) VALUES(%s,%s::jsonb,%s)',
                (db_util.TENANT,json.dumps({'staging_id':str(sid),'card_id':str(cid),'literal':literal,'payload':payload}),
                 'Fictional structural quarantine classification marker.'))
            self.assertEqual(self.conn.execute('SELECT spine.eh_predecessor(%s,%s)',(db_util.TENANT,card)).fetchone()[0]['status'],
                'quarantined_predecessor')
        facts=self._facts(episode)
        with self.conn.transaction():
            self._app()
            self.conn.execute("UPDATE spine.emergency_handoffs SET phase='manual_required',manual_reason='quarantined_predecessor' "
                'WHERE tenant_id=%s AND episode_id=%s',(db_util.TENANT,episode))
        row=self._row('emergency_handoffs','episode_id',episode)
        self.assertEqual((row['phase'],row['manual_reason'],row['artifact_id'],row['recovery_pending']),
            ('manual_required','quarantined_predecessor',None,False))
        new=[f['operation'] for f in self._facts(episode)[len(facts):]]
        self.assertEqual((new[0],new.count('manual_required')),('manual_required',1))
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.emergency_handoff_attempts WHERE tenant_id=%s AND episode_id=%s',
            (db_util.TENANT,episode)).fetchone()[0],0)

    def test_initial_discovery_retains_active_owner_when_only_ratifier_is_disabled(self):
        owner,handle,artifact=self._distinct_owner_artifact()
        healthy_report,healthy_card=handoff_web(self)
        report,card=handoff_web(self);handoff_fold(self)
        healthy=self._discover(healthy_card)
        self.assertEqual(self._row('emergency_handoffs','episode_id',healthy)['phase'],'queued')
        with self.conn.transaction():
            self._app();attempt=self._prepare(healthy);self._claim(attempt);permit=self._permit(attempt)
        with self.conn.transaction():
            self._app()
            self.assertEqual(self._entry(attempt,permit['permit_id'])['permit_id'],permit['permit_id'])
        changed=self.conn.execute("UPDATE spine.operators SET active=false WHERE tenant_id=%s AND handle='dean-rivera'",(db_util.TENANT,))
        self.assertEqual(changed.rowcount,1)
        with self.conn.transaction():
            self._app()
            with handoff_named(self,'eh_entry_authority'):self._entry(attempt,permit['permit_id'])
        episode=self._discover(card)
        row=self._row('emergency_handoffs','episode_id',episode)
        self.assertEqual((row['phase'],row['manual_reason']),('manual_required','owner_unavailable'))
        self.assertEqual((row['artifact_id'],row['owner_operator_id']),(artifact['artifact_id'],owner))
        source=self.conn.execute("SELECT created_at FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s "
            "AND literal='redirect.contact_attempted' AND payload->>'report_ref'=%s",(db_util.TENANT,card,report)).fetchone()[0]
        self.assertEqual(datetime.fromisoformat(row['origin_at']),source)
        self.assertEqual((datetime.fromisoformat(row['first_due_at'])-source).total_seconds(),60)
        self.assertEqual(self._facts(episode)[0]['operation'],'discovered')
        before=self._tenant_rows(db_util.TENANT)
        with self.conn.transaction():
            self._app()
            with handoff_named(self,'eh_entry_authority'):self._prepare(episode)
            with handoff_named(self,'eh_entry_authority'):
                self.conn.execute('SELECT spine.eh_current_epoch(%s,%s)',(db_util.TENANT,episode))
        self.assertEqual(self._tenant_rows(db_util.TENANT),before)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.emergency_handoff_attempts WHERE tenant_id=%s AND episode_id=%s',
            (db_util.TENANT,episode)).fetchone()[0],0)
        login=self.client.post('/api/console/session/login',json={'handle':handle,'password':'meridian-sandbox'})
        self.assertEqual(login.status_code,200,login.text)
        response=self.client.get('/api/console/cards/'+card+'/emergency-handoff')
        self.assertEqual(response.status_code,200,response.text)
        public=response.json()['episode']
        self.assertEqual((public['owner_operator_id'],public['owner_handle'],public['owner_status']),(owner,handle,'active'))
        self.assertEqual(public['manual_reason'],'owner_unavailable')
        self.assertEqual(self._tenant_rows(db_util.TENANT),before)

    def test_claimed_task_owner_does_not_restore_artifact_authority_or_erase_known_history(self):
        owner,handle,artifact=self._distinct_owner_artifact()
        report,card=handoff_web(self);handoff_fold(self)
        episode=self._discover(card)
        with self.conn.transaction():
            self._app();attempt=self._prepare(episode);claim=self._claim(attempt);permit=self._permit(attempt)
        with self.conn.transaction():
            self._app()
            epoch=self.conn.execute('SELECT spine.eh_current_epoch(%s,%s)',(db_util.TENANT,episode)).fetchone()[0]
            self.assertEqual(epoch['owner_operator_id'],owner)
            # Declared receipt model, while genuine SQL entry prerequisites hold.
            # This invokes no fake store or callback and proves no external act.
            receipt=self._receipt_model(attempt,permit,'accepted')
        prepared=self._source_state(episode,card,attempt)
        changed=self.conn.execute('UPDATE spine.operators SET active=false WHERE tenant_id=%s AND operator_id=%s',(db_util.TENANT,owner))
        self.assertEqual(changed.rowcount,1)
        handoff_login(self)  # ratifier remains active and is the legitimate claimant
        body={'request_id':str(uuid4()),'reason':'Fictional task custody after original owner became unavailable.'}
        response=self.client.post('/api/console/emergency-handoffs/'+episode+'/claim',json=body)
        self.assertEqual(response.status_code,200,response.text)
        claimant=str(self.conn.execute("SELECT operator_id FROM spine.operators WHERE tenant_id=%s AND handle='dean-rivera' AND active",
            (db_util.TENANT,)).fetchone()[0])
        self.assertNotEqual(claimant,owner)
        claimed=self._source_state(episode,card,attempt)
        self.assertEqual(claimed['episode']['owner_operator_id'],claimant)
        self.assertFalse(claimed['episode']['recovery_pending'])
        self.assertEqual(claimed['episode']['phase'],'queued')
        owner_fact=claimed['progress'][len(prepared['progress'])][1]
        self.assertEqual(owner_fact['operation'],'owner_claimed')
        self.assertEqual(owner_fact['_actor'],{'type':'human','ref':'dean-rivera'})
        with self.conn.transaction():
            self._app()
            # Recovery has not been declared yet: its pending bit cannot be the
            # alternative reason this current-authority predicate refuses.
            with handoff_named(self,'eh_entry_authority'):
                self.conn.execute('SELECT spine.eh_current_epoch(%s,%s)',(db_util.TENANT,episode))
        self.assertEqual(self._source_state(episode,card,attempt),claimed)
        self._execution_uncertain(attempt)
        with self.conn.transaction():
            self._app()
            self.conn.execute("UPDATE spine.emergency_handoffs SET phase='manual_required',manual_reason='owner_unavailable' "
                'WHERE tenant_id=%s AND episode_id=%s',(db_util.TENANT,episode))
        before=self._source_state(episode,card,attempt)
        self.assertEqual(before['outbox']['state'],'reconcile')
        self.assertTrue(before['episode']['recovery_pending'])
        self.assertEqual(before['attempt']['lookup_observations'],[])
        with self.conn.transaction():
            self._app()
            # A declared delayed accept result, not an invented lookup item.
            self.conn.execute("UPDATE spine.emergency_handoff_attempts SET receipt_snapshot=%s::jsonb,result_provenance='accept_result' "
                'WHERE tenant_id=%s AND attempt_id=%s',(json.dumps(receipt),db_util.TENANT,attempt))
            self.assertTrue(self._row('emergency_handoffs','episode_id',episode)['recovery_pending'])
            self.conn.execute('UPDATE spine.emergency_handoffs SET recovery_pending=false WHERE tenant_id=%s AND episode_id=%s',
                (db_util.TENANT,episode))
            self.conn.execute('SET CONSTRAINTS ALL IMMEDIATE')
        after=self._source_state(episode,card,attempt)
        self.assertEqual((after['episode']['phase'],after['episode']['manual_reason']),('manual_required','owner_unavailable'))
        self.assertEqual(after['episode']['owner_operator_id'],claimant)
        self.assertFalse(after['episode']['recovery_pending']);self.assertEqual(after['outbox']['state'],'observed')
        self.assertEqual(after['attempt']['receipt_snapshot'],receipt)
        self.assertEqual(after['attempt']['receipt_canonical_hex'],handoff_bytes(receipt).hex())
        self.assertEqual(after['attempt']['lookup_observations'],[])
        self.assertEqual(after['attempt']['result_provenance'],'accept_result')
        self.assertEqual(datetime.fromisoformat(after['attempt']['entry_at']),datetime.fromisoformat(receipt['entry']['entry_at_db']))
        for key in ['episode_id','card_id','predecessor','artifact_id','artifact_sha256','origin_at','first_due_at','attempt_ids']:
            self.assertEqual(after['episode'][key],prepared['episode'][key],key)
        self.assertEqual(after['attempt']['attempt_id'],attempt)
        self.assertEqual(after['attempt']['request_snapshot'],prepared['attempt']['request_snapshot'])
        self.assertEqual(after['permits'],prepared['permits']);self.assertEqual(len(after['contacts']),1)
        delta=[r[1] for r in after['progress'][len(before['progress']):]]
        self.assertEqual([f['operation'] for f in delta],['outcome_observed','recovery_completed'])
        self.assertEqual(delta[0]['data'],{'outcome':'accepted','receipt_sha256':receipt['receipt_sha256'],'provenance':'accept_result'})
        self.assertEqual(delta[1]['data'],{'outcome':'accepted'})
        self.assertEqual(delta[1]['revision'],delta[0]['revision']+1)
        with self.conn.transaction():
            self._app()
            self.conn.execute("UPDATE spine.emergency_handoff_attempts SET receipt_snapshot=%s::jsonb,result_provenance='accept_result' "
                'WHERE tenant_id=%s AND attempt_id=%s',(json.dumps(receipt),db_util.TENANT,attempt))
        self.assertEqual(self._source_state(episode,card,attempt),after)

    def acceptance_real_thirty_minute_page_deadline_seals_stale_exactly_once(self):
        from packages.spine.paging import _page,sweep_pages
        episode,card,report,artifact=self._new_episode()
        with self.conn.transaction():
            self._app()
            self.conn.execute("UPDATE spine.emergency_handoffs SET phase='manual_required',manual_reason='adapter_missing' "
                'WHERE tenant_id=%s AND episode_id=%s',(db_util.TENANT,episode))
            self.conn.execute('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) VALUES(%s,%s)',
                (db_util.TENANT,'fictional-clock-oncall'))
            minutes=self.conn.execute("SELECT value->'minutes' FROM spine.send_policy WHERE policy_key='oncall_page_ack' ORDER BY version DESC LIMIT 1").fetchone()[0]
            self.assertIs(type(minutes),int);self.assertEqual(minutes,30)
            self.assertEqual(_page(self.conn,tenant_id=db_util.TENANT,subject_kind='emergency_handoff',subject_id=episode,
                card_id=card,contact_ref='fictional-clock-oncall',channel='seam',ack_minutes=minutes,extra={}),1)
        def snapshot():
            return (self.conn.execute('SELECT to_jsonb(p) FROM spine.pages p WHERE tenant_id=%s ORDER BY page_id',(db_util.TENANT,)).fetchall(),
                self._row('emergency_handoffs','episode_id',episode),
                self.conn.execute('SELECT staging_id,literal,payload FROM spine.event_staging WHERE tenant_id=%s ORDER BY staging_seq',(db_util.TENANT,)).fetchall())
        before=snapshot();self.assertEqual(len(before[0]),1)
        page=before[0][0][0]
        self.assertEqual((datetime.fromisoformat(page['ack_deadline'])-datetime.fromisoformat(page['sent_at'])).total_seconds(),1800)
        self.assertIsNone(page['acked_at']);self.assertIsNone(page['stale_sealed_at'])
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.restore_reach_tasks WHERE tenant_id=%s AND high_need AND resolved_at IS NULL',
            (db_util.TENANT,)).fetchone()[0],0)
        # This existing regime seam keeps unrelated after-hours arms closed.
        # Stale processing itself is window-blind. No now/DB clock override.
        with self.conn.transaction():
            self._app();early=sweep_pages(self.conn,tenant_id=db_util.TENANT,window_at=lambda _: 'business_hours')
        self.assertEqual(early,{'stale_pages':0,'pages_sent':0,'quarantine_pages':0,'high_need_pages':0,'reason':'window_open'})
        self.assertEqual(snapshot(),before)
        started=time.monotonic();maximum=1850.0
        while True:
            elapsed=time.monotonic()-started
            self.assertLess(elapsed,maximum,'The unchanged thirty-minute database deadline exceeded the finite wait budget')
            # No transaction is held while waiting: next sweep's now() must be
            # its own fresh transaction timestamp, not the early-sweep start.
            self.assertTrue(self.conn.autocommit)
            now,deadline=self.conn.execute('SELECT clock_timestamp(),ack_deadline FROM spine.pages WHERE tenant_id=%s AND page_id=%s',
                (db_util.TENANT,page['page_id'])).fetchone()
            self.assertEqual(deadline,datetime.fromisoformat(page['ack_deadline']))
            remaining=(deadline-now).total_seconds()
            print('HANDOFF_REAL_PAGE_WAIT',json.dumps({'elapsed_monotonic_seconds':round(elapsed,3),
                'remaining_database_seconds':round(remaining,3),'maximum_seconds':maximum}),flush=True)
            if remaining<0:break
            time.sleep(min(30.0,max(0.05,remaining+0.05),maximum-elapsed))
        with self.conn.transaction():
            self._app();late=sweep_pages(self.conn,tenant_id=db_util.TENANT,window_at=lambda _: 'business_hours')
        self.assertEqual(late,{'stale_pages':1,'pages_sent':0,'quarantine_pages':0,'high_need_pages':0,'reason':'window_open'})
        after=snapshot();final_page=after[0][0][0]
        self.assertGreater(datetime.fromisoformat(final_page['stale_sealed_at']),datetime.fromisoformat(page['ack_deadline']))
        self.assertIsNone(final_page['acked_at'])
        self.assertEqual(after[1]['page_status'],'recorded_seam')
        self.assertNotEqual(after[1]['phase'],'human_confirmed')
        facts=[r for r in after[2] if r[1]=='page.stale_escalated']
        self.assertEqual(len(facts),1)
        payload=facts[0][2]
        self.assertEqual(set(payload),{'page_id','subject_kind','subject_id','ack_deadline','cascade','_actor'})
        self.assertEqual((payload['page_id'],payload['subject_kind'],payload['subject_id']),
            (page['page_id'],'emergency_handoff',episode))
        self.assertEqual(datetime.fromisoformat(payload['ack_deadline']),datetime.fromisoformat(page['ack_deadline']))
        self.assertEqual(payload['cascade'],'none_configured')
        self.assertEqual(payload['_actor'],{'type':'system_job','ref':'paging.sweep'})
        with self.conn.transaction():
            self._app();again=sweep_pages(self.conn,tenant_id=db_util.TENANT,window_at=lambda _: 'business_hours')
        self.assertEqual(again['stale_pages'],0)
        self.assertEqual(snapshot(),after)
        # Row + staged page.stale_escalated only: no physical page, second
        # contact, human acknowledgment or anchor is asserted by this clock.


# ═════════════════════════════════════════════════════════════════════════
# PR-117 CUT C — THE PERFORMER'S WITNESSES, WRITTEN BEFORE THE PERFORMER
# (maker 4663, 2026-09-29; plan v2 §8.2 with door 4659's re-check A1, A2,
# A8, A10). Appended after every line above; nothing above changed, and
# C-W1 (GovernedHandoffCutBWalking) is byte-identical.
#
# RED DISCIPLINE (PR-82; plan v2 §8.2 "Common rules"). Every witness drives
# the INCUMBENT `packages.spine.worker.beat(conn, tenant_id=, adapter=,
# claimant=)` and B-present names only — never `handoff.sweep` or any other
# future name — so on integrated B its RED is a named assertion about
# governed work that did not happen, never an import, attribute, type or
# fixture error. The organ's value is read through `cutc_organ`, so its
# absence on B is an assertion too, never a KeyError. No skip of any kind;
# no clock override, backdating or trigger disablement: every wait polls
# the DATABASE clock under a bound whose breach is a `fail` that says so.
# Fictional campuses, contacts and 555-01xx endpoints only.
# ═════════════════════════════════════════════════════════════════════════
CUTC_DESK = {'contact_ref': 'fictional-safety-desk', 'endpoint': '555-0142'}
CUTC_SECOND = {'contact_ref': 'fictional-second-desk', 'endpoint': '555-0143'}
CUTC_CONFIRM = {'reason': 'Fictional named human completed the handoff.'}


def cutc_organ(out):
    """The performer's organ value; on B it is absent, and reads as {}."""
    value = out.get('emergency_handoff') if isinstance(out, dict) else None
    return value if isinstance(value, dict) else {}


@contextmanager
def cutc_on(case, tenant):
    """Act as another fictional campus: db_util's id, the API's env (read per
    request) and this connection's GUC. A session binds its campus at login,
    so every route helper below logs in first."""
    home = db_util.TENANT
    with patch.object(db_util, 'TENANT', tenant), patch.dict(os.environ, SPINE_TENANT_ID=tenant):
        case.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
        try:
            yield tenant
        finally:
            case.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (home,))


def cutc_ratify(case, *, contacts=(CUTC_DESK,), mode='fake_auto', fold=True):
    """A human ratification through the real route (replacing the head when
    one exists), then the real fold that seals its proof."""
    handoff_login(case)
    body = {**handoff_body(case), 'contacts': [dict(c) for c in contacts], 'mode': mode}
    response = case.client.post('/api/console/emergency-handoff/artifacts', json=body)
    case.assertEqual(response.status_code, 201, response.text)
    if fold:
        handoff_fold(case)
    return response.json()


def cutc_post(case, path, body):
    handoff_login(case)
    return case.client.post('/api/console' + path, json=body)


def cutc_revoke(case, artifact_id):
    response = cutc_post(case, '/emergency-handoff/artifacts/' + artifact_id + '/revoke',
                         {'request_id': str(uuid4()), 'reason': 'Fictional standing authority withdrawn.'})
    case.assertEqual(response.status_code, 200, response.text)


def cutc_card(case):
    """A member's web report rendered as a deflection, then folded: a card the
    performer may discover (`contact_attempted`, eligible once folded)."""
    report, card = handoff_web(case)
    handoff_fold(case)
    return report, card


def cutc_fake(case, *, refused=()):
    from packages.spine.triage.handoff_fake import initialize_fake_store, GovernedHandoffFake
    tmp = tempfile.TemporaryDirectory(prefix='fictional-handoff-')
    case.addCleanup(tmp.cleanup)
    held = tempfile.TemporaryDirectory(prefix='fictional-handoff-enrollment-')
    case.addCleanup(held.cleanup)
    enrollment = Path(held.name).resolve() / 'enrollment.json'
    path, store = initialize_fake_store(Path(tmp.name).resolve(), enrollment=enrollment,
                                        refused_contact_refs=tuple(refused))
    return path, GovernedHandoffFake(path, store_uuid=store, enrollment=enrollment)


def cutc_store(path, tenant):
    """(receipts, {observation: count}) for one campus. `mode=rw` never
    creates a missing store, which C-W20 relies on."""
    with closing(sqlite3.connect(Path(path).as_uri() + '?mode=rw', uri=True)) as store:
        receipts = [json.loads(r[0]) for r in store.execute(
            'SELECT receipt FROM receipts WHERE tenant_id=? ORDER BY attempt_id', (tenant,))]
        calls = dict(store.execute('SELECT observation,count(*) FROM calls WHERE tenant_id=? '
                                   'GROUP BY observation', (tenant,)).fetchall())
    return receipts, calls


def cutc_episode(case, card):
    row = case.conn.execute('SELECT to_jsonb(h) FROM spine.emergency_handoffs h '
                            'WHERE tenant_id=%s AND card_id=%s', (db_util.TENANT, card)).fetchone()
    return row[0] if row else None


def cutc_episodes(case):
    return case.conn.execute('SELECT count(*) FROM spine.emergency_handoffs WHERE tenant_id=%s',
                             (db_util.TENANT,)).fetchone()[0]


def cutc_attempts(case, card):
    """The card's attempts by contact index, each with its outbox row and permits."""
    return [r[0] for r in case.conn.execute(
        "SELECT to_jsonb(a)||jsonb_build_object('outbox',to_jsonb(o),'permits',"
        "(SELECT coalesce(jsonb_agg(to_jsonb(p) ORDER BY p.generation),'[]'::jsonb) "
        "FROM spine.emergency_handoff_permits p WHERE p.tenant_id=a.tenant_id AND p.attempt_id=a.attempt_id)) "
        'FROM spine.emergency_handoff_attempts a JOIN spine.emergency_handoff_outbox o USING(tenant_id,attempt_id) '
        'JOIN spine.emergency_handoffs h ON (h.tenant_id,h.episode_id)=(a.tenant_id,a.episode_id) '
        'WHERE h.tenant_id=%s AND h.card_id=%s ORDER BY a.contact_index', (db_util.TENANT, card)).fetchall()]


def cutc_facts(case, card):
    return [r[0] for r in case.conn.execute(
        "SELECT payload FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s "
        "AND literal='redirect.handoff_progress' ORDER BY staging_seq", (db_util.TENANT, card)).fetchall()]


def cutc_operations(case, card):
    return [f['operation'] for f in cutc_facts(case, card)]


def cutc_governed(case, card):
    return [r[0] for r in case.conn.execute(
        "SELECT payload FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s "
        "AND literal='redirect.contact_attempted' AND payload->>'variant'='governed_staff_fake' "
        'ORDER BY staging_seq', (db_util.TENANT, card)).fetchall()]


def cutc_pages(case):
    return [r[0] for r in case.conn.execute(
        "SELECT to_jsonb(p) FROM spine.pages p WHERE tenant_id=%s AND subject_kind='emergency_handoff' "
        'ORDER BY sent_at,page_id', (db_util.TENANT,)).fetchall()]


def cutc_until(case, sql, args, bound, what):
    """Poll the DATABASE clock until `sql` holds; the bound is a failure."""
    deadline = time.monotonic() + bound
    while time.monotonic() < deadline:
        if case.conn.execute(sql, args).fetchone()[0]:
            return
        time.sleep(0.2)
    case.fail(f'bound reached: {what} did not hold within {bound} s')


def cutc_after_entry(case, attempt_id, bound=90):
    """Wait until an attempt's DB entry_at + 60 s (the ladder's cadence) has passed."""
    cutc_until(case, "SELECT clock_timestamp()>=entry_at+interval '60 seconds' "
               'FROM spine.emergency_handoff_attempts WHERE tenant_id=%s AND attempt_id=%s',
               (db_util.TENANT, attempt_id), bound, 'entry_at + 60 s of attempt ' + attempt_id)


def cutc_leases_expired(case, tenants=None, bound=25):
    cutc_until(case, "SELECT NOT EXISTS(SELECT 1 FROM spine.emergency_handoff_outbox "
               "WHERE tenant_id=ANY(%s::uuid[]) AND state IN ('claimed','reconcile') "
               'AND lease_expires_at>clock_timestamp())', (list(tenants or [db_util.TENANT]),),
               bound, 'every claimed or reconcile lease expired')


def cutc_counting(fake):
    """Count the real fake's calls on this instance (its type is unchanged)."""
    counts = {'lookup': 0, 'accept': 0}
    for name in counts:
        def counted(*args, _real=getattr(fake, name), _name=name, **kwargs):
            counts[_name] += 1
            return _real(*args, **kwargs)
        setattr(fake, name, counted)
    return counts


def cutc_beat(case, adapter, claimant, **kwargs):
    from packages.spine.worker import beat
    return beat(case.conn, tenant_id=db_util.TENANT, adapter=adapter, claimant=claimant, **kwargs)


class GovernedHandoffCutCDiscoveryAndLadder(unittest.TestCase):
    """PR-117 Cut C, family 1: C-W2, C-W3, C-W4, C-W24; C-W23(e) folded into C-W2.

    Discovery by the worker's own beat, the fold boundary, and the finite
    ladder. Owner DSN throughout, as C-W1. Each method gets a fresh fictional
    campus (handoff_isolated_store_fixture); a second campus, where a method
    needs one, is B's own `_second_tenant` copy of the same real seed graph
    and operator. Written before the performer: on B each method is RED at
    the assertion its docstring names, and nothing else.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        handoff_isolated_store_fixture(self)

    _second_tenant = GovernedHandoffCutBRemaining._second_tenant

    def test_C_W2_two_contact_ladder_advances_from_entry_then_exhausts(self):
        """C-W2 — the bounded ladder (plan v2 §6), through the worker's beat.

        Failure modes: the next contact is scheduled from the wrong instant
        (not contact 0's DB entry_at), the ladder never advances, or it does
        not end at its last index; Contract §8 family 1's "exact
        artifact+deadline pair" on the governed contact fact.
        σ (one hunk of the future performer): skip the advance branch, so an
        awaiting_human episode is exhausted after contact 0 → asserts on
        STATE (calls, the contact_advanced fact, the second attempt).
        Role: owner DSN, as C-W1. Real waits: two 60-s cadences (~125 s).
        First RED on B: `calls accepted == 1` after beat 1 (B makes 0).
        Folded, with NO σ of its own (door 4659 A8, as plan §8.4 does for
        F2/F3/R14): C-W23(e) — a second campus confirmed while awaiting_human
        never starts contact 1; this campus confirmed after ladder_exhausted
        becomes human_confirmed. Both hold by SQL (pass 4 never nominates a
        confirmed episode; `eh_current_epoch` refuses it), not by the
        performer, so no performer σ reddens them.
        """
        cutc_ratify(self, contacts=(CUTC_DESK, CUTC_SECOND))
        _, card = cutc_card(self)
        path, fake = cutc_fake(self)
        other = self._second_tenant()
        with cutc_on(self, other):
            cutc_ratify(self, contacts=(CUTC_DESK, CUTC_SECOND))
            _, other_card = cutc_card(self)
            other_path, other_fake = cutc_fake(self)
        first = cutc_beat(self, fake, 'fictional-cutc-w2')
        self.assertEqual(cutc_store(path, db_util.TENANT)[1].get('accepted', 0), 1, first)
        attempts = cutc_attempts(self, card)
        self.assertEqual([(a['contact_index'], a['status'], a['outcome']) for a in attempts],
                         [(0, 'observed', 'accepted')])
        episode = cutc_episode(self, card)
        self.assertEqual((episode['phase'], episode['contact_index']), ('awaiting_human', 0))
        governed = cutc_governed(self, card)
        due, seconds = self.conn.execute(
            'SELECT spine.eh_time(first_due_at),extract(epoch FROM first_due_at-origin_at) '
            'FROM spine.emergency_handoffs WHERE tenant_id=%s AND card_id=%s', (db_util.TENANT, card)).fetchone()
        self.assertEqual([(g['first_due_at'], g['first_deadline_met']) for g in governed], [(due, True)])
        self.assertEqual(float(seconds), 60.0)
        with cutc_on(self, other):  # folded C-W23(e): contact 0, then the human's confirmation
            cutc_beat(self, other_fake, 'fictional-cutc-w23e')
            response = cutc_post(self, '/cards/' + other_card + '/handoff-confirmed', CUTC_CONFIRM)
            self.assertEqual(response.status_code, 200, response.text)
            self.assertEqual(cutc_episode(self, other_card)['phase'], 'human_confirmed')
        cutc_after_entry(self, attempts[0]['attempt_id'])
        second = cutc_beat(self, fake, 'fictional-cutc-w2')
        self.assertEqual(cutc_store(path, db_util.TENANT)[1], {'accepted': 2}, second)
        entry_due = self.conn.execute("SELECT spine.eh_time(entry_at+interval '60 seconds') "
            'FROM spine.emergency_handoff_attempts WHERE tenant_id=%s AND attempt_id=%s',
            (db_util.TENANT, attempts[0]['attempt_id'])).fetchone()[0]
        advanced = [f['data'] for f in cutc_facts(self, card) if f['operation'] == 'contact_advanced']
        self.assertEqual([(d['new_index'], d['next_due_at']) for d in advanced], [(1, entry_due)])
        attempts = cutc_attempts(self, card)
        self.assertEqual([(a['contact_index'], a['outcome']) for a in attempts], [(0, 'accepted'), (1, 'accepted')])
        with cutc_on(self, other):
            cutc_beat(self, other_fake, 'fictional-cutc-w23e')
            self.assertEqual([a['contact_index'] for a in cutc_attempts(self, other_card)], [0])
            self.assertEqual(cutc_store(other_path, other)[1], {'accepted': 1})
        cutc_after_entry(self, attempts[1]['attempt_id'])
        third = cutc_beat(self, fake, 'fictional-cutc-w2')
        episode = cutc_episode(self, card)
        self.assertEqual((episode['phase'], episode['manual_reason']), ('manual_required', 'ladder_exhausted'), third)
        self.assertIn(episode['page_status'], ('unconfigured_contact', 'recorded_seam'))
        self.assertEqual(cutc_store(path, db_util.TENANT)[1], {'accepted': 2})
        response = cutc_post(self, '/cards/' + card + '/handoff-confirmed', CUTC_CONFIRM)
        self.assertEqual(response.status_code, 200, response.text)  # folded C-W23(e), second half
        self.assertEqual(cutc_episode(self, card)['phase'], 'human_confirmed')

    def test_C_W3_discovery_needs_no_adapter_window_or_configuration(self):
        """C-W3 — discovery is unconditional (plan v2 §1, §3.1 pass 1).

        Failure modes: F1 (a card lost, or discovered twice after a restart);
        Contract §8 family 11 — discovery gated on the SMS seam, a window or
        on-call configuration; a shadow (human_relay) artifact dispatched; an
        `engaged`-only WEB card discovered — its deflection may still render
        (an SMS-only `engaged` card is pass 1b's manual obligation, PR-126 (4),
        witnessed in test_overlay_release). With adapter=None and window_at=None:
        (a) a campus with no artifact → artifact_missing, owner unassigned,
        unconfigured_contact; (b) an artifact → queued → adapter_missing and
        page state; (c) a human_relay artifact → shadow_relay, zero attempts;
        (d) an engaged-only WEB card, never rendered → no episode; (e) a second
        beat → no second episode and no second `discovered` fact.
        σ: give the organ a seam gate on the fake (so adapter=None skips it)
        → asserts on STATE. Role: owner DSN.
        First RED on B: "one episode" for (a) (B discovers none).
        """
        _, card = cutc_card(self)  # (a): this campus has no artifact at all
        label = uuid4().hex.translate(str.maketrans('0123456789', 'ghijklmnop'))
        engaged = self.client.post('/api/reports', json={
            'content_text': 'There is a fire near the fictional hall ' + label})
        self.assertEqual(engaged.status_code, 200, engaged.text)  # (d): admitted, never rendered
        first = cutc_beat(self, None, 'fictional-cutc-w3')
        rows = self.conn.execute('SELECT card_id::text FROM spine.emergency_handoffs WHERE tenant_id=%s',
                                 (db_util.TENANT,)).fetchall()
        self.assertEqual(rows, [(card,)], first)
        episode = cutc_episode(self, card)
        self.assertEqual((episode['phase'], episode['manual_reason'], episode['owner_operator_id'],
                          episode['page_status']), ('manual_required', 'artifact_missing', None, 'unconfigured_contact'))
        cutc_beat(self, None, 'fictional-cutc-w3')  # (e): a restart discovers nothing twice
        self.assertEqual(cutc_episodes(self), 1)
        self.assertEqual(cutc_operations(self, card).count('discovered'), 1)
        for mode, reason in (('fake_auto', 'adapter_missing'), ('human_relay', 'shadow_relay')):
            campus = self._second_tenant()
            with cutc_on(self, campus), self.subTest(mode=mode):
                cutc_ratify(self, mode=mode)
                _, other = cutc_card(self)
                out = cutc_beat(self, None, 'fictional-cutc-w3')
                other_episode = cutc_episode(self, other) or {}
                self.assertEqual((other_episode.get('phase'), other_episode.get('manual_reason'),
                                  other_episode.get('page_status')),
                                 ('manual_required', reason, 'unconfigured_contact'), out)
                self.assertEqual(cutc_attempts(self, other), [])

    def test_C_W4_a_callback_before_the_fold_is_bound_on_the_next_beat(self):
        """C-W4 — the two-beat fold boundary (Contract "Actual worker order").

        Failure modes: the performer folds, or waits for the fold inside its
        own organ; a waiting_proof episode never binds; the governed contact
        fact is later mistaken for a second predecessor (Contract §8 family
        4's "worker's governed contact event"). Rendered, NOT folded, then
        beat N → waiting_proof, zero calls, origin_at = the stage's
        created_at (the chain organ folds later in N); beat N+1 → bound and
        dispatched, one receipt; beat N+2 → still one episode, no
        unsupported_occurrence — an assertion with NO C σ of its own
        (`eh_predecessor` reads surface='member_web' only), disclosed.
        σ: call `fold_staging` from the performer → asserts on STATE (zero
        calls in N). v1's second σ is dropped (A10: origin_at is guard-derived).
        Role: owner DSN. First RED on B: "episode waiting_proof after N" (no episode).
        """
        cutc_ratify(self)
        _, card = handoff_web(self)  # rendered, deliberately NOT folded
        stage = self.conn.execute("SELECT created_at FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s "
            "AND literal='redirect.contact_attempted'", (db_util.TENANT, card)).fetchone()[0]
        path, fake = cutc_fake(self)
        first = cutc_beat(self, fake, 'fictional-cutc-w4')
        episode = cutc_episode(self, card) or {}
        self.assertEqual(episode.get('phase'), 'waiting_proof', first)
        self.assertEqual(cutc_store(path, db_util.TENANT), ([], {}))
        self.assertEqual(datetime.fromisoformat(episode['origin_at']), stage)
        second = cutc_beat(self, fake, 'fictional-cutc-w4')
        self.assertEqual(len(cutc_store(path, db_util.TENANT)[0]), 1, second)
        self.assertIn('authority_bound', cutc_operations(self, card))
        third = cutc_beat(self, fake, 'fictional-cutc-w4')
        self.assertEqual(cutc_episodes(self), 1)
        episode = cutc_episode(self, card)
        self.assertEqual((episode['phase'], episode['manual_reason']), ('awaiting_human', None), third)
        self.assertEqual(len(cutc_store(path, db_util.TENANT)[0]), 1)

    def test_C_W24_a_clean_refusal_keeps_the_cadence(self):
        """C-W24 — R15, a clean refusal (plan v2 §5).

        Failure modes: a refused receipt treated as unknown, as a governed
        contact, or as ending the ladder; the next contact scheduled from
        anything but the refused attempt's DB entry. A two-contact artifact
        and a store that refuses contact 0: observed/refused, no governed
        contact fact, awaiting_human; at entry + 60 s → contact_advanced to
        index 1, which the store accepts.
        σ: skip the advance after a refused outcome (door 4659's replacement
        σ) → asserts on STATE. Role: owner DSN. Real wait: one 60-s cadence.
        First RED on B: "attempt observed/refused" (no attempt).
        """
        cutc_ratify(self, contacts=(CUTC_DESK, CUTC_SECOND))
        _, card = cutc_card(self)
        path, fake = cutc_fake(self, refused=(CUTC_DESK['contact_ref'],))
        first = cutc_beat(self, fake, 'fictional-cutc-w24')
        attempts = cutc_attempts(self, card)
        self.assertEqual([(a['status'], a['outcome']) for a in attempts], [('observed', 'refused')], first)
        self.assertEqual(cutc_governed(self, card), [])
        self.assertEqual(cutc_episode(self, card)['phase'], 'awaiting_human')
        cutc_after_entry(self, attempts[0]['attempt_id'])
        second = cutc_beat(self, fake, 'fictional-cutc-w24')
        advanced = [f['data']['new_index'] for f in cutc_facts(self, card) if f['operation'] == 'contact_advanced']
        self.assertEqual(advanced, [1], second)
        self.assertEqual([(a['contact_index'], a['outcome']) for a in cutc_attempts(self, card)],
                         [(0, 'refused'), (1, 'accepted')])
        self.assertEqual(cutc_store(path, db_util.TENANT)[1], {'refused': 1, 'accepted': 1})


class GovernedHandoffCutCOrganBoundaries(unittest.TestCase):
    """PR-117 Cut C, family 4: C-W13, C-W28, C-W30 — what the organ accepts.

    The connection it is handed, the adapter it recognises, and the `now` it
    is given. Owner DSN, as C-W1, except where a witness builds the very
    connection it tests. Fresh fictional campus per method.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        handoff_isolated_store_fixture(self)

    _second_tenant = GovernedHandoffCutBRemaining._second_tenant

    def test_C_W13_the_performer_refuses_a_connection_outside_its_contract(self):
        """C-W13 — R18 (plan v2 §2), with door 4659's v1 A5 and A6.

        Failure modes: the performer runs on a connection whose transactions
        are not its own top-level READ COMMITTED ones — (i) the caller's
        transaction open (INTRANS), (ii) autocommit off, (iii) a session
        default isolation of REPEATABLE READ or SERIALIZABLE, (iv) psycopg's
        per-connection `isolation_level` REPEATABLE READ or SERIALIZABLE on
        an autocommit connection (`SHOW` reports only the session default,
        A5). A card is ready and the artifact sealed, so a performer that
        ran would write. Each case: `errors['emergency_handoff']` is exactly
        `organ()`'s "HandoffRefused: <message>" (A6: the class name and
        message, not the code), no episode visible to an independent
        connection, zero `lookup` and zero `accept` (counted on the real
        fake instance), and in (i) the caller's transaction still INTRANS.
        σ: remove the performer's `_connection` call (i–iii), or its
        `isolation_level` check (iv) → asserts on ERRORS.
        First RED on B: `errors.get('emergency_handoff')` is None (case i).
        """
        from packages.spine.worker import beat
        cutc_ratify(self)
        cutc_card(self)
        path, fake = cutc_fake(self)
        counts = cutc_counting(fake)
        idle = 'HandoffRefused: This act requires an idle autocommit connection.'
        committed = 'HandoffRefused: This act requires READ COMMITTED.'
        cases = [('intrans', idle), ('autocommit_off', idle),
                 ('session_repeatable_read', committed), ('session_serializable', committed),
                 ('psycopg_repeatable_read', committed), ('psycopg_serializable', committed)]
        for name, expected in cases:
            with self.subTest(case=name), psycopg.connect(db_util.DSN, autocommit=name != 'autocommit_off') as conn:
                conn.execute("SELECT set_config('app.tenant_id',%s,false)", (db_util.TENANT,))
                if name == 'autocommit_off':
                    conn.commit()
                level = 'repeatable read' if 'repeatable' in name else 'serializable'
                if name.startswith('session_'):
                    conn.execute("SET default_transaction_isolation TO '" + level + "'")
                if name.startswith('psycopg_'):
                    conn.isolation_level = (psycopg.IsolationLevel.REPEATABLE_READ if 'repeatable' in name
                                            else psycopg.IsolationLevel.SERIALIZABLE)
                status = None
                if name == 'intrans':
                    with conn.transaction():
                        out = beat(conn, tenant_id=db_util.TENANT, adapter=fake, claimant='fictional-cutc-w13')
                        status = conn.info.transaction_status
                else:
                    out = beat(conn, tenant_id=db_util.TENANT, adapter=fake, claimant='fictional-cutc-w13')
                self.assertEqual(out['errors'].get('emergency_handoff'), expected, out)
                if name == 'intrans':
                    self.assertEqual(status, psycopg.pq.TransactionStatus.INTRANS)
                self.assertEqual((cutc_episodes(self), counts), (0, {'lookup': 0, 'accept': 0}))

    def test_C_W28_only_the_concrete_fake_is_recognised_in_the_seam(self):
        """C-W28 — seam recognition (plan v2 §1; Contract §5 "recognized by
        concrete type, not a caller-controlled wire string").

        Failure modes: the fake reaches the ordinary SMS organ (B's own
        behaviour: `_dispatch` runs with it); a subclass of the fake, or any
        object carrying wire='governed_handoff_fake', is taken for the
        governed fake. The concrete fake: `dispatch` reports its incumbent
        `unconfigured` sentence and the governed path makes one receipt. A
        subclass (fresh campus) and a look-alike (fresh campus): the
        ordinary organ runs (its report has `armed`), no attempt and no
        governed receipt. The plan's "an approved ordinary notice is not
        sent" is carried by `dispatch` never running with the fake; no
        notice is composed here (disclosed).
        σ: `isinstance` for `type is`, or recognition by `.wire` → asserts on
        STATE. Role: owner DSN.
        First RED on B: "`dispatch` = unconfigured" (B passes the fake to `_dispatch`).
        """
        from packages.spine.triage.handoff_fake import GovernedHandoffFake

        class FictionalSubclass(GovernedHandoffFake):
            pass

        class FictionalLookAlike:
            wire = 'governed_handoff_fake'

            def send(self, *, endpoint, body, client_ref):
                raise AssertionError('no ordinary notice exists on this fictional campus')
        cutc_ratify(self)
        cutc_card(self)
        path, fake = cutc_fake(self)
        out = cutc_beat(self, fake, 'fictional-cutc-w28')
        self.assertEqual(out.get('dispatch'), {'unconfigured': 'adapter (the SMS seam — no provider exists at T0)'}, out)
        self.assertEqual(len(cutc_store(path, db_util.TENANT)[0]), 1)
        for label, seam in (('subclass', lambda p, f: FictionalSubclass(p, store_uuid=f.store_uuid, enrollment=f.enrollment)),
                            ('look-alike', lambda p, f: FictionalLookAlike())):
            campus = self._second_tenant()
            with cutc_on(self, campus), self.subTest(seam=label):
                cutc_ratify(self)
                _, card = cutc_card(self)
                other_path, other = cutc_fake(self)
                out = cutc_beat(self, seam(other_path, other), 'fictional-cutc-w28')
                self.assertIn('armed', out.get('dispatch', {}), out)
                self.assertEqual((cutc_attempts(self, card), cutc_store(other_path, campus)), ([], ([], {})))

    def test_C_W30_an_injected_now_has_no_authority_over_due_times(self):
        """C-W30 — Contract §8 family 6, "worker injected now has no authority".

        Failure modes: the performer compares due times with the beat's
        injected `now` instead of `clock_timestamp()` (Contract §6), so a
        past `now` holds due work and a future one fires deadlines, advances
        or exhausts early. A beat with `now` in 2000 over a due queued
        episode dispatches it by the database clock; a later beat with `now`
        in 2100 dispatches a second card and leaves the first (awaiting_human,
        its next contact 60 s away by the DB clock) untouched: no
        deadline_missed, no ladder_exhausted, failures == [].
        σ: use `now` for the due comparison → asserts on STATE (and FAILURES:
        the guards refuse a now-driven transition). Role: owner DSN.
        First RED on B: "one receipt" (0).
        """
        cutc_ratify(self)
        _, card = cutc_card(self)
        path, fake = cutc_fake(self)
        past = cutc_beat(self, fake, 'fictional-cutc-w30', now=datetime(2000, 1, 1, tzinfo=timezone.utc))
        self.assertEqual(len(cutc_store(path, db_util.TENANT)[0]), 1, past)
        self.assertEqual(cutc_organ(past).get('failures'), [])
        _, later = cutc_card(self)
        future = cutc_beat(self, fake, 'fictional-cutc-w30', now=datetime(2100, 1, 1, tzinfo=timezone.utc))
        self.assertEqual((len(cutc_store(path, db_util.TENANT)[0]), cutc_organ(future).get('failures')), (2, []), future)
        for each in (card, later):
            episode = cutc_episode(self, each)
            self.assertEqual((episode['phase'], episode['manual_reason'], episode['first_deadline_missed_at']),
                             ('awaiting_human', None, None))


class GovernedHandoffCutCPagingAndStarvation(unittest.TestCase):
    """PR-117 Cut C, family 5: C-W15 (and its explicit acceptance half) and C-W29.

    Pages owed by emergency episodes (plan v2 §6, pass 5) need no calendar
    window, and work nobody can move never occupies the batch that a new
    episode needs (§3.1, B3). Owner DSN. The on-call contact is an
    owner-labelled fixture row, as B's own page tests write it. The 30-minute
    stale half is `acceptance_…`, outside default discovery (PR-97, PR-110):
    the sealed 1800-s shard cannot carry it.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        handoff_isolated_store_fixture(self)

    _second_tenant = GovernedHandoffCutBRemaining._second_tenant

    def _oncall(self, ref):
        self.conn.execute('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) VALUES(%s,%s)',
                          (db_util.TENANT, ref))

    def _paged_manual_episode(self):
        """A campus with no artifact and an on-call contact: discovery makes
        the card artifact_missing (absorbing), which is owed a page at once."""
        self._oncall('fictional-handoff-oncall')
        _, card = cutc_card(self)
        path, fake = cutc_fake(self)
        return card, fake, cutc_beat(self, fake, 'fictional-cutc-w15')

    def test_C_W15_emergency_pages_need_no_calendar_window(self):
        """C-W15 — F9 and Contract §4's page rule ("without calendar_window/
        business-hour predicates"); plan v2 §6.

        Failure modes: an owed emergency page waits for a window seam (B's
        page organ is window-gated and never pages this subject); a campus
        with no on-call contact fabricates a page; a later configuration
        never pages. window_at=None throughout: (a) a manual episode with
        on-call configured → exactly one `emergency_handoff` page bound to
        the episode (`recorded_seam`), while the incumbent page organ reports
        `unconfigured`; (b) no on-call → `unconfigured_contact` and no page,
        then configured → one page. Death after C's ACK before paging (F9)
        is this same property: the page is owed on the next beat.
        σ: move the page pass behind `window_at` → asserts on STATE (a).
        Role: owner DSN. First RED on B: "one emergency page" (0).
        """
        card, fake, out = self._paged_manual_episode()
        pages, episode = cutc_pages(self), cutc_episode(self, card) or {}
        self.assertEqual(len(pages), 1, out)
        self.assertEqual((pages[0]['subject_id'], pages[0]['card_id']), (episode['episode_id'], card))
        self.assertEqual((episode['page_id'], episode['page_status']), (pages[0]['page_id'], 'recorded_seam'))
        self.assertIn('unconfigured', out['page'])
        campus = self._second_tenant()
        with cutc_on(self, campus):
            _, other = cutc_card(self)
            other_path, other_fake = cutc_fake(self)
            first = cutc_beat(self, other_fake, 'fictional-cutc-w15')
            self.assertEqual(((cutc_episode(self, other) or {}).get('page_status'), cutc_pages(self)),
                             ('unconfigured_contact', []), first)
            self._oncall('fictional-later-oncall')
            later = cutc_beat(self, other_fake, 'fictional-cutc-w15')
            pages, episode = cutc_pages(self), cutc_episode(self, other)
            self.assertEqual(len(pages), 1, later)
            self.assertEqual((episode['page_id'], episode['page_status']), (pages[0]['page_id'], 'recorded_seam'))

    def acceptance_C_W15c_an_unacknowledged_emergency_page_seals_stale_without_a_window(self):
        """C-W15(c) — explicit acceptance (PR-97): the real 30-minute ack clock.

        Failure modes: stale sealing of an emergency page waits for a window,
        never fires, or fires twice. A manual episode is paged (window_at
        None); after the unchanged `oncall_page_ack` deadline passes on the
        database clock, one beat seals it stale — one `page.stale_escalated`
        fact — and a further beat adds nothing.
        σ: omit the performer's emergency stale step → asserts on STATE.
        Role: owner DSN. Real wait: ~1800 s (bound 1850 s).
        First RED on B: "one emergency page" (0), before any wait.
        """
        card, fake, out = self._paged_manual_episode()
        pages = cutc_pages(self)
        self.assertEqual(len(pages), 1, out)
        cutc_until(self, 'SELECT clock_timestamp()>ack_deadline FROM spine.pages WHERE tenant_id=%s AND page_id=%s',
                   (db_util.TENANT, pages[0]['page_id']), 1850, 'the unchanged thirty-minute page deadline')
        stale = ("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND literal='page.stale_escalated' "
                 "AND payload->>'page_id'=%s")
        late = cutc_beat(self, fake, 'fictional-cutc-w15c')
        self.assertEqual(self.conn.execute(stale, (db_util.TENANT, pages[0]['page_id'])).fetchone()[0], 1, late)
        self.assertIsNotNone(cutc_pages(self)[0]['stale_sealed_at'])
        again = cutc_beat(self, fake, 'fictional-cutc-w15c')
        self.assertEqual(self.conn.execute(stale, (db_util.TENANT, pages[0]['page_id'])).fetchone()[0], 1, again)

    def _twenty_absorbing(self, fake):
        """Twenty real web reports, rendered and folded, on a campus with no
        artifact; one beat discovers all twenty (one batch of 20) as
        artifact_missing, an absorbing reason."""
        for _ in range(20):
            handoff_web(self)
        handoff_fold(self)
        cutc_beat(self, fake, 'fictional-cutc-w29')

    def _roll_admission_windows(self, tenants):
        """Age the earlier receipts across one admission window per campus."""
        from packages.spine.intake.damper import ADMISSION, headroom

        window = ADMISSION['window_seconds']
        for tenant in tenants:
            with cutc_on(self, tenant):
                self.conn.execute(
                    "UPDATE spine.reports SET received_at = "
                    "received_at - make_interval(secs => %s) "
                    "WHERE tenant_id = %s AND source_channel = 'member_web' "
                    "AND verification_tier = 'unverified' "
                    "AND received_at > now() - make_interval(secs => %s)",
                    (window, tenant, window))
                self.assertGreater(headroom(self.conn, tenant_id=tenant,
                                            source_channel='member_web'), 0,
                                   'the intake damper has no room for the 21st report')

    def test_C_W29_twenty_absorbing_episodes_do_not_starve_a_new_one(self):
        """C-W29 — R20, starvation (plan v2 §3.1, B3), both variants.

        Failure modes: a single bounded selection over all open episodes,
        ordered by age, is filled by twenty episodes nobody can move, so a
        new eligible emergency is neither dispatched nor paged. Campus A:
        twenty absorbing artifact_missing episodes (real producers, one
        beat), then a ratified artifact and a 21st report: one beat
        dispatches the 21st — one receipt — while the twenty stay manual.
        Campus B, the adapter=None variant with an on-call contact: the 21st
        becomes adapter_missing and is paged, and the twenty are paged too —
        21 pages, one per episode. Before the 21st report, age earlier
        receipts beyond the damper's window in both campus fixtures.
        σ (door 4659 A9, one hunk of v2): drop pass 4's
        `h.phase IN ('queued','awaiting_human')`, so the twenty older manual
        episodes take the batch → asserts on STATE.
        Role: owner DSN. First RED on B: "one receipt for the 21st" (0).
        """
        path, fake = cutc_fake(self)
        self._twenty_absorbing(fake)
        other = self._second_tenant()
        with cutc_on(self, other):
            self._oncall('fictional-handoff-oncall')
            self._twenty_absorbing(None)
        self._roll_admission_windows([db_util.TENANT, other])
        cutc_ratify(self)
        _, card = cutc_card(self)
        out = cutc_beat(self, fake, 'fictional-cutc-w29')
        receipts, _ = cutc_store(path, db_util.TENANT)
        self.assertEqual([r['request']['episode_id'] for r in receipts],
                         [(cutc_episode(self, card) or {}).get('episode_id')], out)
        census = ('SELECT phase,manual_reason,count(*) FROM spine.emergency_handoffs WHERE tenant_id=%s '
                  'AND card_id<>%s GROUP BY 1,2')
        self.assertEqual(self.conn.execute(census, (db_util.TENANT, card)).fetchall(),
                         [('manual_required', 'artifact_missing', 20)])
        with cutc_on(self, other):
            cutc_ratify(self)
            _, other_card = cutc_card(self)
            late = cutc_beat(self, None, 'fictional-cutc-w29')
            episode = cutc_episode(self, other_card) or {}
            self.assertEqual((episode.get('phase'), episode.get('manual_reason')),
                             ('manual_required', 'adapter_missing'), late)
            pages = cutc_pages(self)
            self.assertIn(episode['episode_id'], [p['subject_id'] for p in pages])
            self.assertEqual((len(pages), len({p['subject_id'] for p in pages})), (21, 21))
            self.assertEqual(self.conn.execute(census, (other, other_card)).fetchall(),
                             [('manual_required', 'artifact_missing', 20)])
