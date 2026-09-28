*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,json,os
s=Path(__file__).parent;w='~/.codex/worktrees/tripwire-anchor/Libration AI Platform'
def git(*a):return subprocess.check_output(['git','-C',w,*a],text=True).strip()
assert not git('status','--porcelain');assert git('rev-parse','HEAD')=='4345687966cc149979484ee284f62b080d3c0cf8'
subprocess.run(['git','-C','~/Work/Libration AI Platform','fetch','-q','origin'],check=True)
inv=json.loads((s/'local-integration-inventory-r3.json').read_text());assert git('rev-parse','origin/main')==inv['base']
word=git('rev-parse','codex/preflight-pending-word-docket-r2');assert word=='4345687966cc149979484ee284f62b080d3c0cf8'
watch=git('rev-parse','codex/stopped-beat-watch-cure-4650');assert watch=='1296b7a713ce12330c27061ddc690c1bc7cdef22'
session=git('rev-parse','codex/console-session-reads');assert session=='10c831b2fe4dadd0937f688d24eb10c58ea532d5'
inv['units'] += [
 {'unit':'pending_preflight_word_docket','source_tip':word,'picks':[word]},
 {'unit':'fictional_stopped_beat_observer','source_tip':watch,'picks':git('rev-list','--reverse',inv['base']+'..'+watch).splitlines()},
 {'unit':'observed_console_session_reads','source_tip':session,'standalone_reviewed_tip':'b2abf8b44cc3519be143d2609ed4fc9ba56fb5ca','identity_basis':'Complete byte and ordered-line equivalence independently verified; door4650 appended explicit same-delta qualification for4305-to10c on ae. No combined SAFE.','picks':git('rev-list','--reverse','ae19132e9342c684167a677b56b9b5387204d11e..'+session).splitlines()}
]
(s/'local-integration-inventory-r4.json').write_text(json.dumps(inv,indent=2)+'\n')
subprocess.run(['git','-C',w,'switch','--detach','origin/main'],check=True)
picks=[p for u in inv['units'] for p in u['picks']];assert len(picks)==len(set(picks))
body='Local integration test branch only; not a landing candidate. '+', '.join(u['unit']+' from '+u['source_tip'] for u in inv['units'])+'. Selections generated from saved inventory. Adds independently reviewed bounded pending-word guard, fictional stopped-beat observer with separate ordinary and bypass SAFE, and PR-34 session read delta. Original source refusals and integrated RED results remain historical. Pending wording is not founder ratification, watcher local acceptance not production paging, session behavior follows only observed states. PR-34 original ancestor-relative commits are supported by standalone nonbuilder source identity qualification and parent actual browser at10c; no conflict repair is permitted. No incomplete type-authority source. No ledger, witness admission or checker-register mutation; instrument register/revert preparations remain separate records. No combined SAFE, external landing or status change.'
env=dict(os.environ,CUT_WORKTREE=w,NOPUSH='1',PYTHONDONTWRITEBYTECODE='1',LEDGER_FIX='',REGISTER_ENTRY='',REPORTS='')
subprocess.run(['bash',str(s/'cut-unit-codex.sh'),'reviewed-local-integration-r4','evidence/doors/reviewed-local-integration-r4-2026-09-28','unpublished integration test branch only; no landing or status change','test: prepare fourth local integration with reviewed watcher and session fixes',body,'unattended · rulings 64 89 99 100 · local integration after independent source reviews; no combined SAFE or external landing',*picks],check=True,env=env)
for path in ['exchange/CAPABILITY_LEDGER.md','exchange/TESTING_DOCTRINE.md','exchange/CHECKER_CHANGES.md']:assert git('rev-parse','origin/main:'+path)==git('rev-parse','HEAD:'+path),path
head=git('rev-parse','HEAD');(s/'local-integration-r4-head.txt').write_text(head+'\n');print('Integration HEAD',head);print('Generated picks',len(picks),'units',len(inv['units']));print('Clean source',repr(git('status','--porcelain')))
