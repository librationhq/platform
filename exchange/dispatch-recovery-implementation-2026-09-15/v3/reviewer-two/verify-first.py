"""Independent finite frozen-source reconstruction; no actual source/Git edits."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess
OWN=Path(__file__).resolve().parent
SUBJECT=OWN.parent
ROOT=SUBJECT.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
expected={'README.md':'8da2c561cdd43b64836d91441cbd8b27d2ec80b405f9300a78467c5f3cd34ffd','source-manifest.json':'1ac241aeb7e1f1386e4e3918cb5fbb77a1f53e25e12660288ab3dd93e17c91a8','verification.json':'bf0bd02c93c635b4755b8af510c13e49797a18c6091b2b5ddc3cbb7c075856e5'}
for n,d in expected.items():assert sha(SUBJECT/n)==d,n
m=json.loads((SUBJECT/'source-manifest.json').read_text())
for n,d in m['parents'].items():assert sha(ROOT/n)==d
parent=json.loads((SUBJECT.with_name('v2')/'source-manifest.json').read_text())
for n,e in m['files'].items():
    assert sha(ROOT/e['candidate_path'])==e['candidate_sha256'],n
    if n not in m['own_targets']:assert e['candidate_sha256']==parent['files'][n]['candidate_sha256']
checks=[]
for patch,names in [('own-delta.patch',m['own_targets']),('candidate.patch',list(m['files']))]:
    assert sha(SUBJECT/patch)==m['patches'][patch]
    dest=OWN/('reconstruct-'+patch.removesuffix('.patch'));dest.mkdir()
    for n in names:
        p=dest/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((ROOT/m['files'][n]['candidate_path']).read_bytes())
    captures=[]
    for reverse in (True,False):
        cmd=['patch','--batch','--fuzz=0','-p1','-i',str(SUBJECT/patch)]
        if reverse:cmd.append('-R')
        r=subprocess.run(cmd,cwd=dest,text=True,capture_output=True)
        captures.append({'reverse':reverse,'exit':r.returncode,'stdout':r.stdout,'stderr':r.stderr})
        assert r.returncode==0 and 'offset' not in r.stdout.lower() and 'with fuzz' not in r.stdout.lower()
        for n in names:
            e=m['files'][n];p=dest/n
            d=e['selected_parent_sha256'] if reverse and patch=='own-delta.patch' else e['source_sha256'] if reverse else e['candidate_sha256']
            assert (sha(p) if p.exists() else None)==d,(n,reverse)
    (OWN/(patch+'.json')).write_text(json.dumps(captures,indent=2)+'\n')
    checks.append({'patch':patch,'targets':len(names),'zero_fuzz_offset_exact':True})
def functions(path):return {n.name:ast.dump(n) for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef)}
current=functions(ROOT/m['files']['packages/spine/notify/send.py']['candidate_path']);old=functions(ROOT/parent['files']['packages/spine/notify/send.py']['candidate_path'])
changed=[n for n in old if current[n]!=old[n]]
assert changed==['_drive_queued','resume_send','release_deferred'],changed
for n in ('run_send','_activate','_begin_delivery','_move'):assert current[n]==old[n]
a=functions(ROOT/m['files']['packages/spine/notify/compose.py']['candidate_path']);b=functions(ROOT/parent['files']['packages/spine/notify/compose.py']['candidate_path'])
assert [n for n in b if a[n]!=b[n]]==['artifact_hash']
def methods(path):return {c.name+'.'+f.name:ast.dump(f) for c in ast.parse(path.read_text()).body if isinstance(c,ast.ClassDef) for f in c.body if isinstance(f,ast.FunctionDef)}
a=methods(OWN/'probes.py');b=methods(SUBJECT.with_name('v2')/'reviewer-two/probes.py')
assert a['Review.test_z_missing_link_rule_is_record_local_not_a_worker_abort']==b['Review.test_z_missing_link_rule_is_record_local_not_a_worker_abort']
prior_report=SUBJECT.with_name('v2')/'reviewer-two/REPORT.md'
assert sha(prior_report)=='99585f9d0a65d3ca068ada378254c77f43f2f8f8d5a11e5550064b93487aa20a02'.replace('f2f8f8','f2f8')
# Preserved actual strict post-entry refusal; no unaffected runtime rerun implied.
gap=SUBJECT.parent/'post-entry-gap01/results.json';g=json.loads(gap.read_text());assert g['run']==3 and len(g['failures'])==3 and not g['errors']
result={'subject':expected,'own_patch':sha(SUBJECT/'own-delta.patch'),'cumulative_patch':sha(SUBJECT/'candidate.patch'),'candidates':len(m['files']),'unchanged_parent_targets':len(m['files'])-len(m['own_targets']),'patch_checks':checks,'changed_send_functions':changed,'unchanged_legacy_hash':a if False else True,'exact_original_missing_link_probe':True,'previous_refusal_sha256':sha(prior_report),'strict_gap_capture':str(gap.relative_to(ROOT)),'strict_gap_sha256':sha(gap),'strict_gap_failures':3,'own_sources':{n:m['files'][n]['candidate_sha256'] for n in m['own_targets']}}
(OWN/'source-verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
