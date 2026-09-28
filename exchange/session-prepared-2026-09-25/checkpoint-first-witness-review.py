*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, os, subprocess, sys

s=Path(__file__).parent
c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
prefix='exchange/session-prepared-2026-09-25/'
def git(repo,*args):return subprocess.check_output(['git','-C',str(repo),*args],text=True).strip()
def digest(b):return hashlib.sha256(b).hexdigest()
def copy(p,dest=None):
    subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+(dest or str(p.relative_to(s))),str(c)],check=True,capture_output=True)
assert git(c,'rev-parse','HEAD')=='367b860d2c92d665bcd52f584552b93b3e74a8fc'
assert git(w,'rev-parse','HEAD')=='bbca550c1878246894873f4f7d4b409ec36fad63' and not git(w,'status','--porcelain')
manifest=s/'doors/governed-cut-b-W1-SUPPLEMENT-4651.manifest.json'
assert digest(manifest.read_bytes())=='a1d02d08b50dc20cfcade3eb0df41a76d776a1e34365716efad9cb10af75c284'
m=json.loads(manifest.read_text())
for r in [m['report'],*m['prior_inputs']]:
    b=Path(r['path']).read_bytes();assert len(b)==r['bytes'] and digest(b)==r['sha256']
q=m['source']
for ref in ['base','head']:
    b=subprocess.check_output(['git','-C',q['repository'],'show',q[ref]+':'+q['path']])
    assert len(b)==q[ref+'_bytes'] and digest(b)==q[ref+'_sha256']
diff=subprocess.check_output(['git','-C',q['repository'],'diff',q['base'],q['head'],'--',q['path']])
assert digest(diff)==q['diff_sha256']
for p in [manifest,Path(m['report']['path']),Path(__file__)]:copy(p)
p=Path('~/.codex/sessions/2026/09/28/rollout-2026-09-28T03-10-09-01a0e4cf-a8dd-7192-a269-3dc3f201f094.jsonl')
with p.open('rb') as f:
    f.seek(max(0,p.stat().st_size-12000000));lines=f.read().splitlines()
for line in reversed(lines):
    try:r=json.loads(line)
    except (ValueError,UnicodeDecodeError):continue
    q=r.get('payload',{})
    if q.get('type')=='token_count' and q.get('info',{}):
        usage={'timestamp':r['timestamp'],'total_token_usage':q['info']['total_token_usage']};break
else:raise RuntimeError('No usage measurement in bounded tail')
t=datetime.now(timezone.utc).isoformat()
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
    f.write('\n| root / 4650 / 4651 · first witness source and W1 closure | '+t+' | GPT-6 Astra requested | '+json.dumps(usage,separators=(',',':'))+' | child totals/dollars unavailable | Root preserved full source package/reviews, committed source-first witness and one actual-value correction; existing maker continues remaining witnesses | 20 distinct children unchanged; no runtime or resources; cached/reasoning counts are subsets, not additions |\n')
copy(s/'cost-ledger-2026-09-26.md','scripts/cost-ledger-2026-09-26.md')
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
    f.write('- '+t+' — **W1 independently closed, source only.** Whole3967-byte supplement66fdb4af read; report/two prior file identities, two immutable source identities and exact diff verified. Bounded source-witness SAFE at bbca550c, no execution or product behavior signed. Existing4650 continues only remaining direct-store/proof/fence/instrument witness drafts; interface proposal is not implementation permission. Root noted expired old-permit fixtures cannot alone prove live stale-generation refusal. No new child, source/runtime release or broader admission.\n')
with (c/'session/HANDOFF_LOG.md').open('a') as f:
    f.write('\n## '+t+' — Live continuation: first handoff witnesses committed and source-reviewed\n\n')
    f.write('W2 is clean at bbca550c1878246894873f4f7d4b409ec36fad63/treefd59dd96e90b7987df661fa6dffab60323dad304. First slice858d47be preserves old Cut-A and adds21 methods; bbca makes the independently requested actual-settings check. Whole ordinary CONDITIONAL and W1 bounded SAFE are saved separately; no new tests ran, no migration/producer installed, and old worker/release/paging/fake/races stay exact. R16 remains last full oracle; no runtime resources are held.\n\n')
    f.write('Maker4650 is completing remaining source-only direct-store/proof/fence/instrument witnesses in the existing r2 scratch directory. Next: read whole frozen package/interfaces, inspect exact bounds and meaningful controls, commit needed witnesses, then separately release corrected0127/producer source; never integrate weak v1. Distinct bypass and later actual B runtime remain owed. General full-build goal continues; every specific verifier-sequencing, PR63/PR76, token/metadata/register, sealed/vault/founder/real-use/external hold survives. No timer or merge is armed.\n')
assert not git(c,'diff','--cached','--name-only')
modified=git(c,'diff','--name-only').splitlines()
new=git(c,'ls-files','--others','--exclude-standard').splitlines()
assert set(modified)=={'exchange/DOCKET-2026-09-26.md','exchange/PRESUMED_RULINGS.md','session/HANDOFF_LOG.md',prefix+'scripts/cost-ledger-2026-09-26.md'}
sys.dont_write_bytecode=True
sys.path.insert(0,str(c))
from packages.spine import pii
for name in modified+new:
    assert name in modified or name.startswith(prefix),name
    b=(c/name).read_bytes()
    if name in modified:
        old=subprocess.check_output(['git','-C',str(c),'show','HEAD:'+name]);assert b.startswith(old),name
        b=b[len(old):]
    val=b.decode();assert not pii.non_fictional_pii(val),(name,pii.non_fictional_pii(val))
    assert '/Users/'+os.environ['USER'] not in val and '-Users-'+os.environ['USER'] not in val,name
subprocess.run(['git','-C',str(c),'add','--',*modified,*new],check=True,capture_output=True)
check=subprocess.run(['git','-C',str(c),'diff','--cached','--check'],capture_output=True,text=True)
if check.returncode:
    # Raw evidence is preserved byte-for-byte (after disclosed redaction), never polished.
    diagnostic=s/'first-witness-evidence-whitespace.txt'
    diagnostic.write_text(check.stdout+check.stderr)
    print(check.stdout+check.stderr)
    raise RuntimeError('Inspect exact evidence whitespace before committing')
num,short=git(c,'diff','--cached','--numstat'),git(c,'diff','--cached','--shortstat')
msg=s/'first-witness-review-checkpoint.commit'
msg.write_text('records: preserve first governed handoff witnesses and independent source review\n\nSave whole frozen witness sources, ordinary conditional review and focused W1 closure. Record actual local source commits, append-only inventory correction and measured session usage. Product/schema and runtime remain unreleased while remaining source witnesses are prepared.\n\nWork manifest (Git numstat):\n'+num+'\n\nLanding-Basis: founder 2026-09-29 · live continuation, local evidence checkpoint\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(c),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg)],check=True,capture_output=True)
assert not git(c,'status','--porcelain')
result={'at':datetime.now(timezone.utc).isoformat(),'head':git(c,'rev-parse','HEAD'),'tree':git(c,'rev-parse','HEAD^{tree}'),'shortstat':short,'clean':True,'product_head':git(w,'rev-parse','HEAD'),'usage':usage}
(s/'first-witness-review-checkpoint-result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
