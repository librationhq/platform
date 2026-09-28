#!/usr/bin/env python3
"""Stage-1 named replay only. NOT the fresh-clone M5 ceremony.

No build/oracle, acquisition, install, claim-ledger promotion or Docker cleanup.
Real replay requires an externally reserved worker and execution window. This
entry point never establishes resource closure: Stage 2 still owes that proof.
"""
from __future__ import annotations

import argparse
import io
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import traceback
import unittest
import uuid

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from packages.spine.tests import stranger_capture as capture


def check_selection(suite, required):
    def ids(node):
        if isinstance(node, unittest.TestSuite):
            return [name for child in node for name in ids(child)]
        return [node.id()]
    actual = ids(suite)
    if (not required or len(set(required)) != len(required) or
            len(set(actual)) != len(actual) or actual != list(required)):
        raise capture.Refused('required selection is missing, duplicated, extra or reordered')
    return actual


class ReplayResult(unittest.TextTestResult):
    """Normal public result callbacks, observed once; fixture errors stay errors."""
    def __init__(self, *args, store, **kwargs):
        super().__init__(*args, **kwargs)
        self.store = store

    def event(self, kind, test=None, **data):
        if test is not None:
            data['test_id'] = test.id()
        self.store.emit(kind, data)

    @staticmethod
    def error(err):
        return ''.join(traceback.format_exception(*err))

    def startTestRun(self):
        super().startTestRun()
        self.event('startTestRun')

    def stopTestRun(self):
        super().stopTestRun()
        self.event('stopTestRun')

    def startTest(self, test):
        super().startTest(test)
        self.event('startTest', test)

    def stopTest(self, test):
        super().stopTest(test)
        self.event('stopTest', test)

    def addSuccess(self, test):
        super().addSuccess(test)
        self.event('addSuccess', test)

    def addError(self, test, err):
        super().addError(test, err)
        self.event('addError', test, error=self.error(err))

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.event('addFailure', test, error=self.error(err))

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self.event('addSkip', test, reason=reason)

    def addExpectedFailure(self, test, err):
        super().addExpectedFailure(test, err)
        self.event('addExpectedFailure', test, error=self.error(err))

    def addUnexpectedSuccess(self, test):
        super().addUnexpectedSuccess(test)
        self.event('addUnexpectedSuccess', test)

    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        self.event('addSubTest', test, subtest=subtest.id(),
                   error=self.error(err) if err else None)


def run_suite(suite, required, store):
    actual = check_selection(suite, required)
    start = len(store.events)
    stream = io.StringIO()
    runner = unittest.TextTestRunner(
        stream=stream, verbosity=2,
        resultclass=lambda *a, **kw: ReplayResult(*a, store=store, **kw))
    result = runner.run(suite)
    events = store.events[start:]
    bad = {'addError', 'addFailure', 'addSkip', 'addExpectedFailure', 'addUnexpectedSuccess'}
    errors = [e for e in events if e['kind'] in bad or
              (e['kind'] == 'addSubTest' and e['data']['error'] is not None)]
    starts = [e['data']['test_id'] for e in events if e['kind'] == 'startTest']
    stops = [e['data']['test_id'] for e in events if e['kind'] == 'stopTest']
    successes = [e['data']['test_id'] for e in events if e['kind'] == 'addSuccess']
    complete = (result.wasSuccessful() and not errors and starts == actual and
                stops == actual and successes == actual and
                events[0]['kind'] == 'startTestRun' and events[-1]['kind'] == 'stopTestRun' and
                sum(e['kind'] == 'startTestRun' for e in events) == 1 and
                sum(e['kind'] == 'stopTestRun' for e in events) == 1)
    store.audit()
    return {'stage': capture.STAGE, 'run_id': store.run_id,
            'tests_complete': complete, 'required_ids': actual,
            'named_success_callbacks': successes,
            'ordinary_tests_run': result.testsRun,
            'ordinary_was_successful': result.wasSuccessful(),
            'text_output': stream.getvalue(),
            'ceremony_complete': False, 'resource_cleanup': 'unmeasured'}


def check_source(root=ROOT):
    contract = json.loads((root / 'tools/stranger_sources.json').read_bytes())
    if contract['required_ids'] != list(capture.REQUIRED):
        raise capture.Refused('source contract has another selection')
    sources = contract['files']
    required_files = {name.rsplit('.', 2)[0].replace('.', '/') + '.py'
                      for name in capture.REQUIRED}
    required_files |= {'packages/spine/tests/test_living_loop.py',
                      'packages/spine/tests/stranger_capture.py', 'tools/stranger.py',
                      'packages/spine/tests/test_third_party_verifier.py',
                      'packages/spine/tests/local_tsa.py',
                      'packages/spine/tests/db_util.py', 'packages/spine/tests/__init__.py',
                      'verifier/verify_libration_export.py'}
    if set(sources) != required_files:
        raise capture.Refused('source contract coverage changed')
    for name, expected in sources.items():
        if capture.digest((root / name).read_bytes()) != expected:
            raise capture.Refused('source differs from reviewed contract: ' + name)
    return contract


def write_json(path, value):
    with Path(path).open('xb') as handle:
        handle.write(capture.encoded(value))


def child(output, run_id):
    """Called in a new process; the standard loader owns real fixture imports."""
    output = Path(output)
    report = {'stage': capture.STAGE, 'run_id': run_id, 'evidence_complete': False,
              'ceremony_complete': False, 'resource_cleanup': 'unmeasured'}
    store = None
    try:
        source = check_source()
        store = capture.Store(output / 'capture', run_id)
        openssl = shutil.which('openssl')
        if not openssl or any(c in openssl for c in ' \t\n\r;|&$`<>"\'()'):
            raise capture.Refused('existing ESS fixture requires a shell-safe OpenSSL path')
        capturer = capture.Capture(store, source,
                                   ROOT / 'verifier/verify_libration_export.py', openssl)
        loader = unittest.TestLoader()
        suite = loader.loadTestsFromNames(list(capture.REQUIRED))
        if loader.errors:
            raise capture.Refused('loader errors: ' + '\n'.join(loader.errors))
        with capture.activated(capturer):
            report.update(run_suite(suite, list(capture.REQUIRED), store))
        if not report['tests_complete']:
            raise capture.Refused('required named replay did not complete successfully')
        report['exports'] = capturer.complete_exports(subprocess.run)
        if check_source() != source:
            raise capture.Refused('source changed during replay')
        report['files'] = store.audit()
        report['evidence_complete'] = True
    except BaseException as exc:
        report['error'] = type(exc).__name__ + ': ' + str(exc)
        report['traceback'] = traceback.format_exc()
        if store is not None:
            report['partial_files'] = dict(store.files)
    write_json(output / 'result.json', report)
    return 0 if report['evidence_complete'] else 1


def validate_child(output, run_id):
    """Validate a completed report and its retained stream; exit zero is not proof."""
    output = Path(output)
    report = json.loads((output / 'result.json').read_bytes())
    if (report.get('run_id') != run_id or report.get('stage') != capture.STAGE or
            report.get('evidence_complete') is not True or
            report.get('tests_complete') is not True or
            report.get('ceremony_complete') is not False or
            report.get('resource_cleanup') != 'unmeasured' or
            report.get('required_ids') != list(capture.REQUIRED)):
        raise capture.Refused('missing, partial or wrong-run child report')
    files = report['files']
    root = output / 'capture'
    actual = {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
    if set(files) != actual:
        raise capture.Refused('missing or extra child artifacts')
    events = []
    for name, sha in sorted(files.items()):
        parts = Path(name).parts
        if not parts or Path(name).is_absolute() or '..' in parts:
            raise capture.Refused('invalid child artifact path')
        path = root / name
        if path.is_symlink() or capture.digest(path.read_bytes()) != sha:
            raise capture.Refused('corrupt child artifact')
        if name.startswith('event-'):
            event = json.loads(path.read_bytes())
            if (name != f'event-{len(events):05d}.json' or event['sequence'] != len(events) or
                    event['stage'] != capture.STAGE or event['run_id'] != run_id):
                raise capture.Refused('incomplete or wrong-run event stream')
            events.append(event)
    kinds = [e['kind'] for e in events]
    successes = [e['data']['test_id'] for e in events if e['kind'] == 'addSuccess']
    verified = [(e['data']['story'], e['data']['label']) for e in events
                if e['kind'] == 'original-verified']
    expected = {(s, label) for s in capture.STORIES for label in ('primary', 'secondary')}
    if (successes != list(capture.REQUIRED) or len(verified) != 10 or set(verified) != expected or
            kinds.count('startTestRun') != 1 or kinds.count('stopTestRun') != 1 or
            kinds.count('original-response') != 10 or kinds.count('original-cli') != 14 or
            any(k in kinds for k in ('addError', 'addFailure', 'addSkip',
                                    'addExpectedFailure', 'addUnexpectedSuccess')) or
            any(e['kind'] == 'addSubTest' and e['data']['error'] is not None for e in events)):
        raise capture.Refused('child stream does not substantiate complete evidence')
    starts = [e['data']['test_id'] for e in events if e['kind'] == 'startTest']
    stops = [e['data']['test_id'] for e in events if e['kind'] == 'stopTest']
    if starts != list(capture.REQUIRED) or stops != list(capture.REQUIRED):
        raise capture.Refused('child lifecycle stream is incomplete')
    def read_blob(ref):
        sha = ref['sha256']
        if ref['$blob'] != 'blobs/' + sha or ref['$blob'] not in files:
            raise capture.Refused('unretained blob reference')
        data = (root / ref['$blob']).read_bytes()
        if capture.digest(data) != sha or len(data) != ref['bytes']:
            raise capture.Refused('retained blob identity differs')
        return data
    source = check_source()
    provenance = [e['data'] for e in events if e['kind'] == 'provenance']
    if (len(provenance) != 1 or provenance[0]['verifier_sha256'] !=
            source['files']['verifier/verify_libration_export.py']):
        raise capture.Refused('child verifier is not the bound published source')
    capture.audit_exports(events, read_blob, source)
    return report


def supervise(argv, output, run_id, timeout, env=None):
    """Own only this child process group, never claim database/descendant closure."""
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    report = {'run_id': run_id, 'stage': capture.STAGE, 'evidence_complete': False,
              'ceremony_complete': False, 'resource_cleanup': 'unmeasured',
              'timed_out': False, 'child_exit': None}
    process = None
    with (output / 'stdout.txt').open('xb') as out, (output / 'stderr.txt').open('xb') as err:
        try:
            process = subprocess.Popen(argv, stdout=out, stderr=err, env=env,
                                       start_new_session=True)
            try:
                report['child_exit'] = process.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                report['timed_out'] = True
                os.killpg(process.pid, signal.SIGKILL)
                report['child_exit'] = process.wait()
            if report['child_exit'] == 0 and not report['timed_out']:
                validate_child(output, run_id)
                report['evidence_complete'] = True
        except BaseException as exc:
            report['error'] = type(exc).__name__ + ': ' + str(exc)
        finally:
            if process is not None and process.poll() is None:
                # Only the process group this invocation created. Docker and
                # escaped descendants remain explicitly unmeasured.
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                report['child_exit'] = process.wait()
    write_json(output / 'supervisor.json', report)
    return report


def child_command(output, run_id, worker, environ):
    """Explicit fixture worker, limited environment; no source or runtime action."""
    env = {key: environ[key] for key in
           ('PATH', 'HOME', 'TMPDIR', 'DOCKER_HOST', 'DOCKER_CONTEXT', 'DOCKER_CONFIG')
           if key in environ}
    env.update(PYTHONDONTWRITEBYTECODE='1', SPINE_TEST_WORKER=str(worker))
    return ([sys.executable, str(Path(__file__).resolve()), '_child',
             '--output', str(Path(output).resolve()), '--run-id', run_id,
             '--reserved-worker', str(worker)], env)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('replay', '_child'))
    parser.add_argument('--output', type=Path, required=True,
                        help='new external directory; retained even on failure')
    parser.add_argument('--reserved-worker', type=int, required=True,
                        help='externally reserved db_util worker; this tool reserves nothing')
    parser.add_argument('--run-id', help=argparse.SUPPRESS)
    parser.add_argument('--timeout', type=float, default=3600)
    args = parser.parse_args(argv)
    if not 1 <= args.reserved_worker <= 60000 or args.timeout <= 0:
        parser.error('positive bounded worker and timeout required')
    if args.command == '_child':
        if not args.run_id or os.environ.get('SPINE_TEST_WORKER') != str(args.reserved_worker):
            parser.error('child requires matching explicit run and worker')
        return child(args.output, args.run_id)
    run_id = uuid.uuid4().hex
    command, env = child_command(args.output, run_id, args.reserved_worker, os.environ)
    result = supervise(command, args.output, run_id, args.timeout, env)
    print(json.dumps(result, sort_keys=True))
    return 0 if result['evidence_complete'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
