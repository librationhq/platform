"""ACT-only immutable capture and ordinary unittest observation; no verifier execution."""
import base64
import copy
import hashlib
import json
import math
import os
from pathlib import Path
import re
import stat
import traceback
import inspect
import unittest

E_METHODS = ('test_E1_flip_before_selection_preserves_card_then_restores_proof',
             'test_E2_committed_flip_after_actual_selection_refuses_commit',
             'test_E3_actual_tenant_lock_orders_close_before_flip',
             'test_E4_direct_closable_context_refusal_and_valid_control')
P_METHODS = ('test_P01_literal_fictional_select_and_real_refusal',
             'test_P02_unknown_capability_and_purpose_are_declaration_errors',
             'test_P03_commit_requires_retaining_transaction_then_accepts')
E_IDS = tuple('test_activation_enclosure.ActivationEnclosure.'+v for v in E_METHODS)
P_IDS = tuple('test_activation_enclosure.ActivationPrimitive.'+v for v in P_METHODS)
ACT_IDS = E_IDS + P_IDS
PHASES = ('response','call-start','call-result')

class ACTCaptureRefused(RuntimeError):
    pass


def strict_json(raw):
    def pairs(items):
        obj = {}
        for k,v in items:
            if k in obj:
                raise ACTCaptureRefused('ACT_CAPTURE_DUPLICATE_JSON') from None
            obj[k] = v
        return obj
    def invalid(_):
        raise ACTCaptureRefused('ACT_CAPTURE_NONFINITE') from None
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=invalid)


def encoded(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')+b'\n'


def _closed(value, keys):
    if type(value) is not dict or set(value) != set(keys):
        raise ACTCaptureRefused('ACT_CAPTURE_SCHEMA') from None
    return value


def _hex(value):
    if type(value) is not str or re.fullmatch('[0-9a-f]{64}',value) is None:
        raise ACTCaptureRefused('ACT_CAPTURE_SCHEMA') from None


def read_regular(path):
    """Acquire one regular file through no-follow directory descriptors."""
    value = str(path); p = Path(value)
    if not p.is_absolute() or str(p) != value or '..' in p.parts or len(p.parts) < 2:
        raise ACTCaptureRefused('ACT_FILE_REFUSED') from None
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
        raise ACTCaptureRefused('ACT_FILE_REFUSED') from None
    finally:
        if leaf is not None: os.close(leaf)
        if directory is not None: os.close(directory)


class ACTCapture:
    def __init__(self, root, *, registry, provenance, read_file, read_head):
        self.root = Path(root); self.read_file = read_file; self.read_head = read_head
        self.state = 'NEW'; self.events = []; self.blobs = []; self.errors = []; self.tests = {}
        self.current = None; self.started = False; self.stopped = False; self.finished = False
        self.responses = {}; self.starts = {}; self.results = {}; self._event_disk = []
        self._pending_subtest = None; self._subtest_classifications = []
        try:
            if not self.root.is_absolute() or '..' in self.root.parts or self.root.exists() or self.root.is_symlink():
                raise ValueError()
            for p in self.root.parents:
                if p.is_symlink():
                    raise ValueError()
            if type(registry) is not list or not registry:
                raise ValueError()
            self.registry = copy.deepcopy(registry)
            seen = set()
            for row in registry:
                _closed(row, ('test_id','labels','phases'))
                if row['test_id'] not in ACT_IDS or row['test_id'] in seen:
                    raise ValueError()
                seen.add(row['test_id'])
                expected = (['primary'],list(PHASES)) if row['test_id'] == E_IDS[0] else ([],[])
                if (row['labels'],row['phases']) != expected:
                    raise ValueError()
                self.tests[row['test_id']] = dict(started=False,stopped=False,outcomes=[],subtest_failed=False)
            _closed(provenance, ('run_id','source_manifest_sha256','module_sha256','interpreter','verifier'))
            if type(provenance['run_id']) is not str or not provenance['run_id']:
                raise ValueError()
            _hex(provenance['source_manifest_sha256']); _hex(provenance['module_sha256'])
            if provenance['module_sha256'] != '32163f196525d504b88169e639840daf8380332d3f7231242b5eb0d5d0f0fcd3':
                raise ValueError()
            self.provenance = copy.deepcopy(provenance)
            initial = {k:self._pinned(provenance[k]) for k in ('interpreter','verifier')}
            self.root.mkdir(mode=0o700,parents=True,exist_ok=False)
            self.source_refs = {k:self._blob(raw) for k,raw in initial.items()}
        except Exception:
            raise ACTCaptureRefused('ACT_CAPTURE_CONSTRUCTION_REFUSED') from None

    def _pinned(self, ref):
        _closed(ref, ('path','bytes','sha256'))
        if type(ref['path']) is not str or not Path(ref['path']).is_absolute() or '..' in Path(ref['path']).parts or type(ref['bytes']) is not int or ref['bytes'] < 1:
            raise ACTCaptureRefused('ACT_CAPTURE_SCHEMA') from None
        _hex(ref['sha256'])
        raw = self.read_file(ref['path'])
        if type(raw) is not bytes or len(raw) != ref['bytes'] or hashlib.sha256(raw).hexdigest() != ref['sha256']:
            raise ACTCaptureRefused('ACT_CAPTURE_SOURCE_CHANGED') from None
        return raw

    def _write(self, path, raw):
        fd = os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|getattr(os,'O_NOFOLLOW',0),0o600)
        with os.fdopen(fd,'wb') as f:
            f.write(raw); f.flush(); os.fsync(f.fileno())

    def _blob(self, raw):
        if type(raw) is not bytes:
            raise ACTCaptureRefused('ACT_CAPTURE_BYTES_REQUIRED') from None
        ref = dict(path=f'blob-{len(self.blobs)+1:06d}.bin',bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
        self._write(self.root/ref['path'],raw); self.blobs.append(ref)
        return copy.deepcopy(ref)

    def _emit(self, kind, test_id, data):
        event = dict(sequence=len(self.events)+1,kind=kind,test_id=test_id,data=copy.deepcopy(data))
        raw = encoded(event); name = f"event-{event['sequence']:06d}.json"
        self._write(self.root/name,raw)
        self._event_disk.append(dict(path=name,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
        self.events.append(event)

    def _fail(self, code='ACT_CAPTURE_REFUSED', test_id=None):
        self.errors.append(dict(code=code,test_id=test_id)); self.state = 'REFUSED'
        try:
            self._emit('instrument-error',test_id,dict(code=code))
        except Exception:
            pass
        raise ACTCaptureRefused(code) from None

    def _guard(self, call):
        try:
            return call()
        except ACTCaptureRefused:
            if not self.errors:
                self._fail()
            raise
        except Exception:
            self._fail('ACT_CAPTURE_IO_OR_SCHEMA',self.current)

    def check_story(self, test):
        def check():
            identity = test.id()
            if self.finished or not self.started or self.stopped or self.current != identity or identity not in self.tests or self.tests[identity]['stopped']:
                self._fail('ACT_CAPTURE_INACTIVE',identity)
            return identity
        return self._guard(check)

    def _seam(self, test, label, phase):
        identity = self.check_story(test)
        row = next(r for r in self.registry if r['test_id'] == identity)
        if label not in row['labels'] or phase not in row['phases']:
            self._fail('ACT_CAPTURE_LABEL_OR_PHASE',identity)
        return identity,label

    def retain_response(self, test, label, served, ca_path, before):
        def retain():
            key = self._seam(test,label,'response')
            if key in self.responses or key in self.starts or key in self.results:
                self._fail('ACT_CAPTURE_DUPLICATE',key[0])
            _closed(before, ('story','tenant','head'))
            if before['story'] != key[0] or type(before['tenant']) is not str or not before['tenant']:
                self._fail('ACT_CAPTURE_BEFORE',key[0])
            raw = served.content
            if type(raw) is not bytes or type(served.status_code) is not int or served.status_code != 200:
                self._fail('ACT_CAPTURE_RESPONSE',key[0])
            after = self.read_head(test.conn,before['tenant'])
            obj = strict_json(raw); tail = max(obj['events'],key=lambda e:e['seq'])
            if type(tail['seq']) is not int or tail['seq'] < 1:
                self._fail('ACT_CAPTURE_HEAD',key[0])
            tail_head = f"{tail['seq']}:{base64.b64decode(tail['row_hash'],validate=True).hex()}"
            if before['head'] != after or after != tail_head or re.fullmatch('[1-9][0-9]*:[0-9a-f]{64}',after) is None:
                self._fail('ACT_CAPTURE_HEAD',key[0])
            ca = self.read_file(str(ca_path))
            if type(ca) is not bytes:
                self._fail('ACT_CAPTURE_CA',key[0])
            data = dict(body=self._blob(raw),ca=self._blob(ca),before_head=before['head'],after_head=after,head=tail_head,
                        status_code=served.status_code,source_manifest_sha256=self.provenance['source_manifest_sha256'])
            self.responses[key] = dict(data=data,body_bytes=raw,ca_bytes=ca,ca_path=str(ca_path))
            self._emit('response',key[0],data)
        return self._guard(retain)

    def _source_audit(self):
        for k in ('interpreter','verifier'):
            self._pinned(self.provenance[k])

    def _argv(self, key, argv):
        if type(argv) not in (list,tuple) or len(argv) != 7 or any(type(v) is not str for v in argv):
            self._fail('ACT_CAPTURE_ARGV',key[0])
        response = self.responses[key]
        expected = [self.provenance['interpreter']['path'],self.provenance['verifier']['path'],argv[2],'--ca',response['ca_path'],'--head',response['data']['head']]
        if list(argv) != expected or not Path(argv[2]).is_absolute() or '..' in Path(argv[2]).parts:
            self._fail('ACT_CAPTURE_ARGV',key[0])
        if self.read_file(argv[2]) != response['body_bytes'] or self.read_file(argv[4]) != response['ca_bytes']:
            self._fail('ACT_CAPTURE_OPERAND_CHANGED',key[0])
        self._source_audit()
        return list(argv)

    def start_call(self, test, label, argv):
        def retain():
            key = self._seam(test,label,'call-start')
            if key not in self.responses or key in self.starts or key in self.results:
                self._fail('ACT_CAPTURE_START_ORDER',key[0])
            argv_copy = self._argv(key,argv); response = self.responses[key]['data']
            data = dict(argv=argv_copy,body=response['body'],ca=response['ca'],head=response['head'],
                        source_manifest_sha256=self.provenance['source_manifest_sha256'],
                        source=self.source_refs['verifier'],interpreter=self.source_refs['interpreter'])
            self.starts[key] = copy.deepcopy(data); self._emit('call-start',key[0],data)
        return self._guard(retain)

    def retain_call(self, test, label, result):
        def retain():
            key = self._seam(test,label,'call-result')
            if key not in self.starts or key in self.results:
                self._fail('ACT_CAPTURE_RESULT_ORDER',key[0])
            argv = self._argv(key,result.args)
            if argv != self.starts[key]['argv'] or type(result.returncode) is not int or type(result.stdout) is not str or type(result.stderr) is not str:
                self._fail('ACT_CAPTURE_RESULT',key[0])
            # Text is preserved exactly as returned; it is not pre-decoding raw custody.
            self._blob(result.stdout.encode('utf-8')); self._blob(result.stderr.encode('utf-8'))
            data = dict(self.starts[key],returncode=result.returncode,stdout=result.stdout,stderr=result.stderr)
            self.results[key] = copy.deepcopy(data); self._emit('call-result',key[0],data)
        return self._guard(retain)

    def observe(self, kind, test_id, data):
        def record():
            if self.finished:
                self._fail('ACT_CAPTURE_CLOSED',test_id)
            if kind in ('startTestRun','stopTestRun'):
                if test_id is not None or data != {}:
                    self._fail('ACT_CALLBACK_SCHEMA',test_id)
                if kind == 'startTestRun':
                    if self.started:
                        self._fail('ACT_CALLBACK_ORDER')
                    self.started = True; self.state = 'ACTIVE'
                else:
                    if not self.started or self.stopped or self.current is not None:
                        self._fail('ACT_CALLBACK_ORDER')
                    self.stopped = True; self.state = 'STOPPED' if not self.errors else 'REFUSED'
            else:
                if test_id not in self.tests or not self.started or self.stopped:
                    self._fail('ACT_CALLBACK_ID',test_id)
                test = self.tests[test_id]
                if kind == 'startTest':
                    if data != {} or self.current is not None or test['started']:
                        self._fail('ACT_CALLBACK_ORDER',test_id)
                    self.current = test_id; test['started'] = True
                else:
                    if self.current != test_id or test['stopped']:
                        self._fail('ACT_CALLBACK_ORDER',test_id)
                    if kind in ('addSuccess','stopTest'):
                        if data != {}:
                            self._fail('ACT_CALLBACK_SCHEMA',test_id)
                        if kind == 'addSuccess':
                            if test['subtest_failed'] or test['outcomes']:
                                self._fail('ACT_CALLBACK_FALSE_SUCCESS',test_id)
                            test['outcomes'].append(dict(kind=kind,data={}))
                        else:
                            test['stopped'] = True; self.current = None
                    elif kind == 'addSubTest':
                        _closed(data, ('params','error'))
                        if type(data['params']) is not dict:
                            self._fail('ACT_CALLBACK_SCHEMA',test_id)
                        if data['error'] is not None:
                            _closed(data['error'], ('exception_type',))
                            if type(data['error']['exception_type']) is not str or not data['error']['exception_type']:
                                self._fail('ACT_CALLBACK_SCHEMA',test_id)
                            test['subtest_failed'] = True
                            binding = self._pending_subtest
                            self._pending_subtest = None  # one matching callback consumes it
                            if binding is None:
                                # A manual name string is not observed exception identity.
                                self._subtest_classifications.append(dict(test_id=test_id,semantic=False,phase='unknown',ref=None))
                            elif binding['test_id'] != test_id or binding['data'] != data:
                                self._fail('ACT_SUBTEST_BINDING_MISMATCH',test_id)
                            else:
                                self._subtest_classifications.append(dict(test_id=test_id,semantic=binding['semantic'],phase=binding['phase'],ref=binding['ref']))
                        elif self._pending_subtest is not None:
                            self._pending_subtest = None
                            self._fail('ACT_SUBTEST_BINDING_MISMATCH',test_id)
                        encoded(data)
                    elif kind in ('addFailure','addError','addSkip','addExpectedFailure','addUnexpectedSuccess'):
                        _closed(data, ('exception_type','phase'))
                        if type(data['exception_type']) is not str or not data['exception_type'] or data['phase'] not in ('setup','body','cleanup'):
                            self._fail('ACT_CALLBACK_SCHEMA',test_id)
                        test['outcomes'].append(dict(kind=kind,data=copy.deepcopy(data)))
                    else:
                        self._fail('ACT_CALLBACK_UNKNOWN',test_id)
            self._emit(kind,test_id,data)
        return self._guard(record)

    def _bind_observed_subtest(self, test_id, params, err, trace_ref, diagnostic):
        """Private actual-observer input, never a callback name/approval flag."""
        def bind():
            if self._pending_subtest is not None or self.current != test_id:
                self._fail('ACT_SUBTEST_BINDING_MISMATCH',test_id)
            if (type(err) is not tuple or len(err) != 3 or not isinstance(err[0],type) or
                    not isinstance(err[1],BaseException) or type(err[1]) is not err[0] or
                    err[2] is None or trace_ref not in self.blobs):
                self._fail('ACT_SUBTEST_EVIDENCE_MISSING',test_id)
            # The actual observer's one diagnostic carries this same err/test.
            if (type(diagnostic) is not tuple or len(diagnostic) != 6 or
                    diagnostic[0] != test_id or diagnostic[1] is not err or
                    diagnostic[3] not in self.blobs or diagnostic[4] != trace_ref):
                self._fail('ACT_SUBTEST_EVIDENCE_MISSING',test_id)
            phase = diagnostic[2]
            observed_phase = diagnostic[5]
            if (observed_phase not in ('setup','body','cleanup','unknown') or
                    phase != ('setup' if observed_phase == 'unknown' else observed_phase)):
                self._fail('ACT_SUBTEST_EVIDENCE_MISSING',test_id)
            semantic = err[0] is AssertionError and observed_phase == 'body'
            data = dict(params=copy.deepcopy(params),error=dict(exception_type=err[0].__name__))
            # Retain the derivation alongside the actual full diagnostic trace.
            evidence = dict(test_id=test_id,callback=data,exception_module=err[0].__module__,
                            exception_qualname=err[0].__qualname__,phase=phase,observed_phase=observed_phase,
                            ordinary_assertion_identity=err[0] is AssertionError,trace=copy.deepcopy(trace_ref),
                            phase_derivation=copy.deepcopy(diagnostic[3]))
            ref = self._blob(encoded(evidence))
            self._pending_subtest = dict(test_id=test_id,data=data,phase=phase,semantic=semantic,ref=ref)
        return self._guard(bind)

    def retain_observer_trace(self, test_id, kind, raw):
        """Actual unittest diagnostic bytes, separate from closed callback phase data."""
        return self._guard(lambda:self._blob(raw))

    def observer_boundary_failure(self, test_id):
        # Class/ErrorHolder/missing callbacks cannot masquerade as completed selected methods.
        try:
            self._fail('ACT_OBSERVER_NONMETHOD_OR_CALLBACK_FAILURE',test_id)
        except ACTCaptureRefused:
            pass

    def snapshot(self):
        return copy.deepcopy(dict(state=self.state,events=self.events,blobs=self.blobs,errors=self.errors,tests=self.tests))

    def finish(self):
        if not self.finished:
            if self._pending_subtest is not None:
                try:
                    self._fail('ACT_SUBTEST_EVIDENCE_UNCONSUMED',self._pending_subtest['test_id'])
                except ACTCaptureRefused:
                    pass
            try:
                for ref in self.blobs + self._event_disk:
                    path = self.root/ref['path']
                    raw = read_regular(str(path))
                    if len(raw) != ref['bytes'] or hashlib.sha256(raw).hexdigest() != ref['sha256']:
                        raise ACTCaptureRefused('ACT_BLOB_AUDIT')
            except Exception:
                try:
                    self._fail('ACT_FINAL_AUDIT')
                except ACTCaptureRefused:
                    pass
            self.finished = True
        missing = []
        for row in self.registry:
            key = (row['test_id'],'primary')
            for phase, table in zip(PHASES,(self.responses,self.starts,self.results)):
                if phase in row['phases'] and key not in table:
                    missing.append(dict(test_id=row['test_id'],phase=phase))
        outcomes = [v for t in self.tests.values() for v in t['outcomes']]
        lifecycle = self.started and self.stopped and self.current is None and all(t['started'] and t['stopped'] and (t['outcomes'] or t['subtest_failed']) for t in self.tests.values())
        successful_gap = any(t['outcomes'] and t['outcomes'][0]['kind'] == 'addSuccess' and any(r['test_id'] == identity for r in missing)
                             for identity,t in self.tests.items())
        native_bad = any(r['returncode'] != 0 for r in self.results.values())
        setup_bad = (any(v['kind'] in ('addError','addSkip','addExpectedFailure','addUnexpectedSuccess') or v['data'].get('phase') in ('setup','cleanup') for v in outcomes) or
                     any(not v['semantic'] for v in self._subtest_classifications))
        semantic_bad = any(v['kind']=='addFailure' for v in outcomes) or any(v['semantic'] for v in self._subtest_classifications)
        if self.errors or successful_gap or self._pending_subtest is not None:
            decision = 'INSTRUMENT_FAILURE'
        elif native_bad:
            decision = 'NATIVE_FAILURE'
        elif not lifecycle or setup_bad:
            decision = 'SETUP_FAILURE'
        elif semantic_bad:
            decision = 'SEMANTIC_FAILURE_PARTIAL'
        else:
            decision = 'COMPLETE_SUCCESS'
        if successful_gap and not self.errors:
            # Retain the final completeness failure without changing earlier evidence.
            self.errors.append(dict(code='ACT_MISSING_CAPTURE_PHASES',test_id=None)); self.state = 'REFUSED'
            try:
                self._emit('instrument-error',None,dict(code='ACT_MISSING_CAPTURE_PHASES'))
            except Exception:
                pass
        return dict(decision=decision,tests_run=sum(t['started'] for t in self.tests.values()),calls=len(self.results),
                    complete_phases=not missing,missing_phases=missing)


class ACTResult(unittest.TextTestResult):
    """Preserve native unittest accounting; callback refusal never erases its error."""
    def __init__(self, stream, descriptions, verbosity, *, capture, stop_probe=None):
        super().__init__(stream,descriptions,verbosity); self.capture = capture; self.observations = []
        self.stop_probe = stop_probe; self._last_diagnostic = None

    @staticmethod
    def _phase(test, err):
        """Observe same-test stdlib dispatch identity, never a user function name."""
        dispatch = ((unittest.TestCase._callSetUp, 'setup'),
                    (unittest.TestCase._callTestMethod, 'body'),
                    (unittest.TestCase._callTearDown, 'cleanup'),
                    (unittest.TestCase._callCleanup, 'cleanup'),
                    (unittest.TestCase.doCleanups, 'cleanup'))
        # Effective setup is a conservative outcome bucket, never observed setup.
        evidence = dict(basis='unknown',phase='unknown',effective_phase='setup',
                        same_test_run_owners=0,active=[],traceback=[])
        frame = inspect.currentframe()
        try:
            frame = None if frame is None else frame.f_back
            while frame is not None:
                if frame.f_locals.get('self') is test:
                    if frame.f_code is unittest.TestCase.run.__code__:
                        evidence['same_test_run_owners'] += 1
                    for function, phase in dispatch:
                        if frame.f_code is function.__code__:
                            evidence['active'].append(dict(dispatch='unittest.TestCase.'+function.__name__,
                                phase=phase,source=frame.f_code.co_filename,
                                first_line=frame.f_code.co_firstlineno,same_test=True))
                frame = frame.f_back
        finally:
            del frame  # no frame/locals/exception graph is retained
        tb = err[2]
        try:
            while tb is not None:
                if tb.tb_frame.f_locals.get('self') is test:
                    for function, phase in dispatch:
                        if tb.tb_frame.f_code is function.__code__:
                            evidence['traceback'].append(dict(dispatch='unittest.TestCase.'+function.__name__,
                                phase=phase,source=tb.tb_frame.f_code.co_filename,
                                first_line=tb.tb_frame.f_code.co_firstlineno,same_test=True))
                tb = tb.tb_next
        finally:
            del tb
        if evidence['same_test_run_owners'] == 1:
            # Active dispatch wins for internally caught subTests. Once the
            # ordinary dispatcher unwinds, its real traceback can supply phase.
            rows = evidence['active'] or evidence['traceback']
            phases = {row['phase'] for row in rows}
            if len(phases) == 1:
                evidence['basis'] = 'active-dispatch' if evidence['active'] else 'traceback-dispatch'
                evidence['phase'] = next(iter(phases))
                evidence['effective_phase'] = evidence['phase']
            elif len(phases) > 1:
                evidence['basis'] = 'ambiguous-dispatch'
        else:
            evidence['basis'] = 'missing-or-ambiguous-test-owner'
        return evidence

    def _observe(self, kind, test=None, data=None):
        identity = None if test is None else test.id()
        try:
            self.capture.observe(kind,identity,{} if data is None else data)
        except ACTCaptureRefused:
            self.shouldStop = True
            self.capture.observer_boundary_failure(identity)

    def _diagnostic(self, kind, test, err):
        identity = test.id()
        self._last_diagnostic = None
        derivation = self._phase(test,err)
        phase = derivation['effective_phase']  # closed outcome bucket; derivation retains unknown
        raw = ''.join(traceback.format_exception(*err)).encode('utf-8')
        ref = None; phase_ref = None
        try:
            ref = self.capture.retain_observer_trace(identity,kind,raw)
            phase_ref = self.capture.retain_observer_trace(identity,'phase-derivation',encoded(derivation))
        except ACTCaptureRefused:
            self.shouldStop = True
        self.observations.append(dict(kind=kind,test_id=identity,exception_type=err[0].__name__,phase=phase,trace=ref))
        self._last_diagnostic = (identity,err,phase,phase_ref,ref,derivation['phase'])
        return dict(exception_type=err[0].__name__,phase=phase)

    def startTestRun(self):
        super().startTestRun(); self._observe('startTestRun')
    def stopTestRun(self):
        super().stopTestRun(); self._observe('stopTestRun')
    def startTest(self,test):
        super().startTest(test); self._observe('startTest',test)
    def stopTest(self,test):
        super().stopTest(test); self._observe('stopTest',test)
        if self.stop_probe is not None:
            try:
                stop = self.stop_probe()
                if type(stop) is not bool:
                    raise ValueError()
                if stop:
                    self.shouldStop = True
            except Exception:
                self.shouldStop = True; self.capture.observer_boundary_failure(test.id())
    def addSuccess(self,test):
        super().addSuccess(test); self._observe('addSuccess',test)
    def addFailure(self,test,err):
        super().addFailure(test,err); data = self._diagnostic('addFailure',test,err)
        self._last_diagnostic = None
        self._observe('addFailure',test,data)
        if data['phase'] == 'cleanup': self.shouldStop = True
    def addError(self,test,err):
        super().addError(test,err); data = self._diagnostic('addError',test,err)
        self._last_diagnostic = None
        self._observe('addError',test,data)
        if data['phase'] == 'cleanup': self.shouldStop = True
    def addSkip(self,test,reason):
        super().addSkip(test,reason)
        self.observations.append(dict(kind='addSkip',test_id=test.id(),reason=reason))
        names = [frame.function for frame in inspect.stack(context=0)]
        phase = 'cleanup' if any(n in ('_callCleanup','_callTearDown','doCleanups') for n in names) else 'setup' if any(n in ('_callSetUp','setUpClass','setUpModule') for n in names) else 'body'
        self._observe('addSkip',test,dict(exception_type='SkipTest',phase=phase))
    def addExpectedFailure(self,test,err):
        super().addExpectedFailure(test,err); data = self._diagnostic('addExpectedFailure',test,err)
        self._last_diagnostic = None
        self._observe('addExpectedFailure',test,data)
    def addUnexpectedSuccess(self,test):
        super().addUnexpectedSuccess(test); self._observe('addUnexpectedSuccess',test,dict(exception_type='UnexpectedSuccess',phase='body'))
    def addSubTest(self,test,subtest,err):
        super().addSubTest(test,subtest,err)
        params = {str(k):v for k,v in subtest.params.items()}
        if err is not None:
            self._diagnostic('addSubTest',test,err)
            try:
                self.capture._bind_observed_subtest(test.id(),params,err,self.observations[-1]['trace'],self._last_diagnostic)
            except ACTCaptureRefused:
                self.shouldStop = True
                self.capture.observer_boundary_failure(test.id())
            finally:
                self._last_diagnostic = None
        self._observe('addSubTest',test,dict(params=params,error=None if err is None else dict(exception_type=err[0].__name__)))
