"""Measure inherited app-role overflow permission failure; no grants change."""
from contextlib import contextmanager
import os
import traceback
import unittest
from unittest.mock import patch
import psycopg
from fastapi.testclient import TestClient
from packages.spine.api.app import app
from packages.spine.api import console_api
from packages.spine.tests import db_util, test_quarantine_review as fixture
observations=[]
class GrantDependency(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ['SPINE_DATABASE_URL']=db_util.DSN
        os.environ['SPINE_TENANT_ID']=db_util.TENANT
        os.environ['SPINE_SESSION_SECRET']='quarantine-review-fictional-secret'
        cls.client=TestClient(app,raise_server_exceptions=False)
        cls.conn=cls.connection()
    tearDownClass=classmethod(fixture.QuarantineReview.tearDownClass.__func__)
    connection=classmethod(fixture.QuarantineReview.connection.__func__)
    setUp=fixture.QuarantineReview.setUp
    signin=fixture.QuarantineReview.signin
    quarantine=fixture.QuarantineReview.quarantine
    prepare=fixture.QuarantineReview.prepare
    prepared=fixture.QuarantineReview.prepared
    final=fixture.QuarantineReview.final
    snapshot=fixture.QuarantineReview.snapshot
    backlog=fixture.QuarantineReview.backlog
    def test_inherited_backlog_failure_and_runtime_role_grants(self):
        qid=self.quarantine();self.backlog();before=self.snapshot();errors=[]
        state=self.conn.execute("SELECT c.relrowsecurity,c.relforcerowsecurity,r.rolname," 
            "has_table_privilege('spine_app',c.oid,'SELECT'),has_table_privilege('spine_app',c.oid,'INSERT')," 
            "has_table_privilege('spine_app',c.oid,'UPDATE'),has_table_privilege('spine_app',c.oid,'DELETE') "
            "FROM pg_class c JOIN pg_roles r ON r.oid=c.relowner WHERE c.oid='spine.intake_overflow'::regclass").fetchone()
        self.assertEqual(state,(True,True,'postgres',True,True,True,False))
        original=console_api.readmit_quarantined
        def diagnosed(*args,**kwargs):
            with args[0].cursor() as cur:
                cur.execute('SELECT current_user,rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user')
                self.assertEqual(cur.fetchone(),('spine_app',False,False))
            try:return original(*args,**kwargs)
            except Exception as exc:
                errors.append({'error_type':type(exc).__name__,'sqlstate':getattr(exc,'sqlstate',None),
                               'traceback':traceback.format_exc()})
                raise
        dsn=psycopg.conninfo.make_conninfo(db_util.DSN,options='-c role=spine_app')
        with patch.dict(os.environ,{'SPINE_DATABASE_URL':dsn}),patch.object(console_api,'readmit_quarantined',side_effect=diagnosed):
            self.signin();review=self.prepared(qid);response=self.final(qid,review)
        self.assertEqual(response.status_code,500,response.text)
        self.assertEqual(len(errors),1);self.assertEqual(errors[0]['sqlstate'],'42501')
        self.assertEqual(self.snapshot(),before)
        observations.append(dict(case='inherited-app-role-backlog',table='spine.intake_overflow',
            row_security=state[0],force_row_security=state[1],owner=state[2],
            select=state[3],insert=state[4],update=state[5],delete=state[6],
            http=response.status_code,rollback=True,errors=errors))
