*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import json,subprocess
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
result=json.loads((s/'cut-b-product-integration-result.json').read_text())
head=subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True).strip();assert head==result['head']
assert not subprocess.check_output(['git','-C',str(w),'status','--porcelain']).strip()
selectors=['packages.spine.tests.test_governed_handoff.GovernedHandoffCutBProducer.test_z_actual_app_role_can_commit_route_artifact_and_read_its_pending_proof']
release={'source':head,'worker':85,'r16_lease_closed':True,'selectors':selectors,'timeout_seconds':240,'scope':'First B prerequisite: install all127 migrations and exercise actual authenticated app-role artifact commit/read. No provider/TSA/fake or broad verdict.'}
p=s/'cut-b-first-runtime-release.json';assert not p.exists();p.write_text(json.dumps(release,indent=2)+'\n')
t=datetime.now(timezone.utc).isoformat()
with (c/'exchange/PRESUMED_RULINGS.md').open('a') as f:f.write('''\n\n## PR-99 — '''+t+''' — first finite Cut-B owned runtime prerequisite

- **Question:** What initial execution establishes the reviewed database/producer prerequisites without mistaking setup failure for a behavioral verdict?
- **Assumed decision:** Run one committed actual app-role authenticated approval/read case on exact'''+head+''' through the existing owned wrapper: worker85, port5586, exact named pg18 fixture,240-second child bound. Require pre-acquisition name/port absence, local image, continuously observed exact identities and positive own-container/volume/process closure. Prior R16 and Cut-A leases are closed.
- **Reasoning and evidence:** T2 fictional isolated schema/authority testing; no production or real-person cliff. Reviewed source locally committed after witnesses; full SQL/Python cure signatures and independent witness source account preserved. Test really installs127 migrations then uses the shipped HTTP/session/role machinery. Absent schema/import/SQL/grant failures are prerequisites, not intended RED or evidence of acceptance.
- **Reversal cost:** Only explicit disposable fixture and saved logs/receipts; no source changes during lease, new grant, provider call, fake receipt, local TSA, real data or external effect. No source-only count is promoted to live catalogue.
- **Undo path:** Existing finite wrapper reaps the child, validates exact owned identity before cleanup and positively verifies resource absence and clean unchanged source. Preserve actual failure/success before bounded cure. Broader B, real deadline, C, oracle, formal admission and every held action remain separate.\n''')
for artifact in [p,Path(__file__)]:subprocess.run(['python3',str(s/'copy-report.py'),str(artifact),'exchange/session-prepared-2026-09-25/'+artifact.name,str(c)],check=True,capture_output=True)
print(json.dumps(release,indent=2))
