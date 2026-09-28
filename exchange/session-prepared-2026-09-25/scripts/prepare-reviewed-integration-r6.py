*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,json,os
s=Path(__file__).parent;w='~/.codex/worktrees/tripwire-anchor/Libration AI Platform';base='ac26388c7d8173a6d0942dbbfb351a58ace913b3'
def git(*a):return subprocess.check_output(['git','-C',w,*a],text=True).strip()
assert not git('status','--porcelain');assert git('rev-parse','HEAD')=='4189f0503a713be01b0b48aacf3edc07e03606cc';assert git('rev-parse','origin/main')==base
inv=json.loads((s/'local-integration-inventory-r5.json').read_text());assert inv['base']==base
extra=[('accessibility_matrix','7eb613638f5528fc7c4924041c3501348a40de1d',['7eb613638f5528fc7c4924041c3501348a40de1d']),('server_document_language','f72717b4c8a455beaee9dde87a918c98c0165fab',['f72717b4c8a455beaee9dde87a918c98c0165fab']),('writer_order_prerequisite','4189f0503a713be01b0b48aacf3edc07e03606cc',['dc2c34fe22d807a50fc1367cbfa1d1ba46203f83','4189f0503a713be01b0b48aacf3edc07e03606cc'])]
for unit,tip,picks in extra:
 assert git('rev-parse',tip)==tip
 inv['units'].append({'unit':unit,'source_tip':tip,'picks':picks})
inv['source_boundary']='Local-only integration on recorded ac origin/main, no fresh fetch/remote tip assertion, no landing or external act.'
(s/'local-integration-inventory-r6.json').write_text(json.dumps(inv,indent=2)+'\n')
# Preserve the original cutter; this derivative is only for an unpublished
# fixed-base local integration. Every pick/blob/hunk/map/check step is retained.
original=(s/'cut-unit-codex.sh').read_text();lines=original.splitlines(keepends=True);removed=[];kept=[]
for line in lines:
 if line.startswith('[ "$(gh pr list ') or line=='git -C "$MAIN" fetch -q origin\n':removed.append(line)
 else:kept.append(line)
assert len(removed)==2
local=''.join(kept).replace('set -eo pipefail\n','set -eo pipefail\n# Local-only derivative: no remote query/fetch. All picked-source verification retained.\n[ "$NOPUSH" = 1 ] || { echo "REFUSED: local-only cutter requires NOPUSH=1"; exit 2; }\n')
(s/'cut-local-integration-r6.sh').write_text(local)
(s/'local-integration-r6-cutter-difference.json').write_text(json.dumps({'basis':'explicit local-only unpublished test cut','removed_external_read_lines':removed,'preserved':'all source picks, per-pick trailers, blob/hunk guards, generated map, checks, append-only local handoff and NOPUSH boundary'},indent=2)+'\n')
subprocess.run(['git','-C',w,'switch','--detach',base],check=True)
picks=[p for u in inv['units'] for p in u['picks']];assert len(picks)==len(set(picks))
body='Local integration test branch only on recorded ac26388c; no fresh remote-source claim, landing, capability admission, metadata mutation or external act. '+', '.join(u['unit']+' from '+u['source_tip'] for u in inv['units'])+'. Inventory generated from saved source cuts. New sources: documentation matrix independently checked by root; four-line HTML metadata independently checked by4645; two writer/fixture commits independently checked by root (maker4650). All50matrix entries remain unverified; document language is not conformance; Python locking is not R-S7b.store enforcement. Prior source refusals and root scratch-wrapper inventory error remain preserved. No M5 source, incomplete type helper, held percard source or rejected metadata included. Exact combined oracle still owed.'
env=dict(os.environ,CUT_WORKTREE=w,NOPUSH='1',PYTHONDONTWRITEBYTECODE='1',LEDGER_FIX='',REGISTER_ENTRY='',REPORTS='')
subprocess.run(['bash',str(s/'cut-local-integration-r6.sh'),'reviewed-local-integration-r6','evidence/doors/reviewed-local-integration-r6-2026-09-28','unpublished fixed-base integration only; no landing/status change','test: prepare local integration with reviewed language and writer fixes',body,'unattended · rulings64 89 99 100 · local fixed-base integration after independent unit review; combined oracle owed; no external landing',*picks],check=True,env=env)
for path in ['exchange/CAPABILITY_LEDGER.md','exchange/TESTING_DOCTRINE.md','exchange/CHECKER_CHANGES.md']:assert git('rev-parse',base+':'+path)==git('rev-parse','HEAD:'+path),path
head=git('rev-parse','HEAD');(s/'local-integration-r6-head.txt').write_text(head+'\n');print('Integration HEAD',head);print('Generated picks',len(picks),'units',len(inv['units']));print('Clean source',repr(git('status','--porcelain')))
