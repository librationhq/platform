from pathlib import Path
import json,hashlib,sys,shutil
HERE=Path(__file__).resolve().parent;REPO=HERE.parent.parent
name,mode=sys.argv[1:];out=HERE/'overlays'/name;out.mkdir(parents=True)
m=json.loads((HERE/'predecessor-manifest.json').read_text())
for filename,entry in m.items():
 assert hashlib.sha256((REPO/entry['source']).read_bytes()).hexdigest()==entry['sha256']
 source=HERE/('predecessor' if mode=='red' and not filename.endswith('.test.tsx') else 'candidate')/'web/src/console'/filename
 target=out/'web/src/console'/filename;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
for filename in ['actionResponse.ts','actionResponse.test.tsx']:
 source=HERE/'candidate/web/src/console'/filename
 if source.exists():shutil.copyfile(source,out/'web/src/console'/filename)
(out/'web/node_modules').symlink_to(REPO/'web/node_modules',target_is_directory=True)
(out/'web/package.json').write_text('{"type":"module","private":true}')
(out/'web/tsconfig.json').write_text(json.dumps({'compilerOptions':{'target':'ES2022','lib':['ES2022','DOM','DOM.Iterable'],'module':'ESNext','moduleResolution':'bundler','jsx':'react-jsx','strict':True,'noUnusedLocals':True,'noUnusedParameters':True,'noEmit':True,'skipLibCheck':True},'include':['src']}))
(out/'vitest.config.mjs').write_text('import {defineConfig} from '+repr(str(REPO/'web/node_modules/vitest/dist/config.js'))+'\nimport react from '+repr(str(REPO/'web/node_modules/@vitejs/plugin-react/dist/index.js'))+'\nexport default defineConfig({root:'+repr(str(out/'web'))+',cacheDir:'+repr(str(out/'.cache'))+',plugins:[react()],test:{environment:"jsdom",globals:true,include:["src/console/*.test.tsx"],reporters:["verbose"]}})\n')
print(out)
