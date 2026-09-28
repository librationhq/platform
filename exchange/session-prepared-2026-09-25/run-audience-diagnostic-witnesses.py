*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime, timezone
import ast, difflib, hashlib, json, subprocess, sys, time

S = Path(__file__).parent
W = Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
source = W / 'packages/spine/notify/audience_delta.py'
tests = W / 'packages/spine/tests/test_audience_delta.py'
SOURCE_SHA = '96f1ceb0b3757d2b1ea8eeb86710677669be2cbaf4b9f36a99ff3af66bcc6465'
TEST_SHA = '69e6bb4acf5a6be084c8b36ea7c7d874e89f2b1e136cc88c2d12d0f141fca72a'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(source) == SOURCE_SHA and sha(tests) == TEST_SHA
assert subprocess.check_output(['git', '-C', str(W), 'rev-parse', 'HEAD'], text=True).strip() == '25b48aef2bdf9ff39e5f97ef9dab211c354ff136'
assert subprocess.check_output(['git', '-C', str(W), 'branch', '--show-current'], text=True).strip() == 'codex/living-audience-diagnostic-root'
original = source.read_text()
ast.parse(original)
ast.parse(tests.read_text())
folder = S / 'audience-diagnostic-witnesses-r1'
folder.mkdir(exist_ok=False)
(folder / 'original.py').write_text(original)
(folder / 'test-original.py').write_bytes(tests.read_bytes())
child = folder / 'child.py'
child.write_text('''from pathlib import Path
import importlib.util,json,sys,types,unittest
workspace,product,test_file,selector=sys.argv[1:]
sys.path.insert(0,workspace)
name='packages.spine.notify.audience_delta'
module=types.ModuleType(name);module.__file__=product;module.__package__='packages.spine.notify'
sys.modules[name]=module
exec(compile(Path(product).read_text(),product,'exec'),module.__dict__)
spec=importlib.util.spec_from_file_location('audience_contract_witnesses',test_file)
witnesses=importlib.util.module_from_spec(spec);spec.loader.exec_module(witnesses)
loader=unittest.TestLoader()
suite=loader.loadTestsFromModule(witnesses) if selector=='all' else loader.loadTestsFromName(selector,witnesses)
count=suite.countTestCases()
result=unittest.TextTestRunner(verbosity=2).run(suite)
print(json.dumps({'discovered':count,'run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'success':result.wasSuccessful()}),flush=True)
raise SystemExit(0 if result.wasSuccessful() else 1)
''')
mutations = [
 ('identity-net-only', '        added = supplied["C"] - supplied["P"]', '        added = set() if len(supplied["C"]) == len(supplied["P"]) else supplied["C"] - supplied["P"]', 'test_identity_swaps_and_provenance_have_different_meanings'),
 ('b2-or-to-and', '"absolute_exceeds": absolute, "or_exceeds": _or(percentage, absolute)', '"absolute_exceeds": absolute, "or_exceeds": _known(percentage.get("value", False) and absolute["value"])', 'test_strict_directional_and_inclusive_cumulative_boundaries'),
 ('b5-rounded-allowance', '_known(growth * q <= baseline * p)', '_known(growth <= round(baseline * p / q))', 'test_strict_directional_and_inclusive_cumulative_boundaries'),
 ('history-reset-to-live', '        cumulative = supplied["H"] | added', '        cumulative = supplied["P"] | added', 'test_withdrawal_and_narrower_live_set_cannot_replenish_history'),
 ('unknown-as-empty', 'set(item["members"]) if "members" in item else None', 'set(item["members"]) if "members" in item else set()', 'test_empty_partial_unknown_and_coverage_are_distinct'),
 ('known-subset-skipped', '            if not set(sets[role]["members"]) <= set(sets["H"]["members"]):', '            if False and not set(sets[role]["members"]) <= set(sets["H"]["members"]):', 'test_unknown_operand_cannot_hide_a_known_subset_contradiction'),
 ('set-attachment-skipped', '            if role in _VIEW_ROLE and item["generation"] != views[_VIEW_ROLE[role]]["generation"]:', '            if False and role in _VIEW_ROLE and item["generation"] != views[_VIEW_ROLE[role]]["generation"]:', 'test_set_reason_history_and_epoch_bindings_are_checked'),
 ('context-check-skipped', '    if candidate != context:', '    if False and candidate != context:', 'test_normal_errors_representations_and_serialization_do_not_dump_inputs'),
 ('unknown-comparator-defaulted', '    if parameters["comparator_version"] != _COMPARATORS["b2"]:', '    if False and parameters["comparator_version"] != _COMPARATORS["b2"]:', 'test_known_mismatch_survives_unrelated_unknown_and_future_versions'),
 ('boolean-is-integer', '    if type(value) is not int or value < 0:', '    if not isinstance(value, int) or value < 0:', 'test_exact_types_known_seed_conflicts_and_structural_refusals'),
]
# These two one-hunk mutations target Diagnostic, not its sequence helper.
class_start = original.index('class Diagnostic(Mapping):')
class_end = original.index('\ndef _freeze', class_start)
block = original[class_start:class_end]
mutations.extend([
 ('result-reassignment', block, block.replace('raise TypeError("immutable diagnostic")', 'object.__setattr__(self, name, value)', 1), 'test_owned_results_are_independent_immutable_and_order_independent'),
 ('nested-identity-repr', block, block.replace('return _REPR', 'return repr(self._data)', 1), 'test_normal_errors_representations_and_serialization_do_not_dump_inputs'),
])
started = datetime.now(timezone.utc).isoformat()
clock_start = time.monotonic()
records = []

def run(label, product, selector, red):
    prefix = folder / label
    argv = [sys.executable, '-I', '-B', str(child), str(W), str(product), str(tests), selector]
    began = time.monotonic()
    proc = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    timed_out = False
    try:
        stdout, stderr = proc.communicate(timeout=60)
    except subprocess.TimeoutExpired:
        timed_out = True
        proc.kill()
        stdout, stderr = proc.communicate(timeout=5)
    elapsed = time.monotonic() - began
    prefix.with_suffix('.stdout').write_text(stdout)
    prefix.with_suffix('.stderr').write_text(stderr)
    parsed = None
    try: parsed = json.loads(stdout.splitlines()[-1])
    except (json.JSONDecodeError, IndexError): pass
    expected = not timed_out and parsed is not None and parsed['run'] == parsed['discovered']
    if red:
        expected = expected and proc.returncode == 1 and parsed['failures'] > 0 and 'AssertionError' in stderr
    else:
        expected = expected and proc.returncode == 0 and parsed['success'] and parsed['failures'] == parsed['errors'] == 0
    row = {'label':label,'product_sha256':sha(product),'selector':selector,'argv':argv,'pid':proc.pid,
           'direct_child_reaped':proc.returncode is not None,'exit_code':proc.returncode,'elapsed_seconds':elapsed,
           'timed_out':timed_out,'unittest':parsed,'expected_observed':bool(expected),'requested_red':red}
    records.append(row)
    (folder/'progress.json').write_text(json.dumps(records,indent=2)+'\n')
    print(json.dumps({k:row[k] for k in ('label','exit_code','elapsed_seconds','unittest','expected_observed')}),flush=True)
    return bool(expected)

for label, before, after, method in mutations:
    assert original.count(before) == 1, label
    mutant = original.replace(before, after, 1)
    ast.parse(mutant)
    diff = ''.join(difflib.unified_diff(original.splitlines(True), mutant.splitlines(True), fromfile='a/packages/spine/notify/audience_delta.py', tofile='b/packages/spine/notify/audience_delta.py'))
    assert sum(line.startswith('@@') for line in diff.splitlines()) == 1, label
    p = folder/(label+'.py');p.write_text(mutant)
    (folder/(label+'.patch')).write_text(diff)
    if not run(label,p,'AudienceDiagnosticContract.'+method,True):
        break
else:
    run('unchanged-candidate',source,'all',False)
assert sha(source) == SOURCE_SHA and sha(tests) == TEST_SHA
result = {'started':started,'finished':datetime.now(timezone.utc).isoformat(),'elapsed_seconds':time.monotonic()-clock_start,
          'source_sha256':SOURCE_SHA,'test_sha256':TEST_SHA,'source_unchanged':True,'tests_unchanged':True,
          'mutation_count_planned':len(mutations),'records':records,
          'all_expected':len(records)==len(mutations)+1 and all(r['expected_observed'] for r in records),
          'limits':'New unused pure module only. No DB/Docker/network or E* run; no full SIGNAL/admission/caller-cure claim. Direct owned children reaped; no universal descendant claim.'}
(folder/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'all_expected':result['all_expected'],'records':len(records),'elapsed_seconds':result['elapsed_seconds']}),flush=True)
raise SystemExit(0 if result['all_expected'] else 1)
