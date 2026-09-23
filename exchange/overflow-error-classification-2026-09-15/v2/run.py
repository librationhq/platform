"""Finite red/green ordinary tests on the classification base or caller cure."""
import ast
import json
from pathlib import Path
import sys
import time
import unittest
import run_env as env
from packages.spine.tests import test_overflow_error_classification as own
from packages.spine.tests import test_quarantine_review as compatibility
from packages.spine.tests import test_quarantine_review_privacy as privacy

HERE = Path(__file__).resolve().parent
output = HERE / sys.argv[sys.argv.index('--output') + 1]
assert output.parent == HERE and not output.exists()
output.mkdir()
if '--candidate' in sys.argv:
    selected = list(unittest.defaultTestLoader.loadTestsFromTestCase(own.OverflowErrorClassification))
else:
    selected = []
selected += list(unittest.defaultTestLoader.loadTestsFromTestCase(own.QuarantineReporterValidation))
if '--candidate' in sys.argv:
    selected += [compatibility.QuarantineReview(name) for name in (
        'test_prepare_is_side_effect_free_and_exact_private_binding',
        'test_admitted_result_is_exact_and_private_receipt_is_not_returned',
        'test_hidden_public_policy_and_raw_reason_changes_refuse_without_writes',
        'test_overflow_is_verified_without_inventing_reversal_event',
        'test_malformed_producer_and_receipt_outputs_roll_back',
        'test_prepare_never_drains_a_real_backlog',
        'test_remaining_public_fields_and_tripwire_policy_invalidate',
        'test_failed_receipt_verification_rolls_back_a_measured_drain',
        'test_commitment_cannot_move_between_quarantine_targets')]
    selected += list(unittest.defaultTestLoader.loadTestsFromTestCase(privacy.QuarantineReviewPrivacy))
assert len(selected) == len({test.id() for test in selected})
def flatten(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite): yield from flatten(item)
        else: yield item
discovered = [test.id() for test in flatten(unittest.defaultTestLoader.loadTestsFromModule(own))]
declared = [own.__name__ + '.' + cls.name + '.' + node.name for cls in ast.parse(Path(own.__file__).read_text()).body
    if isinstance(cls, ast.ClassDef) for node in cls.body if isinstance(node, ast.FunctionDef) and node.name.startswith('test')]
assert sorted(discovered) == sorted(declared) and len(discovered) == len(set(discovered)) == 10
(output / 'discovery.json').write_text(json.dumps({'unique': len(discovered), 'ids': discovered}, indent=2) + '\n')
hashes = dict(env.hashes)
for module in tuple(sys.modules.values()):
    filename = getattr(module, '__file__', None)
    if filename:
        path = Path(filename).resolve()
        if path.is_relative_to(env.ROOT) and path.suffix == '.py':
            hashes[str(path.relative_to(env.ROOT))] = env.sha(path)
(output / 'inputs.json').write_text(json.dumps(hashes, indent=2) + '\n')
(output / 'runtime-sources.json').write_text(json.dumps({name:{'path':str(path.relative_to(env.ROOT)),
    'sha256':env.sha(path)} for name,path in env.sources.items()}, indent=2) + '\n')
started, result = time.monotonic(), None
try:
    with (output / 'tests.txt').open('w') as stream:
        result = unittest.TextTestRunner(stream=stream, verbosity=2).run(unittest.TestSuite(selected))
finally:
    env.remove()
    absent = not env.present()
    changes = [name for name,digest in hashes.items() if env.sha(env.ROOT/name) != digest]
    imported = set()
    for module in tuple(sys.modules.values()):
        filename = getattr(module, '__file__', None)
        if filename:
            path = Path(filename).resolve()
            if path.is_relative_to(env.ROOT) and path.suffix == '.py': imported.add(str(path.relative_to(env.ROOT)))
    unbound = sorted(imported-set(hashes))
    record = {'run': result.testsRun if result else 0, 'success': bool(result and result.wasSuccessful()),
        'selected': [test.id() for test in selected],
        'failures': [(test.id(), message) for test,message in result.failures] if result else [],
        'errors': [(test.id(), message) for test,message in result.errors] if result else [],
        'skips': result.skipped if result else [], 'seconds': time.monotonic()-started,
        'inputs': len(hashes), 'input_changes': changes, 'unbound_runtime_repo_imports': unbound,
        'owned_worker_absent': absent, 'cleanup': env.events, 'image': env.IMAGE, 'python': sys.version,
        'mode': 'candidate' if '--candidate' in sys.argv else 'frozen classification base',
        'scope': 'Historical127: classification uses the explicitly counterfactual fixture DELETE grant; caller HTTP tests use the unchanged legacy connection. No tenant-owner or production privilege qualification.'}
    (output / 'results.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps({key: record[key] for key in ('run', 'success', 'seconds', 'inputs',
        'input_changes', 'unbound_runtime_repo_imports', 'owned_worker_absent')}, indent=2), flush=True)
    assert absent and not changes and not unbound
raise SystemExit(0 if result and result.wasSuccessful() else 1)
