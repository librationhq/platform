"""Prospective causal acquisition-state models ONLY; every model UNRUN.

Native CLI is always forbidden in these models. They do not qualify Docker,
filesystem failures, credentials, endpoint exposure, signal or wait behavior.
"""
from contextlib import ExitStack
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from qualification import fixed_fixture_acquisition as subject


CID = 'a' * 64
IMAGE = 'sha256:' + 'b' * 64
VOLUME = 'c' * 64
NONCE = 'd' * 32


def projected():
    return dict(Id=CID, Image=IMAGE, Name='/libration-legacy26-' + NONCE,
                Created='2026-01-01T00:00:00Z', Labels={subject._LABEL: NONCE},
                Status='running', Running=True, Paused=False, Restarting=False,
                Dead=False, OOMKilled=False, ExitCode=0,
                StartedAt='2026-01-01T00:00:01Z', FinishedAt='0001-01-01T00:00:00Z',
                RestartCount=0, RestartPolicy={'Name': 'no', 'MaximumRetryCount': 0},
                RequestedPorts={'5432/tcp': [{'HostIp': '127.0.0.1', 'HostPort': ''}]},
                Ports={'5432/tcp': [{'HostIp': '127.0.0.1', 'HostPort': '55432'}]},
                Mounts=[dict(Type='volume', Name=VOLUME, Source='/fixture/volume',
                             Destination='/var/lib/postgresql', Driver='local', Mode='',
                             RW=True, Propagation='')])


class AcquisitionStateModels(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.parent = Path(self.temp.name)
        self.parent.chmod(0o700)
        self.record = {}
        self.calls = []
        self.route = subject.DockerRoute('/fictional/docker', '/fictional/config', 'fictional')
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(patch.object(subject.core, 'supervise', side_effect=AssertionError('native forbidden')))
        self.stack.enter_context(patch.object(subject.time, 'monotonic', return_value=100.0))
        self.stack.enter_context(patch.object(subject.secrets, 'token_hex', side_effect=[NONCE, 'e' * 64]))

    def native_model(self, stage, argv, route, secret, directory, deadline, pending, raw_record):
        self.calls.append((stage, argv))
        if stage == 'create':
            (directory / 'container.cid').write_bytes((CID + '\n').encode())
            (directory / 'container.cid').chmod(0o600)
            return (CID + '\n').encode()
        if stage == 'start':
            return (CID + '\n').encode()
        return json.dumps(projected()).encode()

    def invoke(self, operation=None, pending=None):
        with patch.object(subject, '_run', side_effect=operation or self.native_model):
            return subject.acquire(IMAGE, self.route, self.parent, 200.0,
                                   [] if pending is None else pending, self.record)

    def test_retained_id_start_and_metadata_do_not_claim_authentication(self):
        result = self.invoke()
        self.assertEqual([x[0] for x in self.calls], ['create', 'start', 'inspect'])
        self.assertEqual(self.calls[1][1], ['start', CID])
        self.assertEqual(self.calls[2][1][-1], CID)
        self.assertIsNone(result.metadata()['qualification'])
        self.assertNotIn('password', result.metadata())
        self.assertNotIn('authenticated', result.metadata())
        self.assertEqual(result.port, 55432)

    def test_cidfile_mismatch_preserves_stdout_identity_without_start(self):
        def mismatch(*args):
            answer = self.native_model(*args)
            if args[0] == 'create':
                (args[4] / 'container.cid').write_bytes(('f' * 64).encode())
            return answer
        with self.assertRaises(BaseExceptionGroup):
            self.invoke(mismatch)
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(self.record['create_stdout_id'], CID)
        self.assertIsNone(self.record['container_id'])

    def test_identity_publication_failure_never_starts_or_cleans(self):
        original = subject.core.publish
        def publish(path, data):
            if Path(path).name == 'retained-identity.json':
                raise OSError('fictional identity publication failure')
            return original(path, data)
        with patch.object(subject.core, 'publish', side_effect=publish):
            with self.assertRaises(BaseExceptionGroup):
                self.invoke()
        self.assertEqual([x[0] for x in self.calls], ['create'])
        self.assertEqual(self.record['container_id'], CID)

    def test_create_response_loss_does_not_discover_retry_or_remove(self):
        def lost(*args):
            self.calls.append((args[0], args[1]))
            raise OSError('fictional response loss after possible daemon allocation')
        with self.assertRaises(BaseExceptionGroup):
            self.invoke(lost)
        self.assertEqual([x[0] for x in self.calls], ['create'])
        self.assertEqual(self.record['resource_outcome'], 'unknown-after-create-attempt')

    def test_pending_signal_prevents_all_acquisition(self):
        with self.assertRaises(BaseExceptionGroup):
            self.invoke(pending=[{'signal': 15}])
        self.assertEqual(self.calls, [])
        self.assertEqual(self.record['resource_outcome'], 'no-create-attempt')

    def test_duplicate_inspect_keys_refuse_instead_of_last_value_wins(self):
        with self.assertRaises(subject.AcquisitionRefused):
            subject._projection(b'{"Id":"a","Id":"b"}', container=CID,
                                image=IMAGE, name='libration-legacy26-' + NONCE, reservation=NONCE)

    def test_wildcard_publication_preserves_known_id_but_no_result(self):
        def wrong(*args):
            answer = self.native_model(*args)
            if args[0] == 'inspect':
                data = projected(); data['Ports']['5432/tcp'][0]['HostIp'] = '0.0.0.0'
                return json.dumps(data).encode()
            return answer
        with self.assertRaises(BaseExceptionGroup):
            self.invoke(wrong)
        self.assertEqual(self.record['container_id'], CID)
        self.assertEqual(self.record['status'], 'failed-stop-no-cleanup')

    def test_collision_does_not_write_into_or_adopt_existing_directory(self):
        existing = self.parent / ('libration-legacy26-' + NONCE)
        existing.mkdir(mode=0o700)
        (existing / 'sentinel').write_text('keep')
        with self.assertRaises(BaseExceptionGroup):
            self.invoke()
        self.assertEqual(sorted(p.name for p in existing.iterdir()), ['sentinel'])
        self.assertEqual(self.calls, [])


# No runner/discovery entry armed; these eight models are UNRUN.
