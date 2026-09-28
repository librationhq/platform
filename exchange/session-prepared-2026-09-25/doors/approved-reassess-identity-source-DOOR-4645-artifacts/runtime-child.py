*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Test runtime only; record exact db_util acquisitions before migration/cleanup."""
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from datetime import datetime,timezone
ROOT=Path('~/.codex/worktrees/records-part14/Libration AI Platform')
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
assert os.environ['SPINE_TEST_WORKER']=='82'
from packages.spine.tests import db_util
assert db_util.WORKER==82 and db_util.PORT==5583 and db_util.CONTAINER=='spine-intake-test-pg-82'
original_run=db_util._run
owned=[]
def stamp():return datetime.now(timezone.utc).isoformat()
def capture(cid):
    r=subprocess.run(['docker','inspect',cid],capture_output=True,text=True,timeout=30)
    assert r.returncode==0,r.stderr
    o=json.loads(r.stdout)[0]
    assert o['Id']==cid and o['Name']=='/'+db_util.CONTAINER
    item=dict(id=cid,created=o['Created'],name=o['Name'],volumes=[m['Name'] for m in o['Mounts'] if m['Type']=='volume'],mounts=o['Mounts'],observed_at=stamp())
    owned.append(item)
    (HERE/'acquired.json').write_text(json.dumps(owned,indent=2)+'\n')
def tracked(*args,**kwargs):
    if args[:4]==('docker','rm','-f','-v'):
        assert args[4]==db_util.CONTAINER
        r=subprocess.run(['docker','inspect',db_util.CONTAINER],capture_output=True,text=True,timeout=30)
        if r.returncode==0:
            o=json.loads(r.stdout)[0]
            matching=[x for x in owned if x['id']==o['Id'] and x['created']==o['Created']]
            assert len(matching)==1,'refuse cleanup without own acquisition identity'
            args=(*args[:4],o['Id'])
        else:assert 'no such object' in r.stderr.lower(),r.stderr
    r=original_run(*args,**kwargs)
    if args[:2]==('docker','run') and r.returncode==0:
        capture(r.stdout.decode().strip())
    return r
db_util._run=tracked
selectors=[
 'packages.spine.tests.test_reassess_identity',
 'packages.spine.tests.test_reassess',
 'packages.spine.tests.test_writer_order.WriterOrder.test_notice_writers_acquire_first_and_parent_evaluation_waits',
 'packages.spine.tests.test_writer_order.WriterOrder.test_changed_parent_after_locator_refuses_without_a_new_seal',
 'packages.spine.tests.test_writer_order.WriterOrder.test_reassessment_cannot_replace_a_newer_baseline_approval']
try:
    suite=unittest.defaultTestLoader.loadTestsFromNames(selectors)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    print(json.dumps(dict(selectors=selectors,run=result.testsRun,failures=len(result.failures),errors=len(result.errors),success=result.wasSuccessful())))
    code=0 if result.wasSuccessful() else 1
finally:
    db_util.stop_db()
raise SystemExit(code)
