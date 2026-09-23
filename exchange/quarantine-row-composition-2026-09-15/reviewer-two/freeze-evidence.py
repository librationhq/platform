from pathlib import Path
import hashlib,json,subprocess,shutil
ROOT=Path.cwd();P=ROOT/'exchange/quarantine-row-composition-2026-09-15';O=P/'reviewer-two';S=ROOT/'exchange/quarantine-review-binding-2026-09-15/server-candidate'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads((P/'source-manifest.json').read_text());sm=json.loads((S/'source-manifest.json').read_text());row=ROOT/'exchange/console-row-validation-2026-09-15';rm=json.loads((row/'source-manifest.json').read_text())
for rel,e in m['submitted_files'].items():assert sha(P/'candidate'/rel)==e['candidate_sha256']
compiled=0
for rel,e in sm['files'].items():
 p=ROOT/e['candidate_path'];assert sha(p)==e['candidate_sha256']
 if rel.endswith('.py'):compile(p.read_text(),str(p),'exec');compiled+=1
recon=O/'client-own';recon.mkdir()
for rel in m['composition_targets']:
 if rel in rm['submitted_files']:
  p=row/'candidate'/rel;assert sha(p)==rm['submitted_files'][rel]['candidate_sha256'];dst=recon/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
r=subprocess.run(['patch','-p1','--batch','--fuzz=0','-i',str(P/'own-delta.patch')],cwd=recon,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
(O/'client-own.txt').write_text(r.stdout);assert r.returncode==0 and 'offset' not in r.stdout and 'fuzz' not in r.stdout,r.stdout
for rel in m['composition_targets']:assert sha(recon/rel)==m['submitted_files'][rel]['candidate_sha256']
contracts=json.loads((row/'inputs.json').read_text())['read_contracts']
for rel,h in contracts.items():assert sha(ROOT/rel)==h
pg1=json.loads((O/'independent-result.json').read_text());pg2=json.loads((O/'overflow-control-result.json').read_text());assert pg1['absent_after'] and pg2['absent_after']
files=['prepare.py','source-bindings.json','client-cumulative.txt','client-own.txt','server-cumulative.txt','server-own.txt','client-independent.txt','client-final-probes.txt','client-wire-corrected.txt','client-qualified-selection.txt','types.txt','types-final.txt','ReviewerTwo-first.test.tsx','WireAndRows-first.test.ts','web/src/console/ReviewerTwo.test.tsx','web/src/console/WireAndRowsIndependent.test.ts','web/src/console/actualServerWire.ts','web/vitest.config.mjs','web/tsconfig.json','pg_probe.py','pg_probe_v2.py','run_pg.py','run_pg_v2.py','pg-tests.txt','pg-overflow-control.txt','independent-inputs.json','independent-result.json','overflow-control-inputs.json','overflow-control-result.json','actual-server-wire.json']
v={'client_subject':{n:sha(P/n) for n in ['README.md','source-manifest.json','candidate.patch','own-delta.patch']},'server_subject':{n:sha(S/n) for n in ['README.md','source-manifest.json','candidate.patch','own-delta.patch']},'all_sources_reverified':{'client_composition':69,'server':35,'server_python_compiled':compiled},'patches':'Four exact reconstructions; all respective target hashes match, zero fuzz and no offset.','read_contracts':contracts,'client':{'final_selected':62,'passed':61,'failed':1,'strict_types_exit':0,'own_methods':8,'maintained_parser_methods':54,'controlling_finding':'Retained Current lane is old review state after fresh current row changed; P2 temporal copy.'},'postgres':{'first_run':{'tests':6,'passed':5,'failed':1,'failure':'Reviewer fixture added nonexistent ADMISSION member_sms key; not a candidate defect. Original source/log preserved.'},'corrected_overflow_run':{'tests':1,'passed':1,'failed':0,'cause_correction':'20 actual ordinary admissions filled unverified_per_window before final; full snapshot restored after verified overflow failure.'},'final_distinct_methods_passed_across_runs':6,'independent_novel':4,'selected_maintained':2,'owned_worker':4312,'loopback_port':9813,'image':'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a','caps':'1GiB/2CPU/256PIDs; no pull','cleanup_both':True},'reviewer_fixture_disclosures':['First wire/row field-removal probe reinserted the removed page_id; its failed source/log remain. Corrected probe creates distinct row identity before removing each field. Final62 selection preserves the genuine temporal failure.','Initial lower-case consoleRows.test.ts config did not select case-sensitive ConsoleRows.test.ts; final config and62-method run select all22 maintained row-parser methods.','First DOM probe unused within import was removed before strict types; original probe remains. All functional assertions unchanged.','Server first import-path lookup assumed candidate/ and runner run_owned.py; both absent; corrected actual files/ and run.py used.'], 'evidence':{n:sha(O/n) for n in files}}
(O/'verification.json').write_text(json.dumps(v,indent=2)+'\n')
print('verification',sha(O/'verification.json'))
for n in ['client-qualified-selection.txt','pg-tests.txt','pg-overflow-control.txt','web/src/console/ReviewerTwo.test.tsx','actual-server-wire.json']:print(n,sha(O/n))
