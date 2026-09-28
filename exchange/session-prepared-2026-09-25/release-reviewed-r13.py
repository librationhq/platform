*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
import subprocess,json,hashlib,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');w=Path('~/.codex/worktrees/tripwire-anchor/Libration AI Platform');prefix=Path('exchange/session-prepared-2026-09-25')
base='ee39139f7518002d002ef31a820c6a086024d850';head='88f9603a54e100d2bef1a866c34fa8f033d4a50b'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def git(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True)
report=s/'doors/reassess-visible-fixture-DOOR-4645.md';m=s/'doors/reassess-visible-fixture-DOOR-4645.manifest.json'
assert sha(report)=='9b28c8b8dd4cd67b8fb687e463e3bbd12652b0151aa2cde61366a361eea02894' and sha(m)=='262fdbccbffc93ad39badb5db0c098a102e4752ab19ad12df5d9a3acda6f3199'
files=[report,m,Path(__file__),s/'checkpoint-r12-red-and-witnesses-result.json',s/'checkpoint-r12-red-and-witnesses-raw-whitespace.txt']
for e in json.loads(m.read_text())['artifacts']:
    p=Path(e['path']);assert p.is_relative_to(s) and p.stat().st_size==e['bytes'] and sha(p)==e['sha256'];files.append(p)
root=json.loads((s/'living-candidate-predecessor-red-r1/result.json').read_text());assert root['reaped'] and root['port_free_after'] and not root['observer_errors'] and all(e['absent'] for e in root['cleanup'])
assert git('rev-parse','HEAD').strip()==base and not git('status','--porcelain')
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST');p=c/'exchange/PRESUMED_RULINGS.md';assert '## PR-72 ' not in p.read_text()
with p.open('a') as f:f.write(f'''\n## PR-72 — {t} — exact reviewed fixture correction R13 oracle\n\n- **Question:** How should the separately signed pure-fixture correction receive a fresh fullsuite result while ongoing candidate work stays isolated?\n- **Assumed decision:** Root selects the exact reviewed88f9603a commit/tree on a new W4 codex/reviewed-local-integration-r13 branch, preserving failedR12. Run one new separately named oracle attempt under the unchanged wrapper mechanism. No additional source merge is involved. Re-cut PR70 witness-only history onto that exact new base under a fresh W2 branch suffix before product implementation; preserve its earlier branch and identical newtest bytes.\n- **Reasoning and evidence:** T2 local verification with T0 mechanical fixture repair, no actual real-use cliff. Root read whole7,886-byte PR71 SAFE and checked13artifacts. Every assertion/product byte is unchanged by the local-name correction. R12 originalRED and captured resourceclosure persist. The separate PR70 historical collision is now measured4failures and its one observedcontainer/volume is absent, ownchildreaped and port5582free. No competing DB remains.\n- **Reversal cost:** New local refs/runtime receipts only for R13; exact source already reviewed. Candidate re-cut adds only its two original witness commits, no product changes in that step. Earlier branches/results/history remain. W1 actual dependencies borrowed only via owned temporary link; no installs or external action.\n- **Undo path:** Preserve failures and stop dependent admission; additive cure or suffixed candidate only. Root solely owns workers0/1–6/7000 and fixedscratch after exact-name/port preflight, with350ms observed identity/volume closure limits. No competing DB until positive closure; candidate source-only implementation may proceed separately under PR70. No fulloracle green borrowed, no status/register/admission/real-use/PR63/token/sealed/vault/external authority inferred.\n''')
subprocess.run(['git','-C',str(w),'switch','-c','codex/reviewed-local-integration-r13',head],check=True,capture_output=True)
assert not git('status','--porcelain') and git('rev-parse','HEAD^{tree}').strip()=='a9f2f41a022f32e90dd8f3da91fdd419df127b35'
derivation=[]
for old,new in [('run-reviewed-integration-r12.py','run-reviewed-integration-r13.py'),('invoke-r12-fulloracle.py','invoke-r13-fulloracle.py')]:
    src=s/old;dst=s/new;assert not dst.exists();dst.write_text(src.read_text().replace('r12','r13').replace(base,head));files.append(dst)
    derivation.append({'source':old,'target':new,'source_sha256':sha(src),'target_sha256':sha(dst),'changes':'labels and exact source pin only'})
q=s/'r13-oracle-wrapper-derivation.json';q.write_text(json.dumps(derivation,indent=2)+'\n');files.append(q)
proof=json.loads((s/'integration-r12-independent-reviews-read.json').read_text())
for e in proof['reports']:assert sha(Path(e['path']))==e['sha256']
proof.update(source=head,recorded=datetime.now(timezone.utc).isoformat(),limits='Exact PR71 reviewed source, same commit/tree selected as R13. R11/R12 original RED persist. Historical instrument ordinary/bypass signatures unchanged; no instrument modification. Complete current report plus root predecessor child/resource closure verified. One new fulloracle release, not an invocation/result.350ms observations do not prove universal resource/descendant/host-loss closure. All holds remain.')
proof['reports'].append({'path':str(report),'bytes':report.stat().st_size,'sha256':sha(report)})
q=s/'integration-r13-independent-reviews-read.json';q.write_text(json.dumps(proof,indent=2)+'\n');files.append(q)
q=s/'local-integration-r13-head.txt';q.write_text(head+'\n');files.append(q)
inv=json.loads((s/'local-integration-inventory-r12.json').read_text());inv['units'].append({'unit':'pure-visible-fixture-pr71','source_tip':head,'picks':[head]});inv.update(preserved_integration_parent=base,verification_head=head,source_boundary='Exact reviewed one-file pure-fixture correction descendant; no source merge. Both failed source/runtimes preserved.')
q=s/'local-integration-inventory-r13.json';q.write_text(json.dumps(inv,indent=2)+'\n');files.append(q)
counts={'units':len(inv['units']),'source_picks':len({p for u in inv['units'] for p in u['picks']}),'ancestor_commits':int(git('rev-list','--count',inv['base']+'..'+head))}
for p in files:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
d=c/'exchange/DOCKET-2026-09-26.md'
with d.open('a') as f:
    f.write(f'- ({t}) **R12 failures and new witnesses checkpointed locally**. Actual495ed6f8c218a6924b6bd31cb38456fc5e1984aa at2026-09-28 21:45:37IST;git181files20758insertions,clean. Initial raw-whitespace guard failed after staging/before commit; exact original tool call/output retrospectively extracted and preserved, rawdiff saved. Suffixed retry permits only two additional named raw evidence files and preserves bytes. No formalrecordsreview/landing or sourcecheck weakening.\n')
    f.write(f'- ({t}) **Whole PR71 SAFE and exact R13 oracle release preserved**.7,886-byte report9b28c8b8/13-entrymanifest262fdbcc read/verified/copied. Independently inversebytes/AST,1479otherpaths,10tests28.424s plusstaticPASS. W4exact88f9603a/treea9f2f41a newR13 branch. Derived{counts["units"]}units/{counts["source_picks"]}sources/{counts["ancestor_commits"]}ancestors. Worker81actualchild/resourceclosed; one sole root fulloracle attempt released underPR72, mechanismonlylabels/pin changed. Invocation/resultnotyetclaimed.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:f.write(f'|door4645/root · PR71 SAFE and R13 release|{t}|GPT-6 Astra high/xhigh(requested/inherited)|unavailable|unavailable|Whole7,886-byte report/13artifacts;exact source ready for freshoracle|20distinctchildren unchanged; originalRED and allholds retained|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'at':t,'head':head,'counts':counts,'docket_lines':len(d.read_text().splitlines()),'presumed_lines':len((c/'exchange/PRESUMED_RULINGS.md').read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
