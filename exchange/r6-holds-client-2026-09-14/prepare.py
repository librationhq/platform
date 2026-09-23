"""Finite hash-bound exchange reconstruction. No product or Git writes."""
from pathlib import Path
import difflib,hashlib,json,shutil,subprocess,sys
BASE=Path(__file__).resolve().parent
ROOT=BASE.parent.parent
DEP=ROOT/'exchange/r6-console-session-propagation-2026-09-14'
OWN=['web/src/console/'+name for name in ['Holds.tsx','holdsReview.ts','HoldsReview.test.tsx','holdsReview.test.ts','holdsReview.fixtures.ts','pythonStripFixtures.ts','SessionPropagationMatrix.test.tsx']]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(DEP/'source-manifest.json')=='44d1e67efdfb2e44d72291cca8baf99e725347d969286c196722ff8c30a5a31e'
assert sha(ROOT/'exchange/r6-freeze-client-2026-09-14/integration/live-v2/snapshot-manifest.json')=='7cbb4b800105e09c4f3e243347da7be672ce5e5e2e83381c833facf958c10c08'
assert sha(ROOT/'exchange/r6-holds-review-binding-2026-09-14/CONTRACT-PRECISION.md')=='2a2320c46f844aa3190c92ddd25b9c5a00b73632d9ffd991e3954993cb3efb1e'
dep=json.loads((DEP/'source-manifest.json').read_text())['files']
for rel,r in dep.items():
    assert sha(DEP/'candidate'/rel)==r['candidate_sha256'],rel
    if rel not in OWN:assert sha(BASE/'candidate'/rel)==r['candidate_sha256'],rel
paths=list(dict.fromkeys(list(dep)+OWN))
if '--verify' in sys.argv:
    manifest=json.loads((BASE/'source-manifest.json').read_text())
    for rel,row in manifest['submitted_files'].items():
        assert sha(BASE/'candidate'/rel)==row['candidate_sha256'],rel
        assert (sha(ROOT/rel) if (ROOT/rel).exists() else None)==row['actual_original_sha256'],rel
    for name,h in manifest['patches'].items():assert sha(BASE/name)==h,name
    print('All finite source, actual original, dependency and patch bindings match; no writes.')
    raise SystemExit(0)
for label,targets,original in [('own-delta.patch',OWN,DEP/'candidate'),('candidate.patch',paths,ROOT)]:
    chunks=[]
    for rel in targets:
        src=original/rel
        chunks.extend(difflib.unified_diff(src.read_text().splitlines(keepends=True) if src.exists() else [],(BASE/'candidate'/rel).read_text().splitlines(keepends=True),fromfile='a/'+rel if src.exists() else '/dev/null',tofile='b/'+rel))
    (BASE/label).write_text(''.join(chunks))
    work=BASE/('reconstruct-'+label.removesuffix('.patch'));assert not work.exists(),work;work.mkdir()
    for rel in targets:
        if (original/rel).exists():
            out=work/rel;out.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(original/rel,out)
    result=subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(BASE/label)],cwd=work,capture_output=True,text=True)
    (BASE/(label+'.reconstruction.txt')).write_text(result.stdout+result.stderr)
    assert result.returncode==0,result.stdout+result.stderr
    for rel in targets:assert sha(work/rel)==sha(BASE/'candidate'/rel),rel
    print(label,len(targets),'targets exact reconstruction',sha(BASE/label))
source_paths=['exchange/r6-holds-review-binding-2026-09-14/CONTRACT.md','exchange/r6-holds-review-binding-2026-09-14/CONTRACT-PRECISION.md','exchange/r6-holds-review-binding-2026-09-14/README.md','exchange/r6-holds-review-binding-2026-09-14/candidate.patch','exchange/r6-holds-review-binding-2026-09-14/source-manifest.json','exchange/untimed-confirmation-preparation-2026-09-14/design-addendum-candidate.md','exchange/untimed-confirmation-preparation-2026-09-14/control-copy-candidate.md','packages/spine/console/holds.py','packages/spine/reasons.py']
manifest={'format':'holds-client-candidate/v1','scope':'T0/off-cliff exchange preparation; maker evidence, no approval or enactment','own_targets':OWN,'base_manifest':str((DEP/'source-manifest.json').relative_to(ROOT)),'base_manifest_sha256':sha(DEP/'source-manifest.json'),
 'patches':{label:sha(BASE/label) for label in ['own-delta.patch','candidate.patch']},'submitted_files':{rel:{'candidate_sha256':sha(BASE/'candidate'/rel),'actual_original_sha256':sha(ROOT/rel) if (ROOT/rel).exists() else None,'predecessor_sha256':dep.get(rel,{}).get('candidate_sha256'),'role':'own' if rel in OWN else 'unchanged dependency'} for rel in paths},'source_basis':{rel:sha(ROOT/rel) for rel in source_paths},
 'python_strip_fixture_sha256':sha(BASE/'candidate/web/src/console/python-strip-fixtures.json'),'copy_sha256':sha(BASE/'COPY.md')}
(BASE/'source-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('source-manifest.json',sha(BASE/'source-manifest.json'))
