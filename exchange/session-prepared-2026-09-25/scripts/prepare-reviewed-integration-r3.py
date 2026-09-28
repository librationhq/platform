*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,json,os
s=Path(__file__).parent;w='~/.codex/worktrees/tripwire-anchor/Libration AI Platform'
def git(*a):return subprocess.check_output(['git','-C',w,*a],text=True).strip()
assert not git('status','--porcelain')
assert git('rev-parse','HEAD')=='5a89646ff84b87e5ad5d6ceeb3e0c9065e4d9fe0'
subprocess.run(['git','-C','~/Work/Libration AI Platform','fetch','-q','origin'],check=True)
inv=json.loads((s/'local-integration-inventory-r2.json').read_text());assert git('rev-parse','origin/main')==inv['base']
allowance=git('rev-parse','codex/readability-allowance-retirement')
assert allowance=='5a89646ff84b87e5ad5d6ceeb3e0c9065e4d9fe0'
preflight=git('rev-parse','codex/late-disposition-preflight')
assert preflight=='ae19132e9342c684167a677b56b9b5387204d11e'
inv['units'].append({'unit':'readability_allowance','source_tip':allowance,'picks':[allowance]})
inv['units'].append({'unit':'late_disposition_preflight','source_tip':preflight,'picks':git('rev-list','--reverse',inv['base']+'..'+preflight).splitlines()})
(s/'local-integration-inventory-r3.json').write_text(json.dumps(inv,indent=2)+'\n')
subprocess.run(['git','-C',w,'switch','--detach','origin/main'],check=True)
picks=[p for u in inv['units'] for p in u['picks']];assert len(picks)==len(set(picks))
body='Local integration test branch only; not a landing candidate. '+', '.join(u['unit']+' from '+u['source_tip'] for u in inv['units'])+'. Selections generated from saved inventory. Adds independently reviewed readability allowance retirement and independently cured facts-only preflight. Original integrated RED records and preflight REFUSED remain preserved. No new combined SAFE asserted. No watcher or incomplete type-authority source included. No ledger, witness admission or checker-register mutation; instrument register/revert preparation remains a separate record. No external progression.'
env=dict(os.environ,CUT_WORKTREE=w,NOPUSH='1',PYTHONDONTWRITEBYTECODE='1',LEDGER_FIX='',REGISTER_ENTRY='',REPORTS='')
subprocess.run(['bash',str(s/'cut-unit-codex.sh'),'reviewed-local-integration-r3','evidence/doors/reviewed-local-integration-r3-2026-09-28','unpublished integration test branch only; no landing or status change','test: prepare third local integration with reviewed preflight and allowance',body,'unattended · rulings 89 99 100 · local integration after independent source reviews; no combined SAFE or external landing',*picks],check=True,env=env)
for p in ['exchange/CAPABILITY_LEDGER.md','exchange/TESTING_DOCTRINE.md','exchange/CHECKER_CHANGES.md']:
 assert git('rev-parse','origin/main:'+p)==git('rev-parse','HEAD:'+p),p
print('Integration HEAD',git('rev-parse','HEAD'));print('Integration status',repr(git('status','--porcelain')))
print('Generated picks',len(picks),'units',len(inv['units']))
print('Ledger, admissions and checker register unchanged; original branches preserved.')
