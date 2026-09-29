*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,subprocess,sys
s=Path(__file__).parent
c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
prefix='exchange/session-prepared-2026-09-25/'
def g(repo,*args):return subprocess.check_output(['git','-C',str(repo),*args],text=True).strip()
def copy(p,dest=None):
 subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+(dest or str(p.relative_to(s))),str(c)],check=True,capture_output=True)
assert g(c,'rev-parse','HEAD')=='c34783c72f8783389cecc1060bfcb932dd320ed4'
assert not g(c,'diff','--cached','--name-only')
assert g(w,'rev-parse','HEAD')=='d60e87e88f2f414c485edeb9d541c4aba7f7c896'
assert not g(w,'status','--porcelain')
for name in ['governed-cut-b-CB-BF1-CURE-4645','governed-cut-b-CB-BF1-ORDINARY-4651']:
 m=s/'doors'/f'{name}.manifest.json';v=json.loads(m.read_text())
 items=[v['report'],*v['artifacts']] if 'report' in v else v['files']
 for x in items:
  p=Path(x['path']);b=p.read_bytes();assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'];copy(p)
 copy(m)
for name in ['handoff-timing-control-model.py','run-handoff-timing-control-model.py','handoff-timing-control-model.stdout','handoff-timing-control-model.stderr','handoff-timing-control-model.run.json']:
 copy(s/name)
t=datetime.now(timezone.utc).isoformat()
p=Path('~/.codex/sessions/2026/09/28/rollout-2026-09-28T03-10-09-01a0e4cf-a8dd-7192-a269-3dc3f201f094.jsonl')
with p.open('rb') as f:
 f.seek(max(0,p.stat().st_size-12000000));lines=f.read().splitlines()
for line in reversed(lines):
 try:r=json.loads(line)
 except (ValueError,UnicodeDecodeError):continue
 q=r.get('payload',{})
 if q.get('type')=='token_count' and q.get('info',{}):
  usage={'timestamp':r['timestamp'],'total_token_usage':q['info']['total_token_usage']};break
else:raise RuntimeError('No usage in bounded tail')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
 f.write('\n| root / 4645 / 4651 · CB-BF1 source cure verified | '+t+' | GPT-6 Astra requested | '+json.dumps(usage,separators=(',',':'))+' | child totals/dollars unavailable | Root reads both whole cure accounts and verifies6/9 files plus3 Git inputs; eight existing synthetic invocations preserved, not repeated | 20 distinct children unchanged;4650 continues corrected source only; cache/reasoning figures are subsets |\n')
copy(s/'cost-ledger-2026-09-26.md','scripts/cost-ledger-2026-09-26.md')
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
 f.write('- '+t+' — **CB-BF1 finite model and both source-cure reviews preserved.** PR90 actual model ran2026-09-29T00:14:01.901493Z to00:14:02.046939Z, exit0/0.14523766600177623s; eight exact-method synthetic invocations, no real SQL/SQLite/project import. Original accepts early-write/read and modeled deferred errors; corrected rejects both early errors and accepts modeled deferred; both reject no refusal. Group85332 reaped/absent per saved receipt. Existing4645 and4651 were actually resumed for source/evidence recheck only and have completed; no new runtime. Whole bypass supplement7679/SHA35379cc4 and ordinary6455/SHA0e269c02 close only CB-BF1 at source level. Root whole-read reports, verified6+9 manifest file entries and3 Git input identities, copied accounts without dropping limits. Original CONDITIONAL and ordinary miss remain preserved. Full B/C, actual SQL and formal admission remain unestablished.\n')
 f.write('- '+t+' — **Current local evidence/source checkpoints measured.** Prior Cc34783c72f8783389cecc1060bfcb932dd320ed4/tree94ce4c091602907b475ce0a8e2011671d67e7cf6 recorded47 files/8557 insertions and clean state. W2d60e87e88f2f414c485edeb9d541c4aba7f7c896/treede5f13f400fbed62555083ce746eb376dd36a478 now clean: latest one-path3/0 correction,54 methods,53 other method ASTs and46397-byte earlier prefix conserved. Existing4650 continues complete corrected B source drafts only in r3; no runtime lease or new child.\n')
with (c/'session/HANDOFF_LOG.md').open('a') as f:
 f.write('\n## '+t+' — Live continuation: source timing condition closed; complete corrected handoff source active\n\n')
 f.write('Product candidate W2 remains clean atd60e87e88f2f414c485edeb9d541c4aba7f7c896/treede5f13f400fbed62555083ce746eb376dd36a478. Sole latest change is three lines requiring the incomplete-recovery witness to reach its transaction-body end before accepting refusal. Ordinary4651 and distinct4645 independently closed CB-BF1 at source level; their complete accounts, original conditional report and eight saved synthetic model observations are preserved. Actual PostgreSQL deferred behavior is unrun. No source/performance/role or completion claim follows from that model.\n\n')
 f.write('Maker4650 remains active on corrected B source drafts in governed-handoff-cut-b-4650-r3 under the saved PR89 brief. Do not integrate the frozen weak v1. Next: read and verify the complete B1-B8 handback and source, obtain independent source review, correct concrete findings, integrate coherent guarded product only, then separately release a finite owned runtime. No corrected0127/producer is installed now. Existing worker/release/paging/fake/races remain exact; R16 at76ba is still last full oracle. B paired tenant/proof/read/export/census and C actual performer/ACK/process/clock/budget/concurrency obligations remain.\n\n')
 f.write('No runtime resource is held;20 distinct children unchanged, two reviewers complete and maker active. All original-verifier/PR63/PR76/token/metadata-register/sealed-vault/founder/real-use/external holds survive. No timer or merge is armed. This records active continuation, not a stop.\n')
copy(Path(__file__))
modified=g(c,'diff','--name-only').splitlines();new=g(c,'ls-files','--others','--exclude-standard').splitlines()
allowed={'exchange/DOCKET-2026-09-26.md','exchange/PRESUMED_RULINGS.md','session/HANDOFF_LOG.md',prefix+'scripts/cost-ledger-2026-09-26.md'}
sys.dont_write_bytecode=True;sys.path.insert(0,str(c));from packages.spine import pii
for name in modified+new:
 assert name in allowed or name.startswith(prefix),name
 b=(c/name).read_bytes()
 if name in modified:
  old=subprocess.check_output(['git','-C',str(c),'show','HEAD:'+name]);assert b.startswith(old),name;b=b[len(old):]
 t1=b.decode();assert not pii.non_fictional_pii(t1),(name,pii.non_fictional_pii(t1));assert '/Users/'+os.environ['USER'] not in t1 and '-Users-'+os.environ['USER'] not in t1,name
subprocess.run(['git','-C',str(c),'add','--',*modified,*new],check=True,capture_output=True)
check=subprocess.run(['git','-C',str(c),'diff','--cached','--check'],capture_output=True,text=True)
(s/'handoff-timing-cure-whitespace.txt').write_text(check.stdout+check.stderr)
if check.returncode:
 print(check.stdout+check.stderr);raise RuntimeError('Preserve bytes and inspect exact evidence diagnostics before committing')
num,short=g(c,'diff','--cached','--numstat'),g(c,'diff','--cached','--shortstat')
msg=s/'handoff-timing-cure-checkpoint.commit'
msg.write_text('records: preserve handoff commit-timing cure and independent source reviews\n\nKeep original conditional finding, exact additive witness correction, finite synthetic control-flow evidence and both whole nonbuilder cure accounts. Actual SQL and full Cut-B remain unverified; corrected product source is still in progress.\n\nWork manifest (Git numstat):\n'+num+'\n\nLanding-Basis: founder '+datetime.now(timezone.utc).date().isoformat()+' · live continuation, local evidence checkpoint\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(c),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg)],check=True,capture_output=True)
assert not g(c,'status','--porcelain')
result={'at':datetime.now(timezone.utc).isoformat(),'head':g(c,'rev-parse','HEAD'),'tree':g(c,'rev-parse','HEAD^{tree}'),'shortstat':short,'clean':True,'product_head':g(w,'rev-parse','HEAD'),'usage':usage}
(s/'handoff-timing-cure-checkpoint-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
