*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,hashlib,sys,os
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix='exchange/session-prepared-2026-09-25/'
sys.dont_write_bytecode=True;sys.path.insert(0,str(c));from packages.spine import pii
base='af7e617771d187c8c2ce1bf5299ca514d2c7d5d2'
def g(*a):return subprocess.check_output(['git','-C',str(c),*a],text=True).strip()
assert g('rev-parse','HEAD')==base and not g('diff','--cached','--name-only')
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
files=[Path(__file__),s/'recut-governed-fake-message-r3.py',s/'governed-fake-recut-r3-result.json',*[s/x for x in ['governed-fake-r3-all-five.stdout.txt','governed-fake-r3-all-five.stderr.txt','governed-fake-r3-all-five.result.json']]]
for dirname in ['governed-fake-pure-r2','governed-fake-source-guards-r2']:
 files.extend(p for p in (s/dirname).rglob('*') if p.is_file())
for p in files:
 subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+str(p.relative_to(s)),str(c)],check=True,capture_output=True)
roll=Path('~/.codex/sessions/2026/09/28/rollout-2026-09-28T03-10-09-01a0e4cf-a8dd-7192-a269-3dc3f201f094.jsonl')
with roll.open('rb') as f:f.seek(max(0,roll.stat().st_size-12000000));tail=f.read()
usage=None
for line in reversed(tail.splitlines()):
 try:
  row=json.loads(line);info=row.get('payload',{}).get('info') or {}
  if info.get('total_token_usage'):usage={'timestamp':row.get('timestamp'),'total_token_usage':info['total_token_usage']};break
 except (ValueError,TypeError):pass
assert usage
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
 f.write('\n| root / 4645 / 4650 / 4651 · governed handoff receipts | '+t+' | GPT-6 Astra requested | '+json.dumps(usage,separators=(',',':'))+' | child aggregate and dollars unavailable | Root retains source integration, record preservation and two message corrections; existing 4650 drafts Cut B, 4651 rechecks ordinary correction, 4645 tests distinct bypass cases | 20 distinct children unchanged; pure SQLite only, no PostgreSQL lease |\n')
subprocess.run(['python3',str(s/'copy-report.py'),str(s/'cost-ledger-2026-09-26.md'),prefix+'scripts/cost-ledger-2026-09-26.md',str(c)],check=True,capture_output=True)
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
 f.write('- ('+t+') **Receipt candidate declarations corrected and reviews resumed.** W2 now 7acd5fd66d79cf45c97e04146c090835837ce603, tree 9fdfd14017a831d1f82a5249b976d6b3b2f027e5 on codex/governed-handoff-root-r3. All five intermediate trees equal r2; both earlier branches and failed checks remain. Actual r2 pure controls: 10 PASS in 0.143s; source guards: 34 PASS in 45.252s, process groups reaped. New exact-head all-five PASS; no source runtime repeated for message-only recut. Existing reviewer 4651 is checking the concrete two-site constructor and metadata corrections; distinct reviewer 4645 is challenging standalone fake recovery and refusal. Both are scratch-only with finite pure/no-PG scope. Maker 4650 is still preparing unrun Cut-B drafts and has explicitly named unresolved future performer table guards. No whole-unit implementation, admission or external landing is claimed.\n')
with (c/'session/HANDOFF_LOG.md').open('a') as f:
 f.write('\n\n## '+t+' · Codex · governed handoff receipt checkpoint, build continuing\n\nThe full platform goal is active by the live continuation instruction. R16 at 76ba356a remains the latest full-oracle GREEN baseline; W4 is clean and no PostgreSQL runtime is active. W2 candidate 7acd5fd66d79cf45c97e04146c090835837ce603 has a standalone fictional SQLite receipt component and its ten controls, plus the original missing-producer witness. The witness observed HTTP405 against unchanged expected201; the route explanation is recorded and no product workaround was made. Two transparent SQLite observer constructor edits preserve all assertions. Actual ten controls and 34 source guards pass; five landing checks now pass after two preserved metadata correction attempts. The current tree equals r2 exactly. These are bounded candidate results, not full handoff completion.\n\nExisting agents: 4650 drafts Cut-B producer/schema/proof/instrument witnesses in scratch only; 4651 reviews the exact receipt corrections; 4645 supplies an independent bypass review. No agent edits a checkout. Next: read and preserve complete handbacks, fix measured blockers, integrate source-first witnesses and only then reviewed Cut-B product. Cut B must leave worker/release/paging unchanged and establish a truly sealed approval before its separately observed zero-attempt failure. PR83 expands the ceiling to 16 paths; PR85 requires exact sealed approval proof and adds proof_status only to artifact GET. No weak staging-only authority or fabricated RED counts.\n\nThe original external sequencing question is still unanswered. PR63/PR76 rejected source actions, held proof/status metadata, token maintenance, sealed/vault/founder/real-use restrictions remain. Do not infer permission from time or general continuation. No timer or automated merge is armed. Preserve earlier failed evidence and all old branches. This record is active continuity, not a new STOP.\n')
modified=g('diff','--name-only').splitlines();new=g('ls-files','--others','--exclude-standard').splitlines()
allowed={'exchange/DOCKET-2026-09-26.md','exchange/PRESUMED_RULINGS.md','session/HANDOFF_LOG.md',prefix+'scripts/cost-ledger-2026-09-26.md'}
assert set(modified)<=allowed
for name in modified+new:
 assert name in allowed or name.startswith(prefix),name
 raw=(c/name).read_bytes();added=raw
 if name in modified:
  old=subprocess.check_output(['git','-C',str(c),'show','HEAD:'+name]);assert raw.startswith(old),name;added=raw[len(old):]
 text=added.decode();assert not pii.non_fictional_pii(text),(name,pii.non_fictional_pii(text))
 assert '/Users/'+os.environ['USER'] not in text and '-Users-'+os.environ['USER'] not in text,name
subprocess.run(['git','-C',str(c),'add','--',*modified,*new],check=True,capture_output=True)
r=subprocess.run(['git','-C',str(c),'diff','--cached','--check'],capture_output=True,text=True)
(s/'governed-receipt-checkpoint-whitespace.txt').write_text(r.stdout+r.stderr)
paths=sorted({l.split(':')[0] for l in r.stdout.splitlines() if l.startswith(('exchange/','session/'))})
audit={'at':t,'base':base,'privacy_prefix_scope_pass':True,'modified':modified,'new':new,'paths':len(modified+new),'shortstat':g('diff','--cached','--shortstat'),'diff_check_exit':r.returncode,'whitespace_paths':[{'path':p,'sha256':hashlib.sha256((c/p).read_bytes()).hexdigest(),'bytes':(c/p).stat().st_size} for p in paths],'usage':usage}
(s/'governed-receipt-checkpoint-audit.json').write_text(json.dumps(audit,indent=2)+'\n')
print(json.dumps({k:v for k,v in audit.items() if k not in ['new','modified']},indent=2))
