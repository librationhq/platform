*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Worker4645-only accounting around real db_util and ordinary unittest."""
import atexit,importlib.util,json,os,socket,subprocess,sys,time,unittest
from pathlib import Path
os.environ['SPINE_TEST_WORKER']='4645';os.environ['PYTHONDONTWRITEBYTECODE']='1';sys.dont_write_bytecode=True
W=Path('~/.codex/worktrees/records-part14/Libration AI Platform');O=Path(__file__).parent
sys.path.insert(0,str(W));os.chdir(W)
from packages.spine.tests import db_util
assert db_util.CONTAINER=='spine-intake-test-pg-4645' and db_util.PORT==10146
phase=sys.argv[1];records=[];owned={};volume_ids=set();start=time.monotonic()
def journal():
 (O/(phase+'-resources.json')).write_text(json.dumps(dict(phase=phase,owned=owned,volumes=sorted(volume_ids),records=records),indent=2)+'\n')
def docker(*args):
 r=subprocess.run(['docker',*args],capture_output=True,text=True,timeout=60);records.append(dict(argv=['docker',*args],exit=r.returncode,stdout=r.stdout,stderr=r.stderr));journal();return r
def inspect_name():
 r=docker('inspect',db_util.CONTAINER)
 if r.returncode:
  assert 'no such object' in r.stderr.lower() or 'no such container' in r.stderr.lower(),r.stderr
  return None
 return json.loads(r.stdout)[0]
def port_free():
 with socket.socket() as sock:sock.bind(('127.0.0.1',10146))
 records.append(dict(port=10146,bind_free=True));journal()
assert inspect_name() is None,'leased name occupied; no removal';port_free()
original=db_util._run

def remember(obj):
 owned[obj['Id']]=dict(name=obj['Name'],volumes=[m['Name'] for m in obj['Mounts'] if m['Type']=='volume']);volume_ids.update(owned[obj['Id']]['volumes']);journal()
def cleanup():
 obj=inspect_name()
 if obj:
  assert obj['Id'] in owned,'refuse unknown resource removal'
  r=docker('rm','-f','-v',obj['Id']);assert r.returncode==0,r.stderr
 for ident in owned:
  r=docker('inspect',ident);assert r.returncode and ('no such object' in r.stderr.lower() or 'no such container' in r.stderr.lower()),r.stdout+r.stderr
 for ident in sorted(volume_ids):
  r=docker('volume','inspect',ident);assert r.returncode and 'no such volume' in r.stderr.lower(),r.stdout+r.stderr
 assert inspect_name() is None;port_free();records.append(dict(closure=True));journal()
atexit.register(cleanup)
def observed_run(*args,**kwargs):
 # Real command/result preserved. Observe only own acquisition/removal; never
 # substitute a database exception, lock, writer or migration.
 if args[:2]==('docker','rm'):
  assert args[-1]==db_util.CONTAINER
  obj=inspect_name()
  if obj:assert obj['Id'] in owned,'refuse db_util removal of unknown resource'
 if args[:2]==('docker','run'):
  assert args[args.index('--name')+1]==db_util.CONTAINER
  assert inspect_name() is None;port_free()
 r=original(*args,**kwargs)
 if args[:2]==('docker','run'):
  records.append(dict(acquisition_argv=list(args),exit=r.returncode,stdout=r.stdout.decode(),stderr=r.stderr.decode()));journal()
  obj=inspect_name()
  if obj:remember(obj)
 return r
db_util._run=observed_run
if phase=='baseline':
 baseline=O.parent.parent/'makers/store-terminal-fence-MAKER-4650-artifacts/baseline-test-source.py'
 spec=importlib.util.spec_from_file_location('door4645_baseline',baseline);module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module;spec.loader.exec_module(module)
 methods=['test_each_terminal_refuses_each_independent_hold_on_card_update','test_reverse_audience_creation_and_frozen_status_reset','test_real_old_repeatable_read_snapshot_requires_parent_version_conflict'];suite=unittest.TestSuite(module.StoredTerminalHolds(m) for m in methods);selectors=methods
else:
 selectors=sys.argv[2:];suite=unittest.defaultTestLoader.loadTestsFromNames(selectors)
result=unittest.TextTestRunner(verbosity=2).run(suite)
cleanup();atexit.unregister(cleanup)
summary=dict(phase=phase,selectors=selectors,tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),skips=len(result.skipped),seconds=time.monotonic()-start,success=result.wasSuccessful(),source=subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD'],text=True).strip())
(O/(phase+'-summary.json')).write_text(json.dumps(summary,indent=2)+'\n');print('REVIEW_SUMMARY',json.dumps(summary),flush=True)
sys.exit(0 if result.wasSuccessful() else 1)
