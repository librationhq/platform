*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import json,hashlib,subprocess,sys,os
sys.dont_write_bytecode=True
E=Path(__file__).parent;S=E.parents[1];raw=S/'reviewed-r8-stage1-replay';W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');sys.path.insert(0,str(W))
from packages.spine.tests import stranger_capture as cap
sha=lambda b:hashlib.sha256(b).hexdigest()
files={p.relative_to(raw).as_posix():{'bytes':len(p.read_bytes()),'sha256':sha(p.read_bytes())} for p in sorted(raw.rglob('*')) if p.is_file()}
(E/'original-failed-replay-file-identities.json').write_text(json.dumps(files,indent=2)+'\n');r=json.loads((raw/'result.json').read_bytes())
for n,h in r['partial_files'].items():assert sha((raw/'capture'/n).read_bytes())==h,n
records=[]; actual=[]
for p in sorted((raw/'capture').glob('event-*.json')):
 e=json.loads(p.read_bytes())
 if e['kind']!='original-cli':continue
 d=e['data'];line=cap.verifier_verdict(d['stdout'],d['returncode'],d['expected_returncode']);records.append({'event':p.name,'label':d['label'],'returncode':d['returncode'],'conclusion':line,'raw_stdout_sha256':sha(d['stdout'].encode())})
 if d['label'] not in ('honest-ess.json','planted.json'):continue
 directory=E/('published-'+d['label'].split('.')[0]);directory.mkdir()
 for name,key in [('input.json','body'),('public-ca.crt','ca'),('openssl-ess','shim')]:
  b=(raw/'capture'/d[key]['$blob']).read_bytes();assert sha(b)==d[key]['sha256'];(directory/name).write_bytes(b)
 (directory/'openssl-ess').chmod(0o700)
 argv=[sys.executable,str(W/'verifier/verify_libration_export.py'),str(directory/'input.json'),'--ca',str(directory/'public-ca.crt'),'--openssl',str(directory/'openssl-ess'),'--explain','--head',d['head']]
 env={k:os.environ[k] for k in ('PATH','TMPDIR') if k in os.environ};env['PYTHONDONTWRITEBYTECODE']='1'
 p2=subprocess.run(argv,env=env,capture_output=True,text=True,timeout=30)
 (directory/'stdout.txt').write_text(p2.stdout);(directory/'stderr.txt').write_text(p2.stderr)
 conclusion=cap.verifier_verdict(p2.stdout,p2.returncode,d['expected_returncode'])
 actual.append({'argv':argv,'timeout':30,'environment':env,'exit':p2.returncode,'expected':d['expected_returncode'],'conclusion':conclusion,'stdout_sha256':sha(p2.stdout.encode()),'stderr_sha256':sha(p2.stderr.encode()),'scope':'new bounded published-verifier process using byte-identical retained fictional control/CA/shim; new paths/results, not original replay or TSA acquisition'})
assert len(records)==14 and len(actual)==2
assert files=={p.relative_to(raw).as_posix():{'bytes':len(p.read_bytes()),'sha256':sha(p.read_bytes())} for p in sorted(raw.rglob('*')) if p.is_file()}
(E/'retained-material-results.json').write_text(json.dumps({'original_replay_still_failed':r['evidence_complete'] is False,'original_files_unchanged':len(files),'verified_partial_digests':len(r['partial_files']),'retained_14_controls':records,'new_published_invocations':actual},indent=2)+'\n')
print(json.dumps({'retained_controls_recognized':len(records),'partial_digests':len(r['partial_files']),'original_files_unchanged':len(files),'new_invocations':[{'exit':a['exit'],'conclusion':a['conclusion']} for a in actual]},indent=2))
