"""Prospective authenticated HTTP witnesses; all UNRUN in source preparation.

Compose with the exact P1 command candidate and its migration. Real T0 login,
session verification, directory reads, PostgreSQL transactions and the retained
fixture are used. Only the declared synthetic service installation is injected.
No genesis, durable installation, separate-process restart, real browser/socket
loss, SSO, production-role isolation or whole-HTTP deadline is proved here.
"""
from contextlib import ExitStack
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import psycopg
from fastapi.testclient import TestClient
from packages.spine.api import session, report_surface
from packages.spine.tests import db_util
from packages.spine.triage import commands as tc
from packages.spine.triage.command_retained_fixture import FictionalRetainedAccounting


PREFIX = '/api/console/triage-command/'
ROUTES = ('prepare', 'execute', 'recover', 'discover', 'cancel', 'acknowledge')
PASSWORD = 'public-fictional-command-password'
CLAIMS = {'issue_class': 'access', 'entity_ref': 'fictional-door',
          'urgency': 'routine', 'safety_adjacent': False,
          'reason': 'Fictional operator assessment.'}
EMPTY_DISCOVERY = {'commands': [], 'next_command_id': None}


class CommandHttpTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()

    def setUp(self):
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.tenant = str(uuid.uuid4())
        self.operator = str(uuid.uuid4())
        self.handle = 'fictional-command-operator'
        self.stack.enter_context(mock.patch.dict(os.environ, {
            'SPINE_DATABASE_URL': db_util.DSN,
            'SPINE_TENANT_ID': self.tenant,
            'SPINE_SESSION_SECRET': 'public-fictional-http-session-secret',
            'SPINE_OIDC_ISSUER': '', 'SPINE_OIDC_CLIENT_ID': '',
            'SPINE_OIDC_CLIENT_SECRET': '', 'SPINE_OIDC_REQUIRED': '',
        }))
        self.conn = self.stack.enter_context(psycopg.connect(db_util.DSN, autocommit=True))
        epoch = str(uuid.uuid4())
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) "
                        "VALUES(%s,%s,'HTTP Example Campus',true)",
                        (self.tenant, 'http-' + self.tenant))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
            # This explicit fixture baseline is not an installation ceremony.
            cur.execute("INSERT INTO spine.triage_command_retention_control"
                        "(tenant_id,restore_epoch,mode,inventory_revision) VALUES(%s,%s,'ready',1)",
                        (self.tenant, epoch))
            cur.execute("INSERT INTO spine.triage_command_keys_private"
                        "(tenant_id,purpose,key_id,state,inventory_revision) VALUES(%s,%s,%s,'current',1)",
                        (self.tenant, tc.PURPOSE, tc.TEST_KEY_ID))
        self.add_operator(self.operator, self.handle)
        directory = self.stack.enter_context(TemporaryDirectory())
        retained = FictionalRetainedAccounting(Path(directory) / 'independent.sqlite',
                                               store_id=str(uuid.uuid4()))
        self.stack.callback(retained.close)
        retained.admit_baseline(tenant=self.tenant, epoch=epoch, checkpoint=0,
                                active_safety_state=[], remaining_ms=5000)
        self.service = tc.CommandService(tc.TestOnlyBindingKeyRing(), retained=retained)
        from packages.spine.api.app import app
        self.app = app
        self.assertNotIn(session.require_operator, app.dependency_overrides)
        self.stack.enter_context(mock.patch.object(app.state, 'triage_command_service',
                                                   self.service, create=True))
        self.client = self.new_client()

    def new_client(self):
        client = TestClient(self.app, raise_server_exceptions=False)
        self.stack.callback(client.close)
        return client

    def add_operator(self, operator, handle):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.operators"
                        "(tenant_id,operator_id,handle,display_name,password_hash) "
                        "VALUES(%s,%s,%s,'Fictional Operator',crypt(%s,gen_salt('bf')))",
                        (self.tenant, operator, handle, PASSWORD))

    def login(self, client=None, *, operator=None, handle=None):
        client = self.client if client is None else client
        response = client.post('/api/console/session/login', json={
            'handle': self.handle if handle is None else handle, 'password': PASSWORD})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()['tenant_id'], self.tenant)
        self.assertEqual(response.json()['operator_id'], self.operator if operator is None else operator)
        self.assertIn(session.SESSION_COOKIE, response.cookies)
        return client

    def card(self):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards(tenant_id,base) VALUES(%s,'triage_review') RETURNING card_id",
                        (self.tenant,))
            card = str(cur.fetchone()[0])
            cur.execute("INSERT INTO spine.reports(tenant_id,card_id,source_channel,verification_tier,"
                        "content_text,provenance,intake_priority) VALUES(%s,%s,'member_web','unverified',"
                        "'Fictional private report body.','{}','normal')", (self.tenant, card))
        return card

    def post(self, route, body, *, client=None, status=200):
        client = self.client if client is None else client
        who = client.get('/api/console/session/whoami')
        proof = who.headers.get(report_surface.HEADER)
        headers = {} if proof is None else {report_surface.HEADER: proof}
        response = client.post(PREFIX + route, json=body, headers=headers)
        self.assertEqual(response.status_code, status, response.text)
        self.assertEqual(response.headers.get('cache-control'), 'no-store')
        self.assertEqual(response.headers.get('referrer-policy'), 'no-referrer')
        return response

    def result(self, response, *, card, operation, outcome, command=None):
        value = response.json()
        self.assertEqual(set(value), {'command_id', 'card_id', 'operation', 'outcome'})
        self.assertEqual(value['card_id'], card)
        self.assertEqual(value['operation'], operation)
        self.assertEqual(value['outcome'], outcome)
        self.assertEqual(str(uuid.UUID(value['command_id'])), value['command_id'])
        if command is not None:
            self.assertEqual(value['command_id'], command)
        return value

    def prepare(self, card, *, operation='ratify', claims=None):
        claims = CLAIMS if claims is None else claims
        response = self.post('prepare', {'card_id': card, 'operation': operation, 'claims': claims})
        return self.result(response, card=card, operation=operation, outcome='prepared')

    def stages(self, command):
        with self.conn.cursor() as cur:
            cur.execute("SELECT literal,payload FROM spine.event_staging WHERE tenant_id=%s "
                        "AND payload->>'operator_command_id'=%s ORDER BY staging_seq",
                        (self.tenant, command))
            return cur.fetchall()

    def test_authenticated_ratify_replay_has_one_action_and_witnessed_actor(self):
        self.login()
        card = self.card()
        prepared = self.prepare(card)
        body = {'card_id': card, 'command_id': prepared['command_id'],
                'operation': 'ratify', 'claims': CLAIMS}
        committed = self.result(self.post('execute', body), card=card, operation='ratify',
                                outcome='committed', command=prepared['command_id'])
        self.assertEqual(self.post('execute', body).json(), committed)
        stages = self.stages(prepared['command_id'])
        self.assertEqual(len(stages), 1)
        self.assertEqual(stages[0][0], 'claim.ratified')
        self.assertEqual(stages[0][1]['_actor'], {'type': 'human', 'ref': self.handle})
        self.assertEqual(self.post('acknowledge', {'card_id': card,
                         'command_id': prepared['command_id']}).json(), committed)
        self.assertEqual(self.post('discover', {}).json(), EMPTY_DISCOVERY)

    def test_committed_response_failure_fresh_client_discovers_terminal_action(self):
        self.login()
        card = self.card()
        initial_queue = self.client.get('/api/console/queue')
        self.assertEqual(initial_queue.status_code, 200, initial_queue.text)
        self.assertIn(card, [row['card_id'] for row in initial_queue.json()['rows']])
        claims = {'reason': 'Not this fictional campus.'}
        prepared = self.prepare(card, operation='not-campus', claims=claims)
        real_handle = self.service.handle

        def lose_result(conn, **kwargs):
            result = real_handle(conn, **kwargs)
            if kwargs['route'] == 'execute':
                raise tc.ServiceUnavailable()
            return result

        # The real outer transaction commits before this injected response
        # failure. This is not a socket-disconnect or process-crash witness.
        with mock.patch.object(self.service, 'handle', side_effect=lose_result):
            failed = self.post('execute', {'card_id': card, 'command_id': prepared['command_id'],
                               'operation': 'not-campus', 'claims': claims}, status=503)
        self.assertEqual(failed.json(), {'detail': 'Command outcome unavailable. Recover before deciding again.'})
        self.assertEqual(len(self.stages(prepared['command_id'])), 1)
        with self.conn.cursor() as cur:
            cur.execute('SELECT base::text FROM spine.cards WHERE tenant_id=%s AND card_id=%s',
                        (self.tenant, card))
            self.assertEqual(cur.fetchone(), ('closed_not_campus',))
        self.client.close()
        fresh = self.login(self.new_client())
        queue = fresh.get('/api/console/queue')
        self.assertEqual(queue.status_code, 200, queue.text)
        self.assertNotIn(card, [row['card_id'] for row in queue.json()['rows']])
        with mock.patch.object(tc.performer, 'dispose_not_campus',
                               side_effect=AssertionError('recovery repeated the action')) as performer:
            # Discovery starts with no remembered command or card identifier.
            found = self.post('discover', {}, client=fresh).json()
            self.assertEqual(set(found), {'commands', 'next_command_id'})
            self.assertEqual(len(found['commands']), 1)
            self.assertIsNone(found['next_command_id'])
            recovered = found['commands'][0]
            self.assertEqual(recovered, prepared | {'outcome': 'committed'})
            self.assertEqual(self.post('recover', {'card_id': recovered['card_id']},
                                      client=fresh).json(), recovered)
            self.assertEqual(self.post('acknowledge', {'card_id': recovered['card_id'],
                             'command_id': recovered['command_id']}, client=fresh).json(), recovered)
            performer.assert_not_called()
        self.assertEqual(self.post('discover', {}, client=fresh).json(), EMPTY_DISCOVERY)
        self.assertEqual(len(self.stages(prepared['command_id'])), 1)

    def test_cancel_and_acknowledge_observe_the_command_phase(self):
        self.login()
        card = self.card()
        prepared = self.prepare(card)
        identity = {'card_id': card, 'command_id': prepared['command_id']}
        refusal = self.post('acknowledge', identity, status=409)
        self.assertEqual(refusal.json(), {'detail': 'Command result is not final.'})
        self.assertEqual(self.post('recover', {'card_id': card}).json(), prepared)
        cancelled = prepared | {'outcome': 'cancelled'}
        self.assertEqual(self.post('cancel', identity).json(), cancelled)
        self.assertEqual(self.post('recover', {'card_id': card}).json(), cancelled)
        self.assertEqual(self.post('acknowledge', identity).json(), cancelled)
        self.assertEqual(self.post('discover', {}).json(), EMPTY_DISCOVERY)
        self.assertEqual(self.stages(prepared['command_id']), [])

    def test_every_command_route_requires_a_session_before_parsing(self):
        replies = []
        with mock.patch.object(self.service, 'handle', side_effect=AssertionError('unauthenticated service call')) as service:
            for route in ROUTES:
                with self.subTest(route=route):
                    replies.append(self.post(route, {}, status=401).content)
            service.assert_not_called()
        self.assertTrue(all(reply == replies[0] for reply in replies))

    def test_disabled_seat_revokes_an_existing_signed_session(self):
        self.login()
        card = self.card()
        prepared = self.prepare(card)
        with self.conn.cursor() as cur:
            cur.execute('UPDATE spine.operators SET active=false WHERE tenant_id=%s AND operator_id=%s',
                        (self.tenant, self.operator))
        self.post('discover', {}, status=401)
        self.post('execute', {'card_id': card, 'command_id': prepared['command_id'],
                             'operation': 'ratify', 'claims': CLAIMS}, status=401)
        self.assertEqual(self.stages(prepared['command_id']), [])

    def test_signed_cookie_cannot_cross_the_configured_tenant(self):
        self.login()
        with mock.patch.dict(os.environ, {'SPINE_TENANT_ID': str(uuid.uuid4())}):
            self.post('discover', {}, status=401)
        self.assertEqual(self.post('discover', {}).json(), EMPTY_DISCOVERY)

    def test_other_authenticated_operator_cannot_find_or_use_the_command(self):
        self.login()
        card = self.card()
        prepared = self.prepare(card)
        other = str(uuid.uuid4())
        self.add_operator(other, 'fictional-other-operator')
        client = self.login(self.new_client(), operator=other, handle='fictional-other-operator')
        self.assertEqual(self.post('discover', {}, client=client).json(), EMPTY_DISCOVERY)
        bodies = {'recover': {'card_id': card},
                  'execute': {'card_id': card, 'command_id': prepared['command_id'],
                              'operation': 'ratify', 'claims': CLAIMS},
                  'cancel': {'card_id': card, 'command_id': prepared['command_id']},
                  'acknowledge': {'card_id': card, 'command_id': prepared['command_id']}}
        for route, body in bodies.items():
            with self.subTest(route=route):
                response = self.post(route, body, client=client, status=404)
                self.assertEqual(response.json(), {'detail': 'Command unavailable.'})
        self.assertEqual(self.stages(prepared['command_id']), [])
        self.assertEqual(self.post('recover', {'card_id': card}).json(), prepared)

    def test_revoked_source_visibility_removes_discovery_and_point_recovery(self):
        self.login()
        card = self.card()
        prepared = self.prepare(card)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.reports SET shield_level='elevated' WHERE tenant_id=%s AND card_id=%s",
                        (self.tenant, card))
        self.assertEqual(self.post('discover', {}).json(), EMPTY_DISCOVERY)
        response = self.post('recover', {'card_id': card}, status=404)
        self.assertEqual(response.json(), {'detail': 'Command unavailable.'})
        self.assertEqual(self.stages(prepared['command_id']), [])

    def test_authenticated_unconfigured_service_refuses_without_creating_commands(self):
        self.login()
        card = self.card()
        with mock.patch.object(self.app.state, 'triage_command_service', None):
            self.post('prepare', {'card_id': card, 'operation': 'ratify', 'claims': CLAIMS}, status=503)
        with self.conn.cursor() as cur:
            cur.execute('SELECT count(*) FROM spine.triage_commands_private WHERE tenant_id=%s', (self.tenant,))
            self.assertEqual(cur.fetchone()[0], 0)
            cur.execute('SELECT count(*) FROM spine.triage_command_slots_private WHERE tenant_id=%s', (self.tenant,))
            self.assertEqual(cur.fetchone()[0], 0)

    def test_authenticated_request_cannot_supply_its_own_actor(self):
        self.login()
        card = self.card()
        response = self.post('prepare', {'card_id': card, 'operation': 'ratify', 'claims': CLAIMS,
                                        'actor': 'fictional-forged-actor'}, status=422)
        self.assertEqual(response.json(), {'detail': 'Invalid command input.'})
        self.assertEqual(self.post('discover', {}).json(), EMPTY_DISCOVERY)


    def test_operator_scope_missing_malformed_and_member_proofs_enter_no_command_or_audit(self):
        self.login(); card = self.card()
        who = self.client.get('/api/console/session/whoami')
        good = who.headers[report_surface.HEADER]
        member = self.client.get('/api/intake/report-surface').json()['scope']
        self.assertNotEqual(good, member)
        body = {'card_id': card, 'operation': 'ratify', 'claims': CLAIMS}
        with mock.patch.object(self.service.retained, 'traffic_guard',
                               side_effect=AssertionError('scope failure entered retained traffic')) as traffic:
            for proof in (None, '', '0' * 64, 'A' * 64, member):
                headers = {} if proof is None else {report_surface.HEADER: proof}
                response = self.client.post(PREFIX + 'prepare', json=body, headers=headers)
                self.assertEqual(response.status_code, 503, response.text)
                with psycopg.connect(db_util.DSN, autocommit=True) as observer:
                    for table in ('triage_commands_private', 'triage_command_access_private'):
                        self.assertEqual(observer.execute('SELECT count(*) FROM spine.' + table +
                            ' WHERE tenant_id=%s', (self.tenant,)).fetchone()[0], 0)
            traffic.assert_not_called()
        control = self.client.post(PREFIX + 'prepare', json=body,
                                   headers={report_surface.HEADER: good})
        self.assertEqual(control.status_code, 200, control.text)
        self.assertEqual(control.json()['outcome'], 'prepared')

    def test_same_cookie_display_change_refuses_old_operator_scope_before_preparation(self):
        self.login(); card = self.card()
        old = self.client.get('/api/console/session/whoami')
        cookie = self.client.cookies.get(session.SESSION_COOKIE)
        self.conn.execute("UPDATE spine.operators SET display_name='Changed Fictional Operator' "
                          "WHERE tenant_id=%s AND operator_id=%s", (self.tenant, self.operator))
        current = self.client.get('/api/console/session/whoami')
        self.assertEqual(self.client.cookies.get(session.SESSION_COOKIE), cookie)
        self.assertNotEqual(old.headers[report_surface.HEADER], current.headers[report_surface.HEADER])
        body = {'card_id': card, 'operation': 'ratify', 'claims': CLAIMS}
        stale = self.client.post(PREFIX + 'prepare', json=body,
                                headers={report_surface.HEADER: old.headers[report_surface.HEADER]})
        self.assertEqual(stale.status_code, 503)
        with psycopg.connect(db_util.DSN, autocommit=True) as observer:
            self.assertEqual(observer.execute('SELECT count(*) FROM spine.triage_commands_private '
                'WHERE tenant_id=%s', (self.tenant,)).fetchone()[0], 0)
        self.assertEqual(self.client.post(PREFIX + 'prepare', json=body,
            headers={report_surface.HEADER: current.headers[report_surface.HEADER]}).status_code, 200)
