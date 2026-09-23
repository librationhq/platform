from pathlib import Path
import json,hashlib,shutil,subprocess
ROOT=Path.cwd();P=ROOT/'exchange/quarantine-row-composition-2026-09-15';O=P/'reviewer-two';S=ROOT/'exchange/quarantine-review-binding-2026-09-15/server-candidate'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P/'source-manifest.json')=='8c9503f4ad8c7fcc50fa57091b530d3e18ad3403159c2a1682323c83a4da1f02'
assert sha(S/'source-manifest.json')=='b9f91e501fe8857ebaff52de5eaf50f85c402805181e6b28edfbb6e349f39dfd'
m=json.loads((P/'source-manifest.json').read_text());sm=json.loads((S/'source-manifest.json').read_text());proof={}
for rel,e in m['submitted_files'].items():
 p=P/'candidate'/rel;assert sha(p)==e['candidate_sha256'];assert sha(ROOT/e['source_path'])==e['source_sha256']
 proof[rel]=sha(p)
 if rel.startswith('web/'):
  dest=O/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
for path,h in m['input_manifests'].items():assert sha(ROOT/path)==h
for rel,e in sm['files'].items():assert sha(ROOT/e['candidate_path'])==e['candidate_sha256']
def reconstruct(name,packet,patch,entries):
 target=O/name;target.mkdir()
 for rel,(src,original,want) in entries.items():
  if original:
   assert sha(src)==original,(rel,src)
   dest=target/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dest)
 r=subprocess.run(['patch','-p1','--batch','--fuzz=0','-i',str(packet/patch)],cwd=target,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 (O/(name+'.txt')).write_text(r.stdout);assert r.returncode==0 and 'offset' not in r.stdout and 'fuzz' not in r.stdout,r.stdout
 for rel,(_,_,want)in entries.items():assert sha(target/rel)==want,rel
reconstruct('client-cumulative',P,'candidate.patch',{r:(ROOT/r,e['actual_original_sha256'],e['candidate_sha256'])for r,e in m['submitted_files'].items()})
reconstruct('server-cumulative',S,'candidate.patch',{r:(ROOT/r,e['source_sha256'],e['candidate_sha256'])for r,e in sm['files'].items()})
reconstruct('server-own',S,'own-delta.patch',{r:(ROOT/e['delta_base_path'] if e['delta_base_path'] else None,e['delta_base_sha256'],e['candidate_sha256'])for r,e in sm['files'].items()if r in sm['delta_files']})
shutil.copyfile(P/'candidate/web/tsconfig.json',O/'web/tsconfig.json');(O/'web/node_modules').symlink_to(ROOT/'web/node_modules',target_is_directory=True)
(O/'web/vitest.config.mjs').write_text("import {defineConfig} from 'vitest/config'\nexport default defineConfig({cacheDir:'.cache-reviewer-two',test:{environment:'jsdom',globals:true,include:['src/console/ReviewerTwo.test.tsx','src/console/consoleRows.test.ts','src/console/quarantineReview.test.ts']}})\n")
(O/'source-bindings.json').write_text(json.dumps({'client':proof,'server':sm['files'],'patches':{'client':sha(P/'candidate.patch'),'server':sha(S/'candidate.patch'),'server_own':sha(S/'own-delta.patch')}},indent=2)+'\n')
print('Verified69 client-composition sources,35 server sources, exact parent sources, and three reconstructions.')
