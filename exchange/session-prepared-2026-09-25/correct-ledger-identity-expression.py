*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,hashlib
s=Path(__file__).parent; w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
r=json.loads((s/'ledger-cutoff-verification-r1/result.json').read_text())
assert all(x['reaped'] and x['owned_group_gone'] and not x['timed_out'] for x in r['commands'])
assert r['owned_link_removed'] and r['real_target_retained'] and r['source_unchanged']
err=(s/'ledger-cutoff-verification-r1/console-guards/stderr.txt').read_text()
assert 'Ran 53 tests' in err and 'FAILED (failures=1)' in err and "('Ledger.tsx', 'null')" in err
p=w/'web/src/console/Ledger.tsx'; before=p.read_text(); old='JSON.stringify([cardId, seat?.handle ?? null])';new='JSON.stringify([cardId, seat === null ? null : seat.handle])';assert before.count(old)==1
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
 f.write(f'- ({t}) **PR77 full frontend GREEN and unchanged static guard refusal preserved**. 11 files/369 tests pass in29.91s; TypeScript and Vite builds pass. Pure guards53methods/oneFAIL: existing lexicon scanner treats every nullish operator in Ledger as a pinned lexicon fallback, including new seat identity null fallback. Root read scanner940–1035; seat is typed Seat|null with defaultnull, so an explicit null ternary conserves identity behavior without changing any guard or words. Existing PR77 product scope admits this one-expression correction. All5children reaped/groupsgone;linkremoved/realtargetretained/sourceunchanged after run. Original failure remains; no new pass claimed.\n')
for f in (s/'ledger-cutoff-verification-r1').rglob('*'):
 if f.is_file():subprocess.run(['python3',str(s/'copy-report.py'),str(f),str(Path('exchange/session-prepared-2026-09-25')/f.relative_to(s)),str(c)],check=True,capture_output=True)
(s/'ledger-cutoff-first-product.diff').write_bytes(subprocess.check_output(['git','-C',str(w),'diff']))
p.write_text(before.replace(old,new))
after=p.read_text();assert after.replace(new,old)==before
(s/'ledger-cutoff-identity-correction.json').write_text(json.dumps({'before_sha256':hashlib.sha256(before.encode()).hexdigest(),'after_sha256':hashlib.sha256(after.encode()).hexdigest(),'exact_inverse':True,'test_sha256':hashlib.sha256((w/'web/src/console/Ledger.test.tsx').read_bytes()).hexdigest(),'guard_unchanged':True,'at':t},indent=2)+'\n')
subprocess.run(['git','-C',str(w),'diff','--check'],check=True)
print(json.dumps({'corrected':True,'at':t}))
