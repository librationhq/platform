"""Freeze three console read-error branches against the exact reviewed parent."""
import difflib,hashlib,json,subprocess,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BASE=ROOT/'exchange/delivery-failure-honesty-2026-09-15/read-error-v2'
sha=lambda data:hashlib.sha256(data).hexdigest()
assert sha((BASE/'source-manifest.json').read_bytes())=='feead8950e182df806b5e02f94f6f006dc73545dc8c54fcdf43335c452c4f52d'
parent=json.loads((BASE/'source-manifest.json').read_text())
own=['web/src/console/'+n for n in ['Dispatch.tsx','Quarantine.tsx','Escalations.tsx','lexicon.ts','Dispatch.test.tsx','Quarantine.test.tsx','Escalations.test.tsx','ConsoleReadFailure.test.tsx']]
names=list(parent['submitted_files'])+[own[-1]]
original,before,after,records={},{},{},{}
for name in names:
    item=parent['submitted_files'].get(name)
    actual=ROOT/name
    original[name]=actual.read_bytes() if actual.exists() else None
    expected=item['actual_original_sha256'] if item else None
    assert (sha(original[name]) if original[name] is not None else None)==expected,name
    before[name]=(BASE/'candidate'/name).read_bytes() if item else None
    if item:assert sha(before[name])==item['candidate_sha256'],name
    after[name]=(HERE/'candidate'/name).read_bytes()
    if name not in own:assert after[name]==before[name],name
    records[name]={'actual_original_sha256':expected,'predecessor_path':str((BASE/'candidate'/name).relative_to(ROOT)) if item else None,'predecessor_sha256':sha(before[name]) if item else None,'candidate_sha256':sha(after[name])}
assert 'Tests  535 passed (535)' in (HERE/'client-final.txt').read_text()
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

evidence=['README.md','freeze.py','client-baseline.txt','client-final.txt','types-final.txt','candidate/web/vitest.config.mjs','candidate/web/vitest.read.config.mjs','candidate/web/tsconfig.json']
manifest={'status':'frozen preparation successor; independent reviews and native cure witness owed','parent_manifest_sha256':sha((BASE/'source-manifest.json').read_bytes()),'submitted_files':records,'own_targets':own,'patches':patches,'verification':{'client_cases':535,'client_suites':14,'strict_types_exit':0,'new_baseline_failed':6,'new_baseline_passed':3,'backend_unchanged':True},'evidence':{n:sha((HERE/n).read_bytes()) for n in evidence}}
data=(json.dumps(manifest,indent=2)+'\n').encode();preserve('source-manifest.json',data)
print(json.dumps({'manifest':sha(data),'sources':len(names),'own_targets':len(own),'patches':patches},indent=2))
