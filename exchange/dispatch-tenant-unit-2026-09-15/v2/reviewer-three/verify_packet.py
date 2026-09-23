"""Independent finite reconstruction and AST/source accounting; no repository scan."""
import ast, hashlib, json, subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
PACKET=HERE.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
expected={'source-manifest.json':'351f462cc96b4f2ad8d3a42a9cbc40fa52999717b52c4a464967216d47c62112','README.md':'9572e463ef4f8723f941b43be22538f96e3cef09a8663cfea8445068d6af2208','evidence-manifest.json':'c4bfa537baaf8d02e754748b691e8c97f68111eef3bb6018479f9914115f6b98'}
for name,digest in expected.items():assert sha(PACKET/name)==digest,name
m=json.loads((PACKET/'source-manifest.json').read_text())
for entry in m['files'].values():
    assert sha(ROOT/entry['candidate_path'])==entry['candidate_sha256']
for entries in (m['files'],m['own_delta_files']):
    for entry in entries.values():
        if entry.get('original_path'):assert sha(ROOT/entry['original_path'])==entry['original_sha256']
for path,digest in m['parents'].items():assert sha(ROOT/path)==digest
records={}
for patch,entries,targets in [('own-delta.patch',m['own_delta_files'],m['own_targets']),('candidate.patch',m['files'],m['cumulative_targets'])]:
    assert sha(PACKET/patch)==m['patches'][patch]['sha256']
    dest=HERE/('reconstruct-'+patch.removesuffix('.patch'));dest.mkdir()
    for target in targets:
        entry=entries[target]
        if entry.get('original_path'):
            p=dest/target;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((ROOT/entry['original_path']).read_bytes())
    proc=subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(PACKET/patch)],cwd=dest,text=True,capture_output=True)
    assert proc.returncode==0,proc.stdout+proc.stderr
    assert 'offset' not in proc.stdout and 'fuzz' not in proc.stdout
    reconstructed={target:sha(dest/target) for target in targets}
    assert all(reconstructed[t]==m['files'][t]['candidate_sha256'] for t in targets)
    records[patch]={'sha256':sha(PACKET/patch),'output':proc.stdout,'targets':reconstructed}
old=ast.parse((ROOT/m['files']['packages/spine/tests/test_console_dispatch.py']['original_path']).read_text())
new=ast.parse((ROOT/m['files']['packages/spine/tests/test_console_dispatch.py']['candidate_path']).read_text())
oldcls=next(n for n in old.body if isinstance(n,ast.ClassDef) and n.name=='Dispatch')
newcls=next(n for n in new.body if isinstance(n,ast.ClassDef) and n.name=='Dispatch')
oldsetup=next(n for n in oldcls.body if isinstance(n,ast.FunctionDef) and n.name=='setUpClass')
helper=next(n for n in new.body if isinstance(n,ast.FunctionDef) and n.name=='prepare_dispatch_fixture')
dump=lambda x:ast.dump(x,include_attributes=False)
assert [dump(n) for n in oldsetup.body[1:]]==[dump(n) for n in helper.body]
assert [dump(n) for n in oldcls.body if getattr(n,'name',None)!='setUpClass']==[dump(n) for n in newcls.body if getattr(n,'name',None)!='setUpClass']
apiold=ast.parse((ROOT/m['files']['packages/spine/api/console_api.py']['original_path']).read_text())
apinew=ast.parse((ROOT/m['files']['packages/spine/api/console_api.py']['candidate_path']).read_text())
assert [dump(n) for n in apiold.body if getattr(n,'name',None)!='_dispatch_review_or_act']==[dump(n) for n in apinew.body if getattr(n,'name',None)!='_dispatch_review_or_act']
compiled=0
for logical,entry in m['files'].items():
    if logical.endswith('.py'):compile((ROOT/entry['candidate_path']).read_bytes(),logical,'exec');compiled+=1
result={'frozen_inputs':expected,'selected_count':len(m['files']),'compiled':compiled,'reconstruction':records,'fixture_extraction_ast_exact':True,'remaining_base_dispatcher_class_ast_unchanged':True,'only_runtime_function_changed':'_dispatch_review_or_act','authorship':'Reviewer-three authored none of the cumulative three candidate targets.'}
(HERE/'packet-check.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'selected_count':len(m['files']),'compiled':compiled,'reconstruction_exact':True,'fixture_extraction_ast_exact':True}))
# Adapt the finite maker environment exclusively in this assigned directory.
s=(PACKET/'run_env.py').read_text().replace('ROOT = HERE.parents[2]','ROOT = HERE.parents[3]').replace('PACKET = HERE.parent','PACKET = HERE.parent')
s=s.replace("'4320'","'4321'").replace('spine-intake-test-pg-4320','spine-intake-test-pg-4321').replace('PORT = 9821','PORT = 9822').replace('dispatch-tenant-unit-v2-20260915-4320','dispatch-reviewer-three-v2-20260915-4321')
s=s.replace("(HERE.parent if logical.endswith('test_console_dispatch.py') else HERE)","(PACKET.parent if logical.endswith('test_console_dispatch.py') else PACKET)")
s=s.replace("path=HERE/'files'/logical","path=PACKET/'files'/logical")
# Bind the final overlay itself, independently of maker invocation flags.
s=s.replace("sys.meta_path.insert(0, Overlay())","final=json.loads((PACKET/'source-manifest.json').read_text())\nfor logical,entry in final['files'].items():\n    source=ROOT/entry['candidate_path'];assert sha(source)==entry['candidate_sha256'];assert sources[logical]==source,logical\nsys.meta_path.insert(0, Overlay())")
(HERE/'run_env.py').write_text(s)
