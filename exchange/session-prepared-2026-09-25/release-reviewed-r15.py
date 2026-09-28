*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
import subprocess,json,hashlib,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');w=Path('~/.codex/worktrees/tripwire-anchor/Libration AI Platform');prefix=Path('exchange/session-prepared-2026-09-25')
base='fe19e2b53ccbb58cced41d2210ed5adbc4c1ce56';head='173274fc65f5319a55b01d853965445498bf4ca2';tree='cb00756453f7c64a6d90bb2c7605bd3a204a0906'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def git(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True)
records=[
 ('doors/as-recorded-console-DOOR-4645.md','6fd2de589f4eeffa71614575296e0aab18ac3530d56f33b6da6d47f51fe45045'),
 ('doors/as-recorded-console-DOOR-4651.md','97a07b531050116b48695d45a04edf85f0000be33450353f08588c458adef1fc'),
 ('doors/as-recorded-console-DOOR-4645.manifest.json','ea86f91d19b8f5cc47260c27c0aabd23e242d6523f1d169fea62a57e0288ec08'),
 ('doors/as-recorded-console-DOOR-4651-manifest.json','af2be30d3d920fd0bb977ee056638901431af04353767f4917cd174a4f826ac5'),
]
files={Path(__file__)}
for rel,h in records:
 p=s/rel;assert sha(p)==h,(rel,sha(p));files.add(p)
review_counts=[]
for rel,_ in records[2:]:
 m=json.loads((s/rel).read_text());entries=m['artifacts']+m.get('inputs',[])
 for e in entries:
  p=Path(e['path']);assert p.is_relative_to(s) and p.is_file() and p.stat().st_size==e['bytes'] and sha(p)==e['sha256'],e;files.add(p)
 for e in m.get('immutable_sources',[])+m.get('authority_source_receipts',[]):
  path=e.get('path',e.get('git_path'));ref=e['commit']+':'+path
  raw=subprocess.check_output(['git','-C',str(w),'show',ref]);assert len(raw)==e['bytes'] and hashlib.sha256(raw).hexdigest()==e['sha256'] and git('rev-parse',ref).strip()==e['blob'],e
 review_counts.append({'manifest':rel,'artifacts':len(m['artifacts']),'inputs':len(m.get('inputs',[])),'source_receipts':len(m.get('immutable_sources',[])),'authority_receipts':len(m.get('authority_source_receipts',[]))})
original=s/'doors/as-recorded-console-DOOR-4651.before-case-count-correction.md';assert sha(original)=='dd29c93aa059d5e7f8bcd7cec80ec3ea5c537b3164388f6a71482ecd38b4ac8c' and (s/records[1][0]).read_bytes().startswith(original.read_bytes())
a=s/'doors/as-recorded-console-DOOR-4651-artifacts';closure=json.loads((a/'closure.json').read_text());rerun=json.loads((a/'independent-probes-r2/result.json').read_text());conservation=json.loads((a/'final-conservation.json').read_text())
assert len(closure['commands'])==7 and all(r['reaped'] and r['group_gone'] and not r['timed_out'] for r in closure['commands'])
assert {r['name']:r['returncode'] for r in closure['commands']}=={'predecessor-red':1,'final-ledger':0,'independent-probes':1,'console-static':0,'map':0,'all-five':0,'diff':0}
assert len(closure['owned_links_removed'])==218 and not closure['remaining_owned_links'] and closure['real_target_retained']
assert rerun['returncode']==0 and rerun['reaped'] and rerun['group_gone'] and rerun['owned_links_removed']==109 and not rerun['remaining_owned_links'] and rerun['real_target_retained']
assert conservation['head']==head and conservation['tree']==tree and conservation['worktree_source_matches_frozen'] and conservation['independent_r2_only_matcher_changed'] and not conservation['remaining_harness_symlinks']
assert all(not Path(p).exists() and not Path(p).is_symlink() for p in closure['owned_links_removed'])
prior=json.loads((s/'reviewed-local-integration-r14-green-parent-closure-audit.json').read_text());assert prior['oracle_exit']==0 and prior['all_observed_absent'] and prior['ports_free'] and prior['source_clean']
browser=json.loads((s/'ledger-cutoff-browser-r1/server-result.json').read_text());port=json.loads((s/'ledger-cutoff-browser-r1/port-followup.json').read_text());assert browser['reaped'] and browser['owned_group_gone'] and browser['owned_links_removed'] and port['bind_reuse_False'] is True
assert git('rev-parse','HEAD').strip()==base and not git('status','--porcelain')
subprocess.run(['git','-C',str(w),'merge-base','--is-ancestor',base,head],check=True,capture_output=True)
assert set(git('diff','--name-only',base,head).splitlines())=={'web/src/console/Ledger.tsx','web/src/console/Ledger.test.tsx','web/src/console/console-shell.css'}
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST');p=c/'exchange/PRESUMED_RULINGS.md';assert '## PR-78 ' not in p.read_text()
with p.open('a') as f:f.write(f'''\n## PR-78 — {t} — full oracle on exact twice-reviewed Ledger UI R15\n\n- **Question:** How should the bounded stored-time Ledger control receive full integration evidence after its two independent implementation/copy signatures?\n- **Assumed decision:** Root selects exact {head}, tree {tree}, on a new W4 codex/reviewed-local-integration-r15 branch from preserved R14. This is the same reviewed descendant, with no cherry-pick, conflict or product merge. Release one separately named oracle run through the existing controller mechanism after exact-name and port preflight.\n- **Reasoning and evidence:** T2 near evidence-truth; no real-use cliff in fictional verification. Whole 18,006-byte second review and 20,672-byte corrected primary review read; original primary report/count error retained with append-only correction. Both independently classify exact copy under ruling100 and find bounded implementation SAFE. Primary independently measured three predecessor RED, final42 PASS, separate19 PASS after a preserved checker-query correction, static53/map/all-five/diff PASS; all eight groups and owned links closed. Root369 frontend/builds and disclosed fictional browser evidence remain separate. No D10 admission or new instrument exists. Only three frontend paths differ from R14; all backend/sealed/instrument bytes unchanged.\n- **Reversal cost:** New local ref and new runtime/evidence only; prior refs and every original failure/report remain. Existing fictional local test image and an owned dependency link to W1; no installation, external provider or real data. No ledger/E* status, fullAC9/history, production or examination-readiness promotion.\n- **Undo path:** Retain RED and investigate before any additive repair; no reset, amend, history rewrite or blind rerun. Root alone owns workers0/1–6/7000 and fixed scratch during oracle; preflight names absent/ports free, 350ms exact-ID/Created/volume observations, positive closure afterward. No competing DB until closure. The separate next-capability investigation is source/report only. PR76/PR63, external sequencing, token/maintenance, founder/sealed/vault and all real-use holds remain.\n''')
subprocess.run(['git','-C',str(w),'switch','-c','codex/reviewed-local-integration-r15',head],check=True,capture_output=True)
assert not git('status','--porcelain') and git('rev-parse','HEAD^{tree}').strip()==tree
derivation=[]
for old,new in [('run-reviewed-integration-r14.py','run-reviewed-integration-r15.py'),('invoke-r14-fulloracle.py','invoke-r15-fulloracle.py')]:
 src=s/old;dst=s/new;assert not dst.exists();dst.write_text(src.read_text().replace('r14','r15').replace(base,head));files.add(dst);derivation.append({'source':old,'target':new,'source_sha256':sha(src),'target_sha256':sha(dst),'changes':'labels and exact source pin only'})
q=s/'r15-oracle-wrapper-derivation.json';q.write_text(json.dumps(derivation,indent=2)+'\n');files.add(q)
proof=json.loads((s/'integration-r14-independent-reviews-read.json').read_text())
for e in proof['reports']:assert sha(Path(e['path']))==e['sha256']
proof.update(source=head,recorded=datetime.now(timezone.utc).isoformat(),limits='Exact twice-reviewed Ledger descendant selected as R15; both whole feature/copy signatures and append-only primary case-count correction read and verified. Historical ordinary/bypass signatures unchanged; no new instrument edit. Actual frontend/static/fictional-browser observations and all finite closures remain qualified. One new fulloracle release, not invocation/result. No new admission or external act; all holds remain.')
for rel,_ in records[:2]:
 r=s/rel;proof['reports'].append({'path':str(r),'bytes':r.stat().st_size,'sha256':sha(r)})
q=s/'integration-r15-independent-reviews-read.json';q.write_text(json.dumps(proof,indent=2)+'\n');files.add(q)
q=s/'local-integration-r15-head.txt';q.write_text(head+'\n');files.add(q)
inv=json.loads((s/'local-integration-inventory-r14.json').read_text());picks=git('rev-list','--reverse',base+'..'+head).splitlines();assert len(picks)==2
inv['units'].append({'unit':'bounded-as-recorded-console-pr77','source_tip':head,'picks':picks});inv.update(preserved_integration_parent=base,verification_head=head,source_boundary='Exact independently reviewed descendant selected; no product merge. Original RED, static failure and checker-query/count corrections retained.')
q=s/'local-integration-inventory-r15.json';q.write_text(json.dumps(inv,indent=2)+'\n');files.add(q)
counts={'units':len(inv['units']),'source_picks':len({p for u in inv['units'] for p in u['picks']}),'ancestor_commits':int(git('rev-list','--count',inv['base']+'..'+head))}
for f in sorted(files):
 dest=c/prefix/f.relative_to(s)
 if f.suffix=='.png':dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,dest);assert sha(f)==sha(dest)
 else:subprocess.run(['python3',str(s/'copy-report.py'),str(f),str(prefix/f.relative_to(s)),str(c)],check=True,capture_output=True)
d=c/'exchange/DOCKET-2026-09-26.md'
with d.open('a') as f:
 f.write(f'- ({t}) **Whole two PR77 feature/copy SAFE accounts preserved**. Read18,006-byte4645 and20,672-byte4651 accounts fully, including append-only correction:42 runtime cases=21 incumbent+21 new. Original19,142-byte account/manifest remain byte-preserved. All reported artifacts/inputs and9 source+2 authority receipts verify; exact final source and copy independently signed. Primary3 predecessor RED/42+19+53 PASS and static map/all-five/diff, original probe matcher error retained; eight groups and218+109 owned links closed. Root browser immediate bindfalse/later positive closure remain distinct. No new D10/ledger/history/production admission.\n')
 f.write(f'- ({t}) **Exact reviewed Ledger R15 full oracle released**. W4 new branch at {head}; derived {counts["units"]} units, {counts["source_picks"]} source picks, {counts["ancestor_commits"]} ancestor commits. Same reviewed descendant with no source merge; wrapper changes only labels/pin. Sole root full-oracle lease after all other runtime closure, invocation and result still unknown. Next investigation remains source-only; PR76 and every other hold survive.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:f.write(f'|4651/4645/root · PR77 two SAFE accounts and R15 release|{t}|GPT-6 Astra high/xhigh(requested/inherited)|unavailable|unavailable|Whole reports and manifests verified; independent42+19+53, three actual predecessor failures, metadata correction retained|20 distinct children unchanged; root owns sole full-oracle lease|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'at':t,'head':head,'counts':counts,'review_manifest_counts':review_counts,'copied_original_paths':len(files),'docket_lines':len(d.read_text().splitlines())}))
