from pathlib import Path
import ast,difflib,hashlib,json,shutil,subprocess
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];PARENT=HERE.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
parent=PARENT/'source-manifest.json';assert sha(parent)=='316a16f2e0467ad4c274526a12fa9dff48afde84a77e283c676994f45d31f657'
m=json.loads(parent.read_text());files=dict(m['files'])
own=['packages/spine/tests/test_holds_review.py','packages/spine/tests/test_holds_transactions.py']
for target in own:
 p=HERE/'files'/target;o=HERE/'originals'/target
 assert sha(o)==m['files'][target]['candidate_sha256']
 files[target]={'candidate_path':str(p.relative_to(ROOT)),'candidate_sha256':sha(p),
  'original_path':str(o.relative_to(ROOT)),'original_sha256':sha(o)}
patches={}
for name,targets,originaldir in [('candidate.patch',own,HERE/'originals'),
                               ('cumulative.patch',m['own_targets'],PARENT/'originals')]:
 lines=[];scratch=HERE/(name+'.reconstruction');scratch.mkdir()
 for target in targets:
  old=originaldir/target;new=ROOT/files[target]['candidate_path']
  if old.exists():
   dest=scratch/target;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(old,dest)
  lines.extend(difflib.unified_diff(old.read_text().splitlines(True) if old.exists() else [],new.read_text().splitlines(True),fromfile='a/'+target if old.exists() else '/dev/null',tofile='b/'+target))
 patch=HERE/name;assert not patch.exists();patch.write_text(''.join(lines));patches[name]=sha(patch)
 r=subprocess.run(['patch','-p1','--fuzz=0','-i',str(patch.resolve())],cwd=scratch,text=True,capture_output=True)
 (HERE/(name+'.reconstruction.txt')).write_text(r.stdout+r.stderr)
 assert r.returncode==0 and 'offset' not in r.stdout and 'fuzz' not in r.stdout
 for target in targets:assert sha(scratch/target)==files[target]['candidate_sha256']
for target,entry in files.items():assert sha(ROOT/entry['candidate_path'])==entry['candidate_sha256']
manifest={'status':'Frozen test-only timeout successor; root review finding cured; independent review owed; no landing',
 'parents':{str(parent.relative_to(ROOT)):sha(parent)},'own_targets':own,'cumulative_targets':m['own_targets'],
 'files':files,'selection_count':len(files),'patches':patches,
 'scope':'Same Holds runtime; test wait timeout LOCAL and before/after actual pool timeout assertion.'}
mp=HERE/'source-manifest.json';assert not mp.exists();mp.write_text(json.dumps(manifest,indent=2)+'\n')
compiled=0
for target,entry in files.items():
 if target.endswith('.py'):compile((ROOT/entry['candidate_path']).read_text(),target,'exec');compiled+=1
unchanged=[n for n in m['files'] if files[n]['candidate_sha256']==m['files'][n]['candidate_sha256']]
assert len(unchanged)==60
for logical,methods in [('packages/spine/tests/test_holds_review.py',['_http_wait']),('packages/spine/tests/test_holds_transactions.py',['_pooled'])]:
 a=ast.parse((HERE/'originals'/logical).read_text());b=ast.parse((HERE/'files'/logical).read_text());aa={n.name:ast.dump(n,include_attributes=False) for n in ast.walk(a) if isinstance(n,ast.FunctionDef)};bb={n.name:ast.dump(n,include_attributes=False) for n in ast.walk(b) if isinstance(n,ast.FunctionDef)}
 changed=[n for n in aa if aa[n]!=bb[n]]
 assert set(methods).issubset(changed)
 # Nested contextmanager functions reflect their parent's intended edit too.
 assert set(changed).issubset(set(methods)|{'connection'})
record={'manifest_sha256':sha(mp),'patches':patches,'selected':len(files),'compiled_python':compiled,
 'unchanged_parent_sources':len(unchanged),'runtime_changed':False}
(HERE/'source-verification.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
