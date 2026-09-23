"""Hash-bind the exact exchange candidate and its named compatibility inputs."""
import difflib,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
parent_name='exchange/dispatch-session-integration-2026-09-15/source-manifest.json';parent=ROOT/parent_name
assert sha(parent)=='b72e9e4e9f1c799b73aeb2c76fd93095fae0c3f7329efb028563895b0207df11'
base=json.loads(parent.read_text());files=dict(base['files'])
targets=['packages/spine/api/console_api.py','packages/spine/tests/test_console_freeze.py','packages/spine/tests/test_freeze_review.py','packages/spine/tests/test_freeze_transactions.py']
patch=[]
for name in targets:
    p=HERE/'files'/name;compile(p.read_bytes(),name,'exec')
    original=HERE/'originals'/name
    entry={'candidate_path':str(p.relative_to(ROOT)),'candidate_sha256':sha(p),'original_path':str(original.relative_to(ROOT)) if original.exists() else None,'original_sha256':sha(original) if original.exists() else None}
    if name in base['files']:assert entry['original_sha256']==base['files'][name]['candidate_sha256']
    old=original.read_text() if original.exists() else ''
    patch.extend(difflib.unified_diff(old.splitlines(True),p.read_text().splitlines(True),fromfile='a/'+name if original.exists() else '/dev/null',tofile='b/'+name))
    files[name]=entry
inputs={'web/src/console/ConsoleShell.tsx':'e1cf389ecb5e4520d1111cc472ec52c367d71b54d8ab9345d3a555a01b6a0b17','packages/spine/tests/test_suite_integrity.py':'126a6ebe5058226ef95ee0b5a549413cb42b38438d8e48a82a860c8e00bcbc01'}
for name,digest in inputs.items():assert sha(ROOT/name)==digest
assert not (HERE/'candidate.patch').exists() and not (HERE/'source-manifest.json').exists()
(HERE/'candidate.patch').write_text(''.join(patch))
m={'status':'Candidate inputs bound for local red/green verification; independent review and landing not claimed','parents':{parent_name:sha(parent)},'own_targets':targets,'files':files,'selection_count':len(files),'named_supporting_inputs':inputs,'patches':{'candidate.patch':sha(HERE/'candidate.patch')},'scope':'Only _move_switch owned tenant transaction and ordinary freeze test maintenance; historical127; legacy timed UI compatibility only, no untimed R6 UI or checker qualification.'}
(HERE/'source-manifest.json').write_text(json.dumps(m,indent=2)+'\n')
s=(ROOT/'exchange/dispatch-session-integration-2026-09-15/run_env.py').read_text()
s=s.replace("'b72e9e4e9f1c799b73aeb2c76fd93095fae0c3f7329efb028563895b0207df11'",repr(sha(HERE/'source-manifest.json')))
s=s.replace("'4320'","'4321'").replace('spine-intake-test-pg-4320','spine-intake-test-pg-4321').replace('PORT = 9821','PORT = 9822').replace('dispatch-session-integration-20260915-4320','freeze-tenant-unit-20260915-4321')
s=s.replace('sys.meta_path.insert(0, Overlay())',"for logical,digest in json.loads(selected.read_text())['named_supporting_inputs'].items():\n    assert sha(ROOT/logical)==digest;hashes[logical]=digest\nif '--baseline' in sys.argv:\n    logical='packages/spine/api/console_api.py';source=HERE/'originals'/logical\n    assert sha(source)==json.loads(selected.read_text())['files'][logical]['original_sha256']\n    sources[logical]=source;hashes[str(source.relative_to(ROOT))]=sha(source)\nsys.meta_path.insert(0, Overlay())")
(HERE/'run_env.py').write_text(s)
print(json.dumps({'manifest':sha(HERE/'source-manifest.json'),'patch':sha(HERE/'candidate.patch'),'targets':len(targets),'selected':len(files)}))
