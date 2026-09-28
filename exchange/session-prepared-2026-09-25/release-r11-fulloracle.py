*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
import subprocess,json,hashlib,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25');head='b7f67b8a6a5f91b23826306ae8e1ca43da71e095'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
manifest=s/'doors/local-integration-r11-COMPOSITION-4645.manifest.json'
assert sha(manifest)=='1155f3e24a464bca3ddb068f9c03f0932d655fc910d58852c76025f1d5e91791'
entries=json.loads(manifest.read_text())['artifacts'];assert len(entries)==15
files=[manifest,Path(__file__),s/'run-reviewed-integration-r11.py',s/'invoke-r11-fulloracle.py']
for e in entries:
    p=Path(e['path']);assert p.is_relative_to(s) and p.stat().st_size==e['bytes'] and sha(p)==e['sha256'];files.append(p)
assert sha(s/'doors/local-integration-r11-COMPOSITION-4645.md')=='0c52940743e2aac1199428abe9e3f5d666975e2c896c06a000594c86182b7674'
old=(s/'run-reviewed-integration-r10.py').read_text();new=(s/'run-reviewed-integration-r11.py').read_text()
assert new==old.replace('r10','r11').replace('25b48aef2bdf9ff39e5f97ef9dab211c354ff136',head)
assert sha(s/'run-reviewed-integration-r11.py')=='8186228745322c1dae2b7b85f78380a8f96a24919ee9386c5c73e572bcd4d4da'
prior=json.loads((s/'integration-r10-independent-reviews-read.json').read_text())
for e in prior['reports']:assert sha(Path(e['path']))==e['sha256']
extra=['doors/audience-diagnostic-cure-RECHECK-4645.md','doors/approved-reassess-identity-source-DOOR-4645.md','doors/reassess-rides-order-source-DOOR-4651.md','doors/local-integration-r11-COMPOSITION-4645.md']
reports=prior['reports']+[{'path':str(s/r),'bytes':(s/r).stat().st_size,'sha256':sha(s/r)} for r in extra]
own=json.loads((s/'reassess-rides-green-r1/result.json').read_text());assert own['returncode']==0 and own['reaped'] and own['port_free_after']
release=json.loads((s/'doors/reassess-rides-source-4651-evidence/release.json').read_text());assert release['worker82_released']
closure=json.loads((s/'doors/reassess-rides-source-4651-evidence/closure-followup.json').read_text())
assert closure[-1]['bind_check_free'] and closure[-1]['own_test_pid_absent']==65154
proof={'source':head,'ordinary_bounded_safe':True,'bypass_bounded_safe':True,'composition_bounded_safe':True,'all_leases_released':True,'parent_accepted_complete_accounts':True,'reports':reports,'recorded':datetime.now(timezone.utc).isoformat(),'limits':'New units alter no instruments; ordinary signatures PR64/65, PR66, PR67 and exact R11 composition are complete. Existing R10 instrument ordinary/bypass history inherited, not reissued. Root81 closure and reviewer82 captured-resource/PID absence support released leases; no missing child-status/reaped receipt invented. Fresh wrapper preflights all its reserved names/ports. Runtime wrapper mechanism unchanged from R10 except labels/source; composition reviewer did not certify it. Cooperative 350ms first-observation resource journal, no universal descendant/host-loss claim. No fresh oracle result or admission yet; all holds remain.'}
p=s/'integration-r11-independent-reviews-read.json';assert not p.exists();p.write_text(json.dumps(proof,indent=2)+'\n');files.append(p)
for p in files:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST');d=c/'exchange/DOCKET-2026-09-26.md';label='Whole R11 independent source-composition SAFE preserved'
assert label not in d.read_text()
with d.open('a') as f:
    f.write(f'- ({t}) **{label}**. Complete17,070-byte report0c529407 and15-entry manifest1155f3e2 read/hash-verified/copied. Exactb7f67b8a/tree d76500fa; nine whole non-map patch/blob pairs,five final reviewed non-map files,derived28units/72sources/75commits; old168tests/126migrations/14actualbindings conserved. Final map/all-five R10 and recorded-origin ranges/diffPASS. Two stale intermediate maps, earlier metadata/source refusals and PR67 controller exit1/missing child-final-status hedge retained. No resources acquired by checker; new runtime still owed.\n')
    f.write(f'- ({t}) **R11 fulloracle exclusive root runtime lease released before invocation**. All earlier leases released within documented captured-resource bounds;4651 now source-only design review. Exactb7f67b8a wrapper81862287 mechanically equals prior R10 except labels/source; fullsuite with absent SPINE_SHARD_INDEX and sixshards,workers0/1-6/7000/fixedscratch only. Wrapper requires exact-name absence/freeports before its owned dependency link/resource acquisition, logs original full output and350ms identity observations, verifies captured closure on return. No global cleanup or universal descendant claim. This is permission for one attempt, not an invocation/result; no held action or external/status admission.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
    f.write(f'|door4645 · complete R11 composition handback|{t}|GPT-6 Astra high(requested/inherited)|unavailable|unavailable|17,070-byte bounded source SAFE;15 artifacts; nine full-patch/blob identities; exact conserved final source|No runtime or source mutation; all inherited qualifiers retained|\n')
    f.write(f'|root · R11 fulloracle release|{t}|GPT-6 Astra xhigh(requested)|unavailable|unavailable|Exactb7f67b8a, sole runtime lease, all source signatures read and bound; invocation not yet claimed|20 distinct children unchanged; no delegated runtime or borrowed green|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'at':t,'files':len(files),'docket_lines':len(d.read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
