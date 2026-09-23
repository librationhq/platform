"""Finite successor reconstruction; writes only this v2 packet."""
from pathlib import Path
import difflib,hashlib,json,shutil,subprocess,sys
BASE=Path(__file__).resolve().parent
V1=BASE.parent
ROOT=V1.parent.parent
SESSION=ROOT/'exchange/r6-console-session-propagation-2026-09-14/v2'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(V1/'source-manifest.json')=='920179e9ac3b3e06a45e015c14c39957cb483668ee90514e689663eb2a6d707c'
assert sha(SESSION/'source-manifest.json')=='21436bd666f7f410caf6ef9d5abe0d94f6293751311fce54f330b9f0dc44fc6b'
v1=json.loads((V1/'source-manifest.json').read_text())['submitted_files']
OWN=['web/src/console/'+p for p in ['Holds.tsx','HoldsReview.test.tsx','HoldsRecovery.test.tsx','HoldsRemovalProbe.test.tsx']]
OVERRIDES=['web/src/console/ConsoleShell.tsx','web/src/console/CampusSends.tsx']
paths=list(dict.fromkeys([*v1,*OWN]))
for rel,r in v1.items():
    assert sha(V1/'candidate'/rel)==r['candidate_sha256'],rel
    assert (sha(ROOT/rel) if (ROOT/rel).exists() else None)==r['actual_original_sha256'],rel
    if rel not in OWN+OVERRIDES:assert sha(BASE/'candidate'/rel)==r['candidate_sha256'],rel
for rel in OVERRIDES:assert sha(BASE/'candidate'/rel)==sha(SESSION/'candidate'/rel),rel
if '--verify' in sys.argv:
    manifest=json.loads((BASE/'source-manifest.json').read_text())
    for rel,r in manifest['submitted_files'].items():
        assert sha(BASE/'candidate'/rel)==r['candidate_sha256'],rel
        assert (sha(ROOT/rel) if (ROOT/rel).exists() else None)==r['actual_original_sha256'],rel
    for name,h in manifest['patches'].items():assert sha(BASE/name)==h,name
    print('All v1, actual-original, session override and frozen v2 source/patch bindings match; no writes.')
    raise SystemExit(0)
for label,targets,original in [('holds-only.patch',OWN,V1/'candidate'),('successor.patch',OWN+OVERRIDES,V1/'candidate'),('candidate.patch',paths,ROOT)]:
    patch=[]
    for rel in targets:
        p=original/rel
        patch.extend(difflib.unified_diff(p.read_text().splitlines(keepends=True) if p.exists() else [],(BASE/'candidate'/rel).read_text().splitlines(keepends=True),fromfile='a/'+rel if p.exists() else '/dev/null',tofile='b/'+rel))
    (BASE/label).write_text(''.join(patch))
    work=BASE/('reconstruct-'+label.removesuffix('.patch'));assert not work.exists(),work;work.mkdir()
    for rel in targets:
        if (original/rel).exists():
            out=work/rel;out.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(original/rel,out)
    run=subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(BASE/label)],cwd=work,capture_output=True,text=True)
    (BASE/(label+'.reconstruction.txt')).write_text(run.stdout+run.stderr)
    assert run.returncode==0,run.stdout+run.stderr
    for rel in targets:assert sha(work/rel)==sha(BASE/'candidate'/rel),rel
    print(label,len(targets),'zero-fuzz exact targets',sha(BASE/label))
manifest={'status':'T0/off-cliff maker successor; independent rechecks and enactment owed','v1_manifest_sha256':sha(V1/'source-manifest.json'),'session_v2_manifest_sha256':sha(SESSION/'source-manifest.json'),'own_targets':OWN,'session_runtime_overrides':OVERRIDES,
 'submitted_files':{rel:{'candidate_sha256':sha(BASE/'candidate'/rel),'v1_sha256':v1.get(rel,{}).get('candidate_sha256'),'actual_original_sha256':sha(ROOT/rel) if (ROOT/rel).exists() else None,'role':'own successor' if rel in OWN else 'session v2 runtime override' if rel in OVERRIDES else 'unchanged v1 dependency'} for rel in paths},
 'patches':{n:sha(BASE/n) for n in ['holds-only.patch','successor.patch','candidate.patch']},'copy_delta_sha256':sha(BASE/'COPY-DELTA.md'),
 'earlier_runtime_freeze':{'path':'prior-runtime-9b0b618e/Holds.tsx','sha256':sha(BASE/'prior-runtime-9b0b618e/Holds.tsx')},'independent_probe':{'original_source':str((V1/'reviewer-one/probes/read-removal-focus.test.tsx').relative_to(ROOT)),'original_sha256':sha(V1/'reviewer-one/probes/read-removal-focus.test.tsx'),'copy_sha256':sha(BASE/'probes/read-removal-focus.test.tsx'),'execution_adaptation':'Only the two relative imports changed to local copied modules; test logic unchanged.'}}
(BASE/'source-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('source-manifest.json',sha(BASE/'source-manifest.json'))
