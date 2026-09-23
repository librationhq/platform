import ast
import hashlib
import json
from pathlib import Path
import subprocess

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];PACKET=HERE.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
expected={'README.md':'aaa1e1907f256e710aa64e9eb23417d2f2ac6344ad0831625ec5f36ccfa698b6',
          'source-manifest.json':'ae37792828ab28aa42b54a495dce8296140bf4fdc74ad945341ac74eddda833d',
          'evidence.json':'c615f03576a16d313159b50886bc0f0f8ef7192bf09b4197fcb64df9b3e66a90'}
for n,d in expected.items():assert sha(PACKET/n)==d,n
m=json.loads((PACKET/'source-manifest.json').read_text())
inputs={str((PACKET/n).relative_to(ROOT)):d for n,d in expected.items()}
for n,d in m['parents'].items():assert sha(ROOT/n)==d;inputs[n]=d
for t,e in m['files'].items():
    p=ROOT/e['candidate_path'];assert sha(p)==e['candidate_sha256'],t
    inputs[e['candidate_path']]=sha(p)
targets=m['own_targets']+m['dependency_targets']
results={}
for name,selected in [('own-delta.patch',m['own_targets']),('candidate.patch',targets)]:
    patch=PACKET/name;assert sha(patch)==m['patches'][name]['sha256']
    work=HERE/(name+'.reconstruction');assert not work.exists();work.mkdir()
    for t in selected:
        e=m['files'][t]
        if e['original_path']:
            p=ROOT/e['original_path'];assert sha(p)==e['original_sha256'];inputs[e['original_path']]=sha(p)
            out=work/t;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(p.read_bytes())
        compile((ROOT/e['candidate_path']).read_text(),t,'exec')
    r=subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(patch)],cwd=work,capture_output=True,text=True)
    (HERE/(name+'.reconstruction.txt')).write_text(r.stdout+r.stderr)
    assert r.returncode==0 and 'fuzz' not in r.stdout.lower() and 'offset' not in r.stdout.lower()
    assert all(sha(work/t)==m['files'][t]['candidate_sha256'] for t in selected)
    results[name]={'sha256':sha(patch),'targets':selected,'zero_fuzz_exact':True}
helper=m['files']['packages/spine/tenancy.py'];old=ROOT/helper['original_path'];new=ROOT/helper['candidate_path']
assert new.read_bytes().startswith(old.read_bytes())
record={'inputs':inputs,'selected_count':len(m['files']),'complete_changed_targets':targets,
    'patches':results,'old_tenancy_is_byte_identical_prefix':True,'all_six_compile':True,
    'scope':'Finite frozen sources and original inputs only; no peer final reports or product changes.'}
(HERE/'source-verification.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({'selected':len(m['files']),'changes':len(targets),'exact_reconstructions':list(results)},indent=2))
