from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, subprocess

s=Path(__file__).parent
def digest(b): return hashlib.sha256(b).hexdigest()
def verify_file(e):
    b=Path(e['path']).read_bytes()
    assert len(b)==e['bytes'] and digest(b)==e['sha256'], e['path']
    return b
def blob(repo, commit, path):
    assert not any(x in path for x in ['sheets/', 'founder-lane/', 'sealed-lane/', 'DOSSIER', 'crucible/ANSWERS', '.env'])
    return subprocess.check_output(['git','-C',repo,'show',commit+':'+path])

m=json.loads((s/'doors/records-r14-r15-DOOR-4651.r2.manifest.json').read_text())
report=verify_file(m['report'])
for e in m['artifacts']+m['additional_originals']: verify_file(e)
clar=m['manifest_stage_clarification']
for k,v in clar.items():
    if isinstance(v,dict) and 'sha256' in v: verify_file(v)
assert report.startswith(verify_file(clar['original_report']))
assert verify_file(clar['original_manifest'])==verify_file(clar['untouched_original_manifest'])
recon=json.loads(verify_file(clar['final_reconciliation']))
by_path={r['path']:r for r in recon['rows']}
assert len(by_path)==len(m['immutable_input_pairs'])==334
initial_false=[]
for e in m['immutable_input_pairs']:
    raw=Path(e['original_path']).read_bytes()
    copy=blob(m['source']['repository'],e['git_commit'],e['path'])
    assert (len(raw),digest(raw))==(e['raw_bytes'],e['raw_sha256']), e['path']
    assert (len(copy),digest(copy))==(e['copy_bytes'],e['copy_sha256']), e['path']
    r=by_path[e['path']];f=e['final_reconciliation']
    assert e['comparison_stage']=='final_reconciliation'
    assert e['body_exact_declared_transform'] and e['disclosure_counts_match']
    assert r['matches'] and r['disclosure_counts_match'] and f['matches'] and f['disclosure_counts_match']
    assert f['source_sha256']==clar['final_reconciliation']['sha256'] and f['row_path']==e['path']
    assert (r['copy_sha256'],r['original_sha256'])==(e['copy_sha256'],e['raw_sha256'])
    assert e['account_occurrences']==r['account_count']==f['account_count']
    assert e['vendor_occurrences']==r['vendor_count']==f['vendor_count']
    if not e['initial_comparison']['body_exact_declared_transform']: initial_false.append(e['path'])
assert len(initial_false)==clar['affected_vendor_rows']==7
for e in m['modified_record_inputs']:
    old=blob(m['source']['repository'],m['source']['base'],e['path'])
    new=blob(m['source']['repository'],m['source']['head'],e['path'])
    assert (len(old),digest(old))==(e['old_bytes'],e['old_sha256'])
    assert (len(new),digest(new))==(e['new_bytes'],e['new_sha256'])
    assert new.startswith(old) and e['prefix']
records={'at':datetime.now(timezone.utc).isoformat(),'manifest':str(s/'doors/records-r14-r15-DOOR-4651.r2.manifest.json'),'manifest_sha256':digest((s/'doors/records-r14-r15-DOOR-4651.r2.manifest.json').read_bytes()),'report':m['report'],'report_and_companions_originals_verified':1+len(m['artifacts'])+len(m['additional_originals']),'immutable_pairs':334,'final_reconciliation_rows_all_bound':True,'initial_false_rows_preserved':initial_false,'record_prefixes_verified':len(m['modified_record_inputs']),'original_report_prefix_and_manifest_conserved':True,'scope':'Byte/provenance reconciliation only; whole final report previously read by parent; no new feature signature or runtime.'}
(s/'records-r14-r15-parent-final-audit.json').write_text(json.dumps(records,indent=2)+'\n')

g=json.loads((s/'makers/governed-handoff-frontier-4650-final-manifest.json').read_text())
gr=verify_file(g['report']);verify_file(g['prior_manifest'])
assert digest(gr[:g['report']['preserved_prefix_bytes']])==g['report']['preserved_prefix_sha256']
for e in g['inputs']:
    b=blob(e['repository'],e['commit'],e['path']) if 'repository' in e else Path(e['path']).read_bytes()
    assert len(b)==e['bytes'] and digest(b)==e['sha256'],e['path']
    if 'repository' in e:
        obj=subprocess.check_output(['git','-C',e['repository'],'rev-parse',e['commit']+':'+e['path']],text=True).strip()
        assert obj==e['git_blob']
assert len(g['inputs'])==g['input_count']==35
proposal={'at':datetime.now(timezone.utc).isoformat(),'report':g['report'],'final_manifest_sha256':digest((s/'makers/governed-handoff-frontier-4650-final-manifest.json').read_bytes()),'inputs_verified':35,'original_prefix_verified':True,'whole_report_read_by_parent':True,'parent_authority_read_scope':'ARCHITECTURE5.7/5.8 selected paragraphs; rulings72/100; migration0091 and0002 standing-command precedent. One combined tool output truncated in0002 lines5-18; no full source read claim.','disposition':'Completed source-only proposal saved as NEXT. Founder finish-and-stop instruction: no independent design dispatch, presumed implementation act, schema vocabulary approval or source/runtime task started.'}
(s/'governed-handoff-frontier-parent-stop-audit.json').write_text(json.dumps(proposal,indent=2)+'\n')
print(json.dumps({'records':records,'proposal':proposal},indent=2))
