*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
import subprocess,json,hashlib,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');w=Path('~/.codex/worktrees/tripwire-anchor/Libration AI Platform');prefix=Path('exchange/session-prepared-2026-09-25')
base='88f9603a54e100d2bef1a866c34fa8f033d4a50b';head='fe19e2b53ccbb58cced41d2210ed5adbc4c1ce56'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def git(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True)
report=s/'doors/living-candidate-consistency-RECHECK-4651.md';m=s/'doors/living-candidate-consistency-RECHECK-4651.manifest.json';assert sha(report)=='e4c8afad0f263338d40a8c527e2d52aff0d550a05a7ce5150936487b21b38fdf' and sha(m)=='eb38851c7e1903de1fd6ad78d0ca1ebfccaedec1132f9891e60081645afce24d'
files=[report,m,Path(__file__),s/'root-usage-candidate-recheck.json',s/'living-signed-comparison-contract-draft.md']
metadata=json.loads(m.read_text())
for e in metadata['artifacts']+metadata['unchanged_inputs']:
    p=Path(e['path']);assert p.is_relative_to(s) and p.stat().st_size==e['bytes'] and sha(p)==e['sha256'];files.append(p)
for name in ('living-candidate-consistency-probes-4651-r1','living-candidate-consistency-current-4651-r1','living-candidate-consistency-green-r1'):
    r=json.loads((s/name/'result.json').read_text());assert r['child_returncode']==0 and r['reaped'] and r['port_free_after'] and not r['observer_errors'] and all(e['absent'] for e in r['cleanup'])
prior=json.loads((s/'reviewed-local-integration-r13-green-parent-closure-audit.json').read_text());assert prior['oracle_exit']==0 and prior['all_observed_absent'] and prior['ports_free'] and prior['source_clean']
assert git('rev-parse','HEAD').strip()==base and not git('status','--porcelain')
subprocess.run(['git','-C',str(w),'merge-base','--is-ancestor',base,head],check=True,capture_output=True)
assert set(git('diff','--name-only',base,head).splitlines())=={'ARCHITECTURE_MAP.md','packages/spine/notify/living_candidate.py','packages/spine/tests/test_living_candidate.py'}
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST');p=c/'exchange/PRESUMED_RULINGS.md';assert '## PR-75 ' not in p.read_text()
with p.open('a') as f:f.write(f'''\n## PR-75 — {t} — full oracle on exact reviewed candidate acquisition R14\n\n- **Question:** How should the independently signed isolated candidate and bounded consistency cure receive their fullsuite integration evidence?\n- **Assumed decision:** Root selects exact reviewedfe19e2b5/tree3ba028e1 on a new W4 codex/reviewed-local-integration-r14 branch from preservedR13. This is the already reviewed descendant, no cherry-pick/conflict/product merge. Run one separately named unchanged-mechanism oracle attempt after exact-name/port preflight, retaining all earlier runs and original candidateCONDITIONAL/RED.\n- **Reasoning and evidence:** T2 fictional notification/identity integration verification; no actual real-use cliff. Whole9,465-byte independentSAFE read,35artifacts5inputs verified;unchanged9probesGREEN15.748s,all23GREEN16.691s,7guards28.639s andmap/allfive/diffPASS. Original6f079594CONDITIONAL remains true historically. R13BASEfulloracleGREEN and all root/checker observed resources positively closed. Source diff is only the two new candidate modules and generatedmap; all prior instrument/sealed bytes unchanged.\n- **Reversal cost:** New local branch and new runtime/evidence only;previousrefs/results retained. Same existing local test image and owned temporary dependency link to W1real dependencies, no installs/network/provider/data. No acceptance/status/fullhistory/audit/B2/B5/production readiness promotion.\n- **Undo path:** On any RED preserve original and investigate before additive correction; no reset/amend/history rewrite or blind rerun. Root alone owns workers0/1–6/7000 and fixedscratch; exactnames absent/ports5501–5507/12501free before run,350ms observedID/Created/volume journals andpositiveclosure after own child return. No competing DB until closure. Source-only preparation for later signedcomparison may proceed only after separate scope and finalseam reconciliation. All PR63/token/founder/sealed/vault/external/real-use holds survive.\n''')
subprocess.run(['git','-C',str(w),'switch','-c','codex/reviewed-local-integration-r14',head],check=True,capture_output=True)
assert not git('status','--porcelain') and git('rev-parse','HEAD^{tree}').strip()=='3ba028e1e47e7ee9a82049ae30d3f0d9cbe86cee'
derivation=[]
for old,new in [('run-reviewed-integration-r13.py','run-reviewed-integration-r14.py'),('invoke-r13-fulloracle.py','invoke-r14-fulloracle.py')]:
    src=s/old;dst=s/new;assert not dst.exists();dst.write_text(src.read_text().replace('r13','r14').replace(base,head));files.append(dst);derivation.append({'source':old,'target':new,'source_sha256':sha(src),'target_sha256':sha(dst),'changes':'labels and exact source pin only'})
q=s/'r14-oracle-wrapper-derivation.json';q.write_text(json.dumps(derivation,indent=2)+'\n');files.append(q)
proof=json.loads((s/'integration-r13-independent-reviews-read.json').read_text())
for e in proof['reports']:assert sha(Path(e['path']))==e['sha256']
proof.update(source=head,recorded=datetime.now(timezone.utc).isoformat(),limits='Exact reviewed candidate descendant selected as R14. All original RED/CONDITIONAL reports preserved; bounded consistency conditions closed independently. Historical instrument ordinary/bypass signatures unchanged, no instrument edits.35 current recheck artifacts5inputs and all new root/checker resource closures verified. One new fulloracle release, not invocation/result;350ms observations retain finite limitations. All holds remain.')
for r in (s/'doors/living-candidate-acquisition-DOOR-4651.md',report):proof['reports'].append({'path':str(r),'bytes':r.stat().st_size,'sha256':sha(r)})
q=s/'integration-r14-independent-reviews-read.json';q.write_text(json.dumps(proof,indent=2)+'\n');files.append(q)
q=s/'local-integration-r14-head.txt';q.write_text(head+'\n');files.append(q)
inv=json.loads((s/'local-integration-inventory-r13.json').read_text());picks=git('rev-list','--reverse',base+'..'+head).splitlines();assert len(picks)==6
inv['units'].extend([{'unit':'fictional-candidate-acquisition-pr70-73','source_tip':picks[3],'picks':picks[:4]},{'unit':'candidate-stage-consistency-pr74','source_tip':head,'picks':picks[4:]}]);inv.update(preserved_integration_parent=base,verification_head=head,source_boundary='Exact independently reviewed descendant selected, no product merge. Original failures and conditional/cure history preserved.')
q=s/'local-integration-inventory-r14.json';q.write_text(json.dumps(inv,indent=2)+'\n');files.append(q)
counts={'units':len(inv['units']),'source_picks':len({p for u in inv['units'] for p in u['picks']}),'ancestor_commits':int(git('rev-list','--count',inv['base']+'..'+head))}
for f in sorted(set(files)):subprocess.run(['python3',str(s/'copy-report.py'),str(f),str(prefix/f.relative_to(s)),str(c)],check=True,capture_output=True)
d=c/'exchange/DOCKET-2026-09-26.md'
with d.open('a') as f:
    f.write(f'- ({t}) **Whole PR74 independent recheck SAFE preserved**.9,465-byte reporte4c8afad/35-artifact5-inputmanifesteb38851c verified/copied. Exactfe19e2b5/tree3ba028e1;unchanged9probes15.748s,23sourcewitnesses16.691s,7guards28.639s andmap/allfive/diffPASS. OriginalCONDITIONAL/RED preserved;bounded stage-consistency conditionclosed,not arbitrary-corruption/fullhistory/production guarantee. Two checkerchildrenreaped/2IDs2volumes4absencechecksalltrue/5583free,rootpriorworker81closed.\n')
    f.write(f'- ({t}) **Exact reviewed candidate R14 fulloracle released**. W4newbranch exact{head};derived{counts["units"]}units/{counts["source_picks"]}sources/{counts["ancestor_commits"]}ancestors. No source merge or instrumentation change;wrapperonlylabels/pin. Sole rootworker0/1–6/7000+fixedscratch release after allpositiveclosures, invocation/result notyetclaimed. Later comparison literalcontract remains preparatory;separate scope required and no concurrentDB.\n')
usage=json.loads((s/'root-usage-candidate-recheck.json').read_text())
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
    f.write(f'|door4651/root · PR74 SAFE and R14 release|{t}|GPT-6 Astra high/xhigh(requested/inherited)|{usage["usage"]["input_tokens"]} cumulative input incl{usage["usage"]["cached_input_tokens"]} cached|{usage["usage"]["output_tokens"]} cumulative output|Event{usage["timestamp"]};whole recheck35artifacts5inputs,9+23+7independenttestsPASS|20children unchanged;cache subset not additive;combineddollars/childusage unavailable|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md');print(json.dumps({'at':t,'head':head,'counts':counts,'docket':len(d.read_text().splitlines()),'presumed':len(p.read_text().splitlines()),'cost':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
