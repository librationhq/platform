*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
import subprocess,json,hashlib,shutil
s=Path(__file__).parent;w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25');base='fe19e2b53ccbb58cced41d2210ed5adbc4c1ce56';parent='f50ff788f53d5e7f6a6b4d3822edc3cf342ac4f1'
def git(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert git('rev-parse','HEAD').strip()==parent and not git('diff','--cached','--name-only')
assert set(git('diff','--name-only').splitlines())=={'web/src/console/Ledger.tsx','web/src/console/console-shell.css'}
source=json.loads((s/'ledger-cutoff-verification-r2/source.json').read_text());assert all(sha(w/p)==v for p,v in source.items())
r=json.loads((s/'ledger-cutoff-verification-r2/result.json').read_text());assert len(r['commands'])==5 and all(x['returncode']==0 and x['reaped'] and x['owned_group_gone'] for x in r['commands']) and r['owned_link_removed']
browser=json.loads((s/'ledger-cutoff-browser-r1/server-result.json').read_text());assert all(browser[k] for k in ('reaped','owned_group_gone','owned_links_removed','real_target_retained','source_unchanged'))
port=json.loads((s/'ledger-cutoff-browser-r1/port-followup.json').read_text());assert port['bind_reuse_False'] is True and port['bind_reuse_True'] is True and port['connect_ex']==61 and port['listener_probe']=={'returncode':1,'stdout':'','stderr':''}
assert json.loads((s/'ledger-cutoff-browser-r1/browser-tab-closed.json').read_text())['closed']
numstat=git('diff','--numstat');message=s/'ledger-cutoff-product.commit'
message.write_text('feat: expose bounded recorded-time Ledger reads\n\nAdd an explicit aware-time cutoff over the existing authenticated as-recorded read, preserving microseconds and offset input. Keep the returned basis, read time, current tenant-chain scope and limits visible. Clear stale responses across requests/card/seat changes and reserve full export for the current view.\n\nWitness-first: three predecessor interactions failed on the absent labelled control. All369 frontend tests and53 static console guards now pass, TypeScript/Vite builds and map check pass. Initial static refusal and equivalent seat-key correction are preserved. Actual component/CSS browser check uses disclosed fictional API fixtures only. Independent implementation/copy reviews remain owed.\n\nWork manifest (Git numstat):\n'+numstat+'\nLanding-Basis: unattended under the door, ruling100, PR77; local reviewed-candidate preparation, nonbuilder signature owed before landing\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(w),'diff','--check'],check=True)
subprocess.run(['git','-C',str(w),'add','--','web/src/console/Ledger.tsx','web/src/console/console-shell.css'],check=True)
subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(message)],check=True,capture_output=True)
head=git('rev-parse','HEAD').strip();tree=git('rev-parse','HEAD^{tree}').strip();assert not git('status','--porcelain')
assert set(git('diff','--name-only',base,head).splitlines())=={'web/src/console/Ledger.tsx','web/src/console/Ledger.test.tsx','web/src/console/console-shell.css'}
out=s/'ledger-cutoff-final-checks';assert not out.exists();out.mkdir()
for name,args in [('all-five',['python3','-B','evals/check_landing.py','--base',base,'--head',head]),('diff',['git','-C',str(w),'diff','--check',base,head])]:
 p=subprocess.run(args,cwd=w,text=True,capture_output=True,timeout=90);(out/(name+'.stdout')).write_text(p.stdout);(out/(name+'.stderr')).write_text(p.stderr);assert p.returncode==0,(name,p.stdout,p.stderr)
result={'head':head,'tree':tree,'parent':parent,'base':base,'product_numstat':git('show','--format=','--numstat',head),'unit_numstat':git('diff','--numstat',base,head),'clean':True,'source':source,'archmap_unchanged':True,'external':'NONE; source frozen for two independent reviews'}
(s/'ledger-cutoff-product-commit.json').write_text(json.dumps(result,indent=2)+'\n')
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
report=s/'makers/as-recorded-console-ROOT.md'
report.write_text(f'''# PR77 bounded as-recorded Ledger UI — root maker, {t}

## Basis and exact source
T2, near an evidence-truth cliff; fictional verification only, no real-use authorization. Ruling100 bounded ordinary engineering under recorded PR77; root authored this unit. Base {base}; witness {parent}; product {head}; tree {tree}. Both local commits explicitly identify Codex and their landing basis. No external push/PR/merge; no checker signature yet. PR76 delegated comparison-test rejection remains held and this is a distinct existing frontend surface.

Whole-unit Git numstat:
```
{result['unit_numstat']}```
Product Git numstat:
```
{result['product_numstat']}```
Exactly these three non-map paths differ. No backend/auth/export/lexicon/instrument/design canon/sealed path changed; ARCHITECTURE_MAP unchanged after actual generation/check. Entire old Ledger.test.tsx 29,327bytes is a byte prefix; all new witnesses unchanged during implementation, SHA{source['web/src/console/Ledger.test.tsx']}.

## Behavior and authored copy
The current read remains default and the first pending read remains blank. After a read settles, the labelled control persists across later pending/refused reads. Draft is separate from applied cutoff; application clears old results and invalidates queued responses immediately. Card/seat key changes synchronously reset private state; stale success and failure are ignored. Null-seat incumbent behavior is preserved; the server remains the authority.

Input requires ISO seconds, optional1–6fraction digits and Z or numeric offset. The exact trimmed string is URI-encoded; no Date normalization drops precision. Calendar/offset validity is server authority. Successful payloads are checked for card identity, entries/chain and all required cutoff truth fields. The UI renders returned cutoff, read-start time, stored-recorded_at basis, tenant chain at read time (not historical prefix), and all five not-established limits. Current empty and cutoff-empty differ. Full proof export is hidden in cutoff mode; return-current is explicit. Chain breaks remain visible and omit the current-only 'export below' suffix when no export exists. Entry full recorded_at is accessible via time/dateTime/aria-label.

All new strings are builder-authored operational labels/help/refusals under ruling100, not founder-ratified prose: full exact table in as-recorded-console-contract.md, including its appended fallback and breakage clarification. Returned machine phrases stay machine voice. The old panel-sentence guard explicitly exempts Ledger; its green is NOT new-copy approval. D10 catalog/extractor remain absent; no instrument installation or mechanical copy-admission claim. Two independent final feature/copy truth reviews remain required.

## Actual witnesses and checks
Predecessor {parent}: three selected tests reached successful current rows, then failed because label 'Recorded on or before' is absent. Actual3failed/39skipped/42collected,4.23s. Downstream assertions were not reached and are not claimed RED. Original stdout/stderr retained.

First product full frontend:369PASS/11files29.91s; TS/Vite pass; 53staticguards oneFAIL. Existing scanner counts every nullish operator as lexicon fallback; seat identity introduced the extra Ledger/null site. Exact one-expression equivalent correction to typed Seat|null ternary, no guard or test edits, original failure retained.

Final r2:369PASS/11files29.88s;53pureconsolelexicon/design/panelguards0.553s PASS; TypeScript, Vite production and archmap check PASS. Final all-five and diff PASS on committed source (see whole output). Five owned groups reaped/gone each run, links removed, real target retained; jsdom scrollTo/canvas limitations remain in raw stderr and axe incompletes are not passes. No backend DB test claimed.

## Actual browser observations
Codex in-app browser, own tab2, localhost4177, actual Ledger/CSS imported into a visibly fictional harness; fetch canned locally, no backend/auth/database/network provider. Configuration/env-file loading disabled for harness. Enter submits a precise cutoff; Tab visits Apply then Return with a visible2px ink focus ring; Enter returns to current rows/export. Naive input displays associated local validation, fictional422 is quiet with no old rows, cutoff-empty shows its own selection and all limits. At375x812 document width375, body359; input/buttons each44px high. Narrow screenshots visually inspected. No browser warning/error logs. This proves these finite rendered UI states, not every viewport/theme/assistive technology or production authentication.

One AX root scroll failed as detached; next grounded coordinate scroll succeeded. Initial full-page screenshot contains capture blanking; narrow viewport captures are the visual evidence, original retained. First wrapper had a quote SyntaxError before any runtime; suffixed wrapper is preserved. Server ran {browser['started']}–{browser['finished']} for{browser['seconds']}s; direct child143 after requested shutdown, reaped/groupgone; two owned links removed and target retained; source unchanged. Immediate port bind failed and is NOT rewritten. Later {port['at']} listener list empty, connection refused61 and both ordinary/reuse binds succeed. Browser tab closed and viewport override reset. No owned resource remains known; no universal escaped-descendant or host-loss guarantee.

## Limits and handoff
No fullAC9/history/state/time-authentication claim, ledger promotion, E* signal admission, production/real-use permission, new full oracle, external landing or instrument bypass. Existing all holds remain, including PR76 and external sequencing. Root retained maker/visual verification instead of adding another child; 20distinctchildren unchanged. Two nonbuilders must independently review exact copy and feature truth before any integration.
''')
files=[s/'as-recorded-console-contract.md',s/'ledger-cutoff-product-draft.json',s/'ledger-cutoff-product-commit.json',s/'ledger-cutoff-identity-correction.json',s/'ledger-cutoff-first-product.diff',s/'implement-ledger-cutoff.py',s/'verify-ledger-cutoff-r1.py',s/'verify-ledger-cutoff-r2.py',s/'correct-ledger-identity-expression.py',s/'prepare-ledger-browser.py',s/'run-ledger-browser-server.py',s/'run-ledger-browser-server-r2.py',Path(__file__),report]
for folder in ('ledger-cutoff-verification-r1','ledger-cutoff-verification-r2','ledger-cutoff-final-checks'):
 files.extend(p for p in (s/folder).rglob('*') if p.is_file())
files.extend(p for p in (s/'ledger-cutoff-browser-r1').iterdir() if p.is_file())
manifest={'source':result,'created':datetime.now(timezone.utc).isoformat(),'artifacts':[{'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)} for p in files]}
m=s/'as-recorded-console-root.manifest.json';m.write_text(json.dumps(manifest,indent=2)+'\n');files.append(m)
for p in files:
 dest=c/prefix/p.relative_to(s)
 if p.suffix=='.png':dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest);assert sha(p)==sha(dest)
 else:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
 f.write(f'- ({t}) **PR77 bounded Ledger UI committed and frozen for two independent truth reviews**. Actual{head}/tree{tree}; generated numstat/report preserved whole.369frontend/53staticPASS,TS/Vite/map/allfive/diffPASS. Real component/CSS fictional-browser states/375px/44px/focus observed; no backend/auth claim. Original staticFAIL/one-expression cure and wrapper SyntaxError retained. Browserchild143reaped/groupgone/linksremoved; immediateportbindfalse preserved then timedemptylistener/refusedconnection/bothbindsuccess;tabclosed/viewportreset. Sourceclean. {len(manifest["artifacts"])}original artifacts hashed; no review/integration/fulloracle/status/external admission.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:f.write(f'| root · PR77 source and finite verification handback | {t} | GPT-6 Astra xhigh | unavailable | unavailable | 369frontend/53static,builds/map/allfive; actual fictional browser; original failures retained |20distinctchildren unchanged; root maker, separate two doors owed|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'source':result,'report':{'bytes':report.stat().st_size,'sha256':sha(report)},'manifest':{'entries':len(manifest['artifacts']),'sha256':sha(m)}}))
