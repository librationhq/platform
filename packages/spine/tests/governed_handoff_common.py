"""Shared fixtures, constants, and non-TestCase helper methods for governed handoff tests.

Non-test module (not discovered by unittest's `test*.py` glob) so split
`test_governed_handoff*.py` modules share identical fixtures and helpers
without importing `unittest.TestCase` subclasses across test modules.
"""
import hashlib
import json
import os
import re
import sqlite3
import tempfile
import time
from contextlib import closing, contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

import psycopg
from fastapi.testclient import TestClient

from packages.spine.tests import db_util, held_clock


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
    # Read once more: a stall that carried the poll past the bound says
    # nothing about whether `sql` holds.
    if case.conn.execute(sql, args).fetchone()[0]:
        return
    case.fail(f'bound reached: {what} did not hold within {bound} s')


def cutc_step_to(case, instant, args, most, what, *conns):
    """Move the DATABASE's clock (`db_util.step_clock`) to the instant the SQL
    expression `instant` names, instead of waiting for it. The instant is
    read from the row, never assumed: one more than `most` seconds ahead is a
    failure (a lease or a cadence longer than the product's), one already
    past, or none, moves nothing. Then the instant must have been reached on
    the clock the product's guards read. `conns`: other open connections of
    the test that must read the same clock; new ones do by themselves."""
    left = case.conn.execute('SELECT extract(epoch FROM (' + instant + ')-clock_timestamp())', args).fetchone()[0]
    if left is None or left <= 0:
        return
    case.assertLessEqual(left, most, f'{what} is more than {most} s ahead')
    if not getattr(case, '_cutc_clock_stepped', False):
        case._cutc_clock_stepped = True
        case.addCleanup(db_util.reset_clock, case.conn, *conns)
    db_util.step_clock(float(left), case.conn, *conns)
    case.assertTrue(case.conn.execute('SELECT (' + instant + ')<=clock_timestamp()', args).fetchone()[0],
                    f'the stepped clock has not reached {what}')


def cutc_after_entry(case, attempt_id):
    """Step the clock to an attempt's DB entry_at + 60 s (the ladder's cadence)."""
    cutc_step_to(case, "SELECT entry_at+interval '60 seconds' FROM spine.emergency_handoff_attempts "
                 'WHERE tenant_id=%s AND attempt_id=%s', (db_util.TENANT, attempt_id), 60,
                 'entry_at + 60 s of attempt ' + attempt_id)


_CUTC_LEASES = ("FROM spine.emergency_handoff_outbox WHERE tenant_id=ANY(%s::uuid[]) "
                "AND state IN ('claimed','reconcile')")


def cutc_leases_expired(case, tenants=None, *conns):
    """Step the clock to the end of the last live 10-s lease. No lease may be
    held by an open transaction here: the first step alters column defaults."""
    cutc_step_to(case, 'SELECT max(lease_expires_at) ' + _CUTC_LEASES, (list(tenants or [db_util.TENANT]),), 10,
                 'the end of the last claimed or reconcile lease', *conns)


def cutc_leases_run_out(case):
    """Wait out the real 10-s lease on the unstepped clock (C-W14 alone: a
    callback that truly outlasts its lease). The bound only ends a hang."""
    cutc_until(case, 'SELECT NOT EXISTS(SELECT 1 ' + _CUTC_LEASES + ' AND lease_expires_at>clock_timestamp())',
               ([db_util.TENANT],), 60, 'every claimed or reconcile lease expired')


def cutc_counting(fake):
    """Count the real fake's calls on this instance (its type is unchanged)."""
    counts = {'lookup': 0, 'accept': 0}
    for name in counts:
        def counted(*args, _real=getattr(fake, name), _name=name, **kwargs):
            counts[_name] += 1
            return _real(*args, **kwargs)
        setattr(fake, name, counted)
    return counts


_ORGAN_LIMIT = re.compile(r"SET LOCAL (lock_timeout|statement_timeout) ?= ?'(\w+)'")
#: What the organ asks for in every transaction it opens (`handoff.py`'s `_start` and `claim_handoff`).
CUTC_ORGAN_LIMITS = {('lock_timeout', '250ms'), ('statement_timeout', '2000ms')}


def cutc_patient(conn):
    """The organ's two waiting limits, on this one connection, sent as 60 s: a machine that stalls cannot turn an
    uncontended act into counted contention, nor end a wait the test holds. The product is not changed, and what it
    asked for is kept: returns the list of `(setting, value)` it sent, for the caller to compare with
    `CUTC_ORGAN_LIMITS`. Never for a witness of the limits themselves (C-W5, C-W17, E-W5)."""
    asked = []

    class Patient(conn.cursor_factory):
        def execute(self, query, params=None, **kwargs):
            limit = _ORGAN_LIMIT.fullmatch(query) if isinstance(query, str) else None
            if limit:
                asked.append(limit.groups())
                query = f"SET LOCAL {limit[1]} = '60s'"
            return super().execute(query, params, **kwargs)
    conn.cursor_factory = Patient
    return asked


def cutc_beat(case, adapter, claimant, **kwargs):
    from packages.spine.worker import beat
    return beat(case.conn, tenant_id=db_util.TENANT, adapter=adapter, claimant=claimant, **kwargs)


class CutBHelpers:
    """Plain helper container (NOT a unittest.TestCase) holding Cut B/C helper methods
    shared across split governed handoff test modules."""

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
        # The genuine DB clock, placed at the row's own expiry; no timestamp
        # mutation. One microsecond before it the guard refuses the not_seen
        # that every caller's settlement goes on to append.
        expires=self.conn.execute('SELECT lease_expires_at FROM spine.emergency_handoff_outbox '
            'WHERE tenant_id=%s AND attempt_id=%s',(db_util.TENANT,attempt)).fetchone()[0]
        held_clock.hold(self,self.conn)
        self.assertLessEqual((expires-held_clock.reading(self.conn)).total_seconds(),10)
        held_clock.move_to(expires-timedelta(microseconds=1),self.conn)
        with handoff_named(self,'eh_observation_binding'):
            self._append_observation(attempt,self._observation(attempt,'not_seen'))
        held_clock.move_to(expires,self.conn)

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

    def _entry(self,attempt,permit,*,claimant='fictional-store-claimant',conn=None):
        conn=conn or self.conn
        observation=self._observation(attempt,'not_seen')
        return conn.execute('SELECT spine.eh_validate_entry(%s,%s,%s,%s,%s::jsonb)',
            (db_util.TENANT,attempt,permit,claimant,json.dumps(observation))).fetchone()[0]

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

    def _app(self):
        self.conn.execute('SET LOCAL ROLE spine_app')
        self.assertEqual(self.conn.execute('SELECT current_user').fetchone()[0], 'spine_app')
        self.assertEqual(self.conn.execute("SELECT current_setting('app.tenant_id')").fetchone()[0], db_util.TENANT)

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
