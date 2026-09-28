*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
import subprocess,json,hashlib,shutil,time
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');out=s/'living-candidate-root';prefix=Path('exchange/session-prepared-2026-09-25')
def git(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True)
closure=json.loads((s/'reviewed-local-integration-r13-green-parent-closure-audit.json').read_text())
assert closure['oracle_exit']==0 and closure['all_observed_absent'] and closure['ports_free'] and closure['source_clean']
assert git('rev-parse','HEAD').strip()=='aff71b0af4f4a7579242fabd768ec08a255c26fa'
assert json.loads((out/'inputs-green-r1.json').read_text())['exit']==0
allowed={'packages/spine/notify/living_candidate.py','ARCHITECTURE_MAP.md'}
assert set(git('diff','--name-only').splitlines())|set(git('ls-files','--others','--exclude-standard').splitlines())==allowed
message=out/'implementation-commit-message.txt'
message.write_text('feat: acquire an isolated fictional living audience candidate\n\nRead the exact signed graph and actual current membership/declaration view without writing ordinary assessments or events. Own one transaction-local repeatable-read, read-only view; refuse inherited work and discard uncertain completion. Return deeply immutable confidential evidence with explicit unknowns. No production caller or purpose/access-audit grant.\n\nLanding-Basis: unattended · ruling100, PR70/PR72 · fictional engineering, independent review owed\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
for args in [('add','--',*sorted(allowed)),('commit','-F',str(message))]:
    r=subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]',*args],check=True,capture_output=True,text=True)
    if args[0]=='commit':(out/'implementation-commit.stdout').write_text(r.stdout)
head=git('rev-parse','HEAD').strip();assert not git('status','--porcelain')
checks=[]
for label,args in [('implementation-all-five-r1',['python3','-B',str(w/'evals/check_landing.py'),'--base','88f9603a54e100d2bef1a866c34fa8f033d4a50b','--head',head])]:
    start=time.monotonic();r=subprocess.run(args,cwd=w,capture_output=True,text=True,timeout=90)
    (out/(label+'.stdout')).write_text(r.stdout);(out/(label+'.stderr')).write_text(r.stderr)
    checks.append({'label':label,'exit':r.returncode,'wall_seconds':time.monotonic()-start});assert r.returncode==0,r.stdout+r.stderr
result={'head':head,'tree':git('rev-parse','HEAD^{tree}').strip(),'at':datetime.now(timezone.utc).isoformat(),'checks':checks,'numstat':git('diff','--numstat','88f9603a54e100d2bef1a866c34fa8f033d4a50b',head),'status':'Two pure input tests and static checks pass; actual DB tests and independent review owed'}
(out/'implementation-commit.json').write_text(json.dumps(result,indent=2)+'\n')
release=s/'living-candidate-runtime-release-r2.json';assert not release.exists()
release.write_text(json.dumps({'r13_lease_closed':True,'worker':81,'name':'spine-intake-test-pg-81','port':5582,'source':head,'at':datetime.now(timezone.utc).isoformat(),'scope':'One root candidate20-method acquisition test run on committed source; own child/resource capture and closure. No fullsuite or independent review credit.'},indent=2)+'\n')
controller=s/'run-living-candidate-owned-r2.py';assert not controller.exists()
controller.write_text((s/'run-living-candidate-owned.py').read_text().replace('living-candidate-runtime-release.json','living-candidate-runtime-release-r2.json').replace("release['r12_lease_closed']","release['r13_lease_closed']"))
files=[Path(__file__),release,controller,*s.glob('reviewed-local-integration-r13*'),s/'audit-r13-green-oracle-closure.py',*out.glob('inputs-green-r1*'),*out.glob('implementation-*'),s/'living-candidate-implementation-draft.py']
for p in files:
    if p.is_file():subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
d=c/'exchange/DOCKET-2026-09-26.md'
with d.open('a') as f:
    f.write(f'- ({t}) **Exact R13 fulloracle GREEN and positive lease closure**. Actualsource88f9603a/treea9f2f41a, invocation16:17:53.635128Z–16:30:31.602344Z, wrapper757.9568623749947s,exit0. All7executedrowsPASS;2standingwaivers unchanged. Full capturedlog preserved, runner does not expose successfulshard fulltranscript here.140observedcontainers139volumes279absencechecks,alltrue;0observererrors,portsfree,sourceclean,ownedlinkremoved/realdependenciesretained. Initial parent port probe was sandbox-denied; identical approved local probe then passed.350ms observations retain finite limits. PriorR11/R12 RED preserved. Sole fulloracle lease released.\n')
    f.write(f'- ({t}) **PR70 isolated reader authored and committed; finite runtime released**. Actualhead{head}/tree{result["tree"]}; whole authoring receipt and generatednumstat preserved. New product21448bytes,20predefined testmethods unchanged; only2pureinputs ran0.003s. Map/diff/allfivePASS. New separately named worker81 release after R13 closure,600s child and observedidentity cleanup; actualDB result stillunknown, separate nonbuilder owed. No productcaller/auditgrant/B2/B5/ledger/status/external promotion.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:f.write(f'|root · R13 GREEN/closure and PR70 implementation|{t}|GPT-6 Astra xhigh|unavailable|unavailable|Fulloracle757.956862s;140IDs139volumes279checks;2purecandidate methods|20distinctchildren unchanged; candidateDB run released separately|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps(result,indent=2));print(json.dumps({'docket_lines':len(d.read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
