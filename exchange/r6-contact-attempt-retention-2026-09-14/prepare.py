"""Freeze a finite component overlay; no product or gate mutation."""
from pathlib import Path
import hashlib,json,shutil,sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
name=sys.argv[1]
assert name.replace('-','').isalnum()
out=HERE/'overlays'/name
out.mkdir(parents=True,exist_ok=False)
source=HERE/'candidate/web/src/console'
dest=out/'web/src/console'
dest.mkdir(parents=True)
files=['Escalations.tsx','Escalations.test.tsx','EscalationsRetention.test.tsx',
       'ReviewConfirm.tsx','ReviewConfirm.test.tsx','reason.ts','lexicon.ts',
       'console-shell.css','console-tokens.css']
for file in files:
    origin = (ROOT/'exchange/r6-native-confirmation-2026-09-14/candidate/web/src/console'/file
              if len(sys.argv)>2 and sys.argv[2]=='v6' and file=='Escalations.tsx'
              else source/file)
    shutil.copyfile(origin,dest/file)
(out/'web/node_modules').symlink_to(ROOT/'web/node_modules',target_is_directory=True)
(out/'web/package.json').write_text('{"type":"module","private":true}\n')
(out/'web/tsconfig.json').write_text(json.dumps({'compilerOptions':{
    'target':'ES2022','lib':['ES2022','DOM','DOM.Iterable'],'module':'ESNext',
    'moduleResolution':'bundler','jsx':'react-jsx','strict':True,
    'noUnusedLocals':True,'noUnusedParameters':True,'noEmit':True,'skipLibCheck':True},
    'include':['src']},indent=2)+'\n')
(out/'vitest.config.mjs').write_text(f'''import {{defineConfig}} from {json.dumps(str(ROOT/'web/node_modules/vitest/dist/config.js'))}
import react from {json.dumps(str(ROOT/'web/node_modules/@vitejs/plugin-react/dist/index.js'))}
export default defineConfig({{root:{json.dumps(str(out/'web'))},cacheDir:{json.dumps(str(out/'.cache'))},plugins:[react()],test:{{environment:'jsdom',globals:true,include:['src/console/*.test.tsx'],reporters:['verbose']}}}})
''')
(out/'inputs.json').write_text(json.dumps({f:hashlib.sha256((dest/f).read_bytes()).hexdigest() for f in files},indent=2)+'\n')
print(out/'vitest.config.mjs')
