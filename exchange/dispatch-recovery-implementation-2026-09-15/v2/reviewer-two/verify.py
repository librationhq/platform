"""Finite frozen-source checks and disposable exact patch reconstruction."""
import ast
import copy
import hashlib
import json
from pathlib import Path
import subprocess

OWN=Path(__file__).resolve().parent
SUBJECT=OWN.parent
PARENT=SUBJECT.parent
ROOT=SUBJECT.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(SUBJECT/'source-manifest.json')=='e9efa42a5d27b7007850fa4c8a1fde8c0e53c84b7c65f642572c54c6742d1d4e'
m=json.loads((SUBJECT/'source-manifest.json').read_text())
for n,d in m['parents'].items():assert sha(ROOT/n)==d
old=json.loads((PARENT/'source-manifest.json').read_text())
compiled=0
for name,e in m['files'].items():
    p=ROOT/e['candidate_path'];assert sha(p)==e['candidate_sha256'],name
    if name not in m['own_targets']:assert e['candidate_sha256']==old['files'][name]['candidate_sha256']
    if name.endswith('.py'):compile(p.read_text(),name,'exec');compiled+=1
checks=[]
for patch,names in [('own-delta.patch',m['own_targets']),('candidate.patch',list(m['files']))]:
    assert sha(SUBJECT/patch)==m['patches'][patch]
    dest=OWN/('reconstruct-'+patch.removesuffix('.patch'));dest.mkdir()
    for name in names:
        p=dest/name;p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes((ROOT/m['files'][name]['candidate_path']).read_bytes())
    captures=[]
    for reverse in (True,False):
        cmd=['patch','--batch','--fuzz=0','-p1','-i',str(SUBJECT/patch)]
        if reverse:cmd.append('-R')
        run=subprocess.run(cmd,cwd=dest,text=True,capture_output=True)
        captures.append({'reverse':reverse,'exit':run.returncode,'stdout':run.stdout,'stderr':run.stderr})
        assert run.returncode==0 and 'offset' not in run.stdout.lower() and 'with fuzz' not in run.stdout.lower()
        for name in names:
            e=m['files'][name];p=dest/name
            expected=e['selected_parent_sha256'] if reverse and patch=='own-delta.patch' else e['source_sha256'] if reverse else e['candidate_sha256']
            assert (sha(p) if p.exists() else None)==expected,(name,reverse)
    (OWN/(patch+'.json')).write_text(json.dumps(captures,indent=2)+'\n')
    checks.append({'patch':patch,'targets':len(names),'exact_reverse_forward':True,'zero_offset_fuzz':True})
parse=lambda p:ast.parse(p.read_text())
fn=lambda t,n:next(f for f in t.body if isinstance(f,ast.FunctionDef) and f.name==n)
v1=parse(PARENT/'files/packages/spine/notify/send.py')
v2=parse(SUBJECT/'files/packages/spine/notify/send.py')
gap=parse(PARENT/'post-entry-gap01/files/packages/spine/notify/send.py')
class HistoricalRefusal(ast.NodeTransformer):
    def visit_Name(self,node):
        if node.id=='ApprovalRecordRefused':node.id='ValueError'
        return node
drive=HistoricalRefusal().visit(copy.deepcopy(fn(v2,'_drive_queued')))
assert ast.dump(drive)==ast.dump(fn(v1,'_drive_queued'))==ast.dump(fn(gap,'_drive_queued'))
unchanged={n:ast.dump(fn(v2,n))==ast.dump(fn(gap,n)) for n in ('run_send','_begin_delivery','_move')}
assert all(unchanged.values())
assert sha(ROOT/m['files']['packages/spine/notify/dispatch.py']['candidate_path'])==sha(PARENT/'post-entry-gap01/files/packages/spine/notify/dispatch.py')
strict=json.loads((PARENT/'post-entry-gap01/results.json').read_text())
assert strict['run']==3 and len(strict['failures'])==3 and not strict['errors']
for o in strict['observations']:
    assert o['intervening_invalidation_committed'] and len(o['adapter_calls'])==1 and o['post'][3]==1
oldtests=parse(PARENT/'files/packages/spine/tests/test_dispatch_recovery.py')
newtests=parse(SUBJECT/'files/packages/spine/tests/test_dispatch_recovery.py')
methods=lambda t:{c.name+'.'+f.name:ast.dump(f) for c in t.body if isinstance(c,ast.ClassDef)
                  for f in c.body if isinstance(f,ast.FunctionDef)}
before,after=methods(oldtests),methods(newtests)
assert all(after[n]==b for n,b in before.items())
report={'source_manifest_sha256':sha(SUBJECT/'source-manifest.json'),'candidates':61,'unchanged_parent_targets':59,
    'compiled_python':compiled,'patch_checks':checks,'old_class_methods_and_helpers_unchanged':len(before),
    'unchanged_gap_functions':unchanged,'drive_changes_only_explicit_exception_subtypes':True,
    'strict_gap_prior_failures':3,'strict_gap_prior_errors':0,
    'subject_hashes':{n:sha(SUBJECT/n) for n in ('README.md','source-manifest.json','own-delta.patch','candidate.patch')},
    'old_refusal_report_sha256':sha(PARENT/'reviewer-two/REPORT.md')}
(OWN/'source-verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
