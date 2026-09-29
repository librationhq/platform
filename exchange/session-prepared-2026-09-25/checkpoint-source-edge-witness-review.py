*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,re,subprocess,sys
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');prefix='exchange/session-prepared-2026-09-25/'
def g(repo,*args):return subprocess.check_output(['git','-C',str(repo),*args],text=True).strip()
def copy(p,dest=None):subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+(dest or str(p.relative_to(s))),str(c)],check=True,capture_output=True)
assert g(c,'rev-parse','HEAD')=='f33999589b2302314967d915f7d12c6a57b7c0ce' and not g(c,'diff','--cached','--name-only')
assert g(w,'rev-parse','HEAD')=='14b3fe70a8834d972f98f9b32bd65a2f547e73bd' and not g(w,'status','--porcelain')
m=s/'doors/governed-cut-b-source-edge-witness-ORDINARY-4651.manifest.json';v=json.loads(m.read_text())
for x in [v['report'],*v['inputs']]:
 b=Path(x['path']).read_bytes();assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256']
p=v['pr91'];b=Path(p['path']).read_bytes()[p['segment_start_byte']:p['segment_end_byte']];assert len(b)==p['bytes'] and hashlib.sha256(b).hexdigest()==p['sha256']
for x in v['git_sources']:
 b=subprocess.check_output(['git','-C',x['repo'],'show',x['commit']+':'+x['path']]);assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256']
for p in [m,Path(v['report']['path']),Path(__file__)]:copy(p)
t=datetime.now(timezone.utc).isoformat()
p=Path('~/.codex/sessions/2026/09/28/rollout-2026-09-28T03-10-09-01a0e4cf-a8dd-7192-a269-3dc3f201f094.jsonl')
with p.open('rb') as f:f.seek(max(0,p.stat().st_size-12000000));lines=f.read().splitlines()
for line in reversed(lines):
 try:r=json.loads(line)
 except (ValueError,UnicodeDecodeError):continue
 q=r.get('payload',{})
 if q.get('type')=='token_count' and q.get('info',{}):usage={'timestamp':r['timestamp'],'total_token_usage':q['info']['total_token_usage']};break
else:raise RuntimeError('No usage in bounded tail')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:f.write('\n| root / 4651 / 4650 · PR91 source-witness signature preserved | '+t+' | GPT-6 Astra requested/inherited | '+json.dumps(usage,separators=(',',':'))+' | child totals/dollars unavailable | Whole9815-byte ordinary review read, report+4files+2Git blobs and PR91 segment verified; source candidate14b3fe70 clean, maker finishing corrected B | 20 distinct children unchanged; no runtime; cached/reasoning figures are subsets |\n')
copy(s/'cost-ledger-2026-09-26.md','scripts/cost-ledger-2026-09-26.md')
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:f.write('- '+t+' — **PR91 bounded ordinary source signature preserved.** Whole9815-byte d3e99ea9 report read; report/four input files/two immutable Git blobs and whole2334-byte PR91 segment verified. Nonbuilder4651 finds bounded SOURCE-WITNESS SAFE for four additions, explicitly no distinct bypass/product/runtime/admission signature. Full B still NOT READY; actual SQL unrun; combined wrong-card/duplicate and model provenance hedges retained. Source-role/census/export/C obligations unchanged. No new resources.\n')
with (c/'session/HANDOFF_LOG.md').open('a') as f:f.write('\n## '+t+' — Active continuation: PR91 ordinary source review complete\n\nW2 remains clean at14b3fe70a8834d972f98f9b32bd65a2f547e73bd/treefdf1c0b8044073564cb912e7efe6190e019cedde,58 test methods, four PR91 additions unrun. Whole9815-byte ordinary source reviewd3e99ea9 is preserved, with all limitations; no distinct bypass or actual SQL result is claimed. Existing4650 is finishing coherent corrected B source r3, including adopted unknown-result union/private actual_result_kind. Existing4645 and4651 are available for completed-package reviews. Next: freeze and inspect full maker handback/manifest, complete outstanding paired source witnesses, obtain independent product review, integrate coherent guarded source, then separately release finite owned database runtime. No runtime resource is held, no remote act/timer armed. Every prior specific hold and remaining B/C obligation survives. This is active work, not a stop.\n')
modified=g(c,'diff','--name-only').splitlines();new=g(c,'ls-files','--others','--exclude-standard').splitlines()
allowed={'exchange/DOCKET-2026-09-26.md','exchange/PRESUMED_RULINGS.md','session/HANDOFF_LOG.md',prefix+'scripts/cost-ledger-2026-09-26.md'}
sys.dont_write_bytecode=True;sys.path.insert(0,str(c));from packages.spine import pii
for name in modified+new:
 assert name in allowed or name.startswith(prefix),name
 b=(c/name).read_bytes()
 if name in modified:
  old=subprocess.check_output(['git','-C',str(c),'show','HEAD:'+name]);assert b.startswith(old),name;b=b[len(old):]
 text=b.decode();assert not pii.non_fictional_pii(text),(name,pii.non_fictional_pii(text));assert '/Users/'+os.environ['USER'] not in text and '-Users-'+os.environ['USER'] not in text,name
subprocess.run(['git','-C',str(c),'add','--',*modified,*new],check=True,capture_output=True)
r=subprocess.run(['git','-C',str(c),'diff','--cached','--check'],capture_output=True,text=True)
exceptions=[]
if r.returncode:
 assert r.returncode==2 and not r.stderr
 lines=r.stdout.splitlines();assert len(lines)%2==0
 for i in range(0,len(lines),2):
  hit=re.fullmatch(r'(.+):(\d+): trailing whitespace\.',lines[i]);assert hit,lines[i]
  path,n=hit.group(1),int(hit.group(2));assert path.startswith(prefix) and path.endswith(('.patch','.diff'))
  assert (c/path).read_text().splitlines()[n-1]==' ' and lines[i+1]=='+ '
  exceptions.append({'path':path,'line':n,'kind':'original unified-diff context marker'})
 receipt=s/'source-edge-evidence-whitespace.json';receipt.write_text(json.dumps({'exit':r.returncode,'exact_stdout':r.stdout,'exceptions':exceptions},indent=2)+'\n');copy(receipt)
 with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:f.write('- '+datetime.now(timezone.utc).isoformat()+' — **Original source-patch context markers conserved.** Diff-check reports exactly'+str(len(exceptions))+' single-space unified-diff context markers in saved evidence patches, each byte verified; lossless JSON diagnostic preserved. Every other staged path passes. No product source/checker is changed to normalize evidence.\n')
 subprocess.run(['git','-C',str(c),'add','--','exchange/DOCKET-2026-09-26.md',prefix+receipt.name],check=True,capture_output=True)
 others=[p for p in g(c,'diff','--cached','--name-only').splitlines() if p not in {x['path'] for x in exceptions}]
 subprocess.run(['git','-C',str(c),'diff','--cached','--check','--',*others],check=True,capture_output=True)
num,short=g(c,'diff','--cached','--numstat'),g(c,'diff','--cached','--shortstat')
msg=s/'source-edge-evidence-checkpoint.commit';msg.write_text('records: preserve remaining handoff coverage plan and four source-edge witnesses\n\nSave complete remaining-B plan and its statement-guard clarification, PR91 source-first regression commit, ordinary nonbuilder signature, actual dispatches and current continuation. Actual product/SQL is still unrun. Preserve '+str(len(exceptions))+' original raw-patch context spaces with their diagnostic; all other paths pass diff-check.\n\nWork manifest (Git numstat):\n'+num+'\n\nLanding-Basis: founder '+datetime.now(timezone.utc).date().isoformat()+' · live continuation, local evidence checkpoint\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(c),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg)],check=True,capture_output=True)
assert not g(c,'status','--porcelain')
result={'at':datetime.now(timezone.utc).isoformat(),'head':g(c,'rev-parse','HEAD'),'tree':g(c,'rev-parse','HEAD^{tree}'),'shortstat':short,'clean':True,'preserved_raw_context_markers':len(exceptions),'usage':usage}
(s/'source-edge-evidence-checkpoint-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
