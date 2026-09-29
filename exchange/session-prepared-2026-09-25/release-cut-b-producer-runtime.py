*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime, timezone
import ast, hashlib, json, subprocess
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');prefix='exchange/session-prepared-2026-09-25/'
def cp(p):subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+str(p.relative_to(s)),str(c)],check=True,capture_output=True)
head=subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True).strip();assert head=='ccd25e88178378d6798e1eaaeea8b18924870f19'
assert not subprocess.check_output(['git','-C',str(w),'status','--porcelain'],text=True).strip()
tree=ast.parse((w/'packages/spine/tests/test_governed_handoff.py').read_text())
passed={'test_z_actual_app_role_can_commit_route_artifact_and_read_its_pending_proof','test_z_saved_artifact_waits_for_actual_fold_and_independent_chain_binding'}
selectors=['packages.spine.tests.test_governed_handoff.'+cl.name+'.'+f.name for cl in tree.body if isinstance(cl,ast.ClassDef) and cl.name in {'GovernedHandoffProducer','GovernedHandoffCutBProducer'} for f in cl.body if isinstance(f,ast.FunctionDef) and f.name.startswith('test_') and f.name not in passed]
assert len(selectors)==19
t=datetime.now(timezone.utc).isoformat()
with (c/'exchange/PRESUMED_RULINGS.md').open('a') as f:f.write('''\n\n## PR-105 — '''+t+''' — remaining producer runtime against integrated B

- **Question:** Can independent producer verification proceed while the measured episode alias cure is drafted?
- **Assumed decision:** Run the original Cut-A route case and the18 previously unrun CutBProducer methods on unchangedccd25, omitting two already passed producer methods. Use the existing finite600s worker85/port5586 wrapper and only its exact owned resources. Root freezes W2 for the lease; agents remain source/report only.
- **Reasoning and evidence:** T2 local fictional authority/proof verification, no real-use cliff. Producer artifact paths do not need the failed episode recovery clause. Three-case lease is closed and its2PASS/1ERROR evidence saved in6a27472. These cases cover actual HTTP, role, replay, canonical body, transaction, settings and proof controls without provider or local TSA work.
- **Reversal cost:** No product/test modification. Temporary fictional database/process only; exact identity cleanup and source preservation are required. Existing warning remains, no dependency change.
- **Undo path:** Stop/reap own child and remove only exact owned container/volume. Preserve full streams and any errors, no weakened assertions. Continue alias cure and remaining store/fence/history/export/clock/C/oracle obligations; all specific holds unchanged.\n''')
out={'source':head,'worker':85,'r16_lease_closed':True,'selectors':selectors,'timeout_seconds':600,'scope':'PR10519remainingproducercontrols,noTSA/provider;W2frozenuntilclosure'}
p=s/'cut-b-producer-runtime-release.json';assert not p.exists();p.write_text(json.dumps(out,indent=2)+'\n');cp(p);cp(Path(__file__))
print(json.dumps(out,indent=2))
