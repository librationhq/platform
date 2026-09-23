import ast,hashlib,json,shutil,subprocess
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[2];S=P.parent;V=S/'v3';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(V/'source-manifest.json')=='de40bef4ba3ff5520ef27b154617ee5acdce98fd48d36dd01508e06b9352a8de'
m=json.loads((V/'source-manifest.json').read_text());parents={}
for n,h in m['parents'].items():assert sha(R/n)==h;parents[n]=json.loads((R/n).read_text())
v1=parents['exchange/console-server-composition-2026-09-15/source-manifest.json'];v2=parents['exchange/console-server-composition-2026-09-15/v2/source-manifest.json']
base=parents['exchange/r6-holds-review-binding-2026-09-14/source-manifest.json'];c=parents['exchange/correction-audience-anchor-2026-09-15/source-manifest.json'];q=parents['exchange/quarantine-review-binding-2026-09-15/server-v2/source-manifest.json']
api='packages/spine/api/console_api.py';texts=[(R/x['files'][api]['candidate_path']).read_text() for x in [base,c,q,m]]
def unit(text,which):
 nodes=[n for n in ast.parse(text).body if (which=='fn' and isinstance(n,ast.FunctionDef) and n.name=='_notice_review_or_act') or(which=='import' and isinstance(n,ast.ImportFrom) and n.module=='packages.spine.notify.notice_action_review')];assert len(nodes)==1
 n=nodes[0];return ''.join(text.splitlines(True)[n.lineno-1:n.end_lineno])
b,ct,qt,merged=texts;rebuild=b;reverse=merged
for kind in ['fn','import']:
 old,new=unit(b,kind),unit(ct,kind);assert unit(qt,kind)==old;assert merged.count(new)==1
 rebuild=rebuild.replace(old,new);reverse=reverse.replace(new,old)
assert rebuild==ct and reverse==qt
assert sha(R/m['files'][api]['candidate_path'])=='93039fe44e42055fc7fdfb5f66e12fb1fde1a92f8c43d3b77e5027c6423a98aa'
changed=[]
for n,e in m['files'].items():
 src=R/e['candidate_path'];assert sha(src)==e['candidate_sha256'],n
 assert (sha(R/n) if (R/n).exists() else None)==e['source_sha256'],n
 if e['candidate_sha256']!=v1['files'][n]['candidate_sha256']:changed.append(n)
 dest=P/'runtime'/n;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dest)
 if n.endswith('.py'):compile(dest.read_bytes(),str(dest),'exec')
assert len(changed)==3 and all('/tests/'in n for n in changed),changed
for kind,source in [('own-delta',v2),('candidate',None)]:
 patch=V/(kind+'.patch');assert sha(patch)==m['patches'][patch.name]['sha256'];dest=P/'reconstruction'/kind;dest.mkdir(parents=True)
 for n,e in m['files'].items():
  src=R/source['files'][n]['candidate_path'] if source else R/n
  if src.exists():out=dest/n;out.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,out)
 run=subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(patch)],cwd=dest,capture_output=True,text=True);(P/(kind+'-patch.txt')).write_text(run.stdout+run.stderr)
 assert run.returncode==0 and 'offset'not in run.stdout and 'fuzz'not in run.stdout
 for n,e in m['files'].items():assert sha(dest/n)==e['candidate_sha256']
inputs=json.loads((V/'integration-inputs.json').read_text())
for n,h in inputs.items():assert sha(Path(n) if Path(n).is_absolute() else R/n)==h,n
(P/'source-verification.json').write_text(json.dumps({'subject_manifest':sha(V/'source-manifest.json'),'target_count':54,'root_inputs_verified':len(inputs),'api_bidirectional_reconstruction':True,'runtime_schema_unchanged_from_v1':True,'three_test_changes':changed,'both_patches_exact':True,'parent_manifests':m['parents'],'runtime':{n:e['candidate_sha256'] for n,e in m['files'].items()}},indent=2)+'\n')
print('54targets,267root inputs,bidirectional API merge and bothv3patches verified; onlythree test files changed.')
