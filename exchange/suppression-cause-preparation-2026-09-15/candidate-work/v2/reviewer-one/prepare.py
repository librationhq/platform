from pathlib import Path
import hashlib,json,subprocess,ast
OWN=Path(__file__).resolve().parent;PACKET=OWN.parent;PRE=PACKET.parent;ROOT=OWN.parents[4]
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();checks={}
def checked(p,expected):
 v=h(p);assert v==expected,(p,v,expected);checks[str(p)]=v;return p.read_bytes()
m=json.loads(checked(PACKET/'source-manifest.json','00e91882db78962e1ad21f17b83dbfd5a58dd2282eeb928e5afba3bdeb03bfcf'))
checked(PACKET/'README.md',m['proof']['README.md'])
checked(PACKET/'candidate.patch',m['patch_sha256']);checked(PACKET/'performance-only.patch',m['performance_delta_sha256'])
for n,d in m['candidate_files'].items():
 assert not Path(n).is_absolute() and '..' not in Path(n).parts
 for targetfolder,source,expected in [('candidate',PACKET/'files'/n,d['sha256']),('reconstruction',PRE/'files'/n,d['v1_sha256']),('cumulative',PACKET/'files'/n,d['sha256'])]:
  p=OWN/targetfolder/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(checked(source,expected))
outputs=[]
def patch(folder,name,reverse=False):
 cmd=['patch','--batch','--fuzz=0','-p1','-d',str(OWN/folder),'-i',str(PACKET/name)]+(['-R'] if reverse else [])
 r=subprocess.run(cmd,text=True,capture_output=True);assert r.returncode==0 and all(x not in r.stdout.lower() for x in ['fuzz','offset']),r.stdout+r.stderr
 outputs.append({'patch':name,'reverse':reverse,'output':r.stdout})
patch('reconstruction','performance-only.patch')
for n,d in m['candidate_files'].items():assert h(OWN/'reconstruction'/n)==d['sha256']
for reverse in [True,False]:
 patch('cumulative','candidate.patch',reverse)
 for n,d in m['candidate_files'].items():
  p=OWN/'cumulative'/n;expected=d['baseline_sha256'] if reverse else d['sha256']
  if expected:assert h(p)==expected,(p,h(p),expected)
  else:assert not p.exists()
# Independently compare executable AST outside the SQL literal.
def normalized(path):
 tree=ast.parse(path.read_text());found=False
 for node in tree.body:
  if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='_DELIVERIES' for t in node.targets):node.value=ast.Constant('independent-comparison-placeholder');found=True
 assert found;return ast.dump(tree)
assert normalized(PRE/'files/packages/spine/console/notice_read.py')==normalized(PACKET/'files/packages/spine/console/notice_read.py')
(OWN/'source-verification.json').write_text(json.dumps({'checks':checks,'reconstructions':outputs,'ast_outside_deliveries_identical':True,'zero_fuzz':True,'zero_offsets':True,'all_other_six_files_unchanged':True},indent=2)+'\n')
print('Seven-source binding and both patch reconstructions pass; AST outside SQL unchanged.')
