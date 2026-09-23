"""Compose only both checker hunks in disposable directories, in either order."""
import ast
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
R12 = REPO/'exchange/decision-enactment-2026-09-14/02-approved-sequence-authority-v2.patch'
S22 = HERE/'candidate.patch'
sha = lambda body:hashlib.sha256(body).hexdigest()
assert sha(R12.read_bytes()) == '17d8a8804a37654a3fb8be74b86dd996e8474c460ad5f4c5e12bb1a321524bde'
original = (REPO/'evals/check_pins.py').read_bytes()
outputs = []
for patches in ((R12,S22),(S22,R12)):
    with tempfile.TemporaryDirectory(prefix='review-two-combination-', dir=HERE) as temp:
        root=Path(temp); path=root/'evals/check_pins.py'; path.parent.mkdir()
        path.write_bytes(original)
        # Without this boundary, git discovers the outer repo and can silently
        # skip patches outside the nested cwd. A first prep attempt caught that
        # no-op at its expected-contract assertion; it was not a passing check.
        env = {**os.environ, 'GIT_CEILING_DIRECTORIES':str(HERE)}
        discovery = subprocess.run(['git','rev-parse','--show-toplevel'], cwd=root, env=env,
                                   capture_output=True, text=True)
        assert discovery.returncode != 0, 'Disposable folder unexpectedly belongs to a Git checkout'
        for patch in patches:
            before=path.read_bytes()
            result=subprocess.run(['git','apply','--include=evals/check_pins.py',str(patch)],
                                  cwd=root, env=env, capture_output=True, text=True)
            assert result.returncode == 0, result.stderr
            assert path.read_bytes() != before, 'Checker hunk was silently skipped'
        outputs.append(path.read_bytes())
assert outputs[0] == outputs[1]
values = {node.targets[0].id:ast.literal_eval(node.value)
    for node in ast.parse(outputs[0]).body if isinstance(node,ast.Assign)
    and isinstance(node.targets[0],ast.Name) and node.targets[0].id in
    {'CONTRACT_SHA256','CANON_SECTION22_SHA256','CANON_SECTION22_MANIFEST'}}
assert values['CONTRACT_SHA256'] == 'b0b4d5df36df9ef44511615c3ab826d25038f509f0b038e69098fe1185625d97'
assert values['CANON_SECTION22_SHA256'] == 'ae2e290f6285936c215d80fd7a9776483fe1b54111515f4d8ee3e0d3ff653f9a'
assert sha(values['CANON_SECTION22_MANIFEST'].encode()) == values['CANON_SECTION22_SHA256']
assert (REPO/'evals/check_pins.py').read_bytes() == original
result = {'status':'MECHANICAL CHECKER-HUNK COMPOSITION ONLY; not full amendment application or enactment',
    'r1r2_patch_sha256':sha(R12.read_bytes()), 'section22_patch_sha256':sha(S22.read_bytes()),
    'both_orders_same_checker_bytes':True, 'each_hunk_confirmed_changed_disposable_bytes':True,
    'combined_checker_sha256':sha(outputs[0]), 'combined_contract_pin':values['CONTRACT_SHA256'],
    'combined_section22_seal':values['CANON_SECTION22_SHA256'],
    'actual_checker_unchanged':True,
    'remaining':'Rebase on actual prior public record; preserve both amendments; regenerate D-078 final checker binding and review exact combined artifact.'}
(HERE/'review-two-combination-check.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
