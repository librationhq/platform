"""Freeze finite sources and reconstruct narrow/cumulative patches without Git."""
import ast,difflib,hashlib,json,subprocess
from pathlib import Path
from overlay import HERE,ROOT,BASE,OWN
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=(BASE/'source-manifest.json').read_bytes()
assert sha(raw)=='d18664ea7d0f388fcf9160d8bf95cb6da8ec2f8e6f4ee95a479fc86e17475c87'
base=json.loads(raw)
assert sha((BASE/'candidate.patch').read_bytes())=='a376e07e8c4c6a19d0fe872e1260b7016f53c8e697f93aeafe61354b1a09c306'
records={};original={};previous={};candidate={}
for name in [*base['files'],*OWN]:
    assert name not in records
    path=ROOT/name
    old=path.read_bytes() if path.exists() else None
    if name in base['files']:
        item=base['files'][name];assert (sha(old) if old is not None else None)==item['source_sha256'],name
        source=ROOT/item['candidate_path'];before=source.read_bytes()
        assert sha(before)==item['candidate_sha256'],name
    else:
        source=HERE/'files'/name;before=old
        if old is not None:assert old==(HERE/'originals'/name).read_bytes(),name
    after=source.read_bytes()
    original[name]=old;previous[name]=before;candidate[name]=after
    records[name]={'candidate_path':str(source.relative_to(ROOT)),
                   'source_sha256':sha(old) if old is not None else None,
                   'delta_base_sha256':sha(before) if before is not None else None,
                   'candidate_sha256':sha(after)}
for name,digest in base['frozen_originals'].items():assert sha((ROOT/name).read_bytes())==digest,name
patches={}
for filename,names,prior in [('own-delta.patch',OWN,previous),('candidate.patch',list(records),original)]:
    text=''.join(''.join(difflib.unified_diff((prior[n] or b'').decode().splitlines(True),candidate[n].decode().splitlines(True),
          fromfile='a/'+n if prior[n] is not None else '/dev/null',tofile='b/'+n)) for n in names)
    data=text.encode();path=HERE/filename
    if path.exists():assert path.read_bytes()==data
    else:path.write_bytes(data)
    directory=HERE/'reconstruction'/filename.removesuffix('.patch')
    if not directory.exists():
        directory.mkdir(parents=True)
        for n in names:
            if prior[n] is not None:
                dest=directory/n;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(prior[n])
        process=subprocess.run(['/usr/bin/patch','-p1','--batch','--fuzz=0'],input=data,cwd=directory,capture_output=True)
        output=process.stdout.decode()+process.stderr.decode()
        assert process.returncode==0 and 'offset' not in output and 'fuzz' not in output,output
        (HERE/(filename+'.reconstruction.txt')).write_text(output)
    for n in names:assert (directory/n).read_bytes()==candidate[n],n
    patches[filename]={'sha256':sha(data),'targets':len(names),'exact_reconstruction':True}
# The triage source has only prose changes; the model remains unchanged.
name='packages/spine/triage/ratify.py'
def semantic(b):
    tree=ast.parse(b)
    for node in ast.walk(tree):
        if isinstance(node,(ast.Module,ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and node.body and isinstance(node.body[0],ast.Expr) and isinstance(node.body[0].value,ast.Constant) and isinstance(node.body[0].value.value,str):node.body=node.body[1:]
    return ast.dump(tree)
assert semantic(original[name])==semantic(candidate[name])
dep_names=['packages/spine/statespec/model.py','packages/spine/reasons.py','packages/spine/tenancy.py',
    'packages/spine/assign/store.py','packages/spine/workorder/store.py','packages/spine/workorder/contract.py',
    'packages/spine/verification.py','packages/spine/tests/db_util.py','packages/spine/tests/test_assignment.py',
    'packages/spine/tests/test_workorder.py','packages/spine/tests/test_verification.py','packages/spine/tests/test_triage_exits.py']
manifest={'scope':'T0/off-cliff finite actual-state engine preparation; no enactment or complete terminal workflow verdict',
    'base_manifest_sha256':sha(raw),'base_patch_sha256':sha((BASE/'candidate.patch').read_bytes()),
    'files':records,'own_targets':OWN,'patches':patches,'triage_semantics_unchanged':True,
    'dependencies':{n:sha((ROOT/n).read_bytes()) for n in dep_names},
    'predecessor_dependencies':base['dependencies'],'migration_bootstrap':base['migration_bootstrap'],
    'frozen_originals':base['frozen_originals']}
data=(json.dumps(manifest,indent=2,sort_keys=True)+'\n').encode();path=HERE/'source-manifest.json'
if path.exists():assert path.read_bytes()==data
else:path.write_bytes(data)
print(json.dumps({'manifest_sha256':sha(data),'source_count':len(records),'patches':patches},indent=2))
