"""Independent finite subject binding and exact patch reconstruction."""
import ast
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

HERE = Path(__file__).resolve().parent
SUBJECT = HERE.parent
V2 = SUBJECT.parents[1] / 'v2'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
expected = {
    'source-manifest.json': '0e7fa4a81814030506a22e9bea6d878ae505a24c7336d006f024abf94c8e03f0',
    'needed-grains-only.patch': 'b6728ca00053bdfb9ede7b0149935854689dadfa6e2a5736d5466a3f5be2a734',
    'candidate.patch': '02f550516a46e9d01b9ce463e3985854c57d9a7d4c841d23b2c1c3b169155682',
    'files/packages/spine/console/notice_read.py': 'df59639329b581c9cb673b53cbe444846b7154115d88602cdcacdff684a7666a',
}
for path, digest in expected.items():
    assert sha(SUBJECT / path) == digest, path
manifest = json.loads((SUBJECT / 'source-manifest.json').read_text())
checks = {'subject': expected, 'sources': {}, 'reconstructions': {}}
assert not (HERE / 'verification.json').exists()
for path, binding in manifest['candidate_files'].items():
    assert sha(SUBJECT / 'files' / path) == binding['sha256'], path
    assert sha(V2 / 'files' / path) == binding['v2_sha256'], path
    if binding['baseline_sha256'] is not None:
        assert sha(SUBJECT / 'baseline' / path) == binding['baseline_sha256'], path
    checks['sources'][path] = binding
    dest = HERE / 'subject' / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SUBJECT / 'files' / path, dest)
for mode, patch in [('cumulative', 'candidate.patch'), ('narrow', 'needed-grains-only.patch')]:
    dest = HERE / 'reconstruction' / mode
    for path, binding in manifest['candidate_files'].items():
        source = V2 / 'files' / path if mode == 'narrow' else SUBJECT / 'baseline' / path
        if not source.exists():
            assert binding['baseline_sha256'] is None
            continue
        (dest / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, dest / path)
    result = subprocess.run(['patch', '--batch', '--fuzz=0', '-p1', '-i', str(SUBJECT / patch)],
                            cwd=dest, capture_output=True, text=True)
    (HERE / (mode + '-patch.txt')).write_text(result.stdout + result.stderr)
    assert result.returncode == 0 and 'offset' not in result.stdout and 'fuzz' not in result.stdout, result
    for path, binding in manifest['candidate_files'].items():
        assert sha(dest / path) == binding['sha256'], (mode, path)
    checks['reconstructions'][mode] = {'targets': 7, 'offset': 0, 'fuzz': 0, 'byte_exact': True}
def outside_query(path):
    tree = ast.parse(path.read_text())
    found = 0
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == '_DELIVERIES' for t in node.targets):
            node.value = ast.Constant(value='REVIEWED QUERY REPLACEMENT')
            found += 1
    assert found == 1
    return ast.dump(tree)
assert outside_query(SUBJECT / 'files/packages/spine/console/notice_read.py') == outside_query(V2 / 'files/packages/spine/console/notice_read.py')
checks['AST_outside_query_identical_to_v2'] = True
checks['six_nonreader_targets_identical_to_v2'] = all(v['sha256'] == v['v2_sha256'] for k, v in checks['sources'].items() if k != 'packages/spine/console/notice_read.py')
assert checks['six_nonreader_targets_identical_to_v2']
checks['README_sha256'] = sha(SUBJECT / 'README.md')
(HERE / 'verification.json').write_text(json.dumps(checks, indent=2) + '\n')
print('Subject hashes: exact. Seven-target cumulative and narrow-base reconstructions: exact, zero offset/fuzz. AST outside SQL and six nonreader files unchanged from v2.')
