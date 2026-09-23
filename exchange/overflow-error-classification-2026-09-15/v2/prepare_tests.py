"""Copy the frozen base originals; add only our ordinary caller regression."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(BASE / 'source-manifest.json') == 'e72ed9d49a3f1be1806f9f7df5412f7ec028b76358022cf92595a0b0fcb2562d'
assert sha(BASE / 'candidate.patch') == '176940266940317b10b97424c21800fbe405071a705afe38024efb5a6d747a3d'
manifest = json.loads((BASE / 'source-manifest.json').read_text())
for logical in ('packages/spine/console/quarantine_review.py',
                'packages/spine/tests/test_overflow_error_classification.py'):
    entry = manifest['files'][logical]
    source = ROOT / entry['candidate_path']
    assert sha(source) == entry['candidate_sha256']
    dest = HERE / 'originals' / logical
    dest.parent.mkdir(parents=True, exist_ok=True)
    assert not dest.exists()
    dest.write_bytes(source.read_bytes())
logical = 'packages/spine/tests/test_overflow_error_classification.py'
dest = HERE / 'files' / logical
dest.parent.mkdir(parents=True, exist_ok=True)
assert not dest.exists()
dest.write_bytes((HERE / 'originals' / logical).read_bytes() + (HERE / 'test-addition.py.txt').read_bytes())
compile(dest.read_text(), logical, 'exec')
print(json.dumps({'new_test_module_sha256': sha(dest)}))
