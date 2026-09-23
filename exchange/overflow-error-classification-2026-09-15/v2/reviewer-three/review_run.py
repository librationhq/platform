"""Independent finite reviewer challenges; fictional disposable state only."""
import ast
from concurrent.futures import ThreadPoolExecutor
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time
import unittest
from unittest import mock
import uuid

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
PACKET = HERE.parent
ROOT = HERE.parents[3]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
OUT = HERE / sys.argv[sys.argv.index('--output')+1]
assert OUT.parent == HERE
assert not OUT.exists()
OUT.mkdir()
manifest = json.loads((PACKET / 'source-manifest.json').read_text())
assert sha(PACKET/'source-manifest.json') == 'f120e061f59df308751fce696b51697b28d7891c142fc43f671c3c919efeacec'
assert sha(PACKET/'README.md') == 'bbbc82280b80f1426614f5b1b2f71338e655a4374fbf8a498aa29384b5840de1'
assert sha(PACKET/'cumulative.patch') == '4b0d6b9baa623df462cb4097b7f1571a751bf3a35e850b8d0ffbc6d5d52f9713'
assert sha(PACKET/'evidence-manifest.json') == '6f8d8c2540716256b6622e77223d2b368b7028350e904a279b83dd315b74a4f6'
compiled = 0
for logical, entry in manifest['files'].items():
    path = ROOT/entry['candidate_path']
    assert sha(path) == entry['candidate_sha256'], logical
    if path.suffix == '.py':
        compile(path.read_bytes(), str(path), 'exec')
        compiled += 1
base_ref = manifest['cumulative_base']
assert sha(ROOT/base_ref['path']) == base_ref['sha256']
base = json.loads((ROOT/base_ref['path']).read_text())
delta = {k for k,v in manifest['files'].items()
         if k not in base['files'] or v['candidate_sha256'] != base['files'][k]['candidate_sha256']}
assert delta == set(manifest['cumulative_targets'])
reconstruction = OUT/'reconstructed'
reconstruction.mkdir()
for target in manifest['cumulative_targets']:
    if target in base['files']:
        entry = base['files'][target]
        path = ROOT/entry['candidate_path']
        assert sha(path) == entry['candidate_sha256']
        dest = reconstruction/target
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, dest)
patch = subprocess.run(['patch', '-p1', '--fuzz=0', '-i', str(PACKET/'cumulative.patch')],
                       cwd=reconstruction, capture_output=True, text=True)
assert patch.returncode == 0, (patch.stdout, patch.stderr)
assert not any(word in patch.stdout.lower() for word in ('offset', 'fuzz', 'failed'))
for target in delta:
    assert sha(reconstruction/target) == manifest['files'][target]['candidate_sha256']
old = PACKET/'originals/packages/spine/tests/test_overflow_error_classification.py'
new = ROOT/manifest['files']['packages/spine/tests/test_overflow_error_classification.py']['candidate_path']
assert new.read_bytes().startswith(old.read_bytes())
evidence = json.loads((PACKET/'evidence-manifest.json').read_text())
for name,digest in evidence['files'].items():
    assert sha(PACKET/name) == digest, name
(OUT/'source-verification.json').write_text(json.dumps(dict(
    selected=len(manifest['files']), compiled=compiled, changed=sorted(delta),
    patch_stdout=patch.stdout, patch_stderr=patch.stderr,
    evidence_files_verified=len(evidence['files']), previous_seven_test_prefix_unchanged=True), indent=2)+'\n')

# Reuse only the maker's finite, inspected environment and fixtures. Its overlay
# binds common61, the three-target candidate, and historical127. Its Docker
# guard enforces exact image/no pull/loopback/limits/label-checked own removal.
sys.argv.append('--candidate')
spec = importlib.util.spec_from_file_location('reviewer_three_env', PACKET/'run_env.py')
env = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = env
spec.loader.exec_module(env)
env.LABEL = 'overflow-independent-three-20260915-4319-4fdce2'
env.events.append('preflight passed: assigned name absent; loopback9820 free; cached exact image')
import psycopg
from packages.spine.intake import damper
from packages.spine.tests import test_overflow_error_classification as ordinary
from packages.spine.tests import test_quarantine_review as fixture
from packages.spine.api import session
from packages.spine.console import quarantine_review


class IndependentDrain(unittest.TestCase):
    setUpClass = classmethod(ordinary.OverflowErrorClassification.setUpClass.__func__)
    tearDownClass = classmethod(ordinary.OverflowErrorClassification.tearDownClass.__func__)
    setUp = ordinary.OverflowErrorClassification.setUp
    queued = ordinary.OverflowErrorClassification.queued
    snapshot = ordinary.OverflowErrorClassification.snapshot
    drain = ordinary.OverflowErrorClassification.drain
    assert_recovery_once = ordinary.OverflowErrorClassification.assert_recovery_once

    def test_delete_permission_failure_after_performer_restores_valid_queue(self):
        oid, _ = self.queued()
        before = self.snapshot()
        self.admin.execute('REVOKE DELETE ON spine.intake_overflow FROM spine_app')
        try:
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                self.drain()
            self.assertEqual(self.snapshot(), before)
        finally:
            self.admin.execute('GRANT DELETE ON spine.intake_overflow TO spine_app')
        self.assert_recovery_once(oid)

    def test_quarantine_write_failure_keeps_invalid_input_and_neighbor(self):
        bad, payload = self.queued(reporter_ref={'fictional_private':'blocked@example.edu'})
        good, _ = self.queued()
        before = self.snapshot()
        self.admin.execute('REVOKE INSERT ON spine.staging_quarantine FROM spine_app')
        try:
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                self.drain(limit=2)
            self.assertEqual(self.snapshot(), before)
        finally:
            self.admin.execute('GRANT INSERT ON spine.staging_quarantine TO spine_app')
        out = self.drain(limit=2)
        self.assertEqual([r['overflow_id'] for r in out], [str(good)])
        self.assertEqual(self.admin.execute('SELECT staging_row FROM spine.staging_quarantine').fetchone()[0]['payload'], payload)
        self.assertEqual(self.drain(), [])

    def test_second_unknown_failure_rolls_back_already_performed_neighbor(self):
        first, _ = self.queued()
        second, _ = self.queued()
        before = self.snapshot()
        actual = damper.intake_report
        calls = []
        def performer(*args, **kwargs):
            if calls:
                raise RuntimeError('Fictional second performer failure')
            result = actual(*args, **kwargs)
            calls.append(result)
            return result
        with mock.patch.object(damper, 'intake_report', side_effect=performer):
            with self.assertRaisesRegex(RuntimeError, 'Fictional second'):
                self.drain(limit=2)
        self.assertEqual(len(calls), 1)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual({r['overflow_id'] for r in self.drain(limit=2)}, {str(first), str(second)})
        self.assertEqual(self.drain(), [])
        self.assertEqual(self.admin.execute('SELECT count(*) FROM spine.reports').fetchone(), (2,))

    def test_new_submission_reporter_failure_precedes_connection_access(self):
        for value in (False, 0, [], {}, ['private@example.edu']):
            connection = mock.Mock()
            with self.assertRaisesRegex(damper.InvalidIntakePayload, '^reporter_ref must be a string or None$'):
                damper.submit_report(connection, tenant_id=fixture.T, source_channel='member_sms',
                    verification_tier='unverified', content_text='A fictional loose step.',
                    provenance={'source':'member_sms','chain':'direct'}, reporter_ref=value)
            self.assertEqual(connection.mock_calls, [])


class IndependentHTTP(unittest.TestCase):
    setUpClass = classmethod(fixture.QuarantineReview.setUpClass.__func__)
    tearDownClass = classmethod(fixture.QuarantineReview.tearDownClass.__func__)
    connection = classmethod(fixture.QuarantineReview.connection.__func__)
    setUp = fixture.QuarantineReview.setUp
    signin = fixture.QuarantineReview.signin
    quarantine = fixture.QuarantineReview.quarantine
    prepare = fixture.QuarantineReview.prepare
    prepared = fixture.QuarantineReview.prepared
    final = fixture.QuarantineReview.final
    snapshot = fixture.QuarantineReview.snapshot
    wait_for_lock = fixture.QuarantineReview.wait_for_lock

    def test_diagnostic_requires_authentication_and_existing_target(self):
        marker = 'private-boundary@example.edu'
        qid = self.quarantine(payload={'reporter_ref':[marker]})
        before = self.snapshot()
        self.client.cookies.clear()
        response = self.prepare(qid)
        self.assertEqual(response.status_code, 401, response.text)
        self.assertNotIn('reporter_ref', response.text)
        self.signin()
        absent = self.prepare(str(uuid.uuid4()))
        self.assertEqual(absent.status_code, 404, absent.text)
        self.assertNotIn('reporter_ref', absent.text)
        response = self.prepare(qid)
        self.assertEqual(response.status_code, 409, response.text)
        self.assertEqual(response.json(), {'detail':'reporter_ref must be a string or None'})
        self.assertNotIn(marker, response.text)
        self.assertEqual(self.snapshot(), before)

    def test_expiry_after_actual_row_wait_hides_reporter_type_diagnostic(self):
        qid = self.quarantine(payload={'reporter_ref':{'fictional_private':'wait@example.edu'}})
        before = self.snapshot()
        with self.connection() as blocker, ThreadPoolExecutor(max_workers=1) as pool:
            blocker.execute('BEGIN')
            blocker.execute('SELECT quarantine_id FROM spine.staging_quarantine WHERE quarantine_id=%s FOR UPDATE', (qid,))
            future = pool.submit(self.prepare, qid)
            self.wait_for_lock(blocker)
            with mock.patch.object(session.time, 'time', return_value=time.time()+100000):
                blocker.commit()
                response = future.result(6)
        self.assertEqual(response.status_code, 401, response.text)
        self.assertNotIn('reporter_ref', response.text)
        self.assertNotIn('wait@example.edu', response.text)
        self.assertEqual(self.snapshot(), before)

    def test_invalid_changed_reporter_refuses_final_before_admission(self):
        qid = self.quarantine()
        review = self.prepared(qid)
        self.conn.execute("UPDATE spine.staging_quarantine SET staging_row=jsonb_set(staging_row,'{payload,reporter_ref}','false') WHERE quarantine_id=%s", (qid,))
        before = self.snapshot()
        with mock.patch.object(damper, 'submit_report', side_effect=AssertionError('Unexpected admission')):
            response = self.final(qid, review)
        self.assertEqual(response.status_code, 409, response.text)
        self.assertEqual(response.json(), {'detail':'reporter_ref must be a string or None'})
        self.assertEqual(self.snapshot(), before)
        self.conn.execute("UPDATE spine.staging_quarantine SET staging_row=jsonb_set(staging_row,'{payload,reporter_ref}','null') WHERE quarantine_id=%s", (qid,))
        current = self.prepared(qid)
        self.assertEqual(self.final(qid, current).status_code, 200)
        self.assertEqual(self.final(qid, current).status_code, 409)

    def test_private_nonstring_channel_or_tier_keeps_generic_refusal(self):
        marker = 'private-claim@example.edu'
        for name in ('source_channel', 'verification_tier'):
            qid = self.quarantine(payload={name:[marker], 'reporter_ref':{'marker':marker}})
            before = self.snapshot()
            response = self.prepare(qid)
            self.assertEqual(response.status_code, 409, response.text)
            self.assertEqual(response.json(), {'detail':quarantine_review.REVIEW_REFUSED})
            self.assertNotIn(marker, response.text)
            self.assertNotIn('reporter_ref', response.text)
            self.assertEqual(self.snapshot(), before)


def flatten(suite):
    for child in suite:
        if isinstance(child, unittest.TestSuite): yield from flatten(child)
        else: yield child

discovery = list(flatten(unittest.defaultTestLoader.loadTestsFromModule(ordinary)))
declared = [ordinary.__name__+'.'+cls.name+'.'+node.name
    for cls in ast.parse(Path(ordinary.__file__).read_text()).body if isinstance(cls, ast.ClassDef)
    for node in cls.body if isinstance(node, ast.FunctionDef) and node.name.startswith('test')]
assert sorted(t.id() for t in discovery) == sorted(declared)
assert len(discovery) == len({t.id() for t in discovery}) == 10
independent = [*unittest.defaultTestLoader.loadTestsFromTestCase(IndependentDrain),
               *unittest.defaultTestLoader.loadTestsFromTestCase(IndependentHTTP)]
selected = discovery + independent
hashes = dict(env.hashes)
hashes[str(Path(__file__).relative_to(ROOT))] = sha(Path(__file__))
for module in tuple(sys.modules.values()):
    name = getattr(module, '__file__', None)
    if name:
        path = Path(name).resolve()
        if path.is_relative_to(ROOT) and path.suffix == '.py':
            hashes[str(path.relative_to(ROOT))] = sha(path)
(OUT/'inputs.json').write_text(json.dumps(hashes, indent=2)+'\n')
(OUT/'runtime-sources.json').write_text(json.dumps({name:{'path':str(path.relative_to(ROOT)), 'sha256':sha(path)}
    for name,path in env.sources.items()}, indent=2)+'\n')
started, result = time.monotonic(), None
try:
    with (OUT/'tests.txt').open('w') as log:
        result = unittest.TextTestRunner(stream=log, verbosity=2).run(unittest.TestSuite(selected))
finally:
    env.remove()
    absent = not env.present()
    changes = [name for name,digest in hashes.items() if sha(ROOT/name) != digest]
    imported = set()
    for module in tuple(sys.modules.values()):
        name = getattr(module, '__file__', None)
        if name:
            path = Path(name).resolve()
            if path.is_relative_to(ROOT) and path.suffix == '.py': imported.add(str(path.relative_to(ROOT)))
    unbound = sorted(imported-set(hashes))
    record = dict(run=result.testsRun if result else 0, success=bool(result and result.wasSuccessful()),
        ordinary_discovered=len(discovery), ordinary_executed=len(discovery), independent_executed=len(independent),
        selected=[t.id() for t in selected], seconds=time.monotonic()-started,
        failures=[(t.id(),msg) for t,msg in result.failures] if result else [],
        errors=[(t.id(),msg) for t,msg in result.errors] if result else [], skips=result.skipped if result else [],
        input_count=len(hashes), input_changes=changes, unbound_runtime_repo_imports=unbound,
        owned_worker_absent=absent, events=env.events, image=env.IMAGE, label=env.LABEL,
        python=sys.version, scope='Historical127 only; DELETE grant remains counterfactual; legacy HTTP fixture, no tenant-owner journey or landing qualification.')
    (OUT/'results.json').write_text(json.dumps(record, indent=2)+'\n')
    print(json.dumps(record, indent=2), flush=True)
    assert absent and not changes and not unbound
raise SystemExit(0 if result and result.wasSuccessful() else 1)
