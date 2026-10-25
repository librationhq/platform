"""Prospective fixed fictional Docker acquisition. ALL UNRUN; no runtime grant.

Acquisition metadata only. No database connection, readiness/authentication,
continuous writer fence, phase actor, backend discharge or resource teardown.
Complete diagnostics are PRIVATE, potentially secret-bearing, and never exported.
"""
from dataclasses import dataclass, field
from datetime import datetime
import json
import math
import os
from pathlib import Path
import re
import secrets
import stat
import time

from . import capture_core as core


_LABEL = 'com.libration.fixture'
_DESTINATION = '/var/lib/postgresql'
_ID = re.compile(r'[0-9a-f]{64}')
_IMAGE = re.compile(r'sha256:[0-9a-f]{64}')
# Deliberately exclude Config.Env, Config as a whole and State.Error.
_INSPECT = '{' + ','.join('"' + key + '":{{json ' + path + '}}' for key, path in (
    ('Id', '.Id'), ('Image', '.Image'), ('Name', '.Name'),
    ('Created', '.Created'), ('Labels', '.Config.Labels'),
    ('Status', '.State.Status'), ('Running', '.State.Running'),
    ('Paused', '.State.Paused'), ('Restarting', '.State.Restarting'),
    ('Dead', '.State.Dead'), ('OOMKilled', '.State.OOMKilled'),
    ('ExitCode', '.State.ExitCode'), ('StartedAt', '.State.StartedAt'),
    ('FinishedAt', '.State.FinishedAt'), ('RestartCount', '.RestartCount'),
    ('RestartPolicy', '.HostConfig.RestartPolicy'),
    ('RequestedPorts', '.HostConfig.PortBindings'),
    ('Ports', '.NetworkSettings.Ports'), ('Mounts', '.Mounts'))) + '}'
_KEYS = {'Id', 'Image', 'Name', 'Created', 'Labels', 'Status', 'Running',
         'Paused', 'Restarting', 'Dead', 'OOMKilled', 'ExitCode', 'StartedAt',
         'FinishedAt', 'RestartCount', 'RestartPolicy', 'RequestedPorts', 'Ports', 'Mounts'}


class AcquisitionRefused(RuntimeError):
    """Fixed authored reasons omit diagnostic contents; raw exceptions stay private."""


@dataclass(frozen=True)
class DockerRoute:
    """Explicit external route selection, NOT proof of local/trusted daemon identity."""
    binary: str
    configuration_directory: str
    context: str


@dataclass(frozen=True, repr=False)
class Acquisition:
    """No readiness/authentication/fence/discharge assertion. Secret stays separate."""
    container_id: str
    image_id: str
    volume_name: str
    port: int
    reservation: str
    private_directory: str
    password: str = field(repr=False)

    def metadata(self):
        # Fixed typed selection only; still requires independent disclosure review.
        return {'format': 'fictional_acquisition_metadata_v1',
                'container_id': self.container_id, 'image_id': self.image_id,
                'volume_name': self.volume_name, 'volume_destination': _DESTINATION,
                'host': '127.0.0.1', 'port': self.port,
                'reservation': self.reservation,
                'status': 'running-metadata-matched', 'qualification': None}


def _require(ok, reason):
    if not ok:
        raise AcquisitionRefused(reason)


def _remaining(deadline, pending):
    core.check_pending(pending)
    remaining = deadline - time.monotonic()
    # Reserve existing core cleanup graces plus a declared publication allowance.
    # Blocking constructors/fsync/daemon operations are NOT a strict wall bound.
    usable = remaining - sum(core.GRACES) - 1.0
    _require(0 < usable <= 3600, 'original acquisition budget exhausted or unsupported')
    return usable


def _private_file(path):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        return os.fdopen(fd, 'wb')
    except BaseException as primary:
        try:
            os.close(fd)
        except BaseException as close_error:
            raise BaseExceptionGroup('private stream construction and fd close failed',
                                     [primary, close_error]) from None
        raise


def _exact_id(data):
    # Exactly full ID, optionally ONE LF. No strip/short IDs/whitespace repair.
    _require(type(data) is bytes and re.fullmatch(rb'[0-9a-f]{64}\n?', data) is not None,
             'full immutable container identity response required')
    return data.removesuffix(b'\n').decode('ascii')


def _object(pairs):
    result = {}
    for key, value in pairs:
        _require(key not in result, 'duplicate inspect JSON key')
        result[key] = value
    return result


def _projection(raw, *, container, image, name, reservation):
    _require(len(raw) <= 65536, 'inspect metadata exceeds fixed limit')
    data = json.loads(raw, object_pairs_hook=_object,
                      parse_constant=lambda _: (_ for _ in ()).throw(AcquisitionRefused('nonfinite inspect value')))
    _require(type(data) is dict and set(data) == _KEYS, 'exact inspect projection required')
    _require(data['Id'] == container and data['Image'] == image and data['Name'] == '/' + name,
             'inspect resource identity mismatch')
    _require(data['Labels'] == {_LABEL: reservation}, 'exact fixture reservation labels required')
    _require(data['Status'] == 'running' and data['Running'] is True and
             all(data[k] is False for k in ('Paused', 'Restarting', 'Dead', 'OOMKilled')),
             'stable running acquisition metadata required')
    _require(type(data['RestartCount']) is int and data['RestartCount'] == 0 and
             type(data['ExitCode']) is int and data['ExitCode'] == 0 and
             type(data['RestartPolicy']) is dict and
             set(data['RestartPolicy']) == {'Name', 'MaximumRetryCount'} and
             data['RestartPolicy']['Name'] == 'no' and
             type(data['RestartPolicy']['MaximumRetryCount']) is int and
             data['RestartPolicy']['MaximumRetryCount'] == 0,
             'exact no-restart metadata required')
    for key in ('Created', 'StartedAt', 'FinishedAt'):
        _require(type(data[key]) is str and
                 re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z', data[key]) is not None,
                 'fixed timestamp metadata required')
        datetime.fromisoformat(data[key].replace('Z', '+00:00'))
    _require(data['FinishedAt'] == '0001-01-01T00:00:00Z',
             'fresh started container must have no finish observation')
    _require(not data['StartedAt'].startswith('0001-'), 'actual nonzero started timestamp required')
    _require(type(data['RequestedPorts']) is dict and set(data['RequestedPorts']) == {'5432/tcp'},
             'only requested PostgreSQL publication allowed')
    requested = data['RequestedPorts']['5432/tcp']
    _require(type(requested) is list and requested == [{'HostIp': '127.0.0.1', 'HostPort': ''}],
             'exact loopback daemon-selected port request required')
    # Strict policy: even additional null exposed ports fail rather than being inferred safe.
    _require(type(data['Ports']) is dict and set(data['Ports']) == {'5432/tcp'},
             'unexpected exposed or published port')
    ports = data['Ports']['5432/tcp']
    _require(type(ports) is list and len(ports) == 1 and type(ports[0]) is dict and
             set(ports[0]) == {'HostIp', 'HostPort'} and ports[0]['HostIp'] == '127.0.0.1' and
             type(ports[0]['HostPort']) is str and re.fullmatch(r'[1-9][0-9]{3,4}', ports[0]['HostPort']) is not None,
             'one exact loopback assigned port required')
    port = int(ports[0]['HostPort'])
    _require(1024 <= port <= 65535, 'nonprivileged assigned port required')
    mounts = data['Mounts']
    _require(type(mounts) is list and len(mounts) == 1 and type(mounts[0]) is dict,
             'one fresh expected volume required')
    mount = mounts[0]
    _require(set(mount) == {'Type', 'Name', 'Source', 'Destination', 'Driver', 'Mode', 'RW', 'Propagation'} and
             mount['Type'] == 'volume' and mount['Destination'] == _DESTINATION and
             mount['Driver'] == 'local' and mount['RW'] is True and
             mount['Mode'] == '' and mount['Propagation'] == '' and
             type(mount['Name']) is str and _ID.fullmatch(mount['Name']) is not None and
             type(mount['Source']) is str and mount['Source'].startswith('/') and '\x00' not in mount['Source'],
             'exact anonymous local PostgreSQL parent volume metadata required')
    return port, mount['Name']


def _read_bounded(path, limit):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    primary = None
    try:
        data = os.read(fd, limit + 1)
        _require(len(data) <= limit and os.read(fd, 1) == b'',
                 'native metadata response exceeds fixed parse limit')
        return data
    except BaseException as exc:
        primary = exc
        raise
    finally:
        try:
            os.close(fd)
        except BaseException as close_error:
            if primary is not None:
                raise BaseExceptionGroup('metadata read and close failed',
                                         [primary, close_error]) from None
            raise


def _run(stage, argv, route, secret, directory, deadline, pending, raw_record):
    """Private streams/records only. Existing core remains the only native waiter."""
    record = {'stage': stage, 'primary_exception': None, 'later_errors': []}
    raw_record['commands'].append(record)  # Retain before any file/native constructor.
    streams = []
    stream_paths = []
    failure = None
    try:
        out_path = directory / (stage + '.stdout')
        out = _private_file(out_path); streams.append(out); stream_paths.append(out_path)
        err_path = directory / (stage + '.stderr')
        err = _private_file(err_path); streams.append(err); stream_paths.append(err_path)
        seconds = _remaining(deadline, pending)
        # No inherited environment/configuration selection; fixed explicit route.
        env = {'LANG': 'C', 'LC_ALL': 'C'}
        if stage == 'create':
            env['POSTGRES_PASSWORD'] = secret
        core.supervise([route.binary, '--config', route.configuration_directory,
                        '--context', route.context, 'container', *argv],
                       str(directory), env, out, err, record, pending,
                       directory / (stage + '.launch.json'),
                       directory / (stage + '.cleanup.json'),
                       {'kind': 'private-fictional-acquisition', 'stage': stage}, seconds=seconds)
        _require(record.get('normalized_exit') == 0 and
                 record.get('direct_child_reaped') is True and record.get('direct_group_empty') is True,
                 'native acquisition command did not complete with known custody')
        _remaining(deadline, pending)
    except BaseException as exc:
        failure = exc
        core.remember(record, exc)
    finally:
        errors = []
        for stream in reversed(streams):
            try:
                stream.flush(); os.fsync(stream.fileno())
            except BaseException as exc:
                core.remember(record, exc); errors.append(exc)
            try:
                stream.close()
            except BaseException as exc:
                core.remember(record, exc); errors.append(exc)
        record['streams'] = []
        for path in stream_paths:
            try:
                record['streams'].append({'path': path.name, **core.digest(path)})
            except BaseException as exc:
                core.remember(record, exc); errors.append(exc)
        try:
            core.publish(directory / (stage + '.result.json'), record)
        except BaseException as exc:
            core.remember(record, exc); errors.append(exc)
        if failure is not None:
            errors.insert(0, failure)
        if errors:
            raise BaseExceptionGroup('private acquisition command failed', errors)
    return _read_bounded(directory / (stage + '.stdout'), 65536 if stage == 'inspect' else 65)


def acquire(image_id, route, private_parent, absolute_deadline, pending, private_record):
    """One fixed create/start/inspect sequence, no cleanup/retry/discovery.

    Caller installs retained INT/TERM handlers ONCE before entry, supplies the
    original monotonic deadline, and exclusively owns a dedicated single-threaded
    process under core's assumptions. Caller retains private_record even if file
    publication fails. Every nested exception and native stream is PRIVATE and
    may contain credentials. Nothing here authorizes its disclosure or execution.
    """
    _require(type(private_record) is dict and not private_record, 'fresh private record required')
    private_record.update(format='private_fixture_acquisition_v1', commands=[],
                          resource_outcome='no-create-attempt', container_id=None,
                          status='preflight', pending_signals=pending)
    directory = None
    directory_owned = False
    old_umask = None
    primary = None
    result = None
    try:
        _require(type(image_id) is str and _IMAGE.fullmatch(image_id) is not None,
                 'explicit preselected immutable local image ID required')
        _require(type(route) is DockerRoute and type(route.binary) is str and
                 Path(route.binary).is_absolute() and type(route.configuration_directory) is str and
                 Path(route.configuration_directory).is_absolute() and
                 type(route.context) is str and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,127}', route.context) is not None,
                 'explicit fixed CLI binary/configuration/context required')
        _require(type(absolute_deadline) in (int, float) and math.isfinite(absolute_deadline) and
                 type(pending) is list, 'original finite deadline and retained signal list required')
        _remaining(absolute_deadline, pending)
        parent = Path(private_parent)
        _require(parent.is_absolute(), 'absolute qualified private parent required')
        metadata = parent.lstat()
        _require(stat.S_ISDIR(metadata.st_mode) and metadata.st_uid == os.getuid() and
                 stat.S_IMODE(metadata.st_mode) == 0o700, 'owned 0700 nonsymlink private parent required')
        reservation = secrets.token_hex(16)
        name = 'libration-legacy26-' + reservation
        secret = secrets.token_hex(32)
        old_umask = os.umask(0o077)  # Dedicated process only; makes core publications 0600.
        directory = parent / name
        private_record.update(private_directory=str(directory), reservation=reservation,
                              image_id=image_id, resource_name=name,
                              directory_custody='creation-attempted')
        directory.mkdir(mode=0o700)  # Exclusive: collision is terminal, never adopted/deleted.
        directory_owned = True
        private_record['directory_custody'] = 'owned-mkdir-returned'
        cidfile = directory / 'container.cid'
        argv = ['create', '--pull=never', '--restart=no', '--name', name,
                '--label', _LABEL + '=' + reservation, '--cidfile', str(cidfile),
                '--publish', '127.0.0.1::5432/tcp',
                '--mount', 'type=volume,dst=' + _DESTINATION + ',volume-nocopy',
                '--env', 'POSTGRES_PASSWORD', '--env', 'POSTGRES_USER=postgres',
                '--env', 'POSTGRES_DB=postgres', '--env', 'POSTGRES_HOST_AUTH_METHOD=scram-sha-256',
                image_id, 'postgres', '-c', 'password_encryption=scram-sha-256']
        private_record.update(status='creating', resource_outcome='unknown-after-create-attempt')
        stdout = _run('create', argv, route, secret, directory, absolute_deadline, pending, private_record)
        container = _exact_id(stdout)
        private_record['create_stdout_id'] = container  # Retain partial identity even if cidfile fails.
        fd = os.open(cidfile, os.O_RDONLY | os.O_NOFOLLOW)
        cid_error = None
        try:
            meta = os.fstat(fd)
            _require(stat.S_ISREG(meta.st_mode) and meta.st_uid == os.getuid() and
                     stat.S_IMODE(meta.st_mode) == 0o600 and meta.st_nlink == 1,
                     'private regular single-link cidfile required')
            cid = os.read(fd, 66)
            _require(os.read(fd, 1) == b'', 'oversized cidfile')
        except BaseException as exc:
            cid_error = exc
            raise
        finally:
            try:
                os.close(fd)
            except BaseException as close_error:
                if cid_error is not None:
                    raise BaseExceptionGroup('cidfile read and close failed',
                                             [cid_error, close_error]) from None
                raise
        _require(_exact_id(cid) == container, 'stdout/cidfile immutable identities differ')
        private_record.update(container_id=container, resource_outcome='created-id-matched-start-not-attempted')
        # Faithfully retain matching identity before start. Failure stops progression.
        core.publish(directory / 'retained-identity.json',
                     {'container_id': container, 'image_id': image_id,
                      'reservation': reservation, 'cidfile': core.digest(cidfile)})
        _remaining(absolute_deadline, pending)
        private_record.update(status='starting', resource_outcome='known-id-start-outcome-unknown')
        started = _run('start', ['start', container], route, secret, directory,
                       absolute_deadline, pending, private_record)
        _require(_exact_id(started) == container, 'start response identity mismatch')
        private_record.update(status='inspecting', resource_outcome='known-id-start-response-returned')
        inspected = _run('inspect', ['inspect', '--format', _INSPECT, container], route, secret,
                         directory, absolute_deadline, pending, private_record)
        port, volume = _projection(inspected, container=container, image=image_id,
                                   name=name, reservation=reservation)
        private_record.update(resource_outcome='running-metadata-matched', volume_name=volume,
                              port=port, status='acquisition-metadata-complete')
        _remaining(absolute_deadline, pending)
        result = Acquisition(container, image_id, volume, port, reservation, str(directory), secret)
    except BaseException as exc:
        primary = exc
        private_record['status'] = 'failed-stop-no-cleanup'
        core.remember(private_record, exc)
    finally:
        errors = []
        if directory_owned:
            try:
                core.publish(directory / 'private-acquisition.json', private_record)
            except BaseException as exc:
                core.remember(private_record, exc); errors.append(exc)
        if old_umask is not None:
            try:
                os.umask(old_umask)
            except BaseException as exc:
                core.remember(private_record, exc); errors.append(exc)
        if primary is not None:
            errors.insert(0, primary)
        if errors:
            private_record['status'] = 'failed-stop-no-cleanup'
            raise BaseExceptionGroup('private acquisition stopped; retain all custody', errors)
    try:
        _remaining(absolute_deadline, pending)
    except BaseException as exc:
        # A late clock/signal failure survives in caller-owned private memory.
        # No overwrite/retry of the already published private snapshot occurs.
        private_record['status'] = 'failed-stop-no-cleanup'
        core.remember(private_record, exc)
        raise
    return result


# No main/discovery/CLI entry. Every native behavior is UNRUN.
