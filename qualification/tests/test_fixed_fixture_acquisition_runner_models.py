"""Prospective models of the actual acquisition runner; ALL UNRUN.

Every replacement, each made with unittest.mock only:
- core.supervise is replaced by native_model below (the native boundary);
- the stdlib clock time.monotonic is pinned at 100.0 in setUp, and the two
  budget models replace it with an advancing clock;
- the stdlib randomness secrets.token_hex is pinned to NONCE, then SECRET,
  and the first model asserts its exact call arguments (16, then 32);
- the first model replaces os.environ with only fictional entries
  (patch.dict, clear=True) to detect inheritance, so no host value can
  reach an assertion message;
- os.fsync (stream-sync model) and core.publish (publication, group-order) are
  delegating fault injectors failing one named call; the late-signal models'
  core.publish always delegates, then appends one fictional signal.
No other 6287 or core logic is replaced. This is not native process, daemon,
credential, deadline, filesystem-failure or crash qualification.
"""
from contextlib import ExitStack
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import call as mock_call, patch  # Model 1 binds `call` as a loop variable.

from qualification import fixed_fixture_acquisition as subject
from qualification.tests.test_fixed_fixture_acquisition_models import (
    CID, IMAGE, NONCE, projected)


SECRET = 'e' * 64  # Fictional synthetic secret.
STDERR = b'fictional complete diagnostic\n'
NAME = 'libration-legacy26-' + NONCE
ROUTE = ('/fictional/docker', '--config', '/fictional/config', '--context', 'fictional', 'container')
# Independent literal, not subject._INSPECT: Config, Config.Env and State.Error stay out.
# ponytail: hand-restated template; a deliberate template change must edit both.
INSPECT = ('{"Id":{{json .Id}},"Image":{{json .Image}},"Name":{{json .Name}},'
           '"Created":{{json .Created}},"Labels":{{json .Config.Labels}},'
           '"Status":{{json .State.Status}},"Running":{{json .State.Running}},'
           '"Paused":{{json .State.Paused}},"Restarting":{{json .State.Restarting}},'
           '"Dead":{{json .State.Dead}},"OOMKilled":{{json .State.OOMKilled}},'
           '"ExitCode":{{json .State.ExitCode}},"StartedAt":{{json .State.StartedAt}},'
           '"FinishedAt":{{json .State.FinishedAt}},"RestartCount":{{json .RestartCount}},'
           '"RestartPolicy":{{json .HostConfig.RestartPolicy}},'
           '"RequestedPorts":{{json .HostConfig.PortBindings}},'
           '"Ports":{{json .NetworkSettings.Ports}},"Mounts":{{json .Mounts}}}')


class AcquisitionRunnerModels(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.parent = Path(self.temp.name)
        self.parent.chmod(0o700)
        self.route = subject.DockerRoute('/fictional/docker', '/fictional/config', 'fictional')
        self.record = {}
        self.pending = []
        self.calls = []
        self.stream_fds = set()
        self.violations = []
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(patch.object(subject.time, 'monotonic', return_value=100.0))
        self.token_hex = self.stack.enter_context(patch.object(subject.secrets, 'token_hex', side_effect=[NONCE, SECRET]))
        # Every possible supervisor call is replaced, including unexpected ones.
        self.supervisor = self.stack.enter_context(patch.object(subject.core, 'supervise', side_effect=self.native_model))

    def boundary(self, ok, reason):
        # Value-free: the fixed reason is recorded and raised; invoke() refuses any record.
        if not ok:
            self.violations.append(reason)
            raise AssertionError(reason)

    def native_model(self, argv, cwd, env, out, err, record, pending,
                     launch_path, cleanup_path, binding, *, seconds):
        stage = binding['stage']
        self.calls.append(dict(stage=stage, argv=tuple(argv), cwd=cwd,
                               env=dict(env), seconds=seconds, binding=dict(binding)))
        self.stream_fds.update((out.fileno(), err.fileno()))
        directory = Path(self.record['private_directory'])
        # 6304 A3 / 6303 A2: the caller's own list (identity, not a copy), fixed private
        # launch/cleanup paths, and the exact secret-free binding that real supervise publishes.
        self.boundary(pending is self.pending, 'supervisor did not receive the caller pending list')
        self.boundary(Path(launch_path) == directory / (stage + '.launch.json'), 'launch path is not the fixed private path')
        self.boundary(Path(cleanup_path) == directory / (stage + '.cleanup.json'), 'cleanup path is not the fixed private path')
        self.boundary(binding == {'kind': 'private-fictional-acquisition', 'stage': stage}, 'binding is not the exact secret-free binding')
        if stage == 'create':
            cidfile = Path(argv[argv.index('--cidfile') + 1])
            # 6304 A7: refuse, before any write, a cidfile outside the private directory.
            self.boundary(cidfile.parent == directory, 'cidfile outside the private directory; nothing written')
            cidfile.write_bytes((CID + '\n').encode())
            cidfile.chmod(0o600)
            data = (CID + '\n').encode()
        elif stage == 'start':
            data = (CID + '\n').encode()
        elif stage == 'inspect':
            data = json.dumps(projected()).encode()
        else:
            raise AssertionError('unexpected native stage')
        out.write(data)
        err.write(STDERR)
        record.update(normalized_exit=0, direct_child_reaped=True, direct_group_empty=True)

    def invoke(self, image=IMAGE):
        try:
            return subject.acquire(image, self.route, self.parent, 200.0,
                                   self.pending, self.record)
        finally:
            # A boundary violation is refused even when acquire folds it into its own group.
            self.assertEqual(self.violations, [])

    def assert_secret_not_retained(self):
        # 6304 A2, value-free messages: every retained private file (stage records and
        # result JSON, retained identity, private acquisition record), the in-memory
        # record, and every supervise binding.
        directory = Path(self.record['private_directory'])
        for path in directory.iterdir():
            self.assertFalse(SECRET.encode() in path.read_bytes(), path.name)
        self.assertFalse(SECRET in repr(self.record), 'in-memory private record')
        self.assertFalse(SECRET in repr([entry['binding'] for entry in self.calls]), 'supervise binding')

    def assert_raw_create_streams(self):
        # Failure paths keep the exact bytes the native model wrote, matching the record.
        directory = Path(self.record['private_directory'])
        self.assertEqual((directory / 'create.stdout').read_bytes(), (CID + '\n').encode())
        self.assertEqual((directory / 'create.stderr').read_bytes(), STDERR)
        for entry in self.record['commands'][0]['streams']:
            self.assertEqual({key: entry[key] for key in ('bytes', 'sha256')}, subject.core.digest(directory / entry['path']))
        self.assert_secret_not_retained()

    def test_actual_runner_uses_fixed_route_and_create_only_noninherited_secret(self):
        # 6304 A4: clear=True, so the environment holds only fictional entries and a
        # failing environment assertion can print no host value.
        with patch.dict(os.environ, {'DOCKER_HOST': 'fictional-invalid', 'UNRELATED_SECRET': 'fictional'}, clear=True):
            result = self.invoke()
        directory = result.private_directory
        # 6304 A1: reservation and secret strength (S:287, S:289), keeping the fixed pins.
        self.assertEqual(self.token_hex.call_args_list, [mock_call(16), mock_call(32)])
        self.assertEqual(directory, str(self.parent / NAME))
        self.assertEqual([call['stage'] for call in self.calls], ['create', 'start', 'inspect'])
        for call in self.calls:
            self.assertEqual(call['argv'][:6], ROUTE)
            self.assertEqual(call['cwd'], directory)
            self.assertEqual(call['env'], {'LANG': 'C', 'LC_ALL': 'C', **({'POSTGRES_PASSWORD': SECRET} if call['stage'] == 'create' else {})})
            for element in call['argv']:
                self.assertNotIn(SECRET, element)  # Substring of every element, not tuple membership.
        create = self.calls[0]['argv']
        self.assertIn('--pull=never', create)
        self.assertIn('--restart=no', create)
        self.assertEqual(create[create.index('--publish') + 1], '127.0.0.1::5432/tcp')
        self.assertEqual(create[-4:], (IMAGE, 'postgres', '-c', 'password_encryption=scram-sha-256'))
        # ponytail: restated from independent literals, not the subject's argv code; a deliberate argv change must edit both.
        self.assertEqual(create, ROUTE + (
            'create', '--pull=never', '--restart=no', '--name', NAME,
            '--label', 'com.libration.fixture=' + NONCE,
            '--cidfile', os.path.join(directory, 'container.cid'),
            '--publish', '127.0.0.1::5432/tcp',
            '--mount', 'type=volume,dst=/var/lib/postgresql,volume-nocopy',
            '--env', 'POSTGRES_PASSWORD', '--env', 'POSTGRES_USER=postgres',
            '--env', 'POSTGRES_DB=postgres', '--env', 'POSTGRES_HOST_AUTH_METHOD=scram-sha-256',
            IMAGE, 'postgres', '-c', 'password_encryption=scram-sha-256'))
        self.assertEqual(self.calls[1]['argv'][6:], ('start', CID))
        self.assertEqual(self.calls[2]['argv'][6:], ('inspect', '--format', INSPECT, CID))
        # 6304 A2: the scan below is not vacuous; every retained private file exists.
        self.assertEqual(sorted(path.name for path in Path(directory).iterdir()), sorted(
            [stage + suffix for stage in ('create', 'start', 'inspect')
             for suffix in ('.stdout', '.stderr', '.result.json')] +
            ['container.cid', 'retained-identity.json', 'private-acquisition.json']))
        self.assert_secret_not_retained()

    def test_each_runner_uses_remaining_original_budget_without_renewal(self):
        clock = [100.0]
        original = self.native_model
        def advancing(*args, **kwargs):
            original(*args, **kwargs)
            clock[0] += 10.0
        self.supervisor.side_effect = advancing
        with patch.object(subject.time, 'monotonic', side_effect=lambda: clock[0]):
            self.invoke()
        allowance = sum(subject.core.GRACES) + 1.0
        self.assertEqual([call['seconds'] for call in self.calls],
                         [100.0 - allowance, 90.0 - allowance, 80.0 - allowance])

    def test_success_retains_complete_streams_with_matching_private_digests(self):
        result = self.invoke()
        directory = Path(result.private_directory)
        # 6303 A3: success-path stdout bytes, compared directly.
        stdout = {'create': (CID + '\n').encode(), 'start': (CID + '\n').encode(),
                  'inspect': json.dumps(projected()).encode()}
        self.assertEqual(len(self.record['commands']), 3)
        for command in self.record['commands']:
            self.assertIsNone(command['primary_exception'])
            self.assertEqual(command['later_errors'], [])
            self.assertEqual(len(command['streams']), 2)
            for entry in command['streams']:
                self.assertEqual({key: entry[key] for key in ('bytes', 'sha256')}, subject.core.digest(directory / entry['path']))
            self.assertEqual((directory / (command['stage'] + '.stderr')).read_bytes(), b'fictional complete diagnostic\n')
            self.assertEqual((directory / (command['stage'] + '.stdout')).read_bytes(), stdout[command['stage']])
            self.assertEqual(json.loads((directory / (command['stage'] + '.result.json')).read_bytes()), command)

    def test_nonzero_native_result_stops_before_start_preserving_raw_diagnostics(self):
        original = self.native_model
        def refused(*args, **kwargs):
            original(*args, **kwargs)
            args[5]['normalized_exit'] = 125
        self.supervisor.side_effect = refused
        with self.assertRaises(BaseExceptionGroup):
            self.invoke()
        self.assertEqual([call['stage'] for call in self.calls], ['create'])
        command = self.record['commands'][0]
        self.assertEqual(command['normalized_exit'], 125)
        self.assertEqual(command['primary_exception']['type'], 'AcquisitionRefused')
        self.assertEqual(len(command['streams']), 2)
        self.assertIsNone(self.record['container_id'])
        self.assert_raw_create_streams()

    def test_unknown_group_custody_cannot_advance_even_with_zero_exit(self):
        original = self.native_model
        def unknown(*args, **kwargs):
            original(*args, **kwargs)
            args[5]['direct_group_empty'] = None
        self.supervisor.side_effect = unknown
        with self.assertRaises(BaseExceptionGroup):
            self.invoke()
        self.assertEqual([call['stage'] for call in self.calls], ['create'])
        self.assertIsNone(self.record['commands'][0]['direct_group_empty'])
        self.assertEqual(self.record['status'], 'failed-stop-no-cleanup')
        self.assert_raw_create_streams()

    def test_primary_supervisor_and_later_stream_sync_errors_both_survive(self):
        real_fsync = subject.os.fsync
        armed = [False]
        def broken(*args, **kwargs):
            self.native_model(*args, **kwargs)
            armed[0] = True
            raise OSError('fictional primary supervisor failure')
        def sync(fd):
            if armed[0] and fd in self.stream_fds:
                armed[0] = False
                raise OSError('fictional later stream sync failure')
            return real_fsync(fd)
        self.supervisor.side_effect = broken
        with patch.object(subject.os, 'fsync', side_effect=sync):
            with self.assertRaises(BaseExceptionGroup) as raised:
                self.invoke()
        command = self.record['commands'][0]
        self.assertEqual(command['primary_exception']['reason'], 'fictional primary supervisor failure')
        self.assertIn('fictional later stream sync failure', [entry['reason'] for entry in command['later_errors']])
        self.assertEqual(len(command['streams']), 2)
        self.assertEqual([call['stage'] for call in self.calls], ['create'])
        # The raised group itself keeps both errors, primary first.
        self.assertEqual(len(raised.exception.exceptions), 1)
        self.assertEqual([str(error) for error in raised.exception.exceptions[0].exceptions],
                         ['fictional primary supervisor failure', 'fictional later stream sync failure'])
        self.assert_raw_create_streams()

    def test_result_publication_failure_is_retained_and_prevents_identity_use(self):
        publish = subject.core.publish
        def broken(path, value):
            if Path(path).name == 'create.result.json':
                raise OSError('fictional command result publication failure')
            return publish(path, value)
        with patch.object(subject.core, 'publish', side_effect=broken):
            with self.assertRaises(BaseExceptionGroup):
                self.invoke()
        self.assertEqual([call['stage'] for call in self.calls], ['create'])
        self.assertIsNone(self.record['container_id'])
        self.assertEqual(self.record['commands'][0]['primary_exception']['reason'], 'fictional command result publication failure')
        self.assertEqual(self.record['status'], 'failed-stop-no-cleanup')
        self.assert_raw_create_streams()

    def test_signal_after_supervisor_success_stops_before_next_native_stage(self):
        original = self.native_model
        def signalled(*args, **kwargs):
            original(*args, **kwargs)
            self.pending.append({'signal': 15})
        self.supervisor.side_effect = signalled
        with self.assertRaises(BaseExceptionGroup):
            self.invoke()
        self.assertEqual([call['stage'] for call in self.calls], ['create'])
        self.assertEqual(self.record['commands'][0]['primary_exception']['type'], 'CaptureInterrupted')
        self.assertEqual(self.record['status'], 'failed-stop-no-cleanup')
        # 6304 A3: the signal stays in the caller's own list and in the published private record.
        self.assertIs(self.record['pending_signals'], self.pending)
        self.assertEqual(self.pending, [{'signal': 15}])
        published = json.loads((Path(self.record['private_directory']) / 'private-acquisition.json').read_bytes())
        self.assertEqual(published['pending_signals'], [{'signal': 15}])
        self.assert_raw_create_streams()

    def test_budget_exhausted_after_native_success_stops_before_next_stage(self):
        clock = [100.0]
        original = self.native_model
        def slow(*args, **kwargs):
            original(*args, **kwargs)
            clock[0] = 198.0  # Deadline 200.0 less 198.0 less 2.2 reserved leaves nothing usable.
        self.supervisor.side_effect = slow
        with patch.object(subject.time, 'monotonic', side_effect=lambda: clock[0]):
            with self.assertRaises(BaseExceptionGroup):
                self.invoke()
        self.assertEqual([call['stage'] for call in self.calls], ['create'])
        self.assertEqual(self.record['commands'][0]['primary_exception']['reason'],
                         'original acquisition budget exhausted or unsupported')
        self.assertIsNone(self.record['container_id'])
        self.assertEqual(self.record['status'], 'failed-stop-no-cleanup')
        self.assert_raw_create_streams()

    def test_unreaped_direct_child_cannot_advance_even_with_zero_exit(self):
        original = self.native_model
        def unreaped(*args, **kwargs):
            original(*args, **kwargs)
            args[5]['direct_child_reaped'] = False
        self.supervisor.side_effect = unreaped
        with self.assertRaises(BaseExceptionGroup):
            self.invoke()
        self.assertEqual([call['stage'] for call in self.calls], ['create'])
        command = self.record['commands'][0]
        self.assertIs(command['direct_child_reaped'], False)
        self.assertEqual(command['normalized_exit'], 0)
        self.assertEqual(command['primary_exception']['reason'],
                         'native acquisition command did not complete with known custody')
        self.assertIsNone(self.record['container_id'])
        self.assertEqual(self.record['status'], 'failed-stop-no-cleanup')
        self.assert_raw_create_streams()

    def test_mutable_image_tag_refused_before_any_native_call(self):
        # 6304 A5 preflight: a fictional mutable tag never reaches create.
        with self.assertRaises(BaseExceptionGroup):
            self.invoke('fictional/postgres:latest')
        self.assertEqual(self.calls, [])
        self.assertEqual(self.record['commands'], [])
        self.assertEqual(self.record['resource_outcome'], 'no-create-attempt')
        self.assertEqual(self.record['primary_exception']['reason'],
                         'explicit preselected immutable local image ID required')
        self.assertEqual(list(self.parent.iterdir()), [])

    def test_signal_between_create_and_start_never_starts_and_stays_retained(self):
        publish = subject.core.publish
        def signalled(path, value):
            publish(path, value)
            if Path(path).name == 'retained-identity.json':
                self.pending.append({'signal': 15})
        with patch.object(subject.core, 'publish', side_effect=signalled):
            with self.assertRaises(BaseExceptionGroup):
                self.invoke()
        self.assertEqual([entry['stage'] for entry in self.calls], ['create'])
        self.assertEqual([command['stage'] for command in self.record['commands']], ['create'])
        self.assertEqual(self.record['primary_exception']['type'], 'CaptureInterrupted')
        self.assertEqual(self.record['container_id'], CID)
        self.assertEqual(self.record['status'], 'failed-stop-no-cleanup')
        self.assertEqual(self.pending, [{'signal': 15}])
        self.assert_secret_not_retained()

    def test_signal_after_inspect_never_returns_success(self):
        publish = subject.core.publish
        def signalled(path, value):
            publish(path, value)
            if Path(path).name == 'inspect.result.json':
                self.pending.append({'signal': 15})
        with patch.object(subject.core, 'publish', side_effect=signalled):
            with self.assertRaises(BaseExceptionGroup):
                self.invoke()
        self.assertEqual([entry['stage'] for entry in self.calls], ['create', 'start', 'inspect'])
        self.assertEqual(self.record['primary_exception']['type'], 'CaptureInterrupted')
        published = json.loads((Path(self.record['private_directory']) / 'private-acquisition.json').read_bytes())
        self.assertEqual(published['status'], 'failed-stop-no-cleanup')
        self.assertEqual(published['pending_signals'], [{'signal': 15}])
        self.assert_secret_not_retained()

    def test_acquire_group_keeps_primary_before_later_record_publication_error(self):
        # 6303 A4: acquire-level order, with two members in the outer group.
        original = self.native_model
        def refused(*args, **kwargs):
            original(*args, **kwargs)
            args[5]['normalized_exit'] = 125
        self.supervisor.side_effect = refused
        publish = subject.core.publish
        def broken(path, value):
            if Path(path).name == 'private-acquisition.json':
                raise OSError('fictional private record publication failure')
            return publish(path, value)
        with patch.object(subject.core, 'publish', side_effect=broken):
            with self.assertRaises(BaseExceptionGroup) as raised:
                self.invoke()
        first, second = raised.exception.exceptions
        self.assertIsInstance(first, BaseExceptionGroup)
        self.assertEqual(str(first.exceptions[0]), 'native acquisition command did not complete with known custody')
        self.assertEqual(str(second), 'fictional private record publication failure')
        self.assertEqual(self.record['later_errors'][0]['reason'], 'fictional private record publication failure')
        self.assertEqual(self.record['status'], 'failed-stop-no-cleanup')
        self.assert_raw_create_streams()


# No entry point or firing armed. Fourteen authored methods are ALL UNRUN.
