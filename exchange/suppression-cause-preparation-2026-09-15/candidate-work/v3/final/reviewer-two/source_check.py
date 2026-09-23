from pathlib import Path
import ast,hashlib,json,re
OUT=Path(__file__).resolve().parent;PACK=OUT.parent;V1=PACK.parents[1];V2=V1/'v2';ROOT=PACK.parents[4]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(PACK/'source-manifest.json')=='0e7fa4a81814030506a22e9bea6d878ae505a24c7336d006f024abf94c8e03f0'
m=json.loads((PACK/'source-manifest.json').read_text())
assert sha(PACK/'candidate.patch')==m['candidate_patch_sha256']=='02f550516a46e9d01b9ce463e3985854c57d9a7d4c841d23b2c1c3b169155682'
assert sha(PACK/'needed-grains-only.patch')==m['needed_grains_delta_sha256']=='b6728ca00053bdfb9ede7b0149935854689dadfa6e2a5736d5466a3f5be2a734'
for name,item in m['candidate_files'].items():
 assert sha(PACK/'files'/name)==item['sha256']
 assert sha(V1/'files'/name)==item['v1_sha256']
 assert sha(V2/'files'/name)==item['v2_sha256']
 if item['baseline_sha256'] is not None:assert sha(PACK/'baseline'/name)==item['baseline_sha256']
for name,digest in m['read_only_originals_reverified'].items():assert sha(Path(name))==digest
assert sha(V2/'source-manifest.json')==m['predecessors']['v2_manifest']
assert sha(V1/'candidate.patch')==m['predecessors']['v1_patch']
assert sha(V2/'candidate.patch')==m['predecessors']['v2_patch']
assert sha(V2/'reviewer-two/independent-review.md')==m['predecessors']['v2_reviews']['reviewer-two']
assert sha(PACK.parent/'ATTEMPT-NOTE.md')==m['predecessors']['first_v3_attempt_note_sha256']
for name,digest in m['predecessors']['first_v3_failed_attempt'].items():assert sha(PACK.parent/name)==digest

def reconstruct(file,narrow):
 lines=file.read_text().splitlines(True);i=0;seen=[]
 while i<len(lines):
  assert lines[i].startswith('--- ');i+=1
  assert lines[i].startswith('+++ b/');name=lines[i][6:].rstrip('\n');i+=1
  source=(V2/'files'/name) if narrow else PACK/'baseline'/name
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
readers={'baseline':PACK/'baseline/packages/spine/console/notice_read.py','v1':V1/'files/packages/spine/console/notice_read.py','v2':V2/'files/packages/spine/console/notice_read.py','v3':PACK/'files/packages/spine/console/notice_read.py'}
queries={};trees={}
for name,p in readers.items():
 tree=ast.parse(p.read_text())
 for node in tree.body:
  if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='_DELIVERIES' for t in node.targets):
   queries[name]=ast.literal_eval(node.value);node.value=ast.Constant(value='comparison-query-removed')
 trees[name]=ast.dump(tree,include_attributes=False)
assert trees['v1']==trees['v2']==trees['v3']
unchanged=[name for name,item in m['candidate_files'].items() if item['sha256']==item['v1_sha256']]
assert len(unchanged)==6
if __name__=='__main__':
 result=dict(cumulative=reconstruct(PACK/'candidate.patch',False),narrow=reconstruct(PACK/'needed-grains-only.patch',True),unchanged_six=unchanged,non_query_ast_equal=True,read_only_originals=17,readers={n:sha(p) for n,p in readers.items()},queries={n:hashlib.sha256(q.encode()).hexdigest() for n,q in queries.items()})
 (OUT/'source-check.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
