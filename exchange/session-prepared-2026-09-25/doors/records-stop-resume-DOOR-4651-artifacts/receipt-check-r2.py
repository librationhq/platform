*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import json,hashlib
S=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad');A=Path(__file__).parent
def sha(b):return hashlib.sha256(b).hexdigest()
rows=[]
for n in ['deflection-channel-predecessor-r1/result.json','deflection-channel-whole-r1/result.json','deflection-channel-regressions-r1/result.json','doors/deflection-channel-BYPASS-4651-artifacts/runtime-r1/result.json','doors/deflection-channel-BYPASS-4651-artifacts/runtime-c1-r2/result.json']:
 r=json.loads((S/n).read_text());ids=set(r['observed']);vols={v for e in r['observed'].values() for v in e['volumes']};closed={(e['kind'],e['id']) for e in r['cleanup']}
 assert closed=={('container',i) for i in ids}|{('volume',v) for v in vols};assert all(e['absent'] for e in r['cleanup']);assert r['reaped'] and r['group_gone'] and not r['timeout'] and not r['observer_errors'] and r['source_unchanged'] and r['port_free_after']
 rows.append({'path':str(S/n),'sha256':sha((S/n).read_bytes()),'containers':len(ids),'volumes':len(vols),'positive_absence_identities':len(closed),'exit':r['child_returncode'],'reaped_group_gone_source_conserved_port_free':True})
n='doors/deflection-channel-ORDINARY-DOOR-4645-runtime-audit.json';o=json.loads((S/n).read_text())
ordinary=[]
for x in o['runs']:
 r=x['receipt'];assert r['reaped'] and r['group_gone'] and not r['timeout'] and not r['observer_errors'] and r['source_clean_unchanged'] and r['port_free_after'] and r['name_absent_after'];assert len(r['closure'])==2 and all(e['absent'] for e in r['closure'])
 ordinary.append({'kind':x['kind'],'tests':x['tests'],'returncode':r['returncode'],'positive_absence_records':len(r['closure']),'all_recorded_closure_flags':True})
b=json.loads((S/'doors/deflection-channel-BYPASS-4651-artifacts/runtime-r1/summary.json').read_text());assert len(b['results'])==9 and sum(x['tests_run'] for x in b['results'])==33 and not b['all_expected'];assert all(x['expected_observation'] for x in b['results'][2:8]);assert not b['results'][-1]['expected_observation']
# Prefixes checked from existing manifest declarations only; no referenced product/held source is opened.
prefixes=[]
for n in ['makers/governed-handoff-frontier-4650-final-manifest.json','doors/records-r14-r15-DOOR-4651.r2.manifest.json']:
 m=json.loads((S/n).read_text());e=m['report'];raw=Path(e['path']).read_bytes();assert sha(raw)==e['sha256'] and len(raw)==e['bytes']
 if 'preserved_prefix_bytes' in e:assert sha(raw[:e['preserved_prefix_bytes']])==e['preserved_prefix_sha256'];prefixes.append({'path':e['path'],'prefix_bytes':e['preserved_prefix_bytes'],'matches':True})
 else:
  old=m['manifest_stage_clarification']['original_report'];oldraw=Path(old['path']).read_bytes();assert sha(oldraw)==old['sha256'] and raw.startswith(oldraw);prefixes.append({'path':e['path'],'prefix_bytes':len(oldraw),'matches':True})
raw=(S/'makers/deflection-channel-ROOT.md').read_bytes();initial=(S/'doors/deflection-channel-BYPASS-4651-artifacts/maker-initial-prefix.md').read_bytes();assert raw.startswith(initial);prefixes.append({'path':str(S/'makers/deflection-channel-ROOT.md'),'prefix_bytes':len(initial),'matches':True})
out={'stage':'corrected receipt summary after local NameError','checks':rows,'ordinary_runs':ordinary,'retained_report_prefixes':prefixes,'r1_nine_runs_33_tests_original_failure_preserved':True,'r1_six_fault_observations_not_rerun':True,'limits':'Recorded observations only. No current host inspection, resource acquisition, project imports or test runs. No universal closure or whole underlying source-reading claim.'}
(A/'recorded-runtime-closure-checks.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
