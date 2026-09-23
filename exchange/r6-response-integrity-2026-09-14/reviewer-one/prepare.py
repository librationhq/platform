"""Independent finite, exchange-owned reconstruction and test overlay."""
from pathlib import Path
import hashlib,json,shutil,subprocess
HERE=Path(__file__).resolve().parent
PACKET=HERE.parent
ROOT=PACKET.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(PACKET/'README.md')=='cb9b4c2d8d9c95d690e1b03c74ffd2fe5bac8e1c05b42bbad429dbb1c595ecb1'
assert sha(PACKET/'source-manifest.json')=='d5c2abd4bac7dcc924e252cea5d7a6615f957679dd15007d793f42bb8070afd7'
m=json.loads((PACKET/'source-manifest.json').read_text())
for p,h in m['patches'].items():assert sha(PACKET/p)==h,p
for name,e in m['files'].items():
    p=ROOT/name
    assert (sha(p) if p.exists() else None)==e['original_sha256'],name
    assert sha(PACKET/'candidate'/name)==e['candidate_sha256'],name
    p=PACKET/'predecessor'/name
    assert (sha(p) if p.exists() else None)==e['predecessor_sha256'],name
for name,e in m['external_unchanged'].items():
    assert sha(ROOT/e['source'])==e['sha256'],name
    assert sha(PACKET/'candidate/web/src/console'/name)==e['sha256'],name

logs=[]
for mode,base in [('cumulative',ROOT),('delta',PACKET/'predecessor')]:
    out=HERE/'reconstruction'/mode;out.mkdir(parents=True)
    for name in m['files']:
        p=base/name
        if p.exists():dest=out/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
    for stem in ('dispatch-'+mode,'contact-'+mode,'shared-response'):
        result=subprocess.run(['/usr/bin/patch','-p1','--batch','--fuzz=0','-d',str(out)],input=(PACKET/(stem+'.patch')).read_text(),text=True,capture_output=True)
        logs.append(result.stdout+result.stderr)
        assert result.returncode==0,(stem,result.stdout,result.stderr)
    assert all(sha(out/name)==e['candidate_sha256'] for name,e in m['files'].items())
(HERE/'reconstruction.txt').write_text(''.join(logs)+'Both exact reconstructions verified; no product changes.\n')
out=HERE/'overlay';out.mkdir()
for name in m['files']:
    dest=out/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(PACKET/'candidate'/name,dest)
for name,e in m['external_unchanged'].items():shutil.copyfile(ROOT/e['source'],out/'web/src/console'/name)
shutil.copyfile(HERE/'probes.test.tsx',out/'web/src/console/reviewer-one.test.tsx')
(out/'web/node_modules').symlink_to(ROOT/'web/node_modules',target_is_directory=True)
(out/'web/package.json').write_text('{"type":"module","private":true}')
(out/'web/tsconfig.json').write_text(json.dumps({'compilerOptions':{'target':'ES2022','lib':['ES2022','DOM','DOM.Iterable'],'module':'ESNext','moduleResolution':'bundler','jsx':'react-jsx','strict':True,'noUnusedLocals':True,'noUnusedParameters':True,'noEmit':True,'skipLibCheck':True},'include':['src']}))
(out/'vitest.config.mjs').write_text('import {defineConfig} from '+repr(str(ROOT/'web/node_modules/vitest/dist/config.js'))+'\nimport react from '+repr(str(ROOT/'web/node_modules/@vitejs/plugin-react/dist/index.js'))+'\nexport default defineConfig({root:'+repr(str(out/'web'))+',cacheDir:'+repr(str(out/'.cache'))+',plugins:[react()],test:{environment:"jsdom",globals:true,include:["src/console/*.test.tsx"],reporters:["verbose"]}})\n')
print('Verified eight files and six unchanged dependencies; both exact reconstructions and owned overlay ready.')
