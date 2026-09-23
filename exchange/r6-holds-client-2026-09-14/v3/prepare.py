"""Reconstruct only finite exchange copies; never applies to product."""
from pathlib import Path
import difflib,hashlib,json,shutil,subprocess,sys
BASE=Path(__file__).resolve().parent
V2=BASE.parent/'v2'
ROOT=BASE.parent.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(V2/'source-manifest.json')=='18ed55b7e51b5e134ab29d7998d684f044bcc4a542e5f9ad28b156f8562bc633'
v2=json.loads((V2/'source-manifest.json').read_text())['submitted_files']
OWN=['web/src/console/'+x for x in ['Holds.tsx','CancelledPreparationProbe.test.tsx','HoldsPreparationOwnership.test.tsx']]
paths=list(dict.fromkeys([*v2,*OWN]))
for rel,r in v2.items():
    assert sha(V2/'candidate'/rel)==r['candidate_sha256'],rel
    assert (sha(ROOT/rel) if (ROOT/rel).exists() else None)==r['actual_original_sha256'],rel
    if rel not in OWN:assert sha(BASE/'candidate'/rel)==r['candidate_sha256'],rel
if '--verify' in sys.argv:
    manifest=json.loads((BASE/'source-manifest.json').read_text())
    for rel,r in manifest['submitted_files'].items():
        assert sha(BASE/'candidate'/rel)==r['candidate_sha256'],rel
        assert (sha(ROOT/rel) if (ROOT/rel).exists() else None)==r['actual_original_sha256'],rel
    for name,h in manifest['patches'].items():assert sha(BASE/name)==h,name
    print('All finite v2, actual-original and v3 source/patch bindings match; no writes.')
    raise SystemExit(0)
for label,targets,original in [('ownership-only.patch',OWN,V2/'candidate'),('candidate.patch',paths,ROOT)]:
    chunks=[]
    for rel in targets:
        src=original/rel
        chunks.extend(difflib.unified_diff(src.read_text().splitlines(keepends=True) if src.exists() else [],(BASE/'candidate'/rel).read_text().splitlines(keepends=True),fromfile='a/'+rel if src.exists() else '/dev/null',tofile='b/'+rel))
    (BASE/label).write_text(''.join(chunks))
    work=BASE/('reconstruct-'+label.removesuffix('.patch'));assert not work.exists(),work;work.mkdir()
    for rel in targets:
        if (original/rel).exists():
            out=work/rel;out.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(original/rel,out)
    run=subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(BASE/label)],cwd=work,capture_output=True,text=True)
    (BASE/(label+'.reconstruction.txt')).write_text(run.stdout+run.stderr)
    assert run.returncode==0,run.stdout+run.stderr
    for rel in targets:assert sha(work/rel)==sha(BASE/'candidate'/rel),rel
    print(label,len(targets),'exact zero-fuzz targets',sha(BASE/label))
manifest={'status':'T0/off-cliff maker successor; independent rechecks owed','predecessor_manifest_sha256':sha(V2/'source-manifest.json'),'own_targets':OWN,'submitted_files':{rel:{'candidate_sha256':sha(BASE/'candidate'/rel),'predecessor_sha256':v2.get(rel,{}).get('candidate_sha256'),'actual_original_sha256':sha(ROOT/rel) if (ROOT/rel).exists() else None,'role':'own successor' if rel in OWN else 'unchanged v2 dependency'} for rel in paths},'patches':{n:sha(BASE/n) for n in ['ownership-only.patch','candidate.patch']},'unchanged_copy_delta_sha256':sha(V2/'COPY-DELTA.md'),'independent_probe':{'source':str((V2/'reviewer-one/probes/cancelled-preparation.test.tsx').relative_to(ROOT)),'original_sha256':sha(V2/'reviewer-one/probes/cancelled-preparation.test.tsx'),'preserved_copy_sha256':sha(BASE/'probes/cancelled-preparation.test.tsx'),'execution_adaptation':'Only3 relative module imports; assertions and test logic unchanged.'}}
(BASE/'source-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('source-manifest.json',sha(BASE/'source-manifest.json'))
