"""Exchange-only freeze/lift tenant-unit delta over the exact selected61 base."""
import ast,hashlib,json,textwrap
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
parent=ROOT/'exchange/dispatch-session-integration-2026-09-15/source-manifest.json'
assert sha(parent)=='b72e9e4e9f1c799b73aeb2c76fd93095fae0c3f7329efb028563895b0207df11'
m=json.loads(parent.read_text())
def original(name):
    entry=m['files'][name];p=ROOT/entry['candidate_path'];assert sha(p)==entry['candidate_sha256']
    out=HERE/'originals'/name;out.parent.mkdir(parents=True,exist_ok=True);assert not out.exists();out.write_bytes(p.read_bytes());return p.read_text()
def write(name,text):
    p=HERE/'files'/name;p.parent.mkdir(parents=True,exist_ok=True);assert not p.exists();p.write_text(text);compile(text,name,'exec')
name='packages/spine/api/console_api.py';s=original(name);begin=s.index('def _move_switch(');end=s.index('\n\n@router.post',begin);f=s[begin:end]
f=f.replace('    with _conn() as conn:\n        try:\n','    try:\n        with tenant_connection(tenant_id) as conn:\n')
f=f.replace('_whoami(require_operator(session_cookie)).model_dump()','_whoami(_require_operator_in_transaction(conn, session_cookie)).model_dump()')
f=f.replace('        except ValueError as exc:\n            raise HTTPException(status_code=409, detail=str(exc)) from None\n        except psycopg.errors.RaiseException as exc:\n            raise HTTPException(status_code=409,\n                detail=str(exc).split("\\nCONTEXT:")[0].strip()) from None','    except ValueError as exc:\n        raise HTTPException(status_code=409, detail=str(exc)) from None\n    except psycopg.errors.RaiseException as exc:\n        raise HTTPException(status_code=409,\n            detail=str(exc).split("\\nCONTEXT:")[0].strip()) from None')
assert f!=s[begin:end] and 'with _conn()' not in f
write(name,s[:begin]+f+s[end:])
name='packages/spine/tests/test_console_freeze.py';s=original(name);tree=ast.parse(s)
cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='FreezeRoute');setup=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=='setUpClass')
lines=s.splitlines(True);body=''.join(lines[setup.body[1].lineno-1:setup.end_lineno]);helper='def prepare_freeze_fixture(cls):\n'+textwrap.indent(textwrap.dedent(body),'    ')+'\n\n'
start=s.index('class FreezeRoute');s=s[:start]+helper+s[start:]
oldbody=body;s=s.replace(oldbody,'        prepare_freeze_fixture(cls)\n',1)
write(name,s)
name='packages/spine/tests/test_freeze_review.py';s=original(name)
s=s.replace('from packages.spine.tests.test_console_freeze import FreezeRoute','from packages.spine.tests import db_util, test_console_freeze as fixtures\nfrom packages.spine.tests import test_approval_review as approval')
s=s.replace('    setUpClass=classmethod(FreezeRoute.setUpClass.__func__)','    @classmethod\n    def setUpClass(cls):\n        db_util.start_db()\n        fixtures.prepare_freeze_fixture(cls)')
s=s.replace('FreezeRoute.','fixtures.FreezeRoute.')
s=s.replace('    from packages.spine.tests.test_approval_review import ApprovalReview\n    _connection=ApprovalReview._connection\n    _wait_for_blocker=ApprovalReview._wait_for_blocker','    _connection=approval.ApprovalReview._connection\n    _wait_for_blocker=approval.ApprovalReview._wait_for_blocker')
s=s.replace('original_conn=console_api._conn;','original_conn=console_api.tenant_connection;').replace('        def connection():\n            with original_conn() as conn:','        def connection(tenant_id):\n            with original_conn(tenant_id) as conn:')
s=s.replace("patch.object(console_api,'_conn',connection)","patch.object(console_api,'tenant_connection',connection)")
start=s.index('    def test_same_transaction_prior_episodes_are_below_exact_receipt_boundary(');end=s.index('\n    def ',start+8)
replacement='''    def test_same_transaction_prior_episodes_are_below_exact_receipt_boundary(self):
        from contextlib import contextmanager
        from unittest.mock import patch
        from uuid import UUID
        from packages.spine.api import console_api, session
        from packages.spine.console.freeze_review import locked_freeze_review
        self._sign_in()
        cookie=self.client.cookies.get(session.SESSION_COOKIE)
        operator=session.require_operator(cookie)
        body=console_api.FreezeIn(reason='  Fictional exact grounds.  ',review_commitment='0'*64)
        original=console_api.tenant_connection;observed={}
        @contextmanager
        def connection(tenant_id):
            # Create a real owner first. Earlier episodes and the reviewed
            # final act share its actual transaction; no ambient unit is adopted.
            with original(tenant_id) as conn:
                self._set(conn,True,'campus');self._set(conn,False,'campus')
                observed['start']=conn.execute('SELECT now()').fetchone()[0]
                observed['prior']=conn.execute('SELECT episode_id FROM spine.send_freeze_episodes').fetchall()
                with locked_freeze_review(conn,tenant_id=tenant_id,frozen=True,reason=body.reason,
                        actor=session._whoami(operator).model_dump(),already_there=console_api._already_there,
                        reauthorize=lambda:(session._whoami(session._require_operator_in_transaction(conn,cookie)).model_dump(),session._secret())) as (review,_):
                    observed['review']=review
                    body.review_commitment=review['commitment']
                yield conn
                self.assertTrue(conn.execute('SELECT frozen FROM spine.tenant_send_freeze WHERE tenant_id=%s',(tenant_id,)).fetchone()[0])
        with patch.object(console_api,'tenant_connection',connection):
            result=console_api.console_throw_freeze(body=body,operator=operator,session_cookie=cookie)
        episode=result['episode']
        self.assertNotIn((UUID(episode['episode_id']),),observed['prior'])
        self.assertEqual(episode['at'],observed['start'].isoformat())
        self.assertEqual(episode['reason'],observed['review']['proposal']['reason'])
        self.assertTrue(self._frozen())
'''
s=s[:start]+replacement+s[end:]
write(name,s)
print(json.dumps({'existing_targets_materialized':3,'runtime_function':'_move_switch','source_parent':sha(parent)}))
