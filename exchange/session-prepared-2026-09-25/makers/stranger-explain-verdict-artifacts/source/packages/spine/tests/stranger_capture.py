"""Explicit Stage-1 journey artifact retention; unset capture is entirely inert.

No discovery hook, patch, environment reader, result facade or resource manager.
The ordinary fixture statements call these helpers; only the dedicated replay
binds a Capture. A successful replay is not a fresh-source M5 ceremony.
"""
from __future__ import annotations

import base64
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys

STAGE = 'named-replay-v1'
STORIES = (
    'packages.spine.tests.test_journey_1_member_reports.JourneyOne.test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG',
    'packages.spine.tests.test_journey_2_operator_accepts.OperatorAccepts.test_an_OPERATOR_ACCEPTS_RESPONSIBILITY_and_a_STRANGER_VERIFIES_IT',
    'packages.spine.tests.test_journey_3_recipient_guided.RecipientGuided.test_the_RECIPIENT_is_GUIDED_and_a_STRANGER_VERIFIES_what_REACHED_them',
    'packages.spine.tests.test_journey_4_maintainer_recovers.MaintainerRecovers.test_a_MAINTAINER_brings_a_FAILED_campus_back_and_a_STRANGER_verifies_the_night',
    'packages.spine.tests.test_journey_5_verifier_establishes.VerifierEstablishes.test_a_STRANGER_ESTABLISHES_WHAT_HAPPENED_and_REFUSES_every_REWRITE',
)
LEDGER = 'packages.spine.tests.test_capability_ledger.CapabilityLedger.test_the_LEDGER_tells_the_truth'
REQUIRED = (*STORIES, LEDGER)
# label: (original response, expected status, head pinned, verification mode)
CONTROLS = {
    story: {'primary': ('primary', 0, True, 'ordinary'),
            'rewrite': ('secondary', 1, i != 3, 'ordinary')}
    for i, story in enumerate(STORIES[:4])
}
CONTROLS[STORIES[4]] = {
    'primary': ('primary', 0, True, 'ordinary'),
    'flipped.json': ('secondary', 1, True, 'ordinary'),
    'rewritten.json': ('secondary', 1, True, 'ordinary'),
    'rewritten-unpinned.json': ('secondary', 1, False, 'ordinary'),
    'honest-ess.json': ('secondary', 0, True, 'ESS-emulation'),
    'planted.json': ('secondary', 1, True, 'ESS-emulation'),
}


class Refused(Exception):
    """Evidence could not establish the bounded replay claim."""


def verifier_verdict(stdout, returncode, expected):
    """One anchored conclusion; --explain diagnostics may precede it.

    The bound CLI emits GREEN, RED with one of these layers, or UNUSABLE.
    Detail lines may follow the conclusion. Never normalize retained output.
    """
    if type(returncode) is not int or returncode != expected or expected not in (0, 1):
        raise Refused('verifier status does not match control')
    conclusions = [line for line in stdout.splitlines()
                   if re.match(r'(?:GREEN|RED|UNUSABLE)\b', line.lstrip(), re.IGNORECASE)]
    if len(conclusions) != 1:
        raise Refused('missing or multiple verifier conclusions')
    line = conclusions[0]
    grammar = (r'GREEN: \S[^\r\n]*' if expected == 0 else
               r'RED \[(?:canonical|chain|truncation|merkle|timestamp|coverage)\]: \S[^\r\n]*')
    if re.fullmatch(grammar, line) is None:
        raise Refused('malformed or contradictory verifier conclusion')
    return line


class ReplayLifecycle:
    """One public-event protocol, used live and when re-reading retained evidence.

Observation latches errors rather than changing unittest's control flow. Fixture
errors remain normal recorded results; they can never finalize complete evidence.
"""
    ORIGINAL = frozenset({'original-response', 'cli-start', 'original-cli'})
    COMPLETION = frozenset({'additional-cli', 'original-verified'})
    NEGATIVE = frozenset({'addError', 'addFailure', 'addSkip',
                          'addExpectedFailure', 'addUnexpectedSuccess'})

    def __init__(self, required):
        self.required = list(required)
        if not self.required or len(set(self.required)) != len(self.required):
            raise Refused('invalid required lifecycle selection')
        self.phase = 'setup'
        self.active = None
        self.outcome = False
        self.test_failed = False
        self.next_test = 0
        self.successes = []
        self.errors = []
        self.provenance_seen = False

    def require_active(self, story):
        if (self.phase != 'running' or self.active != story or
                self.outcome):
            raise Refused('capture/result lacks its matching active test')

    def observe(self, event):
        try:
            self._step(event['kind'], event['data'])
        except (Refused, KeyError, TypeError, IndexError, AttributeError) as exc:
            self.errors.append(str(exc))

    def _step(self, kind, data):
        if kind == 'provenance':
            if self.phase != 'setup' or self.provenance_seen:
                raise Refused('provenance is setup metadata only')
            self.provenance_seen = True
        elif kind == 'startTestRun':
            if self.phase != 'setup':
                raise Refused('duplicate or misplaced run start')
            self.phase = 'running'
        elif kind == 'startTest':
            if (self.phase != 'running' or self.active is not None or
                    self.next_test >= len(self.required) or
                    data['test_id'] != self.required[self.next_test]):
                self.errors.append('test start outside exact ordered lifecycle')
            self.active = data['test_id']
            if self.active in self.required:
                self.next_test = self.required.index(self.active)
            self.outcome = False
            self.test_failed = False
        elif kind in ('addSuccess', 'addSubTest'):
            self.require_active(data['test_id'])
            if kind == 'addSubTest':
                if data['error'] is not None:
                    self.errors.append('failed subtest')
                    self.test_failed = True
            else:
                if self.test_failed:
                    raise Refused('success after failed subtest')
                self.successes.append(data['test_id'])
                self.outcome = True
        elif kind == 'stopTest':
            if (self.phase != 'running' or self.active != data['test_id'] or
                    not (self.outcome or self.test_failed)):
                self.errors.append('test stop without matching start and outcome')
            self.active = None
            self.next_test += 1
        elif kind == 'stopTestRun':
            if (self.phase != 'running' or self.active is not None or
                    self.next_test != len(self.required)):
                raise Refused('run stop before all required tests finish')
            self.phase = 'finished'
        elif kind in self.NEGATIVE:
            self.errors.append('negative or fixture callback: ' + kind)
            if self.active is not None and data.get('test_id') == self.active:
                self.outcome = True
                self.test_failed = True
        elif kind in self.ORIGINAL:
            if data['story'] not in STORIES:
                raise Refused('original capture is not a named story')
            self.require_active(data['story'])
        elif kind in self.COMPLETION:
            if self.errors:
                raise Refused('completion follows an invalid lifecycle')
            self.finish()
        else:
            raise Refused('unknown replay event: ' + str(kind))

    def finish(self, summary=None):
        if (self.errors or self.phase != 'finished' or self.active is not None or
                self.next_test != len(self.required) or self.successes != self.required):
            raise Refused('incomplete lifecycle: ' + '; '.join(self.errors))
        if summary is not None and (
                type(summary.get('ordinary_tests_run')) is not int or
                summary['ordinary_tests_run'] != self.next_test or
                summary.get('ordinary_was_successful') is not True or
                summary.get('named_success_callbacks') != self.successes):
            raise Refused('structured ordinary summary contradicts lifecycle')
        return True


def validate_lifecycle(events, required, summary=None):
    state = ReplayLifecycle(required)
    for event in events:
        state.observe(event)
    return state.finish(summary)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=True, indent=2)
            + '\n').encode()


class Store:
    """Exclusive new run directory; every event is immutable and hash checked."""
    def __init__(self, root, run_id):
        if not re.fullmatch(r'[A-Za-z0-9_-]{1,100}', run_id):
            raise Refused('invalid run identity')
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=False)
        (self.root / 'blobs').mkdir()
        self.run_id = run_id
        self.events = []
        self.files = {}
        self.lifecycle = None

    def write(self, name, data):
        with (self.root / name).open('xb') as handle:
            handle.write(data)
            handle.flush()
        self.files[name] = digest(data)

    def blob(self, data):
        if not isinstance(data, bytes):
            raise Refused('artifact must be original bytes')
        name = 'blobs/' + digest(data)
        path = self.root / name
        if path.exists():
            if path.read_bytes() != data:
                raise Refused('blob collision or corruption')
        else:
            self.write(name, data)
        return {'$blob': name, 'sha256': digest(data), 'bytes': len(data)}

    def emit(self, kind, data):
        event = {'run_id': self.run_id, 'stage': STAGE,
                 'sequence': len(self.events), 'kind': kind, 'data': data}
        self.write(f'event-{len(self.events):05d}.json', encoded(event))
        self.events.append(event)
        if self.lifecycle is not None:
            self.lifecycle.observe(event)

    def read_blob(self, ref):
        if ref.get('$blob') != 'blobs/' + ref.get('sha256', ''):
            raise Refused('invalid blob reference')
        if not re.fullmatch(r'[0-9a-f]{64}', ref['sha256']):
            raise Refused('invalid blob digest')
        body = (self.root / ref['$blob']).read_bytes()
        if digest(body) != ref['sha256'] or len(body) != ref['bytes']:
            raise Refused('changed artifact bytes')
        return body

    def audit(self):
        actual = {p.relative_to(self.root).as_posix()
                  for p in self.root.rglob('*') if p.is_file()}
        if actual != set(self.files):
            raise Refused('missing or unexpected artifact')
        for name, sha in self.files.items():
            path = self.root / name
            if path.is_symlink() or digest(path.read_bytes()) != sha:
                raise Refused('changed artifact: ' + name)
        for i, expected in enumerate(self.events):
            event = json.loads((self.root / f'event-{i:05d}.json').read_bytes())
            if event != expected or event['run_id'] != self.run_id or event['stage'] != STAGE:
                raise Refused('wrong-run or changed event')
        return dict(self.files)


def _head(conn, tenant):
    with conn.cursor() as cur:
        cur.execute('SELECT head_seq, head_hash FROM spine.chain_state '
                    'WHERE tenant_id = %s', (tenant,))
        seq, value = cur.fetchone()
    return f'{seq}:{bytes(value).hex()}'


def _option(argv, name):
    if argv.count(name) != 1 or argv.index(name) + 1 >= len(argv):
        raise Refused('missing or duplicate option ' + name)
    return argv[argv.index(name) + 1]


class Capture:
    """One source-bound replay's explicit responses and original CLI calls."""
    def __init__(self, store, source, verifier, openssl):
        self.store = store
        self.source = source
        self.source_id = digest(encoded(source))
        self.verifier = Path(verifier).resolve()
        self.verifier_sha = digest(self.verifier.read_bytes())
        self.openssl = Path(openssl).resolve()
        self.toolchain = {
            'python': sys.version, 'executable': sys.executable,
            'python_sha256': digest(Path(sys.executable).resolve().read_bytes()),
            'openssl_path': str(self.openssl),
            'openssl_sha256': digest(self.openssl.read_bytes()),
        }
        self.responses = {}
        self.calls = {}
        self.started_calls = {}
        self.closed = False
        store.emit('provenance', {'source': source, 'source_id': self.source_id,
                                 'verifier_sha256': self.verifier_sha,
                                 'verifier_path': str(self.verifier),
                                 'toolchain': self.toolchain})

    def check_story(self, test):
        story = test.id()
        if self.closed or story not in STORIES:
            raise Refused('capture outside the five checked stories')
        if self.store.lifecycle is None:
            raise Refused('capture has no active test lifecycle')
        self.store.lifecycle.require_active(story)
        return story

    def retain_response(self, test, label, response, ca_path, before):
        story = self.check_story(test)
        if label not in ('primary', 'secondary') or (story, label) in self.responses:
            raise Refused('unexpected or duplicate original response')
        if before is None or before['story'] != story:
            raise Refused('response lacks its before-head observation')
        after = _head(test.conn, before['tenant'])
        if response.status_code != 200 or before['head'] != after:
            raise Refused('response failed or head changed around export')
        raw = response.content
        events = json.loads(raw)['events']
        tail = max(events, key=lambda event: event['seq'])
        observed = f"{tail['seq']}:{base64.b64decode(tail['row_hash'], validate=True).hex()}"
        if observed != after:
            raise Refused('original response does not reach independently read head')
        record = {
            'story': story, 'label': label, 'source_id': self.source_id,
            'body': self.store.blob(raw), 'ca': self.store.blob(Path(ca_path).read_bytes()),
            'head': after, 'before_head': before['head'], 'after_head': after,
            'head_origin': 'extra capture-only fixture DB reads bracketing this response',
            'trust_origin': 'fictional local test authority; public CA only; validity is time limited',
            'observed_at': datetime.now(timezone.utc).isoformat(),
            'verifier_sha256': self.verifier_sha, 'mode': 'ordinary',
        }
        self.responses[story, label] = record
        self.store.emit('original-response', record)

    def start_call(self, test, label, argv):
        story = self.check_story(test)
        if label not in CONTROLS[story] or (story, label) in self.started_calls:
            raise Refused('unexpected or repeated CLI start')
        argv = list(argv)
        if len(argv) < 5 or argv[0] != sys.executable or Path(argv[1]).resolve() != self.verifier:
            raise Refused('wrong CLI source at start')
        record = {'story': story, 'label': label, 'argv': argv,
                  'body': self.store.blob(Path(argv[2]).read_bytes()),
                  'ca': self.store.blob(Path(_option(argv, '--ca')).read_bytes()),
                  'source_id': self.source_id, 'verifier_sha256': self.verifier_sha}
        self.started_calls[story, label] = record
        self.store.emit('cli-start', record)

    def retain_call(self, test, label, result):
        story = self.check_story(test)
        if label not in CONTROLS[story] or (story, label) in self.calls:
            raise Refused('unexpected or duplicate original CLI invocation')
        response_label, expected, pinned, mode = CONTROLS[story][label]
        original = self.responses.get((story, response_label))
        if original is None:
            raise Refused('CLI has no retained original response')
        argv = list(result.args)
        if len(argv) < 5 or argv[0] != sys.executable or Path(argv[1]).resolve() != self.verifier:
            raise Refused('wrong interpreter or verifier source')
        if digest(self.verifier.read_bytes()) != self.verifier_sha:
            raise Refused('verifier source changed')
        ca = self.store.blob(Path(_option(argv, '--ca')).read_bytes())
        head = _option(argv, '--head') if '--head' in argv else None
        actual_mode = 'ESS-emulation' if '--openssl' in argv else 'ordinary'
        if (ca != original['ca'] or bool(head) != pinned or
                (pinned and head != original['head']) or actual_mode != mode):
            raise Refused('CLI trust/head/mode does not match reviewed control')
        record = {'story': story, 'label': label, 'original': response_label,
                  'source_id': self.source_id, 'argv': argv,
                  'body': self.store.blob(Path(argv[2]).read_bytes()), 'ca': ca,
                  'head': head, 'mode': mode, 'verifier_sha256': self.verifier_sha,
                  'returncode': result.returncode,
                  'stdout': result.stdout, 'stderr': result.stderr,
                  'expected_returncode': expected,
                  'head_origin': ('existing argv; J5 controls derive from earlier DB-pinned verified tail'
                                  if story == STORIES[4] and label != 'primary'
                                  else 'existing argv, unchanged')}
        if mode == 'ESS-emulation':
            record['shim'] = self.store.blob(Path(_option(argv, '--openssl')).read_bytes())
            record['openssl_under_shim'] = self.toolchain
        started = self.started_calls.get((story, label))
        if started is None or any(started[k] != record[k] for k in
                                  ('argv', 'body', 'ca', 'source_id', 'verifier_sha256')):
            raise Refused('CLI completion differs from retained start')
        self.calls[story, label] = record
        self.store.emit('original-cli', record)

    @staticmethod
    def same_verification(original, call):
        return all(original[key] == call[key] for key in
                   ('body', 'ca', 'head', 'source_id', 'verifier_sha256', 'mode'))

    def complete_exports(self, run):
        validate_lifecycle(self.store.events, REQUIRED)
        expected_responses = {(s, label) for s in STORIES for label in ('primary', 'secondary')}
        expected_calls = {(s, label) for s in STORIES for label in CONTROLS[s]}
        if set(self.responses) != expected_responses or set(self.calls) != expected_calls:
            raise Refused('incomplete ten-response/fourteen-invocation coverage')
        for call in self.calls.values():
            verifier_verdict(call['stdout'], call['returncode'], call['expected_returncode'])
        # Primary inputs must be the raw route bytes, not only another successful control.
        for story in STORIES:
            if not self.same_verification(self.responses[story, 'primary'], self.calls[story, 'primary']):
                raise Refused('primary CLI did not verify exact original response')
        self.store.audit()
        if digest(self.verifier.read_bytes()) != self.verifier_sha:
            raise Refused('verifier changed before additional verification')
        additional = 0
        for key, original in self.responses.items():
            reused = next((c for c in self.calls.values()
                           if c['returncode'] == 0 and self.same_verification(original, c)), None)
            if reused:
                self.store.emit('original-verified', {'story': key[0], 'label': key[1],
                                                     'existing_cli': [reused['story'], reused['label']]})
                continue
            additional += 1
            if additional > 5:
                raise Refused('unexpected extra verification scope')
            argv = [sys.executable, str(self.verifier),
                    str(self.store.root / original['body']['$blob']), '--ca',
                    str(self.store.root / original['ca']['$blob']), '--head', original['head']]
            result = run(argv, capture_output=True, text=True, timeout=600)
            self.store.emit('additional-cli', {'story': key[0], 'label': key[1],
                             'argv': argv, 'returncode': result.returncode,
                             'stdout': result.stdout, 'stderr': result.stderr,
                             'original': original, 'mode': 'ordinary',
                             'input_path': argv[2], 'ca_path': argv[4]})
            verdict = verifier_verdict(result.stdout, result.returncode, 0)
            if 'head pinned and reached' not in verdict:
                raise Refused('additional original-export verification failed')
            self.store.emit('original-verified', {'story': key[0], 'label': key[1],
                                                 'additional_cli': True})
        self.store.audit()
        audit_exports(self.store.events, self.store.read_blob, self.source)
        self.closed = True
        return {'original_responses': 10, 'original_cli': 14,
                'additional_cli': additional, 'originals_verified': 10}


def audit_exports(events, read_blob, source):
    """Reconstruct coverage from retained events, not headline result counts."""
    provenances = [e['data'] for e in events if e['kind'] == 'provenance']
    if len(provenances) != 1 or provenances[0]['source'] != source:
        raise Refused('missing or changed source provenance')
    provenance = provenances[0]
    source_id = digest(encoded(source))
    if provenance['source_id'] != source_id:
        raise Refused('wrong source identity')
    responses, calls, extras, verified, starts = {}, {}, {}, {}, {}
    for event in events:
        kind, data = event['kind'], event['data']
        if kind not in ('original-response', 'cli-start', 'original-cli', 'additional-cli', 'original-verified'):
            continue
        key = (data['story'], data['label'])
        table = {'original-response': responses, 'original-cli': calls,
                 'additional-cli': extras, 'original-verified': verified, 'cli-start': starts}[kind]
        if key in table:
            raise Refused('duplicate retained coverage record')
        if kind == 'original-response':
            if key[0] not in STORIES or key[1] not in ('primary', 'secondary'):
                raise Refused('unexpected original response')
            if (data['source_id'] != source_id or data['mode'] != 'ordinary' or
                    data['verifier_sha256'] != provenance['verifier_sha256'] or
                    data['head'] != data['before_head'] or data['head'] != data['after_head']):
                raise Refused('original trust/source/head identity differs')
            raw = read_blob(data['body'])
            read_blob(data['ca'])
            tail = max(json.loads(raw)['events'], key=lambda e: e['seq'])
            if f"{tail['seq']}:{base64.b64decode(tail['row_hash'], validate=True).hex()}" != data['head']:
                raise Refused('retained original does not reach observed head')
        elif kind == 'cli-start':
            if key[0] not in CONTROLS or key[1] not in CONTROLS[key[0]]:
                raise Refused('unexpected CLI start')
            read_blob(data['body']); read_blob(data['ca'])
        elif kind == 'original-cli':
            if key[0] not in CONTROLS or key[1] not in CONTROLS[key[0]]:
                raise Refused('unexpected original CLI')
            started = starts.get(key)
            if started is None or any(started[k] != data[k] for k in
                                      ('argv', 'body', 'ca', 'source_id', 'verifier_sha256')):
                raise Refused('CLI completion lacks matching start')
            label, expected, pinned, mode = CONTROLS[key[0]][key[1]]
            original = responses.get((key[0], label))
            if original is None:
                raise Refused('CLI precedes original')
            if (data['original'] != label or data['expected_returncode'] != expected or
                    data['returncode'] != expected or data['mode'] != mode or
                    data['source_id'] != source_id or data['ca'] != original['ca'] or
                    data['verifier_sha256'] != original['verifier_sha256'] or
                    data['head'] != (original['head'] if pinned else None)):
                raise Refused('retained CLI result/trust/control mismatch')
            verifier_verdict(data['stdout'], data['returncode'], expected)
            read_blob(data['body']); read_blob(data['ca'])
            argv = data['argv']
            if (argv[0] != provenance['toolchain']['executable'] or
                    str(Path(argv[1]).resolve()) != provenance['verifier_path']):
                raise Refused('retained CLI source path mismatch')
            expected_argv = argv[:3] + ['--ca', _option(argv, '--ca')]
            if mode == 'ESS-emulation':
                read_blob(data['shim'])
                expected_argv += ['--openssl', _option(argv, '--openssl'), '--explain']
                if data['openssl_under_shim'] != provenance['toolchain']:
                    raise Refused('ESS underlying toolchain differs')
            if pinned:
                expected_argv += ['--head', original['head']]
            if argv != expected_argv:
                raise Refused('retained argv differs from existing control')
        elif kind == 'additional-cli':
            original = responses.get(key)
            if (original is None or data['original'] != original or data['mode'] != 'ordinary' or
                    'head pinned and reached' not in verifier_verdict(
                        data['stdout'], data['returncode'], 0) or
                    data['argv'] != [provenance['toolchain']['executable'], provenance['verifier_path'],
                                     data['input_path'], '--ca', data['ca_path'], '--head', original['head']] or
                    not data['input_path'].endswith('/' + original['body']['$blob']) or
                    not data['ca_path'].endswith('/' + original['ca']['$blob'])):
                raise Refused('additional original verification is not successful')
        else:
            original = responses.get(key)
            if original is None:
                raise Refused('verification has no original')
            if 'existing_cli' in data:
                call = calls.get(tuple(data['existing_cli']))
                if call is None or call['returncode'] != 0 or not Capture.same_verification(original, call):
                    raise Refused('reused invocation does not verify exact original')
            elif data.get('additional_cli') is not True or key not in extras:
                raise Refused('original verification lacks a successful invocation')
        table[key] = data
    expected_responses = {(s, label) for s in STORIES for label in ('primary', 'secondary')}
    expected_calls = {(s, label) for s in STORIES for label in CONTROLS[s]}
    if (set(responses) != expected_responses or set(calls) != expected_calls or
            set(starts) != expected_calls or
            set(verified) != expected_responses or len(extras) > 5):
        raise Refused('incomplete retained export coverage')
    for story in STORIES:
        if not Capture.same_verification(responses[story, 'primary'], calls[story, 'primary']):
            raise Refused('primary CLI input is not original bytes')
    return True


_active = None


@contextmanager
def activated(capture):
    global _active
    if _active is not None:
        raise Refused('capture already active')
    _active = capture
    try:
        yield capture
    finally:
        _active = None


def before_response(test, tenant):
    if _active is None:
        return None
    story = _active.check_story(test)
    return {'story': story, 'tenant': tenant, 'head': _head(test.conn, tenant)}


def response(test, label, served, ca_path, before):
    if _active is not None:
        _active.retain_response(test, label, served, ca_path, before)


def invocation(test, label, result):
    if _active is not None:
        _active.retain_call(test, label, result)


def before_invocation(test, label, argv):
    if _active is not None:
        _active.start_call(test, label, argv)
