*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,subprocess
s=Path(__file__).parent
c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
d=s/'makers/governed-handoff-cut-b-4650-r2'
p=s/'doors/governed-handoff-R1-SUPPLEMENT-4651.manifest.json'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='c8f6e01445af6cfc983aa8278f6eff8f7105cb9b7b5e8581db877111d6743323'
m=json.loads(p.read_text())
for r in [m['report'],*m['inputs_by_path'].values()]:
    b=Path(r['path']).read_bytes()
    assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256'],r['path']
b=(d/'TRANSITION-CORRECTION.md').read_bytes()
for r in m['preserved_prefixes']:assert hashlib.sha256(b[:r['bytes']]).hexdigest()==r['sha256']
for r in m['new_segment_hashes']:
    part=b[r['start_byte_zero_based']:r['end_byte_exclusive']]
    assert len(part)==r['bytes'] and hashlib.sha256(part).hexdigest()==r['sha256']
files=[p,Path(m['report']['path']),d/'TRANSITION-CORRECTION.md',*sorted(d.glob('transition-correction*json')),Path(__file__)]
for f in files:
    subprocess.run(['python3',str(s/'copy-report.py'),str(f),'exchange/session-prepared-2026-09-25/'+str(f.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(timezone.utc).isoformat()
with (c/'exchange/PRESUMED_RULINGS.md').open('a') as f:
    f.write('''\n\n## PR-87 — '''+t+''' — deterministic governed-handoff recovery and proof representation

- **Question:** How should the new handoff schema distinguish unresolved execution, actual backend observations, resumable seam failure and terminal cancellation, with truthful atomic progress?
- **Assumed decision:** Root adopts the frozen28429-byte guard design ae8a38bf together with the authoritative42713-byte transition correction2fdab1e0, retaining all earlier statements and their corrections. Within the same emergency-handoff/v1 progress schema, add exactly origin_corrected and seam_restored to the13 existing operations (15 total), with the exact closed data and provenance variants in that correction. Adopt non-null first-observed origin/null due until authentic source, once-only earlier correction, private four DB-generated immutable attempt-ID slots per committed episode, native DB-derived protected prepared_xid/issued_xid with separate client-ACK discipline, and source-derived settled_generation/settled_lookup_index/settled_revision inside the existing outbox. Claimed/reconcile work proven absent under real pinned-store lookup and claimant exclusion settles to pending at the same generation with recovery_completed. Cancellation is terminal. Optional restoration is separate; later generation0 initial claim uses lease_claimed, historical generation g>=1 uses lease_reclaimed at g+1, always a new counted permit and acknowledged boundary before a fresh entry fence. No new public flag, relation, path, secret, grant or authority.
- **Reasoning and evidence:** T2 fictional emergency/proof engineering, no actual real-use cliff; T0 design and instrument preparation. Root accumulated whole-read both designs, all three independent accounts and the exact final append. Whole9975-byte independent supplement e3869175 closes R1 as bounded design SAFE; report/seven inputs/three prefixes/three segments verified. It is not implementation, app-role, runtime or whole Cut-B approval. SQL enforces relational/state/proof consistency; it does not authenticate coherent external SQLite or HTTP provenance fabrication by arbitrary SQL credentials. Concrete performer truthfulness needs separate owned-store witnesses; full AC4/SEC5 remain unclaimed. The two prior CONDITIONAL reports and wrong lease-name sentence stay preserved.
- **Reversal cost:** Remains PR83's16-path ceiling, eight new relations/seven tenant RLS relations, old126 migrations and incumbent assertions/guards unchanged. Current W2 de98eb615064cf4889e316d202c273685d45f16a is clean and holds only previously reviewed receipt work plus source witnesses. First release here is revised executable witness drafts only in scratch, preserving current110-line Cut-A and12954-byte races source. Root will inspect and commit needed new witness source before revised product integration. No runtime or corrected migration/producer implementation is released by this first step; old worker/release/paging stay exact76ba for Cut B. Concrete private names instantiate the reviewed design, not a reusable authorization framework.
- **Undo path:** Preserve all original reports/drafts/prefixes, local candidate refs and actual failures; later reviewed additive revert only. Reject any freely settable settlement tuple, GUC proof authority, duplicate/no-op progress, cancellation revival, invented lookup or lost-ACK callback. No weaker partial0127 integration. Root must separately release corrected source and finite runtime after witness inspection; independent ordinary/distinct bypass and instrument register/revert/digest remain required before formal admission. All original verifier sequencing, PR63/PR76, metadata/register, token-maintenance, sealed/vault, founder forks, real-person/provider/activation and external-action holds persist.
''')
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
    f.write('- '+t+' — **R1 design SAFE preserved; PR87 adopts exact recovery representation.** Whole9975-byte supplement e3869175 read; report/seven inputs/three prefixes/three segments verified. Final42713-byte correction2fdab1e0 retained with all old identities. Root records15 closed operations, native identities/ACK separation, private reserved attempt IDs and source-bound pending settlement. First source release is witness drafts only; no corrected0127/product/runtime yet. Original conditional accounts and limits survive; no formal admission or external act.\n')
print(json.dumps({'at':t,'report_and_inputs':8,'prefixes':3,'segments':3,'files_copied':len(files),'PR87':True}))
