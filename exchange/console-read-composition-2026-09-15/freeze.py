"""Freeze a byte-exact composition; no product implementation occurs here."""
import difflib,hashlib,json,subprocess,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BASE=ROOT/'exchange/console-read-failure-2026-09-15'
sha=lambda data:hashlib.sha256(data).hexdigest()
inputs=json.loads((HERE/'inputs.json').read_text())
for name,digest in inputs['manifests'].items():assert sha((ROOT/name).read_bytes())==digest,name
own=['web/src/console/CaseRoom.tsx','web/src/console/CaseReadFocus.test.tsx']
names=list(inputs['files'])
original,before,after,records={},{},{},{}
for name,item in inputs['files'].items():
    p=ROOT/name
    original[name]=p.read_bytes() if p.exists() else None
    assert (sha(original[name]) if original[name] is not None else None)==item['actual_original_sha256'],name
    old=BASE/'candidate'/name
    before[name]=old.read_bytes() if old.exists() else None
    after[name]=(HERE/'candidate'/name).read_bytes()
    assert sha(after[name])==item['source_sha256'],name
    assert sha((ROOT/item['source_path']).read_bytes())==item['source_sha256'],name
    records[name]=dict(item,candidate_sha256=sha(after[name]))
assert 'Tests  578 passed (578)' in (HERE/'client-final.txt').read_text()
assert (HERE/'types-final.txt').read_bytes()==b''
def preserve(name, data):
    target = HERE / name
    if target.exists():
        assert target.read_bytes() == data, name
    else:
        target.write_bytes(data)

patches = {}
for filename, targets, base in [('own-delta.patch', own, before),
                                 ('candidate.patch', names, original)]:
    patch = ''.join(''.join(difflib.unified_diff(
        (base[n] or b'').decode().splitlines(True), after[n].decode().splitlines(True),
        fromfile='a/' + n if base[n] is not None else '/dev/null', tofile='b/' + n))
        for n in targets).encode()
    with tempfile.TemporaryDirectory(prefix='libration-failure-freeze-') as temporary:
        directory = Path(temporary)
        for name in targets:
            if base[name] is not None:
                path = directory / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(base[name])
        result = subprocess.run(['/usr/bin/patch', '-p1', '--batch', '--fuzz=0'],
                                cwd=directory, input=patch, capture_output=True)
        output = result.stdout.decode() + result.stderr.decode()
        assert result.returncode == 0 and 'offset' not in output and 'fuzz' not in output, output
        for name in targets:
            assert (directory / name).read_bytes() == after[name], name
    preserve(filename, patch)
    patches[filename] = {'sha256': sha(patch), 'changed_targets': sum(after[n] != base[n] for n in targets)}

evidence=['README.md','freeze.py','inputs.json','client-final.txt','types-final.txt','candidate/web/vitest.config.mjs','candidate/web/tsconfig.json']
manifest={'status':'frozen exact composition; reviews of both component candidates and native witness still owed','submitted_files':records,'composition_targets':own,'patches':patches,'input_manifests':inputs['manifests'],'verification':{'client_cases':578,'client_suites':17,'strict_types_exit':0,'client_files':57,'backend_files_unchanged':4,'new_runtime_or_test_implementation':False},'evidence':{n:sha((HERE/n).read_bytes()) for n in evidence}}
data=(json.dumps(manifest,indent=2)+'\n').encode();preserve('source-manifest.json',data)
print(json.dumps({'manifest':sha(data),'sources':len(names),'patches':patches},indent=2))
