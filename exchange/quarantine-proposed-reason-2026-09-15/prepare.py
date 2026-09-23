"""Freeze a single factual-label cure over the exact reviewed composition."""
import difflib
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / 'exchange/quarantine-row-composition-v2-2026-09-15'
sha = lambda b: hashlib.sha256(b).hexdigest()
parent = BASE / 'source-manifest.json'
assert sha(parent.read_bytes()) == '1542910b541fc1d799b60017733365ea2488fffcde8bf1a6d9fbb3ef18e0f176'
manifest = json.loads(parent.read_text())
target = 'web/src/console/Quarantine.tsx'
records, before, original, after = {}, {}, {}, {}


def preserve(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        assert path.read_bytes() == data, path
    else:
        path.write_bytes(data)


for name, item in manifest['submitted_files'].items():
    source = BASE / 'candidate' / name
    before[name] = source.read_bytes()
    assert sha(before[name]) == item['candidate_sha256'], name
    actual = ROOT / name
    original[name] = actual.read_bytes() if actual.exists() else None
    assert (sha(original[name]) if original[name] is not None else None) == item['actual_original_sha256'], name
    body = before[name]
    if name == target:
        old = b'<Fact label="Recorded reason">{r.proposal.recorded_reason}</Fact>'
        assert body.count(old) == 1
        body = body.replace(old, b'<Fact label="Proposed stored reason">{r.proposal.recorded_reason}</Fact>')
    after[name] = body
    preserve(HERE / 'candidate' / name, body)
    records[name] = {'source_path':str(source.relative_to(ROOT)),
                     'source_sha256':sha(before[name]),
                     'actual_original_sha256':item['actual_original_sha256'],
                     'candidate_sha256':sha(body)}
assert len(records) == 70 and [n for n in records if before[n] != after[n]] == [target]
patches = {}
for filename, base, names in [('own-delta.patch', before, [target]),
                              ('candidate.patch', original, list(records))]:
    patch = ''.join(''.join(difflib.unified_diff(
        (base[n] or b'').decode().splitlines(True), after[n].decode().splitlines(True),
        fromfile='a/'+n if base[n] is not None else '/dev/null',tofile='b/'+n)) for n in names).encode()
    with tempfile.TemporaryDirectory(prefix='libration-proposed-reason-') as folder:
        directory = Path(folder)
        for name in records:
            body = base[name]
            if body is not None:
                path = directory / name
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_bytes(body)
        result = subprocess.run(['/usr/bin/patch','-p1','--batch','--fuzz=0'],
                                cwd=directory,input=patch,capture_output=True)
        output = result.stdout + result.stderr
        assert result.returncode == 0 and b'offset' not in output and b'fuzz' not in output, output
        for name in records:
            assert (directory / name).read_bytes() == after[name], name
    preserve(HERE / filename,patch)
    patches[filename] = {'sha256':sha(patch),'changed_targets':sum(base[n] != after[n] for n in names)}
out = {'status':'frozen single-label successor; validation and independent review recorded separately',
       'parent_manifest_sha256':sha(parent.read_bytes()),'submitted_files':records,
       'own_targets':[target],'patches':patches,'prepare_sha256':sha(Path(__file__).read_bytes())}
preserve(HERE / 'source-manifest.json',(json.dumps(out,indent=2)+'\n').encode())
print(json.dumps({'manifest':sha((HERE/'source-manifest.json').read_bytes()),
                  'runtime':sha(after[target]),'sources':len(records),'patches':patches},indent=2))
