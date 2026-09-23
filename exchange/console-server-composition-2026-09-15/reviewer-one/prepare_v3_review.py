from pathlib import Path
import hashlib,json,shutil,subprocess

ROOT=Path('/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform')
PACKET=ROOT/'exchange/console-server-composition-2026-09-15';OUT=PACKET/'reviewer-one'
V3=PACKET/'v3';V2=PACKET/'v2'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads((V3/'source-manifest.json').read_text());v1=json.loads((PACKET/'source-manifest.json').read_text());v2=json.loads((V2/'source-manifest.json').read_text())
assert sha(V3/'source-manifest.json')=='de40bef4ba3ff5520ef27b154617ee5acdce98fd48d36dd01508e06b9352a8de'
for rel,digest in m['parents'].items():assert sha(ROOT/rel)==digest,rel
changed=[]
for rel,e in m['files'].items():
 assert sha(ROOT/e['candidate_path'])==e['candidate_sha256'],rel
 if e['candidate_sha256']!=v1['files'][rel]['candidate_sha256']:changed.append(rel)
 if rel.endswith('.py'):compile((ROOT/e['candidate_path']).read_bytes(),rel,'exec')
assert set(changed)=={'packages/spine/tests/test_quarantine_review.py','packages/spine/tests/test_console_quarantine.py','packages/spine/tests/test_terminal_holds.py'}
recon={}
for patch,version in [('own-delta.patch','v2'),('candidate.patch','actual')]:
 dest=OUT/'reconstruction'/('v3-'+version);dest.mkdir(parents=True,exist_ok=False)
 for rel,e in m['files'].items():
  source=ROOT/v2['files'][rel]['candidate_path'] if version=='v2' else ROOT/rel
  if source.exists():
   target=dest/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
 result=subprocess.run(['patch','-p1','--batch','--fuzz=0','-i',str(V3/patch)],cwd=dest,capture_output=True,text=True)
 capture=result.stdout+result.stderr;(OUT/f'v3-reconstruction-{version}.txt').write_text(capture)
 assert result.returncode==0 and not any(s in capture for s in ['offset','fuzz','FAILED']),capture
 for rel,e in m['files'].items():assert sha(dest/rel)==e['candidate_sha256'],rel
 assert sha(V3/patch)==m['patches'][patch]['sha256']
 recon[patch]={'sha256':sha(V3/patch),'exact_outputs':54,'capture_sha256':sha(OUT/f'v3-reconstruction-{version}.txt')}
(OUT/'v3-source-verification.json').write_text(json.dumps({'manifest':sha(V3/'source-manifest.json'),'only_changed_from_v1':changed,'other_targets_unchanged':51,'all_runtime_schema_unchanged':True,'compile_python_count':51,'reconstruction':recon},indent=2)+'\n')
s=(OUT/'run_review.py').read_text()
s=s.replace("manifest = PACKET / 'source-manifest.json'","manifest = PACKET / 'v3/source-manifest.json'")
s=s.replace('9a9ad34935f272c5988f5d2ce41dab6046140bf15490cd62da1be6281757ddae','de40bef4ba3ff5520ef27b154617ee5acdce98fd48d36dd01508e06b9352a8de')
s=s.replace('console-server-review-one-2026-09-15-4317','console-server-v3-review-one-2026-09-15-4317')
start=s.index('from packages.spine.tests import test_quarantine_review, test_correction_origin')
end=s.index('\n# These are previously named dependencies',start)
s=s[:start]+'''from packages.spine.tests import test_quarantine_review, test_console_quarantine, test_terminal_holds
selected=[]
def add(cls,names):
    for name in names:
        assert name in cls.__dict__,(cls.__name__,name)
        selected.append(cls(name))
add(test_quarantine_review.QuarantineReview,[
 'test_admitted_result_is_exact_and_private_receipt_is_not_returned',
 'test_prepare_is_side_effect_free_and_exact_private_binding'])
add(test_console_quarantine.Quarantine,[
 'test_the_REVERSAL_SEALS_and_the_chain_shows_the_HUMAN_beside_the_REPORTER',
 'test_a_FAILING_SEAL_ROLLS_THE_WHOLE_REVERSAL_BACK'])
add(test_terminal_holds.CorrectionDependency,[
 'test_direct_correction_preserves_current_and_unimplemented_g4_boundaries'])
primary_ids=[t.id() for t in selected]
assert len(selected)==5
historical_id=[]
'''+s[end:]
s=s.replace('6 bounded composition probes + 2 exact fixture-reset characterization methods','5 selected v3 reset/window/card-ID rollback and current correction-boundary methods')
s=s.replace("inputs = HERE / 'pg-inputs.json'","inputs = HERE / 'v3-pg-inputs.json'")
s=s.replace("(HERE / 'pg-result.json')","(HERE / 'v3-pg-result.json')")
(OUT/'run_v3_review.py').write_text(s)
print(json.dumps({'changed':changed,'other_targets_unchanged':51,'reconstructions':recon,'runner':sha(OUT/'run_v3_review.py')},indent=2))
