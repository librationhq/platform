*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,json,os,hashlib
s=Path(__file__).parent;w='~/.codex/worktrees/tripwire-anchor/Libration AI Platform';base='ac26388c7d8173a6d0942dbbfb351a58ace913b3'
def git(*a):return subprocess.check_output(['git','-C',w,*a],text=True).strip()
assert not git('status','--porcelain');assert git('rev-parse','HEAD')=='95f6558528d88e343dffd000bc9443a0e58533f5';assert git('rev-parse','origin/main')==base
# Root must verify the final independent binding door before executing this script.
assert (s/'integration-r7-independent-doors-read.json').is_file()
proof=json.loads((s/'integration-r7-independent-doors-read.json').read_text());assert proof['store_tip']=='95f6558528d88e343dffd000bc9443a0e58533f5' and proof['binding_tip']=='543f302c7a07b93ed4c2079790d105482acde332'
for r in proof['reports']:
 p=Path(r['path']);assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256'],str(p)
inv=json.loads((s/'local-integration-inventory-r6.json').read_text());assert inv['base']==base
inv['units'] += [
 {'unit':'bounded_stranger_stage1_reviewed_binding','source_tip':'543f302c7a07b93ed4c2079790d105482acde332','picks':['3b7b6c8e2210473439d5beb84f2127016005b101','3a1c4021734d4eb02f7c47e78657bf5be7237631','0f714acfc320f50d2660b77162d66d196e4d62cf','cc50e961636cac641338655e141c9eab8302ec02','543f302c7a07b93ed4c2079790d105482acde332']},
 {'unit':'stored_terminal_holds_and_truthful_refusal','source_tip':'95f6558528d88e343dffd000bc9443a0e58533f5','picks':['460d809779469c7c66215981dcb2f3e550d1185c','95f6558528d88e343dffd000bc9443a0e58533f5']}]
inv['source_boundary']='Local-only integration on recorded ac origin/main; no fresh fetch/remote tip assertion, landing, status admission or external act.'
(s/'local-integration-inventory-r7.json').write_text(json.dumps(inv,indent=2)+'\n')
(s/'cut-local-integration-r7.sh').write_bytes((s/'cut-local-integration-r6.sh').read_bytes())
assert (s/'cut-local-integration-r7.sh').read_bytes()==(s/'cut-local-integration-r6.sh').read_bytes()
subprocess.run(['git','-C',w,'switch','--detach',base],check=True)
picks=[p for u in inv['units'] for p in u['picks']];assert len(picks)==len(set(picks))==51 and len(inv['units'])==19
body='Local integration test branch on recorded ac26388c only; no fresh remote-source claim, landing, capability admission or external act. '+', '.join(u['unit']+' from '+u['source_tip'] for u in inv['units'])+'. Inventory generated from saved source cuts. New sources have independent ordinary and distinct bypass reviews: bounded Stage1 lifecycle/capture plus explicit two-file R6 source binding, and three-table stored holds with truthful current-step API refusal. Preserved original semantic/diagnostic/API refusals and additive corrections; all inherited source qualifications stay. Stage1 selects five journey stories plus the capability-ledger test; no actual replay, full ceremony, source acquisition or real-use claim. Full combined oracle and owned resource closure still owed. Held percard source, incomplete legacy helper, rejected ledger/E* metadata and founder authority forks remain excluded.'
env=dict(os.environ,CUT_WORKTREE=w,NOPUSH='1',PYTHONDONTWRITEBYTECODE='1',LEDGER_FIX='',REGISTER_ENTRY='',REPORTS='')
subprocess.run(['bash',str(s/'cut-local-integration-r7.sh'),'reviewed-local-integration-r7','evidence/doors/reviewed-local-integration-r7-2026-09-28','unpublished fixed-base integration only; no landing/status change','test: combine reviewed stored holds and bounded stranger replay',body,'unattended · rulings64 89 99 100 · local fixed-base integration after independent unit review; combined oracle owed; no external landing',*picks],check=True,env=env)
for p in ['exchange/CAPABILITY_LEDGER.md','exchange/TESTING_DOCTRINE.md','exchange/CHECKER_CHANGES.md']:assert git('rev-parse',base+':'+p)==git('rev-parse','HEAD:'+p),p
head=git('rev-parse','HEAD');(s/'local-integration-r7-head.txt').write_text(head+'\n');print('Integration HEAD',head);print('Generated picks',len(picks),'units',len(inv['units']));print('Clean source',repr(git('status','--porcelain')))
