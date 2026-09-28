*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import json,hashlib,subprocess,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
files=[s/x for x in ['audit-r9-replay-and-preserve-raw.py','reviewed-r9-stage1-parent-audit.json','reviewed-r9-stage1-replay.log','reviewed-r9-stage1-replay-resources.jsonl','reviewed-r9-stage1-replay-closure.json','record-pr56-and-r9-replay.py','record-r9-replay-and-namespace.py','briefs/stranger-namespace-DOOR-4645.md']]
r=s/'makers/stranger-namespace-MAKER-4651.md';assert r.stat().st_size==10372 and hashlib.sha256(r.read_bytes()).hexdigest()=='909ca41591267e66a7cf346c0fd16ee715b2efb71f509c697077d00780020921';files.append(r)
m=s/'makers/stranger-namespace-MAKER-4651-artifacts/manifest.json';assert hashlib.sha256(m.read_bytes()).hexdigest()=='9ad45bc1c87347d2e877099737429234394ad2db9d66733ead938a63938a4ebf';files.append(m)
rows=json.loads(m.read_text());assert len(rows)==25
for e in rows:
 p=Path(e['path']);assert p.stat().st_size==e['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==e['sha256'];files.append(p)
out=s/'reviewed-r9-stage1-replay';a=json.loads((s/'reviewed-r9-stage1-parent-audit.json').read_text());assert a['replay_exit']==0 and a['unchanged_stage1_raw_validator_passed'] and a['all_observed_absent'] and a['ports_free'] and a['source_clean']
derivatives=[]
for p in files+sorted(p for p in out.rglob('*') if p.is_file()):
 dest=c/prefix/p.relative_to(s);subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(dest.relative_to(c)),str(c)],check=True,capture_output=True)
 if p.is_relative_to(out):
  raw=p.read_bytes();derived=dest.read_bytes();derivatives.append({'path':str(p.relative_to(out)),'original_bytes':len(raw),'original_sha256':hashlib.sha256(raw).hexdigest(),'repository_bytes':len(derived),'repository_sha256':hashlib.sha256(derived).hexdigest(),'byte_identical':raw==derived})
mp=s/'reviewed-r9-stage1-repository-derivatives.json';assert not mp.exists();mp.write_text(json.dumps({'source':a['source'],'run_id':a['run_id'],'transform':'unchanged copy-report.py disclosed account/address redaction','original_stage1_revalidation_from_this_copy':False,'private_original_archive':'see reviewed-r9-stage1-parent-audit.json; original set byte-verified separately','files':derivatives,'limits':'Repository copies are derivatives. Original complete-files digests stay original and are not recomputed to bless transformed copies. Original Stage1 passed at exact R9; full ceremony still false.'},indent=2)+'\n');subprocess.run(['python3',str(s/'copy-report.py'),str(mp),str(prefix/mp.name),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
 f.write(f'- ({t}) **R9 fresh Stage1 complete and original bytes revalidated/preserved**. Exact{a["source"]}, run{a["run_id"]}, finished{a["finished"]};6tests107.932sOK, wrapper{a["elapsed_seconds"]}s/exit0.70events19blobs89complete digests verified,10 originalresponses14 originalCLI10originalverified; unchanged raw validator passed with no original mutation. Five observed IDs/fivevolumes10 positiveabsencechecks, ports/sourceclean; descendantclosure unmeasured andceremonyfalse. Private byte-identical archive contains{len(derivatives)}files; separate repository derivatives change{sum(not e["byte_identical"] for e in derivatives)}files under unchangedcopy routine, identitiesmapped. R8 failedattemptunchanged. Root runtime reservation released; no other lease automatically granted.\n')
 f.write(f'- ({t}) **PR56 cure maker4650 actually dispatched**. Saved wholebrief followed up after14:32:36PR56record; source/syntheticonly, exactoriginalb020 preserved; noDB/dependency/runtimelease. Ordinary4645 willrecheck afterfreeze; sourcecorrection notbychecker.\n')
 f.write(f'- ({t}) **PR55 PhaseA wholemaker handback read and copied**. Exact24438a0fbbb0a73fbee6b84e607e085f858b1b65, fourpaths507+/1-,10372bytewholeaccount25companionsverified;15pure/static tests28.820s andallfive/map/diff0. Noactualnamespace/runtimequalification. Separate unimplemented deterministic-handshake proposalread; PhaseBstillheld. Source-first ordinarybrief prepared, dispatchnotyetclaimed.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
 for who,detail in [('root','R9 replay6/107.932s, wrapper109.76812737499131s;89capturefiles10absencechecks; raw revalidated'),('4650','PR56 cure actual dispatch; source/synthetic only'),('4651','PR55 PhaseA handback10372bytes25companions;15/28.820s source/pure only')]:f.write(f'|{who}|{t}|GPT-6 Astra xhigh root/high children(requested)|unavailable|unavailable|{detail}|20distinctchildren unchanged; no admission or externalact|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md');print(json.dumps({'recorded':t,'whole_companions':len(files),'raw_derivatives':len(derivatives),'changed_derivatives':sum(not e['byte_identical'] for e in derivatives),'docket_lines':len((c/'exchange/DOCKET-2026-09-26.md').read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
