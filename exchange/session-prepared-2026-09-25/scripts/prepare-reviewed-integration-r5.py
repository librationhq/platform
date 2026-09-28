*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,json,os
s=Path(__file__).parent;w='~/.codex/worktrees/tripwire-anchor/Libration AI Platform'
def git(*a):return subprocess.check_output(['git','-C',w,*a],text=True).strip()
assert not git('status','--porcelain');assert git('rev-parse','HEAD')=='72f6452b38bcc5a8df219edfcb6fd89d7dca0697'
subprocess.run(['git','-C','~/Work/Libration AI Platform','fetch','-q','origin'],check=True)
inv=json.loads((s/'local-integration-inventory-r4.json').read_text());assert git('rev-parse','origin/main')==inv['base']
source=git('rev-parse','codex/preflight-tenant-guard');assert source=='67b51cf5596c5657f6e7477e726bc81b3ab319ab'
inv['units'].append({'unit':'direct_preflight_tenant_guard','source_tip':source,'picks':[source]})
(s/'local-integration-inventory-r5.json').write_text(json.dumps(inv,indent=2)+'\n')
subprocess.run(['git','-C',w,'switch','--detach','origin/main'],check=True)
picks=[p for u in inv['units'] for p in u['picks']];assert len(picks)==len(set(picks))
body='Local integration test branch only; not a landing candidate. '+', '.join(u['unit']+' from '+u['source_tip'] for u in inv['units'])+'. Selections generated from saved inventory. Adds only explicit canonical tenant assertion to the preflight reader under PR36; existing indirect assertion and all guards preserved. Jointly invalid card/context errors prefer the tenant refusal, disclosed by maker and door. Original failures/refusals remain historical. Pending prose is not ratified; local alert acceptance not production paging; session behavior observes only resolved states. No incomplete type-authority or held percard source, metadata/admission, ledger, doctrine, checker-register mutation, external landing or combined SAFE.'
env=dict(os.environ,CUT_WORKTREE=w,NOPUSH='1',PYTHONDONTWRITEBYTECODE='1',LEDGER_FIX='',REGISTER_ENTRY='',REPORTS='')
subprocess.run(['bash',str(s/'cut-unit-codex.sh'),'reviewed-local-integration-r5','evidence/doors/reviewed-local-integration-r5-2026-09-28','unpublished integration test branch only; no landing or status change','test: prepare fifth local integration with direct preflight tenant guard',body,'unattended · rulings 64 89 99 100 · local integration after independent source reviews; no combined SAFE or external landing',*picks],check=True,env=env)
for path in ['exchange/CAPABILITY_LEDGER.md','exchange/TESTING_DOCTRINE.md','exchange/CHECKER_CHANGES.md']:assert git('rev-parse','origin/main:'+path)==git('rev-parse','HEAD:'+path),path
head=git('rev-parse','HEAD');(s/'local-integration-r5-head.txt').write_text(head+'\n');print('Integration HEAD',head);print('Generated picks',len(picks),'units',len(inv['units']));print('Clean source',repr(git('status','--porcelain')))
