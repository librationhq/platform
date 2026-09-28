*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,hashlib
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix='exchange/session-prepared-2026-09-25/'
p=s/'doors/governed-fake-ORDINARY-4651.manifest.json';m=json.loads(p.read_text());print('ordinary manifest keys',list(m))
files={p,Path(__file__),s/'makers/governed-handoff-fake-ROOT.md',s/'governed-handoff-fake-root.manifest.json',s/'run-governed-fake-source-guards.py'}
items=m.get('artifacts',[])+m.get('inputs',[])+[m['report']]
for r in items:
 if 'bytes' not in r:continue
 b=Path(r['path']).read_bytes();assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256'],r['path']
for r in m.get('artifacts',[])+[m['report']]:files.add(Path(r['path']))
for rel in ['governed-fake-pure-r1','governed-fake-source-guards-r1']:
 files.update(p for p in (s/rel).rglob('*') if p.is_file())
for p in files:subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+str(p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
with (c/'exchange/PRESUMED_RULINGS.md').open('a') as f:f.write(f'''

## PR-84 — {t} — preserve failed candidate and correct its two integration issues

- **Question:** How should the actual SQLite ownership-classifier failure and invalid local commit declarations be corrected without weakening a guard or rewriting history?
- **Assumed decision:** Preserve codex/governed-handoff-root at5812028b and reconstruct its exact four content commits, in order, from76ba on new codex/governed-handoff-root-r2. Correct only each declaration to begin Landing-Basis: founder 2026-09-29 and disclose the original source commit. Verify every intermediate tree equals its original. Then replace exactly two sqlite3.connect(self.path) observer calls in the new races test with explicit sqlite3.Connection(self.path), retaining closing, queries, fixture paths and every assertion. No alias, hidden helper, fake start_db, exemption or guard edit.
- **Reasoning and evidence:** T0 metadata and owned-fixture correction within the T2 fictional handoff unit; no actual cliff. Root read full34-method output:33PASS and the sole receiver-blind connect-classifier failure. All-five independently refused allfour declaration formats; otherarms passed. Whole11744-byte nonbuilder account9b43858f and bound artifacts/inputs read/verified: stock10PASS0.129s plus13 independentPASS0.435s, five child outcomes preserved, no new behavioral defect found. The report accepts the exact constructor proposal as source-only, not its future outcome. Private temporary SQLite state is separately owned; no PostgreSQL state is inherited.
- **Reversal cost:** New local branch/commits with oldrefs retained and identical source trees, then exactly two constructor spellings in the root-authored test. All assertions and product bytes remain exact; this is not a claimed cure to an actual shared-database leak. All source and gate failures remain on record. No source collapse, amendment, reset or external push.
- **Undo path:** If any intermediate tree differs, stop the reconstruction and preserve evidence; do not resolve by discarding content. Run unchanged suite-integrity/affected pure controls and all-five on the corrected exact candidate, with finite captured child groups. A separate nonbuilder rechecks the actual correction. New schema/worker work remains separately scoped; formal admission, PR63/76, token, sealed/vault, external and real-use holds survive.

## PR-85 — {t} — distinguish saved approval from sealed approval proof

- **Question:** When may the new standing artifact become usable authority, and how does an operator see that a saved approval is still awaiting proof?
- **Assumed decision:** Within PR81–83's16 paths, require exactly one matching sealed artifact_ratified human event before load_authority can authorize an attempt. Verify tenant/literal/null-card/actor, full immutable payload minus _actor, canonical bytes/hash, and unique unquarantined retained-stage correlation. Missing/duplicate/mismatched/quarantined proof never authorizes. Add only proof_status=pending|sealed|refused to the artifact GET read, separate from the existing four effective_status values; those values describe stored validity, not permission to dispatch. Keep POST and exact request-replay response fields unchanged. Internal loader refusal codes are artifact_proof_pending and artifact_proof_refused; no new event literal or human authority. The B witness must actually fold and independently verify this approval proof before calling unchanged beat and claiming its zero-attempt RED.
- **Reasoning and evidence:** T2 proof/approval engineering, no actual real-use cliff. The reviewed contract distinguishes staging, sealed chain and external proof, and already requires authentic folded web predecessor. Maker's first unrun draft checked committed artifact+matching stage only; root identified this as insufficient to claim sealed approval. The proposed refinement closes that gap instead of relabeling staging as proof. A route201 means committed artifact, not immediate dispatch permission. No external anchor or cryptographic HTTP-session provenance is inferred from an arbitrary privileged SQL writer's declared active human handle.
- **Reversal cost:** One additive read field and two internal refusal codes, exact refinement and prerequisite witnesses within existing new unit; no class/recipient/template/policy or real ratifier change. Existing responses, old stages and history remain. New authority is conservatively unready until the required evidence exists; no producer or fold is fabricated in tests.
- **Undo path:** Preserve the original contract and unrun staged-only proposal as history; final implementation/report must disclose this clarification. Tests separately exercise pending, sealed, refused and post-revocation/replay behavior, including an explicit machine actor faithfully folded but not usable as human authority. No weakening of existing fold attribution or direct-store guards. Independent implementation reviews and full integration remain owed; all specific holds persist.
''')
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:f.write(f'- ({t}) **Standalone fake ordinary review complete; precise corrections recorded.** Whole11744-byte account9b43858f read and manifest-bound artifacts/inputs verified. Independent10+13PASS are bounded behavior only; original ownership FAIL and four declaration REFUSALs remain. PR84 records exact-tree new-suffix reconstruction and two transparent owned-SQLite constructor changes before new measurements. PR85 records sealed artifact-proof readiness and GET proof_status; B must establish real folded authority before its old-worker RED. Neither correction is claimed executed here.\n')
print(json.dumps({'at':t,'ordinary_file_identities_verified':sum('bytes'in r for r in items),'files_preserved':len(files),'PR84_PR85_recorded':True}))
