"""DB-free HTTP boundary checks; these are not graph-authority integration tests.

No setup opens a database. The real cookie/signing-principal ceremony is covered
by test_graph_pipeline_api using an isolated database and explicit fixture seats.
"""
import contextlib
import os
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from packages.spine import graph_pipeline as graph
from packages.spine.api.app import app
from packages.spine.api.session import WitnessedOperator, require_operator

CID='00000000-0000-4000-8000-000000009006'
OP=WitnessedOperator(operator_id=CID,handle='graph-fixture',display_name='Fictional graph desk',
                     tenant_id='00000000-0000-4000-8000-000000000001',campus='Meridian Ridge')


class GraphEdgeWithoutDatabase(unittest.TestCase):
    def setUp(self):
        self.no_database = patch.object(graph.psycopg, 'connect', side_effect=AssertionError('DB-free test attempted a connection'))
        self.no_database.start()

    def tearDown(self):
        app.dependency_overrides.clear()
        self.no_database.stop()

    def test_every_graph_read_and_act_refuses_without_a_cookie_before_any_connection(self):
        routes=[('GET','/candidates',None),('GET','/candidates/'+CID,None),
                ('GET','/candidates/'+CID+'/export',None),('GET','/coverage-tasks',None),('GET','/coverage-oversight',None),('GET','/coverage-deferrals',None),('GET','/coverage-tasks/'+CID+'/context',None),
                ('POST','/sources',{'documents':[{}],'ontology_release':'fixture'}),
                ('POST','/candidates/'+CID+'/publish',{'candidate_digest':'a'*64,'permit_id':CID}),
                ('POST','/candidates/'+CID+'/sections/source:assets:1/ratifications',{'candidate_digest':'a'*64,'section_digest':'b'*64,'reason':'Review'}),
                ('POST','/coverage-tasks/'+CID+'/disposition',{'reason':'Review'})]
        with patch.object(graph,'connection',side_effect=AssertionError('unauthenticated graph connection')),TestClient(app) as client:
            for method,path,body in routes:
                with self.subTest(path=path):
                    self.assertEqual(client.request(method,'/api/console/graph'+path,json=body).status_code,401)

    def test_a_witnessed_fixture_seat_with_no_signer_configuration_cannot_use_general_dsn(self):
        app.dependency_overrides[require_operator]=lambda:OP
        with patch.dict(os.environ,{'SPINE_GRAPH_SIGNER_DSNS':'{}','SPINE_DATABASE_URL':'unused-fixture-dsn'}),patch.object(graph.psycopg,'connect',side_effect=AssertionError('unexpected DB attempt')),TestClient(app) as client:
            response=client.get('/api/console/graph/candidates')
        self.assertEqual(response.status_code,503)
        self.assertEqual(response.json(),{'detail':'graph_signer_unconfigured'})

    def test_task_credentials_are_separate_and_never_fall_back_to_a_signer(self):
        app.dependency_overrides[require_operator]=lambda:OP
        with patch.dict(os.environ,{'SPINE_GRAPH_TASK_DSNS':'{}','SPINE_GRAPH_SIGNER_DSNS':'{}','SPINE_DATABASE_URL':'unused-fixture-dsn'}),TestClient(app) as client:
            response=client.get('/api/console/graph/coverage-tasks')
        self.assertEqual(response.status_code,503)
        self.assertEqual(response.json(),{'detail':'graph_task_unconfigured'})

    def test_unconfigured_task_owner_preflight_never_calls_publication(self):
        app.dependency_overrides[require_operator]=lambda:OP
        @contextlib.contextmanager
        def fixture_connection(operator, *, purpose='section_review'):
            if purpose=='owned_task':raise graph.Refused('graph_task_unconfigured')
            yield object()
        with patch.object(graph,'connection',fixture_connection),patch.object(graph,'coverage_readiness',return_value={'policy_id':CID,'owner_operator':CID,'next_operator':'00000000-0000-4000-8000-000000009007'}),patch.object(graph,'publish',side_effect=AssertionError('unavailable task chain reached publication')),TestClient(app) as client:
            response=client.post('/api/console/graph/candidates/'+CID+'/publish',json={'candidate_digest':'a'*64,'permit_id':CID})
        self.assertEqual(response.status_code,503)
        self.assertEqual(response.json(),{'detail':'graph_task_unconfigured'})

    def test_body_asserted_identity_and_invalid_digest_refuse_before_graph_execution(self):
        app.dependency_overrides[require_operator]=lambda:OP
        with patch.object(graph,'connection',side_effect=AssertionError('invalid body reached graph connection')),TestClient(app) as client:
            response=client.post('/api/console/graph/sources',json={'documents':[{}],'ontology_release':'fixture','operator_id':CID})
            self.assertEqual(response.status_code,422)
            response=client.post('/api/console/graph/candidates/'+CID+'/publish',json={'candidate_digest':'forged','permit_id':CID})
            self.assertEqual(response.status_code,422)
            response=client.post('/api/console/graph/candidates/'+CID+'/publish',json={'candidate_digest':'a'*64,'permit_id':CID,'owner_receipt':CID})
            self.assertEqual(response.status_code,422)

    def test_unreadable_tenant_context_is_a_fixed_refusal(self):
        with patch.object(graph,'assert_session_tenant',side_effect=ValueError('fixture unreadable context')):
            class Cursor:
                def __enter__(self):return self
                def __exit__(self,*args):pass
            class Connection:
                def transaction(self):return Cursor()
                def cursor(self):return Cursor()
            with self.assertRaisesRegex(graph.Refused,'graph_operation_refused'):
                graph.coverage_tasks(Connection(),tenant_id=OP.tenant_id,operator_id=OP.operator_id)

    def test_unavailable_publication_authority_is_a_fixed_conflict_without_internal_details(self):
        app.dependency_overrides[require_operator]=lambda:OP
        @contextlib.contextmanager
        def fixture_connection(operator, *, purpose="section_review"):
            self.assertIn(operator.operator_id,(OP.operator_id,'00000000-0000-4000-8000-000000009007'))
            yield object()
        with patch.object(graph,'connection',fixture_connection),patch.object(graph,'coverage_readiness',return_value={'policy_id':CID,'owner_operator':CID,'next_operator':'00000000-0000-4000-8000-000000009007'}),patch.object(graph,'task_preflight',return_value=CID),patch.object(graph,'publish',side_effect=graph.Refused('publication_authority_required')),TestClient(app) as client:
            response=client.post('/api/console/graph/candidates/'+CID+'/publish',json={'candidate_digest':'a'*64,'permit_id':CID})
        self.assertEqual(response.status_code,409)
        self.assertEqual(response.json(),{'detail':'publication_authority_required'})
