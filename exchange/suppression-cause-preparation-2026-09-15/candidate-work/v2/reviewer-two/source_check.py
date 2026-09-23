from pathlib import Path
import ast,hashlib,json,re
OUT=Path(__file__).resolve().parent;PACK=OUT.parent;V1=PACK.parent;ROOT=PACK.parents[3]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(PACK/'source-manifest.json')=='00e91882db78962e1ad21f17b83dbfd5a58dd2282eeb928e5afba3bdeb03bfcf'
m=json.loads((PACK/'source-manifest.json').read_text())
assert sha(PACK/'candidate.patch')==m['patch_sha256']=='8f7bb973e7fcccb8d34ca56c6663819f8efd058fbc434e757662a310bcef497a'
assert sha(PACK/'performance-only.patch')==m['performance_delta_sha256']=='39b472ec4f47fa4fa6ec0b63b694ce0b39da7e6f2c65c6a4792423830e6659c4'
for name,item in m['candidate_files'].items():
 assert sha(PACK/'files'/name)==item['sha256']
 assert sha(V1/'files'/name)==item['v1_sha256']
 if item['baseline_sha256'] is not None:assert sha(PACK/'baseline'/name)==item['baseline_sha256']
for name,digest in m['read_only_originals_reverified'].items():assert sha(Path(name))==digest
assert sha(V1/'source-manifest.json')==m['predecessor']['source_manifest_sha256']
assert sha(V1/'candidate.patch')==m['predecessor']['candidate_patch_sha256']
assert sha(V1/'reviewer-two/pg-results.json')==m['predecessor']['reviewer_two_results_sha256']

def reconstruct(file,narrow):
 lines=file.read_text().splitlines(True);i=0;seen=[]
 while i<len(lines):
  assert lines[i].startswith('--- ');i+=1
  assert lines[i].startswith('+++ b/');name=lines[i][6:].rstrip('\n');i+=1
  source=(V1/'files'/name) if narrow else PACK/'baseline'/name
  old=source.read_text().splitlines(True) if source.exists() else []
  result=[];pos=0
  while i<len(lines) and not lines[i].startswith('--- '):
   head=re.fullmatch(r'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@\n',lines[i]);assert head,lines[i]
   start=max(int(head[1])-1,0);assert start>=pos;result+=old[pos:start];pos=start;i+=1;minus=plus=0
   while i<len(lines) and not lines[i].startswith(('--- ','@@ ')):
    sign=lines[i][0];value=lines[i][1:];assert sign in ' +-'
    if sign in ' -':assert old[pos]==value,(name,pos);pos+=1;minus+=1
    if sign in ' +':result.append(value);plus+=1
    i+=1
   assert minus==int(head[2] or 1) and plus==int(head[4] or 1)
  result+=old[pos:];assert ''.join(result).encode()==(PACK/'files'/name).read_bytes();seen.append(name)
 assert len(seen)==len(set(seen))==(1 if narrow else 7)
 return seen
readers={'baseline':PACK/'baseline/packages/spine/console/notice_read.py','v1':V1/'files/packages/spine/console/notice_read.py','v2':PACK/'files/packages/spine/console/notice_read.py'}
queries={};trees={}
for name,p in readers.items():
 tree=ast.parse(p.read_text())
 for node in tree.body:
  if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='_DELIVERIES' for t in node.targets):
   queries[name]=ast.literal_eval(node.value);node.value=ast.Constant(value='comparison-query-removed')
 trees[name]=ast.dump(tree,include_attributes=False)
assert trees['v1']==trees['v2']
unchanged=[name for name,item in m['candidate_files'].items() if item['sha256']==item['v1_sha256']]
assert len(unchanged)==6
if __name__=='__main__':
 result=dict(cumulative=reconstruct(PACK/'candidate.patch',False),narrow=reconstruct(PACK/'performance-only.patch',True),unchanged_six=unchanged,non_query_ast_equal=True,read_only_originals=17,readers={n:sha(p) for n,p in readers.items()},queries={n:hashlib.sha256(q.encode()).hexdigest() for n,q in queries.items()})
 (OUT/'source-check.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
