from pathlib import Path
import hashlib,json,subprocess
HERE=Path(__file__).resolve().parent;PACKET=HERE.parent;ROOT=PACKET.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha((PACKET/'README.md').read_bytes())=='cb9b4c2d8d9c95d690e1b03c74ffd2fe5bac8e1c05b42bbad429dbb1c595ecb1'
assert sha((PACKET/'source-manifest.json').read_bytes())=='d5c2abd4bac7dcc924e252cea5d7a6615f957679dd15007d793f42bb8070afd7'
m=json.loads((PACKET/'source-manifest.json').read_text());results={}
for kind in ('cumulative','delta'):
 directory=HERE/('runtime' if kind=='cumulative' else 'delta-reconstruction');directory.mkdir(exist_ok=False)
 for name,h in m['files'].items():
  source=ROOT/name if kind=='cumulative' else PACKET/'predecessor'/name
  expected=h['original_sha256' if kind=='cumulative' else 'predecessor_sha256']
  assert (sha(source.read_bytes()) if source.exists() else None)==expected,name
  if source.exists():
   target=directory/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(source.read_bytes())
 for patch in (f'dispatch-{kind}.patch',f'contact-{kind}.patch','shared-response.patch'):
  data=(PACKET/patch).read_bytes();assert sha(data)==m['patches'][patch],patch
  r=subprocess.run(['/usr/bin/patch','--batch','-p1','-d',str(directory)],input=data,capture_output=True)
  assert r.returncode==0,r.stdout.decode()+r.stderr.decode()
 results[kind]={}
 for name,h in m['files'].items():
  actual=sha((directory/name).read_bytes());assert actual==h['candidate_sha256'],name;results[kind][name]=actual
runtime=HERE/'runtime'
results['external']={}
for name,h in m['external_unchanged'].items():
 data=(ROOT/h['source']).read_bytes();assert sha(data)==h['sha256'],name
 assert (PACKET/'candidate/web/src/console'/name).read_bytes()==data,name
 (runtime/'web/src/console'/name).write_bytes(data);results['external'][name]=h['sha256']
(runtime/'web/node_modules').symlink_to(ROOT/'web/node_modules',target_is_directory=True)
config='import {defineConfig} from '+json.dumps(str(ROOT/'web/node_modules/vitest/dist/config.js'))+'\nimport react from '+json.dumps(str(ROOT/'web/node_modules/@vitejs/plugin-react/dist/index.js'))+'\nexport default defineConfig({root:'+json.dumps(str(runtime/'web'))+',cacheDir:'+json.dumps(str(runtime/'.cache'))+',plugins:[react()],test:{environment:"jsdom",globals:true,include:["src/console/reviewer-two.test.tsx"],reporters:["verbose"]}})\n'
(runtime/'vitest.config.mjs').write_text(config)
for name,stop,exports in [('Dispatch.test.tsx','afterEach(', 'mount, open, finalCalls, response, deferred, SEAT, lane, review, wire'),('Escalations.test.tsx','afterEach(', 'withAct, posts, esc, SEAT, TASK, N1, COMMITMENT')]:
 text=(runtime/'web/src/console'/name).read_text();text=text[:text.index(stop)]
 (runtime/'web/src/console'/('reviewer-'+name.replace('.test','-fixture'))).write_text(text+'\nexport { '+exports+' }\n')
(HERE/'source-verification.json').write_text(json.dumps(results,indent=2)+'\n')
print('Verified both eight-source patch compositions and six unchanged dependencies; prepared finite runtime.')
