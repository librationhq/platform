"""Independent finite byte/AST/coupling reconstruction; no live mutations."""
import ast,difflib,hashlib,json,os,re,subprocess,tempfile
from pathlib import Path
H=Path(__file__).resolve().parent;R=H.parents[2]
sha=lambda b:hashlib.sha256(b).hexdigest()
files=('3_Engineering.md','evals/check_pins.py')
before={p:(R/p).read_bytes() for p in files};after={p:(H/'files'/p).read_bytes() for p in files}
p=(H/'candidate.patch').read_bytes();checks={}
rebuilt=''.join(''.join(difflib.unified_diff(before[n].decode().splitlines(True),after[n].decode().splitlines(True),fromfile='a/'+n,tofile='b/'+n)) for n in files)
checks['exact_two_file_diff']=rebuilt.encode()==p
checks['exact_target_set']=re.findall(r'^\+\+\+ b/(.+)$',p.decode(),re.M)==list(files)
checks['line_count_32_added_3_removed']=(sum(x.startswith('+') and not x.startswith('+++') for x in p.decode().splitlines()),sum(x.startswith('-') and not x.startswith('---') for x in p.decode().splitlines()))==(32,3)
def blocks(text):
 result={}
 for m in re.finditer(r'^<!-- EXECUTABLE: (\S+) BEGIN -->\n(.*?)^<!-- EXECUTABLE: (\S+) END -->$',text,re.M|re.S):
  assert m[1]==m[3] and m[1] not in result
  result[m[1]]=''.join(x+'\n' for x in m[2].splitlines() if not x.startswith('```'))
 assert len(result)==5
 return result
oldcanon=before[files[0]].decode();newcanon=after[files[0]].decode();old=blocks(oldcanon);new=blocks(newcanon);workflow='.github/workflows/ai-code-gates.yml'
checks['one_changed_block']=set(old)==set(new) and {n for n in old if old[n]!=new[n]}=={workflow}
checks['baseline_materialized_blocks_match']=all((R/n).read_bytes()==b.encode() for n,b in old.items())
card=lambda t:t.split('<!-- CARD:BEGIN -->')[1].split('<!-- CARD:END -->')[0]
checks['card_identical']=card(oldcanon)==card(newcanon)
checks['card_pinned']=sha(card(newcanon).encode())=='e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a'
oldrow=next(x for x in oldcanon.splitlines() if x.startswith('- **§22 executable manifest —'))
newrows=[x for x in newcanon.splitlines() if x.startswith('- **§22 executable manifest —')];assert len(newrows)==1
checks['complete_original_row_preserved']=newcanon.count('> '+oldrow+'\n')==1
header=next(x for x in newcanon.splitlines() if x.startswith('**D10 coupling proposal —'))
start=newcanon.index(header);end=newcanon.index(newrows[0])+len(newrows[0])
restored=newcanon[:start]+oldrow+newcanon[end:]
assert restored.count(new[workflow])==1
restored=restored.replace(new[workflow],old[workflow],1)
checks['no_other_constitution_edits']=restored==oldcanon
names={'CANON_SECTION22_MANIFEST','CANON_SECTION22_SHA256'}
def without_seals(body):
 tree=ast.parse(body)
 for n in tree.body:
  if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id in names for t in n.targets):n.value=ast.Constant(None)
 return ast.dump(tree,include_attributes=False)
checks['only_two_executable_checker_constants']=without_seals(before[files[1]])==without_seals(after[files[1]])
def values(body):
 return {n.targets[0].id:ast.literal_eval(n.value) for n in ast.parse(body).body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in names|{'CONTRACT_SHA256'}}
vals=values(after[files[1]]);manifest=''.join(f'{sha(new[n].encode())}  {n}\n' for n in sorted(new));seal=sha(manifest.encode())
checks['manifest_and_seal_match_extracted_blocks']=manifest==vals['CANON_SECTION22_MANIFEST'] and seal==vals['CANON_SECTION22_SHA256']
checks['standalone_contract_pin_preserved']=vals['CONTRACT_SHA256']==values(before[files[1]])['CONTRACT_SHA256']
checks['registry_machine_seal_matches']=re.findall(r'canonical-manifest sha256 \*\*`([0-9a-f]{64})`\*\*',newrows[0])==[seal]
checks['five_registry_machine_pairs_match']=dict(re.findall(r'`([0-9a-f]{8})…  ([^`]+)`',newrows[0]))=={sha(b.encode())[:8]:n for n,b in new.items()}
D=H.parent/'evidence-candidate/candidate.patch';assert sha(D.read_bytes())=='3aa43154130e874fc1f0d066bd09f09fe79dc847337c0974de593d19bd4de8cb'
with tempfile.TemporaryDirectory(prefix='review-two-workflow-',dir=H) as temp:
 root=Path(temp);f=root/workflow;f.parent.mkdir(parents=True);f.write_bytes((R/workflow).read_bytes());env={**os.environ,'GIT_CEILING_DIRECTORIES':str(H)}
 discovery=subprocess.run(['git','rev-parse','--show-toplevel'],cwd=root,env=env,capture_output=True);assert discovery.returncode!=0
 result=subprocess.run(['git','apply','--include='+workflow,str(D)],cwd=root,env=env,capture_output=True);assert result.returncode==0,result.stderr
 checks['d10_workflow_patch_matches_embedded_bytes']=f.read_bytes()==new[workflow].encode()
 checks['d10_supplied_workflow_matches_reconstruction']=f.read_bytes()==(H.parent/'evidence-candidate/files'/workflow).read_bytes()
verification=json.loads((H/'verification.json').read_text());checks['maker_verification_hashes_match']=all(sha((H/v['capture']).read_bytes())==v['capture_sha256'] for v in verification.values() if isinstance(v,dict) and 'capture' in v)
checks['actual_inputs_unchanged']=all((R/n).read_bytes()==b for n,b in before.items())
assert all(checks.values()),checks
output={'checks':checks,'inputs':{n:sha(b) for n,b in before.items()},'outputs':{n:sha(b) for n,b in after.items()},'patch_sha256':sha(p),'manifest':manifest,'seal':seal,'old_row_sha256':sha(oldrow.encode()),'unchanged_card_sha256':sha(card(newcanon).encode())}
(H/'review-two-source-check.json').write_text(json.dumps(output,indent=2)+'\n');print(json.dumps(output,indent=2))
