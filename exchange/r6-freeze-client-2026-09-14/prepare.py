"""Reproduce finite consumer patches and verify bytes; never apply to product."""
from pathlib import Path
import difflib,hashlib,json,shutil,subprocess,sys
BASE=Path(__file__).resolve().parent
ROOT=BASE.parent.parent
OWN=['ConsoleShell.tsx','CampusSends.tsx','freezeReview.ts','campus-sends.css','ConsoleShell.test.tsx','CampusSends.test.tsx','freezeReview.test.ts','freezeFixtures.ts']
DEPS=['ReviewConfirm.tsx','actionResponse.ts','console-shell.css']
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
inputs=json.loads((BASE/'inputs.json').read_text())
for row in inputs:
    assert sha(ROOT/row['source'])==row['sha256'],row['source']
    if row['role'].startswith('unchanged'):
        assert sha(BASE/'candidate'/row['target'])==row['sha256'],row['target']
assert sha(BASE/'CONTRACT.md')=='d31c5e306ae8df3a1a272a8797d209ab52e5a30ec8d0615909e61bd6733e00bc'
if '--verify' in sys.argv:
    manifest=json.loads((BASE/'source-manifest.json').read_text())
    for row in manifest['files']:
        assert sha(BASE/'candidate'/row['path'])==row['candidate_sha256'],row['path']
        source=ROOT/row['path']
        assert (sha(source) if source.exists() else None)==row['source_sha256'],row['path']
    for name,expected in manifest['patches'].items():assert sha(BASE/name)==expected,name
    print('Frozen candidate/input/patch hashes match; no writes performed.')
    raise SystemExit(0)

files=[]
for name in OWN+DEPS:
    rel='web/src/console/'+name;source=ROOT/rel;candidate=BASE/'candidate'/rel
    files.append({'path':rel,'role':'own' if name in OWN else 'frozen dependency','source_sha256':sha(source) if source.exists() else None,'candidate_sha256':sha(candidate)})
for label,names in [('consumer-only.patch',OWN),('candidate.patch',OWN+DEPS)]:
    chunks=[]
    for name in names:
        rel='web/src/console/'+name;source=ROOT/rel;candidate=BASE/'candidate'/rel
        old=source.read_text().splitlines(keepends=True) if source.exists() else []
        chunks.extend(difflib.unified_diff(old,candidate.read_text().splitlines(keepends=True),fromfile='a/'+rel if source.exists() else '/dev/null',tofile='b/'+rel))
    (BASE/label).write_text(''.join(chunks))
    work=BASE/('reconstruct-'+label.removesuffix('.patch'))
    assert not work.exists(),f'Preserve existing reconstruction: {work}'
    work.mkdir()
    for name in names:
        rel='web/src/console/'+name;source=ROOT/rel
        if source.exists():
            target=work/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
    run=subprocess.run(['patch','--batch','-p1','-i',str(BASE/label)],cwd=work,capture_output=True,text=True)
    assert run.returncode==0,run.stdout+run.stderr
    for name in names:
        rel='web/src/console/'+name
        assert sha(work/rel)==sha(BASE/'candidate'/rel),rel
    print(f'{label}: exact reconstruction of {len(names)} targets; sha256={sha(BASE/label)}')
manifest={'format':'r6-freeze-client-source/v1','scope':'T0 off-cliff exchange-only maker candidate; no acceptance or enactment',
 'contract_sha256':sha(BASE/'CONTRACT.md'),'patches':{name:sha(BASE/name) for name in ['consumer-only.patch','candidate.patch']},'files':files,'finite_inputs':inputs,
 'reviewed_server_dependency':{'core_v2_patch':'2da52926728fad3a1dcb3a4af71406d1c1cf77728c19a242ee2a84881ae7480e','core_v2_manifest':'f6bee08db51647e8c7009f497fb77af9ed4f1f29a9b5dee4d756184a190216e4','posture_v2_patch':'55bbf933fcb1e1a5723d82af24060e3f8caabe8684a023e645918b87a59de108','posture_v2_manifest':'d5a1bd3f782ca1111ad7dc038afa6a9e52dd8f906f340d3a8975f0d00339f1ae'},
 'source_basis':{rel:sha(ROOT/rel) for rel in ['packages/spine/api/session.py','packages/spine/notify/send.py','packages/spine/worker.py','ARCHITECTURE.md','exchange/untimed-confirmation-preparation-2026-09-14/design-addendum-candidate.md','exchange/untimed-confirmation-preparation-2026-09-14/control-copy-candidate.md']}}
(BASE/'source-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('source-manifest.json: '+sha(BASE/'source-manifest.json'))
