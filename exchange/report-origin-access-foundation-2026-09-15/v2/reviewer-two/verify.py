"""Finite exact ancestry reconstruction and evidence preservation."""
import hashlib
import json
from pathlib import Path
import subprocess

HERE=Path(__file__).resolve().parent
SUBJECT=HERE.parent
PARENT=SUBJECT.parent
ROOT=SUBJECT.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(SUBJECT/'source-manifest.json')=='49fa010fec4dd986d902fece90dc98b458c0325f2f18738da55ff93d48592d58'
assert sha(SUBJECT/'README.md')=='b16d19bbd5dc2a196319974a85026d7b613e4fc2de4da6ff4954ffe494d06c58'
m=json.loads((SUBJECT/'source-manifest.json').read_text())
old=json.loads((PARENT/'source-manifest.json').read_text())
for n,d in m['base'].items():assert sha(ROOT/n)==d
for n,d in m['references'].items():assert sha(ROOT/n)==d
for n,d in m['evidence'].items():assert sha(SUBJECT/n)==d
compiled=0
for files in (m['historical_base_files'],m['files']):
    for n,e in files.items():
        p=ROOT/e['candidate_path'];assert sha(p)==e['candidate_sha256'],n
        if n.endswith('.py'):compile(p.read_text(),n,'exec');compiled+=1
for n in ('packages/spine/tests/test_report_origin.py','packages/spine/tests/test_console.py'):
    assert m['files'][n]['candidate_sha256']==old['files'][n]['candidate_sha256']
checks=[]
for name,targets in [('own-delta.patch',list(m['files'])),
                     ('v2-only.patch',['db/migrations/0131_report_origins_do_not_move.sql','packages/spine/tests/test_report_visits.py'])]:
    assert sha(SUBJECT/name)==m['patches'][name]
    dest=HERE/('reconstructed-'+name.removesuffix('.patch'));dest.mkdir()
    for n in targets:
        p=dest/n;p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes((ROOT/m['files'][n]['candidate_path']).read_bytes())
    captures=[]
    for reverse in (True,False):
        cmd=['patch','--batch','--fuzz=0','-p1','-i',str(SUBJECT/name)]
        if reverse:cmd.append('-R')
        result=subprocess.run(cmd,cwd=dest,text=True,capture_output=True)
        captures.append({'reverse':reverse,'exit':result.returncode,'stdout':result.stdout,'stderr':result.stderr})
        assert result.returncode==0 and 'offset' not in result.stdout.lower() and 'with fuzz' not in result.stdout.lower()
        for n in targets:
            if not reverse:expected=m['files'][n]['candidate_sha256']
            elif name=='own-delta.patch':expected=m['files'][n]['source_sha256']
            else:expected=old['files'].get(n,{}).get('candidate_sha256')
            actual=sha(dest/n) if (dest/n).exists() else None
            assert actual==expected,(name,n,reverse)
    (HERE/(name+'.json')).write_text(json.dumps(captures,indent=2)+'\n')
    checks.append({'patch':name,'targets':len(targets),'reverse_forward_exact':True,'zero_offset_fuzz':True})
assert sha(SUBJECT/'replayed/probes.py')==sha(PARENT/'reviewer-two/probes.py')=='8ede51eb3bdd665fce27695010612a637a9884b38f39356e72c66da40474ae4b'
assert sha(PARENT/'reviewer-two/REPORT.md')=='017cbc4e4d224a3c21db87567f95d02a22520e360381f0cb44515460be162bfa'
port=json.loads((SUBJECT/'portability-02/portability.json').read_text())
assert port['complete_migration_error']['sqlstate']=='42501'
assert port['complete_migration_error']['message']=='must be owner of table tenants'
assert port['installed'] is False and port['after_attempt']==[False,None,None,0]
assert port['event_triggers_before']==port['event_triggers_after']
out={'manifest_sha256':sha(SUBJECT/'source-manifest.json'),'own_sources':4,'parent_sources':len(m['historical_base_files']),
    'python_compile_count':compiled,'preserved_evidence_count':len(m['evidence']),'patch_checks':checks,
    'original_multihop_probe_unchanged':True,'original_refusal_unchanged':True,
    'inherited_origin_and_console_tests_unchanged':True,
    'known_complete_narrow_owner_install':'FAILED42501 at existing tenants RI hardener; maker capture/source inspected, not rerun',
    'subject_hashes':{n:sha(SUBJECT/n) for n in ('README.md','source-manifest.json','own-delta.patch','v2-only.patch')}}
(HERE/'source-verification.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
