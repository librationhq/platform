"""The graph edge witnesses actual login cookies and restricted DB principals."""
import contextlib
import os
import unittest
import uuid
from unittest.mock import patch

import psycopg
from fastapi.testclient import TestClient
from psycopg import sql

from packages.spine.api.app import app
from packages.spine.api import session
from packages.spine import graph_pipeline as graph
from packages.spine.tests import db_util, test_graph_pipeline as fixture


class GraphAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        self.state = fixture.Compilation()
        self.state.conn = self.conn
        self.state.setUp()

        @contextlib.contextmanager
        def signer_connection(operator, *, purpose="section_review"):
            side = next((side for side, op in self.state.operators.items()
                         if op == operator.operator_id), None)
            if side is None or (purpose == 'owned_task') != (side in ('owner','next')):
                raise graph.Refused('graph_seat_not_authorized')
            self.conn.execute(sql.SQL('SET SESSION AUTHORIZATION {}').format(
                sql.Identifier('fixture_graph_' + side)))
            try:
                yield self.conn
            finally:
                self.conn.execute('RESET SESSION AUTHORIZATION')

        @contextlib.contextmanager
        def identity_connection():
            yield self.conn

        self.original_connection = graph.connection
        self.patches = [patch.dict(os.environ, {'SPINE_TENANT_ID': fixture.TENANT}), patch.object(graph, 'connection', signer_connection),
                        patch.object(session, '_conn', identity_connection)]
        for item in self.patches:
            item.start()
        self.clients = {side: TestClient(app) for side in ('campus', 'libration','owner','next')}
        for side, client in self.clients.items():
            handle = self.conn.execute('SELECT handle FROM spine.operators WHERE tenant_id=%s AND operator_id=%s',
                                       (fixture.TENANT, self.state.operators[side])).fetchone()[0]
            response = client.post('/api/console/session/login', json={
                'handle': handle, 'password': 'meridian-sandbox'})
            self.assertEqual(response.status_code, 200, response.text)

    def tearDown(self):
        for client in self.clients.values():
            client.close()
        for item in reversed(self.patches):
            item.stop()
        self.state.tearDown()

    def test_two_logins_review_exact_sections_and_publish_with_fixture_authority(self):
        client = self.clients['campus']
        response = client.post('/api/console/graph/sources', json={
            'documents': fixture.documents(), 'ontology_release': fixture.ONTOLOGY})
        self.assertEqual(response.status_code, 200, response.text)
        candidate = response.json()
        for section in candidate['sections']:
            for signer in (self.clients['campus'],self.clients['libration']):
                response = signer.post(f"/api/console/graph/candidates/{candidate['candidate_id']}/sections/{section['id']}/ratifications", json={
                    'candidate_digest': candidate['digest'],
                    'section_digest': section['digest'], 'reason': 'Reviewed this fictional document section.'})
                self.assertEqual(response.status_code, 200, response.text)
        denied = client.post(f"/api/console/graph/candidates/{candidate['candidate_id']}/publish", json={
            'candidate_digest': candidate['digest'], 'permit_id': '00000000-0000-4000-8000-000000009006'})
        self.assertEqual(denied.status_code, 409)
        permit = self.state.permit(candidate)
        released = client.post(f"/api/console/graph/candidates/{candidate['candidate_id']}/publish", json={
            'candidate_digest': candidate['digest'], 'permit_id': permit})
        self.assertEqual(released.status_code, 200, released.text)
        exported = client.get(f"/api/console/graph/candidates/{candidate['candidate_id']}/export")
        self.assertEqual(exported.status_code, 200)
        self.assertEqual(exported.json()['publication']['release_id'], released.json()['release_id'])
        self.assertIn('attachment', exported.headers['content-disposition'])

    def test_task_only_cookie_works_when_candidate_workspace_is_refused(self):
        self.state.pinned_card('meridian-ridge-graph/v0')
        candidate=self.state.prepare();self.state.ratify(candidate);self.state.publish(candidate,self.state.permit(candidate))
        owner=self.clients['owner'];wrong=self.clients['campus']
        self.assertEqual(owner.get('/api/console/graph/candidates').status_code,409)
        task=owner.get('/api/console/graph/coverage-tasks').json()[0]
        self.assertEqual(owner.get('/api/console/graph/coverage-tasks/'+task['task_id']+'/context').status_code,200)
        self.assertEqual(wrong.post('/api/console/graph/coverage-tasks/'+task['task_id']+'/disposition',json={'reason':'Wrong authority purpose'}).status_code,409)
        self.assertEqual(owner.post('/api/console/graph/coverage-tasks/'+task['task_id']+'/disposition',json={'reason':'Owned evidence reviewed without a ratifier seat.'}).status_code,200)
        self.assertEqual(owner.get('/api/console/graph/coverage-tasks').json(),[])

    def test_task_cookie_cannot_use_another_principal_or_cross_a_tenant(self):
        self.state.pinned_card('meridian-ridge-graph/v0')
        candidate=self.state.prepare();self.state.ratify(candidate);self.state.publish(candidate,self.state.permit(candidate))
        task=self.state.as_seat('owner',graph.coverage_tasks)[0]
        @contextlib.contextmanager
        def mismatched(operator, *, purpose='section_review'):
            self.conn.execute('SET SESSION AUTHORIZATION fixture_graph_next')
            try:yield self.conn
            finally:self.conn.execute('RESET SESSION AUTHORIZATION')
        with patch.object(graph,'connection',mismatched):
            denied=self.clients['owner'].get('/api/console/graph/coverage-tasks')
            self.assertEqual(denied.status_code,409)
            self.assertEqual(denied.json()['detail'],'graph_task_seat_not_authorized')
        foreign=str(uuid.uuid4())
        self.conn.execute("INSERT INTO spine.tenants (tenant_id,slug,display_name,synthetic) VALUES (%s,'graph-api-other','Fictional other API campus',true)",(foreign,))
        op=str(self.conn.execute("INSERT INTO spine.operators (tenant_id,handle,display_name,password_hash) SELECT %s,'foreign-task-owner','Fictional foreign task owner',password_hash FROM spine.operators WHERE tenant_id=%s LIMIT 1 RETURNING operator_id",(foreign,fixture.TENANT)).fetchone()[0])
        self.conn.execute('CREATE ROLE fixture_graph_foreign_task NOLOGIN NOSUPERUSER NOBYPASSRLS NOCREATEROLE NOCREATEDB')
        self.conn.execute('GRANT USAGE ON SCHEMA spine,graph_build TO fixture_graph_foreign_task')
        self.conn.execute('GRANT EXECUTE ON FUNCTION spine.current_tenant() TO fixture_graph_foreign_task')
        self.conn.execute('GRANT EXECUTE ON FUNCTION graph_build.coverage_tasks(uuid,uuid),graph_build.task_context(uuid,uuid,uuid),graph_build.disposition(uuid,uuid,uuid,text),graph_build.task_preflight(uuid,uuid,uuid,uuid,text,uuid) TO fixture_graph_foreign_task')
        self.conn.execute("INSERT INTO spine.graph_authorities (tenant_id,operator_id,principal,purpose,side,sections,authority_ref,valid_until) VALUES (%s,%s,'fixture_graph_foreign_task','owned_task',NULL,'[]','isolated foreign task actor',now()+interval '1 day')",(foreign,op))
        @contextlib.contextmanager
        def foreign_connection(operator, *, purpose='section_review'):
            self.assertEqual(operator.tenant_id,foreign);self.assertEqual(operator.operator_id,op)
            self.conn.execute("SELECT set_config('app.tenant_id',%s,false)",(foreign,))
            self.conn.execute('SET SESSION AUTHORIZATION fixture_graph_foreign_task')
            try:yield self.conn
            finally:
                self.conn.execute('RESET SESSION AUTHORIZATION')
                self.conn.execute("SELECT set_config('app.tenant_id',%s,false)",(foreign,))
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)",(foreign,))
        with TestClient(app) as client,patch.dict(os.environ,{'SPINE_TENANT_ID':foreign}),patch.object(graph,'connection',foreign_connection):
            login=client.post('/api/console/session/login',json={'handle':'foreign-task-owner','password':'meridian-sandbox'})
            self.assertEqual(login.status_code,200,login.text)
            listed=client.get('/api/console/graph/coverage-tasks')
            self.assertEqual(listed.status_code,200,listed.text)
            self.assertEqual(listed.json(),[])
            for method,path,body in (('GET','/context',None),('POST','/disposition',{'reason':'Foreign duty must refuse'})):
                response=client.request(method,'/api/console/graph/coverage-tasks/'+task['task_id']+path,json=body)
                self.assertEqual(response.status_code,409,response.text)
                self.assertEqual(response.json()['detail'],'task_owner_required')
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)",(fixture.TENANT,))

    def test_no_cookie_and_body_identity_cannot_authorize(self):
        with TestClient(app) as stranger:
            for path in ('/candidates', '/coverage-tasks'):
                self.assertEqual(stranger.get('/api/console/graph' + path).status_code, 401)
        body = {'documents': fixture.documents(), 'ontology_release': fixture.ONTOLOGY,
                'operator_id': self.state.operators['libration']}
        self.assertEqual(self.clients['campus'].post('/api/console/graph/sources', json=body).status_code, 422)

    def test_dedicated_signer_configuration_never_falls_back_to_general_dsn(self):
        from types import SimpleNamespace
        operator = SimpleNamespace(operator_id=self.state.operators['campus'],tenant_id=fixture.TENANT)
        with patch.object(graph, 'connection', self.original_connection), patch.dict(os.environ, {'SPINE_GRAPH_SIGNER_DSNS': '{}', 'SPINE_DATABASE_URL': db_util.DSN}):
            with self.assertRaisesRegex(graph.Refused, 'graph_signer_unconfigured'):
                with graph.connection(operator):
                    self.fail('general DSN became a graph signer')
