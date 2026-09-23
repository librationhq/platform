"""Existing §22 tests in a finite disposable overlay; never the full oracle."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
derived = json.loads((HERE/'derivation.json').read_text())
def sha(body):
    return hashlib.sha256(body).hexdigest()
def record(name, result):
    (HERE/('review-two-'+name)).write_text(result.stdout+result.stderr)
    return {'exit_code':result.returncode, 'capture':'review-two-'+name,
            'capture_sha256':sha((HERE/('review-two-'+name)).read_bytes())}

for relative, digest in derived['inputs'].items():
    assert sha((REPO/relative).read_bytes()) == digest
candidate_canon = (HERE/'files/3_Engineering.md').read_text()
candidate_checker = (HERE/'files/evals/check_pins.py').read_text()
current_canon = (REPO/'3_Engineering.md').read_text()
current_checker = (REPO/'evals/check_pins.py').read_text()
test = 'packages/spine/tests/test_section22_seal.py'
inputs = {
    test, '1_Vision.md', 'CAMPAIGN_CONTRACT.md', 'exchange/MERGED_FLOORS_PROPOSAL.md',
    'evals/run_evals.py', 'evals/statespec_shards.py', 'loop.sh', '.gitignore',
    'packages/spine/tests/test_console_notices.py', 'packages/spine/tests/test_understand.py',
    'packages/spine/tests/test_policy_floors.py', 'packages/spine/tests/test_fictional_register.py',
    'packages/spine/tests/test_pii.py',
}
evidence = {'status':'MECHANICAL TEST EVIDENCE ONLY; not founder reseal or formal review',
            'python':sys.version, 'input_hashes':{}, 'candidate_patch_sha256':derived['candidate_patch_sha256']}
with tempfile.TemporaryDirectory(prefix='review-two-overlay-', dir=HERE) as temp:
    overlay = Path(temp)
    for relative in sorted(inputs):
        body = (REPO/relative).read_bytes()
        evidence['input_hashes'][relative] = sha(body)
        target = overlay/relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(body)
    # Existing tests define CANONICAL as an existence check. These are explicit
    # empty fixture stand-ins, not copied product/canon claims or proof of content.
    for relative in ('README.md','GROUNDWORK.md','GROUNDWORK_VERIFICATION.md',
                     'ARCHITECTURE.md','DECISIONS.md','FORKS.md','RESEARCH.md','fix_plan.md'):
        (overlay/relative).write_text('')
    workflow = '.github/workflows/ai-code-gates.yml'
    target = overlay/workflow
    target.parent.mkdir(parents=True)
    target.write_bytes((HERE.parent/'evidence-candidate/files'/workflow).read_bytes())
    (overlay/'3_Engineering.md').write_text(candidate_canon)
    (overlay/'evals/check_pins.py').write_text(candidate_checker)
    environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE':'1', 'TMPDIR':str(overlay)}
    def run(args):
        return subprocess.run([sys.executable, *args], cwd=overlay, env=environment,
                              capture_output=True, text=True, timeout=60)

    # Two-sided negative controls: coupling cannot be replaced by moving one leg.
    (overlay/'evals/check_pins.py').write_text(current_checker)
    result = run(['evals/check_pins.py'])
    evidence['new_blocks_old_seal'] = record('new-blocks-old-seal.txt', result)
    assert result.returncode == 1 and '~ .github/workflows/ai-code-gates.yml' in result.stdout
    (overlay/'evals/check_pins.py').write_text(candidate_checker)
    (overlay/'3_Engineering.md').write_text(current_canon)
    result = run(['evals/check_pins.py'])
    evidence['new_seal_old_blocks'] = record('new-seal-old-blocks.txt', result)
    assert result.returncode == 1 and '~ .github/workflows/ai-code-gates.yml' in result.stdout

    old_row = next(line for line in current_canon.splitlines() if line.startswith('- **§22 executable manifest —'))
    new_row = next(line for line in candidate_canon.splitlines() if line.startswith('- **§22 executable manifest —'))
    (overlay/'3_Engineering.md').write_text(candidate_canon.replace(new_row,old_row,1))
    result = run([test, 'Section22Seal.test_T9_the_registry_row_agrees_with_the_seal_it_registers', '-v'])
    evidence['coupled_blocks_seal_stale_registry'] = record('stale-registry.txt', result)
    assert result.returncode == 1 and 'ENFORCEMENT ROOT DISAGREE' in result.stderr

    (overlay/'3_Engineering.md').write_text(candidate_canon)
    result = run(['evals/check_pins.py'])
    evidence['candidate_pins'] = record('candidate-pins.txt', result)
    assert result.returncode == 0
    result = run([test, '-v'])
    evidence['existing_section22_tests'] = record('section22-tests.txt', result)
    assert result.returncode == 0, result.stdout+result.stderr
    assert 'Ran 12 tests' in result.stderr

    # Run only the oracle's two named read-only guards, never main/run_evals.
    code = ("import importlib.util; s=importlib.util.spec_from_file_location('oracle','evals/run_evals.py');"
            "m=importlib.util.module_from_spec(s);s.loader.exec_module(m);"
            "raise SystemExit(0 if m.run_drift_guard() and m.run_card_guard() else 1)")
    result = run(['-c', code])
    evidence['candidate_materialized_drift_and_card'] = record('drift-card.txt', result)
    assert result.returncode == 0

for relative, digest in derived['inputs'].items():
    assert sha((REPO/relative).read_bytes()) == digest
evidence['actual_canon_and_checker_inputs_unchanged'] = True
(HERE/'review-two-verification.json').write_text(json.dumps(evidence,indent=2)+'\n')
print(json.dumps(evidence,indent=2))
