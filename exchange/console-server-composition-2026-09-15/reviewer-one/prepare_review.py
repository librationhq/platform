from pathlib import Path
import ast,hashlib,json,shutil,subprocess

ROOT=Path('/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform')
PACKET=ROOT/'exchange/console-server-composition-2026-09-15';OUT=PACKET/'reviewer-one'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(PACKET/'source-manifest.json')=='9a9ad34935f272c5988f5d2ce41dab6046140bf15490cd62da1be6281757ddae'
m=json.loads((PACKET/'source-manifest.json').read_text())
loaded={}
for rel,digest in m['parents'].items():assert sha(ROOT/rel)==digest;loaded[rel]=json.loads((ROOT/rel).read_text())
base=loaded['exchange/r6-holds-review-binding-2026-09-14/source-manifest.json']
c45=loaded['exchange/correction-audience-anchor-2026-09-15/source-manifest.json']
q36=loaded['exchange/quarantine-review-binding-2026-09-15/server-v2/source-manifest.json']
reader=loaded['exchange/quarantine-proposed-reason-2026-09-15/source-manifest.json']
api='packages/spine/api/console_api.py'
changed_shared=[];sources={}
for rel,e in m['files'].items():
 assert rel.startswith(('packages/spine/','db/migrations/')) and '..' not in Path(rel).parts
 path=ROOT/e['candidate_path'];assert sha(path)==e['candidate_sha256'],rel
 parent=ROOT/e['selected_parent_path'];assert sha(parent)==e['selected_parent_sha256'],rel
 if e['source_sha256'] is not None:assert sha(ROOT/rel)==e['source_sha256'],rel
 if rel!=api:assert path.read_bytes()==parent.read_bytes(),rel
 if rel.endswith('.py'):compile(path.read_bytes(),rel,'exec')
 if rel in c45['files'] and rel in q36['files'] and rel!=api:
  ce,qe=c45['files'][rel],q36['files'][rel]
  if ce['candidate_sha256']!=qe['candidate_sha256']:
   assert qe['candidate_sha256']==base['files'][rel]['candidate_sha256']
   assert e['candidate_sha256']==ce['candidate_sha256'];changed_shared.append(rel)
 sources[rel]=e['candidate_sha256']
assert len(changed_shared)==5
assert set(sources)==set(c45['files'])|set(q36['files'])|{r for r in reader['submitted_files'] if r.startswith('packages/')}

def text_of(manifest):return (ROOT/manifest['files'][api]['candidate_path']).read_text()
base_text,c_text,q_text,combined=text_of(base),text_of(c45),text_of(q36),(PACKET/'files'/api).read_text()
def units(text):
 out={};import_counts={}
 for node in ast.parse(text).body:
  if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):key=(type(node).__name__,node.name)
  elif isinstance(node,ast.ImportFrom):
   count=import_counts.get(node.module,0);import_counts[node.module]=count+1
   key=('ImportFrom',node.module,count)
  else:continue
  assert key not in out,key
  start=min([node.lineno]+[d.lineno for d in getattr(node,'decorator_list',[])])-1
  out[key]=''.join(text.splitlines(keepends=True)[start:node.end_lineno])
 return out
u0,uc,uq,um=map(units,[base_text,c_text,q_text,combined])
correction_changes=[k for k in u0 if u0[k]!=uc[k]]
assert set(correction_changes)=={('FunctionDef','_notice_review_or_act'),('ImportFrom','packages.spine.notify.notice_action_review',0)}
rebuilt=q_text
for k in correction_changes:
 assert uq[k]==u0[k] and um[k]==uc[k]
 assert rebuilt.count(u0[k])==1;rebuilt=rebuilt.replace(u0[k],uc[k])
assert rebuilt==combined
assert set(um)==set(uq)
assert all(um[k]==uq[k] for k in uq if k not in correction_changes)
assert sha(PACKET/'files'/api)=='93039fe44e42055fc7fdfb5f66e12fb1fde1a92f8c43d3b77e5027c6423a98aa'

reconstruct={}
for patch,kind in [('own-delta.patch','c45'),('candidate.patch','original')]:
 dst=OUT/'reconstruction'/kind;dst.mkdir(parents=True,exist_ok=False)
 for rel,e in m['files'].items():
  source=ROOT/c45['files'][rel]['candidate_path'] if kind=='c45' and rel in c45['files'] else ROOT/rel
  if source.exists():
   target=dst/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
 proc=subprocess.run(['patch','-p1','--fuzz=0','--batch','-i',str(PACKET/patch)],cwd=dst,text=True,capture_output=True)
 capture=proc.stdout+proc.stderr;(OUT/f'reconstruction-{kind}.txt').write_text(capture)
 assert proc.returncode==0 and not any(s in capture for s in ['offset','fuzz','FAILED']),capture
 for rel,digest in sources.items():assert sha(dst/rel)==digest,rel
 assert sha(PACKET/patch)==m['patches'][patch]['sha256']
 reconstruct[patch]={'sha256':sha(PACKET/patch),'exact_outputs':54,'capture_sha256':sha(OUT/f'reconstruction-{kind}.txt')}
result={'manifest':sha(PACKET/'source-manifest.json'),'source_hashes':sources,'compile_python_count':sum(n.endswith('.py') for n in sources),'exact_correction_units':correction_changes,'remaining_api_units_equal_q36':True,'superseded_q_ancestor_copies':changed_shared,'no_undeclared_union_targets':True,'reconstruction':reconstruct,'parent_manifests':m['parents']}
(OUT/'source-verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='source_hashes'},indent=2))
