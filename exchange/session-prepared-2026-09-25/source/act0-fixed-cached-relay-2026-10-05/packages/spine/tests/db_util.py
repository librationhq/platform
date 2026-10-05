# Test-side Docker protocol (the db-apply harness's Live-rule pattern,
# duplicated minimally on purpose — the harness stays the gate, tests stay
# tests; drift between them is caught by both running migration zero).
# Deps (psycopg) are REQUIRED: absence FAILS the suite, never skips (D-081.4).
import os
import subprocess
import time
from pathlib import Path

IMAGE = "pgvector/pgvector:pg18"

#: **THE ONE-TEST-PROCESS LAW, KEPT BY GIVING EACH PROCESS ITS OWN DATABASE.**
#: The law's intent is DB isolation per process — never a global lock on the
#: number of processes. A worker index names a container and a port, so N
#: worker processes are still exactly ONE process per database; nothing is
#: shared and nothing races. `evals/statespec_shards.py` sets this per worker
#: (the founder's ruled lever 2, 2026-08-11).
#:
#: **Worker 0 — the default, i.e. an UNSET env var — is the legacy identity
#: byte for byte**, so `python3 -m unittest discover -s packages/spine/tests`
#: run by hand is unchanged: same container name, same 5501. The shard runner
#: numbers its workers from 1 precisely so it can never collide with a
#: hand-run legacy suite on the same machine.
WORKER = 0 if any(k in os.environ for k in ("SPINE_TEST_ACT_CONFIG", "SPINE_TEST_ACT_CONFIG_SHA256")) else int(os.environ.get("SPINE_TEST_WORKER", "0"))
CONTAINER = "spine-intake-test-pg" + (f"-{WORKER}" if WORKER else "")
PORT = 5501 + WORKER
DSN = f"postgresql://postgres:test@127.0.0.1:{PORT}/postgres"
REPO = Path(__file__).resolve().parents[3]
MIGRATIONS = sorted((REPO / "db" / "migrations").glob("[0-9]*.sql"))

TENANT = "00000000-0000-4000-8000-000000000001"  # Meridian Ridge (0001 seed)


def _run(*args: str, stdin: bytes | None = None, timeout: int = 120):
    return subprocess.run(args, input=stdin, capture_output=True,
                          timeout=timeout)


#: **`-v` — AND ITS ABSENCE WAS A REAL LEAK, MEASURED.** `docker rm -f`
#: without it removes the container and ORPHANS its anonymous volume, and
#: every one of these containers has one: the postgres image declares
#: `/var/lib/postgresql/data` as a VOLUME, so each `docker run` mints an
#: anonymous volume holding the whole PGDATA. Two call sites, ~64
#: `start_db()` sites across the suite, six shards, every gate run — on
#: 2026-08-15 this machine carried **3,649 orphaned volumes, 164.7 GB**,
#: none of them reachable by any container. `-v` removes the volume with
#: the container it belonged to, which is the whole fix: nothing else in
#: this file wanted that data to survive, and nothing anywhere reads it.
_RM = ("docker", "rm", "-f", "-v")


def _legacy_start_db() -> None:
    _run(*_RM, CONTAINER)
    # timeout 600: a cold CI runner's first image pull rides this call
    # (the pass-1 door's F6).
    # `-c max_connections=150`: AC-10's founder leg runs 100 CONCURRENT
    # create races on one correlation key, each on its own connection —
    # the default 100 cap (minus reserved slots) would make the witness
    # flake on connect instead of measuring the lease.
    r = _run("docker", "run", "-d", "--name", CONTAINER,
             "-e", "POSTGRES_PASSWORD=test", "-p", f"{PORT}:5432", IMAGE,
             "-c", "max_connections=150",
             timeout=600)
    if r.returncode != 0:
        raise RuntimeError(f"container start failed: {r.stderr.decode()}")
    for _ in range(60):
        if _run("docker", "exec", CONTAINER, "pg_isready", "-U",
                "postgres").returncode == 0:
            break
        time.sleep(1)
    else:
        raise RuntimeError("postgres never became ready")
    time.sleep(2)
    for mig in MIGRATIONS:
        r = _run("docker", "exec", "-i", CONTAINER, "psql", "-U", "postgres",
                 "-v", "ON_ERROR_STOP=1", "-q", stdin=mig.read_bytes())
        if r.returncode != 0:
            raise RuntimeError(f"{mig.name} failed: {r.stderr.decode()}")


def _legacy_stop_db() -> None:
    _run(*_RM, CONTAINER)

# ACT successor. Native operations are never performed during module import.
import copy
import hashlib
import json
import math
import re
import socket
import stat
import threading

class ACTSupportRefused(RuntimeError):
    pass


def _reject():
    raise ACTSupportRefused('ACT_CONFIG_REFUSED') from None


def _closed(value, keys):
    if type(value) is not dict or set(value) != set(keys):
        _reject()
    return value


def _integer(v, minimum=1):
    if type(v) is not int or v < minimum:
        _reject()
    return v


def _finite(v, minimum=0):
    if type(v) not in (int, float) or not math.isfinite(v) or v < minimum:
        _reject()
    return v


def _absolute(v):
    if type(v) is not str or not v.startswith('/') or str(Path(v)) != v or '..' in Path(v).parts:
        _reject()
    return v


def _relative(v):
    if type(v) is not str or Path(v).is_absolute() or str(Path(v)) != v or '..' in Path(v).parts:
        _reject()
    return v


def _digest(v):
    if type(v) is not str or re.fullmatch('[0-9a-f]{64}', v) is None:
        _reject()
    return v


def _json(raw):
    def pairs(rows):
        d = {}
        for k, v in rows:
            if k in d:
                _reject()
            d[k] = v
        return d
    try:
        return json.loads(raw, object_pairs_hook=pairs, parse_constant=lambda _: _reject())
    except (ValueError, TypeError, UnicodeError):
        _reject()


def _read_regular(path):
    """Acquire one regular file through no-follow directory descriptors."""
    value = str(path); p = Path(value)
    if not p.is_absolute() or str(p) != value or '..' in p.parts or len(p.parts) < 2:
        raise ACTSupportRefused('ACT_FILE_REFUSED') from None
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
        raise ACTSupportRefused('ACT_FILE_REFUSED') from None
    finally:
        if leaf is not None: os.close(leaf)
        if directory is not None: os.close(directory)


def _pinned(ref, read_file, *, absolute=True):
    _closed(ref, ('path', 'bytes', 'sha256'))
    (_absolute if absolute else _relative)(ref['path'])
    _integer(ref['bytes']); _digest(ref['sha256'])
    try:
        raw = read_file(ref['path'])
    except Exception:
        _reject()
    if type(raw) is not bytes or len(raw) != ref['bytes'] or hashlib.sha256(raw).hexdigest() != ref['sha256']:
        _reject()
    return raw


def select_act_config(environment, *, read_file):
    keys = ('SPINE_TEST_ACT_CONFIG', 'SPINE_TEST_ACT_CONFIG_SHA256')
    if not any(k in environment for k in keys):
        return None
    try:
        path = _absolute(environment[keys[0]]); pin = _digest(environment[keys[1]])
        raw = read_file(path)
        if type(raw) is not bytes or hashlib.sha256(raw).hexdigest() != pin:
            _reject()
        cfg = _json(raw)
        _closed(cfg, ('schema_version','run_id','source_root','manifest','task_root','evidence_root',
                      'client_config_root','docker','docker_host','native_env','image','platform',
                      'storage','worker','port','dsn','generations','limits','relay_admission','transport_host_closure','transport_container_suppliers'))
        if type(cfg['schema_version']) is not int or cfg['schema_version'] != 2:
            _reject()
        for k in ('source_root','task_root','evidence_root','client_config_root','docker'):
            _absolute(cfg[k])
        source, task, evidence, client = map(Path, [cfg[k] for k in ('source_root','task_root','evidence_root','client_config_root')])
        if source == task or source in task.parents or task in source.parents:
            _reject()
        if not all(task in p.parents for p in (evidence,client)) or evidence == client or evidence in client.parents or client in evidence.parents:
            _reject()
        if type(cfg['run_id']) is not str or re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]{0,127}',cfg['run_id']) is None:
            _reject()
        if type(cfg['docker_host']) is not str or not cfg['docker_host'].startswith('unix:///'):
            _reject()
        _absolute(cfg['docker_host'][7:])
        if type(cfg['native_env']) is not dict or not cfg['native_env'] or not set(cfg['native_env']) <= {'PATH','LANG','LC_ALL','TZ'}:
            _reject()
        if any(type(v) is not str or '\x00' in v for v in cfg['native_env'].values()):
            _reject()
        if type(cfg['image']) is not str or re.fullmatch('sha256:[0-9a-f]{64}',cfg['image']) is None or cfg['platform'] != 'linux/arm64':
            _reject()
        worker = _integer(cfg['worker']); port = _integer(cfg['port'])
        if port != 5501 + worker or port > 65535 or cfg['dsn'] != f'postgresql://postgres:test@127.0.0.1:{port}/postgres':
            _reject()
        _closed(cfg['storage'], ('image_volumes','tmpfs'))
        for values in cfg['storage'].values():
            if type(values) is not list or not values or len(values) != len(set(values)):
                _reject()
            for v in values:
                _absolute(v)
        if set(cfg['storage']['image_volumes']) != set(cfg['storage']['tmpfs']):
            _reject()
        _closed(cfg['limits'], ('command_seconds','readiness_attempts'))
        if _finite(cfg['limits']['command_seconds']) <= 0:
            _reject()
        _integer(cfg['limits']['readiness_attempts'])
        generations = cfg['generations']
        if type(generations) is not list or not generations:
            _reject()
        for g in generations:
            _closed(g, ('label','container'))
            for v in g.values():
                if type(v) is not str or re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]{0,127}',v) is None:
                    _reject()
        if any(len({g[k] for g in generations}) != len(generations) for k in ('label','container')):
            _reject()
        if len({g[k] for g in generations for k in ('container',)}) != len(generations):
            _reject()
        manifest = _json(_pinned(cfg['manifest'], read_file))
        _closed(manifest, ('schema_version','subjects','migrations'))
        if type(manifest['schema_version']) is not int or manifest['schema_version'] != 1:
            _reject()
        subjects, migrations = manifest['subjects'], manifest['migrations']
        if type(subjects) is not list or type(migrations) is not list or len(subjects) != 6 or len(migrations) != 128:
            _reject()
        expected = {'packages/spine/tests/db_util.py','packages/spine/tests/act0_capture.py','act0_runner.py','act0_relay.py','act0_relay_child.pl','act0_admission.py'}
        if {r['path'] for r in subjects} != expected:
            _reject()
        for i, row in enumerate(migrations, 1):
            _closed(row, ('path','bytes','sha256')); _relative(row['path'])
            if re.fullmatch(rf'db/migrations/{i:04d}_[A-Za-z0-9_.-]+\.sql',row['path']) is None:
                _reject()
        all_rows = subjects + migrations
        if len({r['path'] for r in all_rows}) != len(all_rows):
            _reject()
        for row in all_rows:
            _closed(row, ('path','bytes','sha256')); _relative(row['path'])
            _pinned(dict(row,path=str(source/row['path'])), read_file)
        _json(_pinned(cfg['relay_admission'], read_file))
        return copy.deepcopy(cfg)
    except ACTSupportRefused:
        _reject()
    except Exception:
        _reject()


class ACTOwner:
    def __init__(self, environment, *, native, read_file, participant_alive):
        self.cfg = select_act_config(environment, read_file=read_file)
        if self.cfg is None or not all(callable(v) for v in (native,read_file,participant_alive)):
            _reject()
        self.native = native; self.participant_alive = participant_alive
        manifest = _json(_pinned(self.cfg['manifest'], read_file))
        self.migrations = [_pinned(dict(r,path=str(Path(self.cfg['source_root'])/r['path'])),read_file) for r in manifest['migrations']]
        self.state = 'NEW'; self.next_generation = 0; self.generation = None
        self.resources = []; self.commands = []; self.failures = []; self.quarantined = False
        # Private irreversible removal boundary; public resource status stays closed.
        self._removals = {}
        from act0_relay import qualify, Relay
        self.relay_admission = _json(_pinned(self.cfg['relay_admission'], read_file))
        self.relay_program = qualify(self.relay_admission, self.cfg, read_file)
        self._relay_type = Relay
        self.relays = []
        self.transport_profile=self.relay_admission['binding']['profile']
        # Child source must equal the subject manifest, not an unrelated pinned file.
        child_row = next(r for r in manifest['subjects'] if r['path']=='act0_relay_child.pl')
        if self.relay_admission['binding']['child'] != dict(child_row,path=str(Path(self.cfg['source_root'])/child_row['path'])):
            _reject()


    def snapshot(self):
        return copy.deepcopy(dict(state=self.state,next_generation=self.next_generation,generation=self.generation,
                                  resources=self.resources,commands=self.commands,failures=self.failures,
                                  relays=[r.evidence() for r in self.relays]))

    def _fail(self, code, operation):
        self.failures.append(dict(code=code,operation=operation,generation=self.generation))
        self.quarantined = True; self.state = 'QUARANTINED'
        raise ACTSupportRefused(code) from None

    def _call(self, operation, args, stdin=None):
        cfg = self.cfg
        argv = [] if operation == 'port_probe' else [cfg['docker'],'--config',cfg['client_config_root'],'--host',cfg['docker_host'],*args]
        req = dict(operation=operation,argv=argv,stdin=stdin,timeout=cfg['limits']['command_seconds'],env=copy.deepcopy(cfg['native_env']),cwd=cfg['task_root'])
        try:
            result = self.native(copy.deepcopy(req))
            if type(result) is not dict or set(result) != {'stdout','stderr','returncode','timed_out','elapsed_seconds'}:
                raise ValueError()
            if type(result['stdout']) is not bytes or type(result['stderr']) is not bytes or type(result['timed_out']) is not bool:
                raise ValueError()
            if result['returncode'] is not None and type(result['returncode']) is not int:
                raise ValueError()
            _finite(result['elapsed_seconds'])
            if result['returncode'] is None and not result['timed_out']:
                raise ValueError()
        except _NativeJournalFailure as exc:
            self.commands.append(dict(request=copy.deepcopy(req),result=copy.deepcopy(exc.result)))
            self._fail('NATIVE_FAILURE',operation)
        except Exception:
            result = dict(stdout=b'',stderr=b'ACT_NATIVE_BOUNDARY_ERROR',returncode=127,timed_out=False,elapsed_seconds=0)
        self.commands.append(dict(request=copy.deepcopy(req),result=copy.deepcopy(result)))
        return result

    @staticmethod
    def _ok(r):
        return not r['timed_out'] and r['returncode'] == 0

    def _success(self, operation, args, stdin=None, code=None):
        r = self._call(operation,args,stdin)
        if not self._ok(r):
            self._fail(code or ('NATIVE_TIMEOUT' if r['timed_out'] else 'NATIVE_FAILURE'),operation)
        return r

    @staticmethod
    def _absence(raw):
        # Docker list --format '{{json .}}' is NDJSON (empty stream when empty).
        # Scripted units stipulate a complete JSON-array reply; neither implies exit success.
        if not raw.strip():
            return True
        try:
            v = json.loads(raw)
            if type(v) is list:
                return not v
            if type(v) is dict:
                return False
            return False
        except (ValueError,UnicodeError):
            try:
                rows = [json.loads(line) for line in raw.splitlines() if line.strip()]
                if not rows or not all(type(v) is dict for v in rows):
                    raise ValueError()
                return False
            except (ValueError,UnicodeError):
                raise ValueError('invalid enumeration') from None

    def _check_absence(self, operation, args, *, retiring=False):
        r = self._success(operation,args,code='REMOVAL_UNCERTAIN' if retiring else None)
        try:
            absent = self._absence(r['stdout'])
        except ValueError:
            self._fail('REMOVAL_UNCERTAIN' if retiring else 'OWNERSHIP_MISMATCH',operation)
        if not absent:
            self._fail('REMOVAL_UNCERTAIN' if retiring else 'OWNERSHIP_MISMATCH',operation)

    def start(self):
        if self.quarantined or self.state == 'READY':
            raise ACTSupportRefused('ACT_OWNER_NOT_REARMABLE') from None
        if self.next_generation >= len(self.cfg['generations']):
            self._fail('GENERATION_EXHAUSTED','start')
        g = self.cfg['generations'][self.next_generation]
        self.next_generation += 1; self.generation = g['label']; cfg = self.cfg
        self._check_absence('container_absence',['container','ls','--all','--no-trunc','--filter','name=^/'+g['container']+'$','--format','{{json .}}'])
        r = self._success('port_probe',[])
        try:
            port_reply = _json(r['stdout'])
            if type(port_reply) is not dict or set(port_reply) != {'available'} or port_reply['available'] is not True:
                raise ValueError()
        except Exception:
            self._fail('OWNERSHIP_MISMATCH','port_probe')
        r = self._success('image',['image','inspect',cfg['image']])
        try:
            [image] = _json(r['stdout'])
            if (image['Id'] != cfg['image'] or image['Os'] != 'linux' or image['Architecture'] != 'arm64' or
                    image['Config']['Volumes'] != {v:{} for v in cfg['storage']['image_volumes']}):
                raise ValueError()
        except Exception:
            self._fail('OWNERSHIP_MISMATCH','image')
        labels = ['--label','libration.act0.run='+cfg['run_id'],'--label','libration.act0.generation='+g['label']]
        args = ['run','-d','--pull=never','--platform',cfg['platform'],
                '--name',g['container'],*labels,'--network','none',
                '-e','POSTGRES_PASSWORD=test',
                *[item for v in cfg['storage']['tmpfs'] for item in ('--tmpfs',v)],
                cfg['image'],'-c','max_connections=150']
        r = self._call('container_create',args)
        try:
            container_id = r['stdout'].decode('ascii')[:-1]
            if not self._ok(r) or r['stdout'] != (container_id+'\n').encode() or re.fullmatch('[A-Za-z0-9][A-Za-z0-9_-]{0,127}',container_id) is None:
                raise ValueError()
        except Exception:
            self._fail('CREATION_UNCERTAIN','container_create')
        self.resources.append(dict(kind='container',id=container_id,generation=self.generation,status='OWNED'))
        r = self._success('container_verify',['container','inspect',container_id])
        try:
            [row] = _json(r['stdout'])
            if (row['Id'] != container_id or row['Image'] != cfg['image'] or
                row['Config']['Labels'].get('libration.act0.run') != cfg['run_id'] or
                row['Config']['Labels'].get('libration.act0.generation') != g['label'] or
                row['State']['Running'] is not True or
                row['HostConfig']['NetworkMode'] != 'none' or
                set(row['NetworkSettings']['Networks']) != {'none'} or
                row['NetworkSettings']['Networks']['none'].get('IPAddress') not in ('',None) or
                row['HostConfig']['PortBindings'] not in (None,{}) or
                any(v not in (None,[]) for v in row['NetworkSettings']['Ports'].values()) or
                row['Config']['Env'] != self.relay_admission['binding']['container_env'] or
                row['Config']['User'] != self.transport_profile['user'] or
                row['Config']['Entrypoint'] != [self.transport_profile['entrypoint']] or
                row['Config']['Cmd'] != self.transport_profile['command'] or
                row['HostConfig']['ReadonlyRootfs'] is not self.transport_profile['readonly'] or
                row['HostConfig']['CapDrop'] != self.transport_profile['cap_drop'] or
                row['HostConfig']['SecurityOpt'] != self.transport_profile['security_opt'] or
                row['HostConfig']['Tmpfs'] != {v:'' for v in cfg['storage']['tmpfs']} or
                row['HostConfig']['Binds'] is not None or
                ('Mounts' in row['HostConfig'] and row['HostConfig']['Mounts'] is not None) or
                row['Mounts'] != []):
                raise ValueError()
        except Exception:
            self._fail('OWNERSHIP_MISMATCH','container_verify')
        for _ in range(cfg['limits']['readiness_attempts']):
            r = self._call('ready',['exec',container_id,'pg_isready','-U','postgres'])
            if self._ok(r):
                break
            if r['timed_out']:
                self._fail('NATIVE_TIMEOUT','ready')
        else:
            self._fail('NATIVE_FAILURE','ready')
        for raw in self.migrations:
            self._success('migration',['exec','-i',container_id,'psql','-U','postgres','-v','ON_ERROR_STOP=1','-q'],raw)
        relay = self._relay_type(cfg,self.relay_admission,self.relay_program,
                                 container_id,self.generation)
        self.relays.append(relay)
        try:
            relay.start()
        except BaseException:
            self.quarantined = True; self.state = 'QUARANTINED'
            raise
        self.state = 'READY'

    def relay_thread_is_owned(self, thread):
        return any(r.is_exact_thread(thread) for r in self.relays)

    def stop(self):
        if self.quarantined:
            raise ACTSupportRefused('ACT_QUARANTINED_NO_RETIREMENT')
        owned = [r for r in self.resources if r['status'] == 'OWNED']
        if not owned:
            if not self.quarantined:
                self.state = 'RETIRED'
            return
        try:
            live = self.participant_alive()
            if type(live) is not bool or live:
                self._fail('LIVE_OWNER','stop')
        except ACTSupportRefused:
            raise
        except Exception:
            self._fail('LIVE_OWNER','stop')
        # Witness threads must already be quiescent. Relay has separate owned custody.
        for relay in self.relays:
            try:
                relay.stop()
            except BaseException:
                self.quarantined = True; self.state = 'QUARANTINED'
                raise
        for kind in ('container','network'):
            for resource in [r for r in owned if r['kind'] == kind]:
                op = kind+'_remove'; native_id = resource['id']
                args = ['container','rm','-f',native_id] if kind == 'container' else ['network','rm',native_id]
                key = (resource['generation'],kind,native_id)
                attempt = self._removals.get(key)
                if attempt is None:
                    # Persist BEFORE entering the destructive native boundary.
                    attempt = dict(attempted=True,acknowledged=False,result=None,
                                   command_index=len(self.commands))
                    self._removals[key] = attempt
                    try:
                        r = self._call(op,args)
                    except ACTSupportRefused:
                        if len(self.commands) > attempt['command_index']:
                            attempt['result'] = copy.deepcopy(self.commands[attempt['command_index']]['result'])
                        self._fail('REMOVAL_UNCERTAIN',op)
                    attempt['result'] = copy.deepcopy(r)
                    if not self._ok(r) or r['stdout'] != (native_id+'\n').encode():
                        self._fail('REMOVAL_UNCERTAIN',op)
                    attempt['acknowledged'] = True
                elif not attempt['acknowledged']:
                    # Later absence cannot invent an unreceived acknowledgement.
                    self._fail('REMOVAL_UNCERTAIN',op)
                # Acknowledged deletion may owe observation, never another deletion.
                self._check_absence(kind+'_id_absence',[kind,'ls',*(['--all'] if kind == 'container' else []),'--no-trunc','--filter','id='+native_id,'--format','{{json .}}'],retiring=True)
                resource['status'] = 'RETIRED'
        self.state = 'QUARANTINED' if self.quarantined else 'RETIRED'


class _NativeJournalFailure(ACTSupportRefused):
    def __init__(self, result):
        super().__init__('ACT_NATIVE_JOURNAL_FAILURE')
        self.result = result


class _RealNative:
    """Fixed native transport; unit callbacks never select this production bridge."""
    def __init__(self, cfg):
        self.cfg = cfg
        self.sequence = 0
        self.root = Path(cfg['task_root'])/'native'
        self.root.mkdir(mode=0o700,exist_ok=False)
    def _save(self, name, raw):
        with os.fdopen(os.open(self.root/name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|getattr(os,'O_NOFOLLOW',0),0o600),'wb') as f:
            f.write(raw); f.flush(); os.fsync(f.fileno())
    def __call__(self, request):
        self.sequence += 1; number = f'{self.sequence:04d}'
        operand = None
        if request['stdin'] is not None:
            operand = number+'-stdin.bin'; self._save(operand,request['stdin'])
        intent = dict(request,stdin=None if operand is None else dict(path=operand,bytes=len(request['stdin']),sha256=hashlib.sha256(request['stdin']).hexdigest()))
        self._save(number+'-intent.json',json.dumps(intent,sort_keys=True,allow_nan=False).encode()+b'\n')
        result = self._execute(request)
        try:
            self._save(number+'-stdout.bin',result['stdout']); self._save(number+'-stderr.bin',result['stderr'])
            summary = {k:v for k,v in result.items() if k not in ('stdout','stderr')}
            summary.update(stdout=dict(path=number+'-stdout.bin',bytes=len(result['stdout']),sha256=hashlib.sha256(result['stdout']).hexdigest()),stderr=dict(path=number+'-stderr.bin',bytes=len(result['stderr']),sha256=hashlib.sha256(result['stderr']).hexdigest()))
            self._save(number+'-result.json',json.dumps(summary,sort_keys=True,allow_nan=False).encode()+b'\n')
        except OSError:
            raise _NativeJournalFailure(result) from None
        return result
    def _execute(self, request):
        began = time.monotonic()
        if request['operation'] == 'port_probe':
            try:
                with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as sock:
                    sock.bind(('127.0.0.1',self.cfg['port']))
                return dict(stdout=b'{"available":true}\n',stderr=b'',returncode=0,timed_out=False,elapsed_seconds=time.monotonic()-began)
            except OSError:
                return dict(stdout=b'{"available":false}\n',stderr=b'ACT_PORT_UNAVAILABLE',returncode=1,timed_out=False,elapsed_seconds=time.monotonic()-began)
        try:
            r = subprocess.run(request['argv'],input=request['stdin'],capture_output=True,timeout=request['timeout'],env=request['env'],cwd=request['cwd'])
            return dict(stdout=r.stdout,stderr=r.stderr,returncode=r.returncode,timed_out=False,elapsed_seconds=time.monotonic()-began)
        except subprocess.TimeoutExpired as exc:
            return dict(stdout=exc.stdout or b'',stderr=exc.stderr or b'',returncode=None,timed_out=True,elapsed_seconds=time.monotonic()-began)
        except OSError as exc:
            return dict(stdout=b'',stderr=('ACT_NATIVE_OS_ERROR:'+type(exc).__name__).encode('ascii'),returncode=127,timed_out=False,elapsed_seconds=time.monotonic()-began)


_selection_env = {k:os.environ[k] for k in ('SPINE_TEST_ACT_CONFIG','SPINE_TEST_ACT_CONFIG_SHA256') if k in os.environ}
_selected = select_act_config(_selection_env,read_file=_read_regular)
_owner = None
_participant_probe = None
if _selected is not None:
    if str(Path(__file__).absolute()) != str(Path(_selected['source_root'])/'packages/spine/tests/db_util.py'):
        _reject()
    WORKER = _selected['worker']; PORT = _selected['port']; DSN = _selected['dsn']


def bind_act_participants(probe):
    """Runner-owned current liveness callable; no env-selected callback or authority."""
    global _participant_probe
    if _selected is None or _owner is not None or _participant_probe is not None or not callable(probe):
        raise ACTSupportRefused('ACT_PARTICIPANTS_UNBOUND') from None
    _participant_probe = probe


def _real_participants():
    if _participant_probe is None:
        raise ACTSupportRefused('ACT_PARTICIPANTS_UNBOUND') from None
    return _participant_probe()


def prepare_act_owner():
    """Exclusive task acquisition only; invoked by the bound runner before capture."""
    global _owner
    if _selected is None or _participant_probe is None:
        raise ACTSupportRefused('ACT_PARTICIPANTS_UNBOUND') from None
    if _owner is None:
        if select_act_config(_selection_env,read_file=_read_regular) != _selected:
            _reject()
        for name in ('task_root','client_config_root'):
            p = Path(_selected[name])
            if p.exists() or p.is_symlink():
                raise ACTSupportRefused('ACT_OUTPUT_ADOPTION_REFUSED') from None
        task = Path(_selected['task_root'])
        for p in task.parents:
            if p.is_symlink():
                raise ACTSupportRefused('ACT_OUTPUT_SYMLINK_REFUSED') from None
        task.mkdir(mode=0o700)
        client = Path(_selected['client_config_root']); client.mkdir(mode=0o700,parents=True)
        _owner = ACTOwner(_selection_env,native=_RealNative(_selected),read_file=_read_regular,participant_alive=_real_participants)
    return _owner


def start_db():
    if _selected is None:
        return _legacy_start_db()
    prepare_act_owner().start()


def stop_db():
    if _selected is None:
        return _legacy_stop_db()
    if _owner is not None:
        return _owner.stop()


def act_owner_snapshot():
    return _owner.snapshot() if _owner is not None else None


def quarantine_act_owner():
    """Retain actual witness quarantine without treating late exit as rearming."""
    if _owner is not None:
        try:
            _owner._fail('LIVE_OWNER','witness-quarantine')
        except ACTSupportRefused:
            pass
