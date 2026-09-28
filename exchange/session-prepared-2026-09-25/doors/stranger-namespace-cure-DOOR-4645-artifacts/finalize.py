*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import hashlib,json,subprocess
from pathlib import Path
A=Path(__file__).parent
S=A.parent.parent
W=Path('~/.codex/worktrees/records-part14/Libration AI Platform')
def identity(path):
    path=Path(path);raw=path.read_bytes()
    return dict(path=str(path),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
inputs=[S/'briefs/stranger-namespace-cure-DOOR-4645.md',S/'makers/stranger-namespace-CURE-4651.md',
        S/'makers/stranger-namespace-CURE-4651-artifacts/manifest.json',S/'doors/stranger-namespace-DOOR-4645.md']
for name in ['red-original24438.log','red-helper-shape-3c87.log','pure-static-shape-final.log','register-revert-DRAFT.md','future-phaseB-plan-UNEXECUTED.md','phaseA-command-classification.json']:
    inputs.append(S/'makers/stranger-namespace-CURE-4651-artifacts'/name)
(A/'input-receipts.json').write_text(json.dumps([identity(p) for p in inputs],indent=2)+'\n')
log=(A/'pure-static.log').read_text()
assert 'Ran 22 tests in 28.134s' in log and log.endswith('\nOK\n')
(A/'pure-static-command.json').write_text(json.dumps(dict(
    cwd=str(W),argv=['python3','-m','unittest','-v','packages.spine.tests.test_stranger_namespace','packages.spine.tests.test_suite_integrity','packages.spine.tests.test_tenancy_guard.CensusDetectionTest'],
    environment_overlay={'PYTHONDONTWRITEBYTECODE':'1'},exit=0,unittest_seconds=28.134,tests=22,
    scope='Pure models, immediate host refusal, static/introspection integrity and static census only; no supervisor child/tree, namespace, daemon or DB lease.'),indent=2)+'\n')
def git(*args):return subprocess.check_output(['git','-C',str(W),*args]).decode().strip()
release=dict(head=git('rev-parse','HEAD'),branch=git('branch','--show-current'),status=git('status','--porcelain'),
             prior_refs=git('for-each-ref','--format=%(refname) %(objectname)','refs/heads/codex').splitlines(),
             own_commands_completed=True,runtime_lease=False,runtime_resources_acquired=False,phaseB_armed=False,
             statement='No daemon/process census or positive resource absence is inferred from this ordinary command completion.')
assert release['head']=='452bc9c79443b44a71e70373ec014683884e6b08' and release['status']==''
(A/'release.json').write_text(json.dumps(release,indent=2)+'\n')
manifest=[identity(p) for p in sorted(A.iterdir()) if p.is_file() and p.name!='manifest.json']
(A/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
report=A.parent/'stranger-namespace-cure-DOOR-4645.md'
print(json.dumps({'report':identity(report),'manifest':identity(A/'manifest.json'),'companions':len(manifest),
                  'release':{k:release[k] for k in ['head','branch','status','runtime_lease','phaseB_armed']}},indent=2))
