*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

#!/usr/bin/env python3
"""PR57 six-case proposal. NEVER executed during preparation; needs separate lease.
No backend/ceremony signature. Exact source + engine evidence still needs review.
"""
import argparse
import contextlib
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import signal
import stat
import subprocess
import sys
import time

S = Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad')
SOURCE = S / 'makers/stranger-namespace-CURE-4651-artifacts/stranger_namespace.py'
SOURCE_SHA = '8f7bc96c1b092dfa7abba6b09f779de3c2ed9fc948b20e4917d2418c4aee3a88'
SOURCE_COMMIT = '452bc9c79443b44a71e70373ec014683884e6b08'
RECORDED_IMAGE_PREFIX = '78387bc3881b'  # Earlier inventory had no full immutable pin.
CASES = (('direct', 'positive'), ('nested', 'positive'), ('fast-orphan', 'positive'),
         ('held', 'positive'), ('held', 'supervisor-loss'), ('held', 'journal-path-loss'))
DOCKER = ['docker', '--context', 'desktop-linux']


def need(value, message):
    if not value:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return (json.dumps(value, sort_keys=True) + '\n').encode()


def strict(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, 'duplicate JSON key')
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=pairs)


def save(path, raw):
    with Path(path).open('xb') as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


def record(path, value):
    save(path, canonical(value))


@contextlib.contextmanager
def wall(seconds):
    """Additional POSIX wall alarm; loss of controller/host is incomplete, never success."""
    def expired(signum, frame):
        raise TimeoutError('outer wall budget expired')
    previous = signal.signal(signal.SIGALRM, expired)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield time.monotonic() + seconds
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)


class Commands:
    def __init__(self, folder):
        self.folder = folder
        self.count = 0
        self.cli_unclosed = False

    def call(self, argv, deadline):
        self.count += 1
        stem = self.folder / ('command-%03d' % self.count)
        remaining = deadline - time.monotonic()
        need(remaining > .5, 'insufficient remaining command budget')
        budget = min(5.0, remaining)
        record(str(stem) + '-start.json', {'argv': argv, 'utc_unix': time.time(),
               'monotonic': time.monotonic(), 'timeout_seconds': budget,
               'environment': 'inherited host CLI environment; explicit desktop-linux context; no container env injection'})
        process = None
        out, err, code, fault = b'', b'', None, None
        started = time.monotonic()
        try:
            process = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            out, err = process.communicate(timeout=max(.01, budget - .3))
            code = process.returncode
        except BaseException as exc:
            fault = type(exc).__name__ + ': ' + str(exc)
            if isinstance(exc, subprocess.TimeoutExpired):
                out, err = exc.output or b'', exc.stderr or b''
            if process is not None:
                # Only this exact still-unreaped CLI child; never a host-wide process target.
                try:
                    process.kill()
                    out, err = process.communicate(timeout=.2)
                    code = process.returncode
                except BaseException as close_exc:
                    self.cli_unclosed = True
                    if isinstance(close_exc, subprocess.TimeoutExpired):
                        out = close_exc.output if close_exc.output is not None else out
                        err = close_exc.stderr if close_exc.stderr is not None else err
                    fault += '; own CLI closure uncertain: ' + repr(close_exc)
            if isinstance(exc, (KeyboardInterrupt, SystemExit)):
                fault += '; interruption'
        finally:
            save(str(stem) + '-stdout.bin', out)
            save(str(stem) + '-stderr.bin', err)
            record(str(stem) + '-result.json', {'exit': code, 'fault': fault,
                   'elapsed_seconds': time.monotonic() - started})
        need(fault is None, 'command observation failed: ' + str(fault))
        return code, out, err

    def docker(self, args, deadline):
        return self.call(DOCKER + args, deadline)

    def json(self, args, deadline):
        code, out, _ = self.docker(args, deadline)
        need(code == 0, 'Docker command refused')
        value = strict(out)
        need(isinstance(value, list) and len(value) == 1, 'one engine object required')
        return value[0]


def process_identity(value, init=False):
    need(isinstance(value, dict) and set(value) == {'pid', 'start_ticks'}, 'identity fields')
    need(type(value['pid']) is int and type(value['start_ticks']) is int, 'identity integer types')
    need((value['pid'] == 1 if init else value['pid'] > 1) and value['start_ticks'] > 0, 'identity range')


def prefix_records(raw, attempt, scenario):
    """Independent semantic prefix check; helper's hash of opaque lines is insufficient."""
    lines = raw.splitlines(keepends=True)
    need(len(lines) >= 3 and all(x.endswith(b'\n') for x in lines[:3]), 'three complete prefix records')
    rows = [strict(x) for x in lines[:3]]
    extra = {'nonce'} if scenario == 'held' else set()
    fields = [{'seq', 'kind', 'attempt', 'source_sha256', 'scenario', 'namespace', 'supervisor'} | extra,
              {'seq', 'kind', 'attempt', 'source_sha256', 'identity'},
              {'seq', 'kind', 'attempt', 'source_sha256'}]
    for seq, (row, keys, kind, raw_line) in enumerate(zip(rows, fields, ('start', 'leader', 'launching_closed'), lines)):
        need(isinstance(row, dict) and set(row) == keys, 'prefix exact fields')
        need(canonical(row) == raw_line, 'prefix canonical raw bytes')
        need(type(row['seq']) is int and row['seq'] == seq and row['kind'] == kind, 'prefix lifecycle')
        need(type(row['attempt']) is str and row['attempt'] == attempt, 'prefix attempt')
        need(type(row['source_sha256']) is str and row['source_sha256'] == SOURCE_SHA, 'prefix source')
    start, leader, _ = rows
    need(type(start['scenario']) is str and start['scenario'] == scenario, 'prefix scenario')
    need(type(start['namespace']) is str and re.fullmatch(r'pid:\[[1-9][0-9]*\]', start['namespace']), 'namespace')
    process_identity(start['supervisor'], init=True)
    process_identity(leader['identity'])
    need(leader['identity']['start_ticks'] >= start['supervisor']['start_ticks'], 'leader predates init')
    if scenario == 'held':
        need(type(start['nonce']) is str and re.fullmatch(r'[0-9a-f]{32}', start['nonce']), 'nonce')
    context = {key: start[key] for key in ('attempt', 'source_sha256', 'scenario', 'namespace', 'supervisor')}
    if scenario == 'held':
        context['nonce'] = start['nonce']
    return context, leader['identity'], b''.join(lines[:3])


def inspect_scope(obj, cid, created, name, image, source, container_parent, attempt, cmd):
    need(obj['Id'] == cid and obj['Created'] == created and obj['Name'] == '/' + name, 'container identity changed')
    need(obj['Image'] == image, 'container image changed')
    config, host = obj['Config'], obj['HostConfig']
    need(config['Image'] == image and config['Entrypoint'] == ['python3'] and config['Cmd'] == cmd, 'actual command differs')
    need(config['User'] == '0:0' and not config.get('Volumes'), 'unexpected user or declared volume')
    need(config.get('WorkingDir', '') in ('', '/') and not config.get('Healthcheck'), 'inherited workdir/healthcheck outside profile')
    need(host.get('RestartPolicy', {}).get('Name') in ('', 'no'), 'automatic restart forbidden')
    need(host.get('IpcMode') == 'private' and host.get('UTSMode', '') == '', 'shared namespace forbidden')
    need(config.get('Labels', {}).get('libration.pr57.attempt') == attempt, 'ownership label mismatch')
    need(host['NetworkMode'] == 'none' and not host['Privileged'] and host['ReadonlyRootfs'] is True, 'security mismatch')
    need(host.get('PidMode', '') in ('', 'private') and not host.get('Init'), 'must be private PID namespace without init wrapper')
    need(not host.get('CapAdd') and set(host.get('CapDrop') or []) == {'ALL'}, 'capability mismatch')
    need(set(host.get('SecurityOpt') or []) in ({'no-new-privileges'}, {'no-new-privileges:true'}), 'security options mismatch')
    need(not host.get('PortBindings') and not config.get('ExposedPorts'), 'ports forbidden')
    need(host['PidsLimit'] == 32 and host['Memory'] == 134217728 and host['NanoCpus'] == 1000000000, 'resource bounds mismatch')
    need(host.get('Tmpfs') == {'/tmp': 'rw,noexec,nosuid,size=16m'}, 'tmpfs mismatch')
    need(not host.get('Devices') and not host.get('DeviceRequests') and not host.get('VolumesFrom'), 'extra device/volume access')
    mounts = obj['Mounts']
    need(len(mounts) == 2 and all(m['Type'] == 'bind' for m in mounts), 'unexpected actual mount/volume')
    expected = {'/supervisor.py': (str(source), False), '/evidence': (str(container_parent), True)}
    need({m['Destination'] for m in mounts} == set(expected), 'mount destinations')
    for m in mounts:
        src, rw = expected[m['Destination']]
        need(m['Source'] == src and m['RW'] is rw and m.get('Propagation') == 'rprivate', 'private exact mount mismatch')
    return []  # Actual observed mount list establishes zero volumes, not an image-tag assumption.


def snapshot(ns, run, observations, label):
    target = observations / label
    target.mkdir()
    rows = []
    if run.exists():
        for path in sorted(run.iterdir()):
            raw, owned = ns.read_owned(path)
            save(target / path.name, raw)
            rows.append({'name': path.name, 'bytes': len(raw), 'sha256': digest(raw), 'device_inode': owned})
    record(target / 'artifact-manifest.json', rows)


def ready_in_budget(until, now):
    need(now < until, 'readiness observation/intervention deadline')


def validate_positive_flags(validation):
    value = strict(validation)
    need(isinstance(value, dict) and set(value) == {
        'bounded_record_consistent', 'runtime_qualified', 'ceremony_complete'}, 'validator result fields')
    need(value['bounded_record_consistent'] is True
         and value['runtime_qualified'] is False and value['ceremony_complete'] is False,
         'validator flags must be exact booleans')


def validate_ready_suffix(journal, prefix, attempt, ready):
    need(journal.startswith(prefix), 'journal prefix differs')
    expected = canonical({'seq': 3, 'kind': 'ready', 'attempt': attempt,
                          'source_sha256': SOURCE_SHA, 'marker': ready})
    need(expected.startswith(journal[len(prefix):]), 'ready journal suffix differs')


def ready_capture(ns, run, observations, attempt, until):
    ready_in_budget(until, time.monotonic())
    while not os.path.lexists(run / 'ready.json'):
        ready_in_budget(until, time.monotonic())
        time.sleep(.01)  # Bounded file-readiness polling; no Docker action retried.
    ready_raw, ready_inode = ns.read_owned(run / 'ready.json')
    ready = strict(ready_raw)
    need(ready_raw == canonical(ready), 'noncanonical ready')
    journal, journal_inode = ns.read_owned(run / 'events.jsonl')
    context, leader, prefix = prefix_records(journal, attempt, 'held')
    ns.validate_ready(ready, context, leader, prefix)  # Correlation only, after independent semantics.
    lines = journal.splitlines(keepends=True)
    validate_ready_suffix(journal, prefix, attempt, ready)
    save(observations / 'ready-original.json', ready_raw)
    save(observations / 'prefix-original.jsonl', prefix)
    save(observations / 'journal-at-ready.jsonl', journal)
    record(observations / 'ready-observation.json', {'ready_inode': ready_inode, 'journal_inode': journal_inode,
           'observed_at_unix': time.time(), 'observed_monotonic': time.monotonic(),
           'ready_until_monotonic': until, 'context': context, 'leader': leader,
           'post_prefix_observed_bytes': len(journal) - len(prefix),
           'post_prefix_complete_line': len(lines) == 4 and lines[3].endswith(b'\n'),
           'namespace_and_process_identities': 'emitted by bound toy source, not independently host-authenticated'})
    ready_in_budget(until, time.monotonic())
    return context, ready, ready_raw, journal_inode


def case(ns, index, scenario, control, root, lease, image, source):
    folder = root / ('case-%02d-%s-%s' % (index, scenario, control))
    folder.mkdir()
    obs = folder / 'observer'; obs.mkdir()
    container_parent = folder / 'container-output'; container_parent.mkdir()
    run = container_parent / 'run'
    commands = Commands(obs)
    attempt = 'pr57-' + lease + '-' + str(index)
    name = 'libration-' + attempt
    cmd = ['-I', '/supervisor.py', 'supervise', '--attempt', attempt, '--scenario', scenario, '--output', '/evidence/run']
    cid = created = None
    create_attempted = False
    case_started = time.monotonic()
    result = {'started_unix': time.time(), 'case': index, 'scenario': scenario, 'control': control, 'attempt': attempt,
              'runtime_qualified': False, 'ceremony_complete': False, 'case_expectation_met': False,
              'closure_confirmed': False, 'failure': None}
    try:
        with wall(45) as deadline:
            code, out, _ = commands.docker(['container', 'ls', '--all', '--no-trunc', '--filter', 'name=^/' + name + '$', '--format', '{{.ID}}'], deadline)
            need(code == 0 and out == b'', 'leased name must be observably absent')
            create_attempted = True
            args = ['create', '--pull=never', '--name', name, '--label', 'libration.pr57.attempt=' + attempt,
                    '--network', 'none', '--restart=no', '--cap-drop', 'ALL', '--security-opt', 'no-new-privileges',
                    '--pids-limit', '32', '--memory', '128m', '--cpus', '1', '--user', '0:0',
                    '--read-only', '--tmpfs', '/tmp:rw,noexec,nosuid,size=16m',
                    '--mount', 'type=bind,src=' + str(source) + ',dst=/supervisor.py,readonly,bind-propagation=rprivate',
                    '--mount', 'type=bind,src=' + str(container_parent) + ',dst=/evidence,bind-propagation=rprivate',
                    '--entrypoint', 'python3', image, *cmd]
            code, out, _ = commands.docker(args, deadline)
            need(code == 0 and re.fullmatch(rb'[0-9a-f]{64}\n', out), 'create identity not established; no cleanup by name')
            cid = out.decode().strip()
            first = commands.json(['inspect', cid], deadline)
            need(first['Id'] == cid and type(first['Created']) is str, 'initial identity')
            created = first['Created']
            inspect_scope(first, cid, created, name, image, source, container_parent, attempt, cmd)
            need(first['State']['Status'] == 'created', 'not unstarted')
            need(digest(source.read_bytes()) == SOURCE_SHA, 'source changed')
            start_invoked = time.monotonic()
            ready_until = min(deadline, start_invoked + 10)
            result['start_invoked_monotonic'] = start_invoked
            result['ready_until_monotonic'] = ready_until
            code, _, _ = commands.docker(['start', cid], deadline); need(code == 0, 'start failed')
            result['start_returned_monotonic'] = time.monotonic()
            if scenario == 'held':
                context, ready, ready_raw, journal_inode = ready_capture(ns, run, obs, attempt, ready_until)
                live = commands.json(['inspect', cid], deadline)
                inspect_scope(live, cid, created, name, image, source, container_parent, attempt, cmd)
                need(live['State']['Running'] is True and live['State']['Status'] == 'running', 'not live at intervention')
                need(not os.path.lexists(run / 'release.json'), 'preexisting release')
                if control == 'supervisor-loss':
                    ready_in_budget(ready_until, time.monotonic())
                    code, _, _ = commands.docker(['kill', '--signal', 'KILL', cid], ready_until)
                    need(code == 0, 'kill not observed successful')
                else:
                    if control == 'journal-path-loss':
                        preserved = run / 'preserved-events.jsonl'
                        ns.check_path(run / 'events.jsonl', journal_inode)
                        need(not os.path.lexists(preserved), 'preserved target already exists')
                        # Exclusive fresh case directory, one controller writer. No hostile-writer guarantee.
                        ready_in_budget(ready_until, time.monotonic())
                        os.rename(run / 'events.jsonl', preserved)
                        ns.check_path(preserved, journal_inode)
                        need(not os.path.lexists(run / 'events.jsonl'), 'journal remained after rename')
                        snapshot(ns, run, obs, 'after-rename-before-release')
                    release = {**ready, 'phase': 'release-held-child', 'ready_sha256': digest(ready_raw)}
                    ns.validate_release(release, ready, ready_raw)
                    ready_in_budget(ready_until, time.monotonic())
                    ns.publish_once(run / 'release.json', canonical(release))
                    save(obs / 'release-original.json', canonical(release))
            code, wait_out, _ = commands.docker(['wait', cid], deadline)
            need(code == 0 and re.fullmatch(rb'[0-9]+\n', wait_out), 'wait status missing')
            code, _, _ = commands.docker(['logs', cid], deadline); need(code == 0, 'log read failure')
            final = commands.json(['inspect', cid], deadline)
            inspect_scope(final, cid, created, name, image, source, container_parent, attempt, cmd)
            need(final['State']['Status'] == 'exited' and final['State']['Running'] is False, 'not exited')
            need(type(final['State']['ExitCode']) is int and int(wait_out) == final['State']['ExitCode'], 'wait/inspect disagreement')
            need(final['State']['OOMKilled'] is False, 'OOM invalidates control')
            if scenario != 'held':
                raw, _ = ns.read_owned(run / 'events.jsonl')
                context, _, _ = prefix_records(raw, attempt, scenario)
            binding = {**context, 'container_id': cid, 'created': created, 'image_id': image,
                       'container_state': final['State']['Status'], 'container_exit_code': final['State']['ExitCode'],
                       'oom_killed': final['State']['OOMKilled']}
            record(obs / 'binding.json', binding)
            snapshot(ns, run, obs, 'terminal-originals')
            code, validation, _ = commands.call([sys.executable, '-I', str(source), 'validate-records', '--output', str(run), '--binding', str(obs / 'binding.json')], deadline)
            if control == 'positive':
                need(final['State']['ExitCode'] == 0 and code == 0, 'positive did not complete')
                validate_positive_flags(validation)
            else:
                need(final['State']['ExitCode'] != 0 and code == 2 and not os.path.lexists(run / 'receipt.json'), 'loss did not refuse')
                if control == 'supervisor-loss':
                    need(final['State']['ExitCode'] == 137 and not os.path.lexists(run / 'release.json'), 'unexpected signal outcome/release')
                else:
                    need(not os.path.lexists(run / 'events.jsonl'), 'journal recreated after loss')
                    ns.check_path(run / 'preserved-events.jsonl', journal_inode)
            need(digest(source.read_bytes()) == SOURCE_SHA, 'final source changed')
            result['case_expectation_met'] = True
    except BaseException as exc:
        result['failure'] = type(exc).__name__ + ': ' + str(exc)
    finally:
        # Separate finite closure budget. Uncertain identity never authorizes name cleanup.
        try:
            with wall(15) as deadline:
                if cid is not None and created is not None:
                    live = commands.json(['inspect', cid], deadline)
                    need(live['Id'] == cid and live['Created'] == created and live['Name'] == '/' + name
                         and live['Config'].get('Labels', {}).get('libration.pr57.attempt') == attempt, 'closure identity changed')
                    volumes = [m.get('Name') for m in live['Mounts'] if m['Type'] == 'volume']
                    record(obs / 'actual-closure-volumes.json', volumes)
                    # Unexpected volumes are not assumed owned. Retain them and report incomplete.
                    rm = ['rm', '-f'] + ([] if volumes else ['-v']) + [cid]
                    code, _, _ = commands.docker(rm, deadline); need(code == 0, 'owned-ID removal failed')
                    code, out, _ = commands.docker(['container', 'ls', '--all', '--no-trunc', '--filter', 'id=' + cid, '--format', '{{.ID}}'], deadline)
                    need(code == 0 and out == b'' and not volumes and not commands.cli_unclosed, 'closure absent/unowned-volume/CLI observation incomplete')
                    result['closure_confirmed'] = True
                elif not create_attempted:
                    need(not commands.cli_unclosed, 'no container create, but owned CLI closure unresolved')
                    result['closure_confirmed'] = True
                else:
                    raise ValueError('create may have occurred but full ID+Created was not established; stop, no cleanup by name')
        except BaseException as exc:
            result['closure_failure'] = type(exc).__name__ + ': ' + str(exc)
        result['total_case_and_closure_seconds'] = time.monotonic() - case_started
        result['cli_unclosed'] = commands.cli_unclosed
        record(obs / 'case-result.json', result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lease', required=True, help='separately granted unique lease token, not permission by itself')
    args = parser.parse_args()
    need(re.fullmatch(r'[a-z0-9-]{1,24}', args.lease), 'lease token shape')
    need(sys.platform == 'darwin', 'this proposed controller profile is macOS only')
    raw = SOURCE.read_bytes(); need(digest(raw) == SOURCE_SHA, 'reviewed source mismatch')
    root = S / ('namespace-pr57-qualification-' + args.lease)
    root.mkdir(exist_ok=False)
    source = root / 'supervisor.py'; save(source, raw); source.chmod(0o444)
    record(root / 'preparation.json', {'source_commit': SOURCE_COMMIT, 'source_sha256': SOURCE_SHA,
           'controller_sha256': digest(Path(__file__).read_bytes()), 'lease': args.lease,
           'recorded_image_prefix': RECORDED_IMAGE_PREFIX, 'runtime_qualified': False, 'ceremony_complete': False})
    preflight = root / 'preflight'; preflight.mkdir()
    commands = Commands(preflight)
    results = []
    error = None
    try:
        with wall(15) as deadline:
            context = commands.json(['context', 'inspect', 'desktop-linux'], deadline)
            need(context['Name'] == 'desktop-linux' and context['Endpoints']['docker']['Host'].startswith('unix://'), 'unexpected engine endpoint')
            image = commands.json(['image', 'inspect', RECORDED_IMAGE_PREFIX], deadline)
            image_id = image['Id']
            need(re.fullmatch(r'sha256:[0-9a-f]{64}', image_id) and image_id.startswith('sha256:' + RECORDED_IMAGE_PREFIX), 'recorded local image mismatch')
            need(image['Os'] == 'linux' and image['Architecture'] == 'arm64', 'image platform mismatch')
            config = image['Config']
            need(config.get('WorkingDir', '') in ('', '/') and not config.get('Healthcheck'), 'image workdir/healthcheck outside profile')
            need(not config.get('Volumes') and not config.get('ExposedPorts') and config.get('User', '') in ('', '0', '0:0'), 'image volumes/ports/user outside profile')
            record(root / 'resolved-local-image-pin.json', {'id': image_id, 'repo_digests': image.get('RepoDigests'),
                   'entrypoint': config.get('Entrypoint'), 'cmd': config.get('Cmd'), 'user': config.get('User'),
                   'volumes': config.get('Volumes'), 'pin_resolved_now_not_historical_full_pin': True})
        spec = importlib.util.spec_from_file_location('reviewed_namespace', source)
        ns = importlib.util.module_from_spec(spec); spec.loader.exec_module(ns)
        for index, (scenario, control) in enumerate(CASES, 1):
            result = case(ns, index, scenario, control, root, args.lease, image_id, source)
            results.append(result)
            if not result['case_expectation_met'] or not result['closure_confirmed']:
                raise ValueError('case failed or closure incomplete; no further cases/retry')
    except BaseException as exc:
        error = type(exc).__name__ + ': ' + str(exc)
    record(root / 'controller-result.json', {'source_commit': SOURCE_COMMIT, 'results': results,
           'failure': error, 'six_case_expectations_met': len(results) == 6 and error is None,
           'runtime_qualified': False, 'ceremony_complete': False,
           'preflight_cli_unclosed': commands.cli_unclosed,
           'requires_independent_review_of_original_observations': True})
    # Original output bytes remain unredacted. A later redacted copy needs separate identities.
    manifest = []
    for path in sorted(root.rglob('*')):
        if path.is_file() and not path.is_symlink():
            data = path.read_bytes()
            manifest.append({'relative_path': str(path.relative_to(root)), 'bytes': len(data), 'sha256': digest(data)})
    record(root / 'original-artifact-manifest.json', manifest)
    return 0 if len(results) == 6 and error is None else 2


if __name__ == '__main__':
    raise SystemExit(main())
