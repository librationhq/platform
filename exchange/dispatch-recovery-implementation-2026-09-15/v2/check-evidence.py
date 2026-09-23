"""Bind the finite captures to final source; no database or provider calls."""
import ast
import hashlib
import json
from pathlib import Path
from unittest.mock import Mock

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
manifest = json.loads((HERE / 'source-manifest.json').read_text())
assert sha(HERE / 'source-manifest.json') == 'e9efa42a5d27b7007850fa4c8a1fde8c0e53c84b7c65f642572c54c6742d1d4e'
final_send = HERE / 'files/packages/spine/notify/send.py'
final_test = HERE / 'files/packages/spine/tests/test_dispatch_recovery.py'
final_tree = ast.parse(final_test.read_text())
final_class = next(n for n in final_tree.body if isinstance(n, ast.ClassDef) and n.name == 'DispatchRecovery')
final_methods = {n.name: ast.dump(n, include_attributes=False) for n in final_class.body if isinstance(n, ast.FunctionDef)}
captures = {}
passing = set()
for name in ('baseline02', 'candidate01', 'candidate02', 'candidate03'):
    directory = HERE / name
    result = json.loads((directory / 'results.json').read_text())
    inputs = json.loads((directory / 'inputs.json').read_text())
    assert result['owned_worker_absent'] and not result['input_changes']
    failure_ids = {name for name, _ in result['failures'] + result['errors']}
    if name != 'baseline02':
        assert sha(directory / 'files/packages/spine/notify/send.py') == sha(final_send)
        passing.update(set(result['selected']) - failure_ids)
    captures[name] = {'result_sha256': sha(directory / 'results.json'),
                      'run': result['run'], 'failures': len(result['failures']), 'errors': len(result['errors']),
                      'seconds': result['seconds'], 'inputs': result['input_count'],
                      'post_run_inputs_unchanged': True, 'owned_worker_absent': True}
assert len(passing) == 20
# Final test bodies for the 5 unaffected new methods match candidate02; the
# two legacy methods and their shared helper match candidate03 exactly.
for name, methods in (
    ('candidate02', ['test_activation_rechecks_sending_after_real_notice_lock_wait',
                     'test_regular_continuation_rechecks_sending_after_real_notice_lock_wait',
                     'test_release_keeps_unrelated_valueerror_and_actual_database_fault_visible',
                     'test_activation_requires_owned_read_committed_transaction',
                     'test_activation_keeps_fk_share_compatible_and_active_later_send_meaning']),
    ('candidate03', ['test_legacy_refusal_does_not_block_independent_receipt_and_debt',
                     'test_legacy_refusal_keeps_later_queued_neighbor_releasing', 'legacy_due', 'recovery_record'])):
    tree = ast.parse((HERE / name / 'files/packages/spine/tests/test_dispatch_recovery.py').read_text())
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'DispatchRecovery')
    recorded = {n.name: ast.dump(n, include_attributes=False) for n in cls.body if isinstance(n, ast.FunctionDef)}
    for method in methods:
        assert final_methods[method] == recorded[method], (name, method)

# The only runner change after candidate02 added the two-method selector.
# Preserve a hash-verified reconstruction; do not call it a contemporaneous
# capture or rewrite earlier inputs.json.
old_runner = (HERE / 'run.py').read_text().replace(
    "if '--legacy-neighbors' in sys.argv:\n    new = [new[2], new[3]]\n", '')
old_runner_bytes = old_runner.encode()
runner_name = str((HERE / 'run.py').relative_to(ROOT))
for name in ('baseline02', 'candidate01', 'candidate02'):
    expected = json.loads((HERE / name / 'inputs.json').read_text())[runner_name]
    assert hashlib.sha256(old_runner_bytes).hexdigest() == expected
saved = HERE / 'run-before-neighbor-selection.reconstructed.py'
assert not saved.exists()
saved.write_bytes(old_runner_bytes)

# Compile only the actual frozen logging function with a capture sink. This
# checks result retention, not full worker scheduling or a logging service.
worker = ROOT / manifest['files']['packages/spine/worker.py']['candidate_path']
tree = ast.parse(worker.read_text())
node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == '_log_beat')
log = Mock()
scope = {'log': log, 'json': json}
exec(compile(ast.Module(body=[node], type_ignores=[]), str(worker), 'exec'), scope)
results = json.loads((HERE / 'candidate03/results.json').read_text())['observations']['legacy_isolation']['worker_results']
for result in results:
    scope['_log_beat']({'dispatch': result, 'errors': {}})
    logged = json.loads(log.info.call_args.args[1])
    assert logged['dispatch']['released'] == result['released']
    assert logged['dispatch']['recovery_debt'] == result['recovery_debt']
assert log.info.call_count == 2

report = {'captures': captures, 'distinct_passing_methods_on_identical_runtime_send_bytes': sorted(passing),
          'passing_population': 20, 'not_one_final_20_method_green_run': True,
          'seven_final_new_test_bodies_bound_to_actual_passing_captures': True,
          'two_exact_worker_log_projections_preserve_refusal_notice_and_reason': True,
          'worker_log_probe_scope': 'actual AST function with mocked log sink, no services',
          'prior_runner_reconstruction_sha256': sha(saved),
          'strict_wire_event': 'Original post-entry-gap01 has 3 strict failures; unchanged wire path and preparation event remain controlling, not rerun or cured here'}
out = HERE / 'evidence-summary.json'
assert not out.exists()
out.write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
