"""Independent finite frozen-source check; no peer reports or scanner."""
import ast,hashlib,json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent;PACKET=HERE.parent;ROOT=HERE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
expected={'README.md':'886dc4c6069381869ffbd9cebc034caa5f9fe8b701c1982a1395a1d20600f71f','source-manifest.json':'e72ed9d49a3f1be1806f9f7df5412f7ec028b76358022cf92595a0b0fcb2562d','candidate.patch':'176940266940317b10b97424c21800fbe405071a705afe38024efb5a6d747a3d','evidence-manifest.json':'fd33bd82abba360016bde285d6882209a4b9bdff91b5189c5ada4e04ace5d1c1'}
for n,d in expected.items():assert sha(PACKET/n)==d,n
m=json.loads((PACKET/'source-manifest.json').read_text());basepath=ROOT/'exchange/dispatch-session-integration-2026-09-15/source-manifest.json'
assert sha(basepath)=='b72e9e4e9f1c799b73aeb2c76fd93095fae0c3f7329efb028563895b0207df11'
base=json.loads(basepath.read_text());compiled=0
for n,e in m['files'].items():
    p=ROOT/e['candidate_path'];assert sha(p)==e['candidate_sha256'],n
    if n not in m['own_targets']:assert e==base['files'][n],n
    if n.endswith('.py'):compile(p.read_bytes(),n,'exec');compiled+=1
dest=HERE/'reconstruction';dest.mkdir()
for n in m['own_targets']:
    e=m['files'][n]
    if e.get('original_path'):
        p=ROOT/e['original_path'];assert sha(p)==e['original_sha256']==base['files'][n]['candidate_sha256']
        d=dest/n;d.parent.mkdir(parents=True,exist_ok=True);d.write_bytes(p.read_bytes())
r=subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(PACKET/'candidate.patch')],cwd=dest,text=True,capture_output=True)
assert r.returncode==0 and 'offset' not in r.stdout and 'fuzz' not in r.stdout,r.stdout+r.stderr
for n in m['own_targets']:assert sha(dest/n)==m['files'][n]['candidate_sha256']
a=ast.parse((PACKET/'originals/packages/spine/intake/damper.py').read_text());b=ast.parse((PACKET/'files/packages/spine/intake/damper.py').read_text());dump=lambda n:ast.dump(n,include_attributes=False)
old={n.name:dump(n) for n in a.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))};new={n.name:dump(n) for n in b.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
changed=sorted(n for n in old if old[n]!=new[n]);added=sorted(set(new)-set(old))
assert changed==['_drain_locked','_validate','submit_report'] and added==['InvalidIntakePayload','_queued_report_fields']
assert [dump(n) for n in a.body if isinstance(n,(ast.Assign,ast.AnnAssign))]==[dump(n) for n in b.body if isinstance(n,(ast.Assign,ast.AnnAssign))]
(HERE/'source-check.json').write_text(json.dumps({'frozen_bindings':expected,'selected':len(m['files']),'compiled':compiled,'patch_output':r.stdout,'changed_existing_runtime_nodes':changed,'added_nodes':added,'assignments_unchanged':True,'inherited_entries_equal_base':True,'authorship':'Reviewer authored neither selected delta target.'},indent=2)+'\n')
s=(PACKET/'run_env.py').read_text();s=s.replace("HERE = Path('/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/quarantine-tenant-unit-2026-09-15')","HERE = Path(__file__).resolve().parent").replace('ROOT = HERE.parents[1]','ROOT = HERE.parents[2]')
s=s.replace('overflow-classification-maker-20260915-4319','overflow-classification-review-one-20260915-4319')
s=s.replace('sys.meta_path.insert(0, Overlay())',"frozen=OWN/'source-manifest.json'\nassert sha(frozen)=='e72ed9d49a3f1be1806f9f7df5412f7ec028b76358022cf92595a0b0fcb2562d'\nhashes[str(frozen.relative_to(ROOT))]=sha(frozen)\nfor name,entry in json.loads(frozen.read_text())['files'].items():\n    assert sources[name]==ROOT/entry['candidate_path'];assert sha(sources[name])==entry['candidate_sha256']\nsys.meta_path.insert(0, Overlay())")
# TCP readiness avoids the temporary Unix-socket bootstrap phase.
s=s.replace('    return raw_run(*args, **kwargs)\n\n\ndb_util._run',"    if args[:3] == ('docker','exec',NAME) and 'pg_isready' in args:\n        args=list(args);i=args.index('pg_isready')+1;args[i:i]=['-h','127.0.0.1']\n    return raw_run(*args, **kwargs)\n\n\ndb_util._run")
(HERE/'run_env.py').write_text(s)
print(json.dumps({'frozen_source_match':True,'selected':len(m['files']),'compiled':compiled,'patch_reconstruction_exact':True}))
