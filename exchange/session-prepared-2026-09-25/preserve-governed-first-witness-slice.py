*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import ast,hashlib,json,subprocess
s=Path(__file__).parent
c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
d=s/'makers/governed-handoff-cut-b-witnesses-4650-r2/producer-walking-FROZEN'
manifest=d/'files-manifest.json'
rows=json.loads(manifest.read_text())
for r in rows:
    b=Path(r['path']).read_bytes();assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256']
inputs=json.loads((d/'inputs.json').read_text())
for r in inputs:
    if 'git' in r:b=subprocess.check_output(['git','-C',str(w),'show',r['git']+':'+r['path']])
    else:b=Path(r['path']).read_bytes()
    if 'segment_offset' in r:
        b=b[r['segment_offset']:r['segment_offset']+r['segment_bytes']]
        assert len(b)==r['segment_bytes'] and hashlib.sha256(b).hexdigest()==r['segment_sha256']
    else:assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256']
base=subprocess.check_output(['git','-C',str(w),'show','de98eb615064cf4889e316d202c273685d45f16a:packages/spine/tests/test_governed_handoff.py'])
candidate=(d/'test_governed_handoff.candidate.py.txt').read_bytes()
assert candidate==base+(d/'append.py.txt').read_bytes()
tree=ast.parse(candidate)
methods=[f'{n.name}.{f.name}' for n in tree.body if isinstance(n,ast.ClassDef) for f in n.body if isinstance(f,ast.FunctionDef) and f.name.startswith('test_')]
assert len(methods)==22
for f in [manifest,*[Path(r['path']) for r in rows],Path(__file__),s/'governed-transition-checkpoint-result.json']:
    subprocess.run(['python3',str(s/'copy-report.py'),str(f),'exchange/session-prepared-2026-09-25/'+str(f.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(timezone.utc).isoformat()
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
    f.write('- '+t+' — **First producer/walking witness slice preserved, not integrated.** Whole4201-byte partial handoff3b332bd3 read; five artifacts and23 inputs verified, including exact PR87 segment. AST22 test methods includes one preserved Cut-A method and21 new methods; candidate44796bytes retains exact5256-byte current prefix. Source-only: zero runtime/import/resource results. Root inspected producer/walking source and flagged shared-driver acquisition injection, repeated SQLite ownership spelling, nondeterministic uppercase-negative and actor-case naming/fixtures. Maker independently corrected acquisition before this freeze; the other three require a separate preserved correction. No schema/product/worker change or RED claim.\n')
    f.write('- '+t+' — **Reviewed-design local checkpoint actually committed.** C367b860d2c92d665bcd52f584552b93b3e74a8fc/treeb0ebd604db7f9f670f27b35744b29575e8e548b0; Git28 files/1290 insertions, clean at checkpoint. Current source-preparation and slice records follow it. Product de98 remains unchanged; no external act or admission.\n')
print(json.dumps({'at':t,'files':len(rows),'inputs':len(inputs),'methods_including_old':len(methods),'prefix_bytes':len(base)}))
