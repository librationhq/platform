"""Bounded local PostgreSQL and client-pool verification; no full oracle."""
import json,sys,time,unittest
from pathlib import Path
import run_env as env
from packages.spine.tests import test_quarantine_transactions as own
# HYPOTHETICAL DIAGNOSTIC ONLY: this grant is not in the candidate or current schema.
import psycopg
from packages.spine.tests import db_util
start=db_util.start_db
def hypothetical_start():
    start()
    with psycopg.connect(db_util.DSN,autocommit=True) as conn:
        before=conn.execute("SELECT has_table_privilege('spine_app','spine.intake_overflow','DELETE')").fetchone()[0]
        assert before is False
        conn.execute('GRANT DELETE ON spine.intake_overflow TO spine_app')
        after=conn.execute("SELECT has_table_privilege('spine_app','spine.intake_overflow','DELETE')").fetchone()[0]
        assert after is True
        own.observations.append(dict(case='hypothetical-fixture-privilege',table='spine.intake_overflow',
            privilege='DELETE',before=before,after=after,
            scope='Disposable diagnostic only. No proposed schema or grant cure; existing role remains unqualified.'))
db_util.start_db=hypothetical_start
selected=list(unittest.defaultTestLoader.loadTestsFromTestCase(own.QuarantineTransactions))
if '--baseline' in sys.argv:
    selected=[own.QuarantineTransactions('test_preparation_and_verified_admission_use_one_owned_backend')]
if '--compat' in sys.argv:
    from packages.spine.tests import test_quarantine_review, test_quarantine_review_privacy
    selected.extend(unittest.defaultTestLoader.loadTestsFromTestCase(test_quarantine_review.QuarantineReview))
    selected.extend(unittest.defaultTestLoader.loadTestsFromTestCase(test_quarantine_review_privacy.QuarantineReviewPrivacy))
output=Path(sys.argv[sys.argv.index('--output')+1]).resolve()
assert output.parent==env.HERE and not output.exists()
output.mkdir()
hashes=dict(env.hashes)
for module in tuple(sys.modules.values()):
    filename=getattr(module,'__file__',None)
    if filename:
        path=Path(filename).resolve()
        if path.is_relative_to(env.ROOT) and path.suffix=='.py':
            hashes[str(path.relative_to(env.ROOT))]=env.sha(path)
(output/'inputs.json').write_text(json.dumps(hashes,indent=2)+'\n')
(output/'runtime-sources.json').write_text(json.dumps({n:{'path':str(p.relative_to(env.ROOT)),'sha256':env.sha(p)} for n,p in env.sources.items()},indent=2)+'\n')
started=time.monotonic();result=None
try:
    with (output/'tests.txt').open('w') as stream:
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.TestSuite(selected))
finally:
    env.remove();absent=not env.present()
    changes=[name for name,digest in hashes.items() if env.sha(env.ROOT/name)!=digest]
    record={'run':result.testsRun if result else 0,'success':result.wasSuccessful() if result else False,
            'selected':[t.id() for t in selected],
            'failures':[(t.id(),detail) for t,detail in result.failures] if result else [],
            'errors':[(t.id(),detail) for t,detail in result.errors] if result else [],
            'skips':result.skipped if result else [],'seconds':time.monotonic()-started,
            'observations':own.observations,'input_count':len(hashes),'input_changes':changes,
            'owned_worker_absent':absent,'cleanup':env.events,'image':env.IMAGE,'python':sys.version,
            'scope':'HYPOTHETICAL MODIFIED-PRIVILEGE diagnostic: historical127 plus disposable spine_app DELETE on intake_overflow. Not current-role qualification, schema cure, oracle or deployment evidence.'}
    (output/'results.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({k:record[k] for k in ('run','success','seconds','input_count','input_changes','owned_worker_absent')}),flush=True)
    assert absent and not changes
raise SystemExit(0 if result and result.wasSuccessful() else 1)
