*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,os,sys,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix='exchange/session-prepared-2026-09-25/'
roll=Path('~/.codex/sessions/2026/09/28/rollout-2026-09-28T03-10-09-01a0e4cf-a8dd-7192-a269-3dc3f201f094.jsonl')
with roll.open('rb') as f:
    f.seek(max(0,roll.stat().st_size-12000000));lines=f.read().splitlines()
for line in reversed(lines):
    try:r=json.loads(line)
    except (ValueError,UnicodeDecodeError):continue
    payload=r.get('payload',{})
    if payload.get('type')=='token_count' and payload.get('info',{}).get('total_token_usage'):
        usage={'timestamp':r['timestamp'],'usage':payload['info']['total_token_usage'],'scope':'Cumulative root usage only; cached input is subset, no child sum or dollar estimate.'};break
else:raise AssertionError('no usage event')
u=s/'root-usage-pr76.json';assert not u.exists();u.write_text(json.dumps(usage,indent=2)+'\n')
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
d=c/'exchange/DOCKET-2026-09-26.md'
with d.open('a') as f:f.write(f'- ({t}) **PR76 witness maker actually dispatched to reused4650**. Exactfe19e2b5 W3 exclusive, complete brief/literalcontract/finalSAFE prerequisite supplied; only newtest/map authorized, no product and no DB while R14 runs. Existing20distinctchildren unchanged; root retains record preservation and oracle supervision.\n')
v=usage['usage']
with (s/'cost-ledger-2026-09-26.md').open('a') as f:f.write(f'|maker4650/root · PR76 witness-only dispatch|{t}|GPT-6 Astra high/xhigh(requested/inherited)|{v["input_tokens"]} cumulative input incl{v["cached_input_tokens"]} cached|{v["output_tokens"]} cumulative output|Event{usage["timestamp"]};one reusedmaker no resources, root sole fulloracle lease|20distinctchildren unchanged;cache subset not additive;child totals/dollars unavailable|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
for src in (u,Path(__file__)):
    subprocess.run(['python3',str(s/'copy-report.py'),str(src),prefix+str(src.relative_to(s)),str(c)],check=True,capture_output=True)
sys.dont_write_bytecode=True;sys.path.insert(0,str(c));from packages.spine import pii
def git(*args):return subprocess.check_output(['git','-C',str(c),*args],text=True)
assert git('rev-parse','HEAD').strip()=='3a865a41d35865bb27baa6e055c393d6d4aa3e5c'
modified=git('diff','--name-only').splitlines();new=git('ls-files','--others','--exclude-standard').splitlines();findings=[]
assert set(modified)=={'exchange/DOCKET-2026-09-26.md','exchange/PRESUMED_RULINGS.md',prefix+'scripts/cost-ledger-2026-09-26.md'}
for name in modified+new:
    assert name in modified or name.startswith(prefix),name
    text=(c/name).read_text()
    if name in modified:
        old=git('show','HEAD:'+name);assert text.startswith(old),name;text=text[len(old):]
    if pii.non_fictional_pii(text):findings.append({'path':name,'kind':'guard-token'})
    if '/Users/'+os.environ['USER'] in text or '-Users-'+os.environ['USER'] in text:findings.append({'path':name,'kind':'unredacted-account'})
result={'head':git('rev-parse','HEAD').strip(),'modified':len(modified),'new':len(new),'findings':findings,'at':t,'docket':len(d.read_text().splitlines()),'cost':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}
(s/'checkpoint-pr74-76-preflight.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
