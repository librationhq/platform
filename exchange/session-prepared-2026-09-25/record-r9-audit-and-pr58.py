*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import json, hashlib, subprocess, shutil
s=Path(__file__).parent
c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
prefix=Path('exchange/session-prepared-2026-09-25')
files=[]
for rel,size,sha in [('doors/r9-runtime-evidence-DOOR-4645',13897,'f755fed3f19deca35db3f23db2ae890d65a8da30e48e120489f2e48ca314c3f2'),('makers/delivery-matrix-INVESTIGATE-4650',28293,'19d9d8819102640f83bc327d059238a91c8ffeba412d28c42952739718352aea')]:
 p=s/(rel+'.md'); assert p.stat().st_size==size and hashlib.sha256(p.read_bytes()).hexdigest()==sha; files.append(p)
 m=s/(rel+'-artifacts/manifest.json'); data=json.loads(m.read_text()); rows=data['entries'] if isinstance(data,dict) else data; files.append(m)
 for e in rows:
  p=Path(e['path']); assert p.is_relative_to(s) and p.stat().st_size==e['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==e['sha256']; files.append(p)
files += [s/'briefs/delivery-receipt-matrix-MAKER-4650.md',Path(__file__)]
files=list(dict.fromkeys(files))
for p in files: subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
pr=c/'exchange/PRESUMED_RULINGS.md'; assert '## PR-58 ' not in pr.read_text()
with pr.open('a') as f:f.write(f'''
## PR-58 — {t} — completed SMS receipt replay and bounded independent matrix

- **Question:** Which concrete delivery-state defect can be fixed without inventing the outstanding AC3 contract or a new cancellation policy?
- **Assumed decision:** Commit independent witnesses, reproduce real-DB repeated SMS delivered/failed refusals after completed first handling, then minimally add the two missing identity entries with all old behavior conserved. Exercise a 64-cell SMS/email receipt matrix and relevant tenant/receipt/concurrency/side-effect controls. Characterize carrier-commit-before-cancellation interruption separately; no recovery claim or transaction restructuring in this unit.
- **Reasoning and evidence:** Complete 28293-byte read-only investigation read, including appended count corrections; R9 source explicitly dockets missing SMS identities. Ruling71 supplies later Phase1 SMS/email fake-wire scope; full AC3 quantitative/condition floor unchanged. Complaint suppression can precede refused movement and sibling cancellation is a separate transaction. T2 cliff-adjacent fictional delivery/proof engineering under ruling100; no actual send, new permission, late-contradiction policy or floor amendment. Exact twelve enumeration remains an admitted-source dependency, not discretionary labels.
- **Reversal cost:** Local additive source/test commits from preserved R9; production limited to two identity entries and truthful commentary, optional independent helper and generated map. New finite tests do not substitute for ordered store pairs, all guards, 1000 sequences/channel or exact twelve-condition coverage. Independent review and later exact-tree oracle still required.
- **Undo path:** Additive repair/reversal, preserve all old source/tests/reports/bindings and failed attempts. No migrations, sealed paths, canon/ledger/register/status, real provider or external act. Exclusive worker4650/10151 fictional DB lease with positive preflight/owned-ID/volume closure; namespace PhaseB remains unreleased. Ordinary nonbuilder plus independent root bypass must sign before integration; no borrowed R9 GREEN.
''')
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
 f.write(f'- ({t}) **R9 whole independent evidence audit read and preserved**. Whole13897bytes and five companions verified/copied; bounded SAFE for recorded66325 oracle and c6e5ddc49f0b4aa3ae972f995b69f79c Stage1 replay. Independent unchanged validator0.01646670899935998s, whole audit0.2369302920124028s;93original/archive files and63identical/30changed repository derivatives reconcile. Historical137/136/273 and5/5/10 closure records only; no fresh runtime/closure or fullM5/admission claim. Source association is not authenticated full-history provenance; two standing waivers,350ms observation gaps, borrowed dependencies and unmeasured escape/host-loss remain. W3released.\n')
 f.write(f'- ({t}) **Whole delivery investigation read/preserved; PR58 recorded before edits**. Whole28293bytes with seven manifest entries (including report/script), source-only R9 investigation; W1cleanb9a4 no runtime. Ruling71 channel correction and both append-only inventory corrections preserved. Exact12 enumeration not found in24 scoped admitted paths, not global absence. Completed SMS duplicates proposed for independent real-DB red and minimal cure; incomplete sibling cancellation remains separate measured boundary. Maker brief prepared; dispatch not yet claimed.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
 for who,detail in [('4645','R9 bounded evidence SAFE;13897bytes5companions; audit0.2369302920124028s, validator0.01646670899935998s'),('4650','AC3 source-only investigation28293bytes7manifestentries; no runtime; full floor outstanding')]: f.write(f'|{who}|{t}|GPT-6 Astra high(requested)|unavailable|unavailable|{detail}|20distinct children unchanged; no admission or external act|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'recorded':t,'whole_copies':len(files),'docket_lines':len((c/'exchange/DOCKET-2026-09-26.md').read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
