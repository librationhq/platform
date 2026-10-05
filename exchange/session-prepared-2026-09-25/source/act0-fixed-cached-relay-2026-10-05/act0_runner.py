"""Exact ACT selectors and one owned sequential test process.
UNRUN candidate: the entire held consumer closure must be released/qualified first.
"""
import hashlib
import importlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import threading
import traceback
import unittest

WITNESS_SHA256 = '32163f196525d504b88169e639840daf8380332d3f7231242b5eb0d5d0f0fcd3'
CARRIER_SHA256 = 'd1fc9c4d31d0e7c44cd83ace1a497d89f47e6f3103e3a2b94f18925191a51f14'
SOURCE_PATHS = {'packages/spine/tests/db_util.py','packages/spine/tests/act0_capture.py','act0_runner.py','act0_relay.py','act0_relay_child.pl','act0_admission.py'}

class ACTRunnerRefused(RuntimeError):
    pass


def closed(obj, keys):
    if type(obj) is not dict or set(obj) != set(keys):
        raise ACTRunnerRefused('ACT_RUNNER_SCHEMA') from None
    return obj


def read_file(path):
    """Acquire one regular file through no-follow directory descriptors."""
    value = str(path); p = Path(value)
    if not p.is_absolute() or str(p) != value or '..' in p.parts or len(p.parts) < 2:
        raise ACTRunnerRefused('ACT_FILE_REFUSED') from None
    directory = None; leaf = None
    try:
        directory = os.open('/',os.O_RDONLY|os.O_DIRECTORY)
        for component in p.parts[1:-1]:
            next_directory = os.open(component,os.O_RDONLY|os.O_DIRECTORY|getattr(os,'O_NOFOLLOW',0),dir_fd=directory)
            os.close(directory); directory = next_directory
        leaf = os.open(p.parts[-1],os.O_RDONLY|getattr(os,'O_NOFOLLOW',0),dir_fd=directory)
        if not stat.S_ISREG(os.fstat(leaf).st_mode):
            raise ValueError()
        with os.fdopen(leaf,'rb') as stream:
            leaf = None
            return stream.read()
    except (OSError,ValueError):
        raise ACTRunnerRefused('ACT_FILE_REFUSED') from None
    finally:
        if leaf is not None: os.close(leaf)
        if directory is not None: os.close(directory)


def json_bytes(raw):
    def pairs(items):
        obj = {}
        for k,v in items:
            if k in obj:
                raise ACTRunnerRefused('ACT_RUNNER_DUPLICATE') from None
            obj[k] = v
        return obj
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda _: (_ for _ in ()).throw(ACTRunnerRefused('ACT_RUNNER_NONFINITE')))


def pin(ref):
    closed(ref, ('path','bytes','sha256'))
    if type(ref['bytes']) is not int or ref['bytes'] < 1 or type(ref['sha256']) is not str or len(ref['sha256']) != 64:
        raise ACTRunnerRefused('ACT_RUNNER_PIN') from None
    raw = read_file(ref['path'])
    if len(raw) != ref['bytes'] or hashlib.sha256(raw).hexdigest() != ref['sha256']:
        raise ACTRunnerRefused('ACT_RUNNER_PIN') from None
    return raw


def encoded(value):
    def native_bytes(v):
        if type(v) is bytes:
            # JSON index encoding of an original in-memory buffer; raw bytes also live in native/.
            import base64
            return {'encoding':'base64','bytes':len(v),'sha256':hashlib.sha256(v).hexdigest(),'value':base64.b64encode(v).decode('ascii')}
        raise TypeError()
    return json.dumps(value,sort_keys=True,allow_nan=False,default=native_bytes).encode('utf-8')+b'\n'


def save(path, raw):
    with os.fdopen(os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|getattr(os,'O_NOFOLLOW',0),0o600),'wb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())


def load_whole_witness(ref, raw):
    if ref['sha256'] != WITNESS_SHA256 or 'test_activation_enclosure' in sys.modules:
        raise ACTRunnerRefused('ACT_WITNESS_IDENTITY') from None
    spec = importlib.util.spec_from_file_location('test_activation_enclosure',ref['path'])
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    try:
        # Full original authenticated buffer, under its real ordinary module identity.
        exec(compile(raw,ref['path'],'exec'),module.__dict__)
    except BaseException:
        sys.modules.pop(spec.name,None)
        raise
    return module


def real_head(conn,tenant):
    with conn.cursor() as cur:
        cur.execute('SELECT head_seq,head_hash FROM spine.chain_state WHERE tenant_id=%s',(tenant,))
        row = cur.fetchone()
    if row is None or type(row[0]) is not int or row[0] < 1:
        raise ACTRunnerRefused('ACT_HEAD_UNBOUND') from None
    raw = bytes(row[1])
    if len(raw) != 32:
        raise ACTRunnerRefused('ACT_HEAD_UNBOUND') from None
    return f'{row[0]}:{raw.hex()}'


def run(invocation):
    """One future source-bound operation; never called during candidate authorship."""
    closed(invocation, ('schema_version','config','witness','carrier','provenance','selectors','output'))
    if type(invocation['schema_version']) is not int or invocation['schema_version'] != 1:
        raise ACTRunnerRefused('ACT_RUNNER_SCHEMA') from None
    config_raw = pin(invocation['config']); cfg = json_bytes(config_raw)
    witness_raw = pin(invocation['witness']); carrier_raw = pin(invocation['carrier'])
    if invocation['witness']['sha256'] != WITNESS_SHA256 or invocation['carrier']['sha256'] != CARRIER_SHA256:
        raise ACTRunnerRefused('ACT_SOURCE_IDENTITY') from None
    source = Path(cfg['source_root'])
    # These are reviewed import paths, not discovery; complete dependency/initializer
    # closure and host outbound denial remain separate exact dispatch prerequisites.
    if str(Path(__file__).absolute()) != str(source/'act0_runner.py'):
        raise ACTRunnerRefused('ACT_RUNNER_SOURCE_LOCATION') from None
    if any(k in sys.modules for k in ('packages.spine.tests.db_util','packages.spine.tests.act0_capture','packages.spine.tests.stranger_capture','act0_relay','act0_admission')):
        raise ACTRunnerRefused('ACT_PRELOADED_SUBJECT') from None
    os.environ['SPINE_TEST_ACT_CONFIG'] = invocation['config']['path']
    os.environ['SPINE_TEST_ACT_CONFIG_SHA256'] = invocation['config']['sha256']
    sys.path.insert(0,str(source))
    helper = importlib.import_module('packages.spine.tests.db_util')
    relay_module = importlib.import_module('act0_relay')
    admission_module = importlib.import_module('act0_admission')
    collector = importlib.import_module('packages.spine.tests.act0_capture')
    carrier = importlib.import_module('packages.spine.tests.stranger_capture')
    manifest_raw = pin(cfg['manifest']); manifest = json_bytes(manifest_raw)
    subject_rows = {r['path']:r for r in manifest['subjects']}
    if set(subject_rows) != SOURCE_PATHS or len(subject_rows) != len(manifest['subjects']):
        raise ACTRunnerRefused('ACT_SOURCE_INVENTORY') from None
    for relative,module in [('packages/spine/tests/db_util.py',helper),('packages/spine/tests/act0_capture.py',collector),('act0_relay.py',relay_module),('act0_admission.py',admission_module)]:
        if str(Path(module.__file__).absolute()) != str(source/relative) or read_file(module.__file__) != pin(dict(subject_rows[relative],path=str(source/relative))):
            raise ACTRunnerRefused('ACT_LOADED_SOURCE') from None
    if read_file(__file__) != pin(dict(subject_rows['act0_runner.py'],path=str(source/'act0_runner.py'))):
        raise ACTRunnerRefused('ACT_RUNNER_SOURCE') from None
    if str(Path(carrier.__file__).absolute()) != invocation['carrier']['path'] or read_file(carrier.__file__) != carrier_raw:
        raise ACTRunnerRefused('ACT_CARRIER_SOURCE') from None
    provenance = invocation['provenance']
    closed(provenance, ('run_id','source_manifest_sha256','module_sha256','interpreter','verifier'))
    if provenance['source_manifest_sha256'] != hashlib.sha256(manifest_raw).hexdigest() or provenance['module_sha256'] != WITNESS_SHA256 or provenance['run_id'] != cfg['run_id'] or provenance['interpreter']['path'] != sys.executable:
        raise ACTRunnerRefused('ACT_PROVENANCE') from None
    pin(provenance['interpreter']); pin(provenance['verifier'])
    selectors = invocation['selectors']
    if type(selectors) is not list or not selectors or any(type(v) is not str or v not in collector.ACT_IDS for v in selectors) or len(set(selectors)) != len(selectors):
        raise ACTRunnerRefused('ACT_SELECTORS') from None
    if selectors != [v for v in collector.ACT_IDS if v in selectors]:
        raise ACTRunnerRefused('ACT_SELECTOR_ORDER') from None
    expected_labels = []
    if any(v in collector.E_IDS for v in selectors): expected_labels.append('enclosure')
    if any(v in collector.P_IDS for v in selectors): expected_labels.append('primitive')
    if [g['label'] for g in cfg['generations']] != expected_labels:
        raise ACTRunnerRefused('ACT_GENERATIONS') from None
    if invocation['output'] != str(Path(cfg['task_root'])/'RESULT.json'):
        raise ACTRunnerRefused('ACT_OUTPUT') from None
    witness = load_whole_witness(invocation['witness'],witness_raw)
    cases = []
    for identity in selectors:
        _module,class_name,method = identity.split('.')
        case = getattr(witness,class_name)(method)
        if case.id() != identity:
            raise ACTRunnerRefused('ACT_TEST_ID') from None
        cases.append(case)
    owner_handle = None
    def participant_alive():
        # No caller-supplied success/liveness flag. These are current native thread
        # facts and the actual frozen race participants; unknown liveness refuses.
        if any(t is not threading.current_thread() and t.is_alive() and
               not (owner_handle is not None and owner_handle.relay_thread_is_owned(t))
               for t in threading.enumerate()):
            return True
        return any(t.is_alive() for t in getattr(witness.ActivationEnclosure,'_race_threads',()))
    helper.bind_act_participants(participant_alive)
    owner_handle = helper.prepare_act_owner()
    registry = [dict(test_id=v,labels=['primary'] if v == collector.E_IDS[0] else [],
                     phases=list(collector.PHASES) if v == collector.E_IDS[0] else []) for v in selectors]
    cap = collector.ACTCapture(cfg['evidence_root'],registry=registry,provenance=provenance,read_file=read_file,read_head=real_head)
    def stop_probe():
        state = helper.act_owner_snapshot()
        return bool(getattr(witness.ActivationEnclosure,'_quarantined',False) or (state is not None and state['state'] == 'QUARANTINED'))
    result = collector.ACTResult(unittest.runner._WritelnDecorator(sys.stderr),True,2,capture=cap,stop_probe=stop_probe)
    failures = []
    result.startTestRun()
    try:
        with carrier.activated(cap):
            # One suite preserves genuine class setup/cleanup and sequential
            # generations; shouldStop enforces observer/owner quarantine.
            suite = unittest.TestSuite(cases)
            suite.run(result)
    except BaseException as exc:
        failures.append(dict(code='ACT_RUNNER_EXECUTION_FAILURE',exception_type=type(exc).__name__))
        try:
            cap.retain_observer_trace(None,'runner-error',''.join(traceback.format_exception(exc)).encode('utf-8'))
        except Exception:
            pass
        cap.observer_boundary_failure(None)
    finally:
        if getattr(witness.ActivationEnclosure,'_quarantined',False):
            helper.quarantine_act_owner()
        try:
            result.stopTestRun()
        except BaseException as exc:
            failures.append(dict(code='ACT_RESULT_STOP_FAILURE',exception_type=type(exc).__name__))
            cap.observer_boundary_failure(None)
        try:
            helper.stop_db()
        except BaseException as exc:
            failures.append(dict(code='ACT_RETIREMENT_FAILURE',exception_type=type(exc).__name__))
            cap.observer_boundary_failure(None)
    result.printErrors()
    owner_snapshot = helper.act_owner_snapshot()
    output = dict(schema_version=1,summary=cap.finish(),capture=cap.snapshot(),owner=owner_snapshot,
                  unittest=dict(tests_run=result.testsRun,failures=len(result.failures),errors=len(result.errors),
                                skipped=len(result.skipped),expected_failures=len(result.expectedFailures),unexpected_successes=len(result.unexpectedSuccesses),
                                successful=result.wasSuccessful(),observations=result.observations),failures=failures,
                  participants_live=participant_alive(),runtime_acceptance=False)
    save(Path(invocation['output']),encoded(output))
    # The external owner must retain an unresolved live task and supervise process
    # exit; this runner never kills unrelated processes or retries the test/cleanup.
    if output['participants_live'] or owner_snapshot['state'] == 'QUARANTINED':
        return 2
    return 0 if output['summary']['decision'] == 'COMPLETE_SUCCESS' and result.wasSuccessful() else 1


def main():
    if len(sys.argv) != 3:
        raise ACTRunnerRefused('ACT_INVOCATION_ARGUMENTS') from None
    invocation = pin(dict(path=sys.argv[1],bytes=Path(sys.argv[1]).stat().st_size,sha256=sys.argv[2]))
    return run(json_bytes(invocation))

if __name__ == '__main__':
    try:
        code = main()
    except BaseException as exc:
        # Fixed projection is not an intended red; outer exact capture retains
        # actual native process status and reports any early unbound setup.
        print('ACT_RUNNER_SETUP_FAILURE:'+type(exc).__name__,file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        code = 2
    raise SystemExit(code)
