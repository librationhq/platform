*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
import subprocess,json,hashlib,shutil,sys
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');w=Path('~/.codex/worktrees/tripwire-anchor/Libration AI Platform');prefix=Path('exchange/session-prepared-2026-09-25')
base='b7f67b8a6a5f91b23826306ae8e1ca43da71e095';head='ee39139f7518002d002ef31a820c6a086024d850'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def git(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True)
report=s/'doors/reassess-visible-DOOR-4645.md';manifest=s/'doors/reassess-visible-DOOR-4645.manifest.json'
assert len(sys.argv)==3 and sha(report)==sys.argv[1] and sha(manifest)==sys.argv[2]
assert 'SAFE' in report.read_text()
files=[report,manifest,Path(__file__),s/'run-reviewed-integration-r12.py',s/'invoke-r12-fulloracle.py',s/'r12-oracle-wrapper-derivation.json',s/'root-usage-r12-preflight.json']
for e in json.loads(manifest.read_text())['artifacts']:
    p=Path(e['path']);assert p.is_relative_to(s) and p.stat().st_size==e['bytes'] and sha(p)==e['sha256'];files.append(p)
prior=json.loads((s/'integration-r11-independent-reviews-read.json').read_text())
for e in prior['reports']:assert sha(Path(e['path']))==e['sha256']
closure=json.loads((s/'reviewed-local-integration-r11-red-parent-closure-audit.json').read_text());assert closure['source']==base and closure['oracle_exit']==1 and closure['ports_free'] and closure['all_observed_absent'] and closure['source_clean']
assert (s/'run-reviewed-integration-r12.py').read_text()==(s/'run-reviewed-integration-r11.py').read_text().replace('r11','r12').replace(base,head)
assert git('rev-parse','HEAD').strip()==base and not git('status','--porcelain')
assert git('rev-parse',head+'^{tree}').strip()=='719949f61991a02f72b0c6af1fcc4f42a99d6527'
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
p=c/'exchange/PRESUMED_RULINGS.md';assert '## PR-69 ' not in p.read_text()
with p.open('a') as f:f.write(f'''\n## PR-69 — {t} — test the reviewed R11 repair as exact R12\n\n- **Question:** How should the repaired R11 be validated without overwriting its failed run or inventing a new composition?\n- **Assumed decision:** After root reads the complete nonbuilder PR68 SAFE and verifies its manifest, preserve W4 R11 branch and create codex/reviewed-local-integration-r12 directly at the exact reviewed PR68 head ee39139f. It already descends from R11; no cherry-pick or source resolution is needed. Source/tree identity is the reviewed identity, with no added product edits. Run one new full oracle under the separately named R12 logs and existing unchanged wrapper mechanism.\n- **Reasoning and evidence:** T2 local notification/proof-adjacent verification; no actual real-use cliff. R11's original RED, all140observedIDs/139volumes279absencechecks and its released ports/dependency link remain recorded. Narrow cure has witnesses-before-product and a separate nonbuilder. Fullsuite result is still unknown; inherited source reviews are not inherited runtime success.\n- **Reversal cost:** One additive local branch and new runtime records, no source changes beyond exact reviewed PR68. Previous R11, R10 and all unit refs/results preserved. Existing local test image and real W1 dependencies borrowed by an owned temporary link only; no installs, real data/provider or external action.\n- **Undo path:** On any failure preserve the original result and stop dependent admission, investigate and correct additively. Root owns the sole oracle lease: workers0/1–6/7000 and fixed scratch name; preflight exact names absent/ports5501–5507/12501free;350ms identity observations and owned-ID/volume cleanup/absence checks. Cooperative capture is not universal descendant/host-loss proof. No competing DB run until root positive closure. All PR63/token/founder/sealed/vault/status/external holds remain.\n''')
subprocess.run(['git','-C',str(w),'switch','-c','codex/reviewed-local-integration-r12',head],check=True,capture_output=True)
assert git('rev-parse','HEAD').strip()==head and not git('status','--porcelain')
inventory=json.loads((s/'local-integration-inventory-r11.json').read_text())
inventory['units'].append({'unit':'reassess-visible-identity-pr68','source_tip':head,'picks':['d6538121f89d593065c8cbc95b343cb1233d706f',head]})
inventory.update({'preserved_integration_parent':base,'verification_head':head,'source_boundary':'Exact independently reviewed PR68 descendant of failed R11; branch selection only, no source merge/resolution. R11 RED remains.'})
inv=s/'local-integration-inventory-r12.json';inv.write_text(json.dumps(inventory,indent=2)+'\n');files.append(inv)
(s/'local-integration-r12-head.txt').write_text(head+'\n');files.append(s/'local-integration-r12-head.txt')
proof=dict(prior,source=head,reports=prior['reports']+[{'path':str(report),'bytes':report.stat().st_size,'sha256':sha(report)}],recorded=datetime.now(timezone.utc).isoformat(),limits='Exact PR68 source reviewed independently; R12 is the same reviewed commit/tree, no additional composition. Historical instrument ordinary/bypass signatures are inherited and not reissued. R11 runtime RED preserved; original captured resource closure verified. One fresh exact-source fulloracle released, no result or admission yet. Wrapper unchanged except labels/pin;350ms capture not universal descendant/host-loss proof; all held actions remain.')
proof['repair_bounded_safe']=True
q=s/'integration-r12-independent-reviews-read.json';assert not q.exists();q.write_text(json.dumps(proof,indent=2)+'\n');files.append(q)
counts={'units':len(inventory['units']),'source_picks':len({p for u in inventory['units'] for p in u['picks']}),'ancestor_commits':int(git('rev-list','--count',inventory['base']+'..'+head))}
result={'source':head,'tree':git('rev-parse','HEAD^{tree}').strip(),'counts':counts,'at':t,'numstat':git('diff','--numstat',base,head),'source_clean':True,'invoked':False,'scope':'Exact reviewed source selection and one exclusive runtime release; not a result.'}
q=s/'r12-reviewed-source-release.json';q.write_text(json.dumps(result,indent=2)+'\n');files.append(q)
for p in files:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
d=c/'exchange/DOCKET-2026-09-26.md';label='PR68 whole independent SAFE and exact R12 runtime release preserved'
assert label not in d.read_text()
with d.open('a') as f:f.write(f'- ({t}) **{label}**. Complete report{report.stat().st_size}bytes/{sha(report)}, manifest{sha(manifest)} read/verified/copied. W4 newR12 branch at exact reviewed ee39139f/tree719949f6, no source composition/picks/resolution; R11 remains b7f67b8a with original RED. Inventory derives{counts["units"]}units/{counts["source_picks"]}distinctsources/{counts["ancestor_commits"]}ancestorcommits. R11 resourceclosure verified; root exclusive newfulloracle lease released under PR69, mechanism only labels/pin changed. Invocation/result not yet claimed; no borrowed green/status/external act.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:f.write(f'|door4645/root · PR68 review and R12 release|{t}|GPT-6 Astra high/xhigh(requested/inherited)|unavailable|unavailable|Whole nonbuilder SAFE retained; exact reviewed descendant selected without another merge|20distinctchildren; new fulloracle not yet invoked|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps(dict(result,docket_lines=len(d.read_text().splitlines()),presumed_lines=len((c/'exchange/PRESUMED_RULINGS.md').read_text().splitlines()),cost_lines=len((s/'cost-ledger-2026-09-26.md').read_text().splitlines()))))
