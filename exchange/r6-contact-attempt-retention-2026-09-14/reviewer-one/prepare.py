"""Independent finite reviewer overlay; writes only reviewer-one."""
from pathlib import Path
import hashlib,json,shutil
HERE=Path(__file__).resolve().parent
PACKET=HERE.parent
ROOT=PACKET.parents[1]
expected={
'candidate.patch':'2ada0a92c3507cbff49daa31ac119f290f280d3c88d115bdf8e648ce6e129077',
'retention-only.patch':'7906d86a0d3617604c327466be3f545ce9de639393fc3cd3eddb15c88a4ba6df',
'source-manifest.json':'7e05650f7794e7da77baa99dad5d836345d3056ada659879b827174e900f3094'}
for name,digest in expected.items():
    assert hashlib.sha256((PACKET/name).read_bytes()).hexdigest()==digest,name
manifest=json.loads((PACKET/'source-manifest.json').read_text())
for group in ('candidate','support'):
    for name,digest in manifest[group].items():
        assert hashlib.sha256((PACKET/'candidate'/name).read_bytes()).hexdigest()==digest,name
out=HERE/'overlay'
dest=out/'web/src/console'
dest.mkdir(parents=True,exist_ok=True)
files=['Escalations.tsx','Escalations.test.tsx','EscalationsRetention.test.tsx',
       'ReviewConfirm.tsx','ReviewConfirm.test.tsx','reason.ts','lexicon.ts',
       'console-shell.css','console-tokens.css']
for name in files:
    shutil.copyfile(PACKET/'candidate/web/src/console'/name,dest/name)
if not (out/'web/node_modules').exists():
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
(HERE/'input-hashes.json').write_text(json.dumps({name:hashlib.sha256((dest/name).read_bytes()).hexdigest() for name in files},indent=2)+'\n')
print('Independent overlay prepared; all pinned inputs verified.')
