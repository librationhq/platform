"""Opt-in, exclusively created fictional backend. SOURCE ONLY; no runtime grant."""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time
import uuid

class BackendReadiness(RuntimeError):
    pass

class BackendFailure(RuntimeError):
    pass

def _object(pairs):
    out={}
    for key,value in pairs:
        if key in out:raise BackendReadiness('RET1_BACKEND_DUPLICATE_KEY')
        out[key]=value
    return out

def _read_pin(path, digest):
    if not isinstance(path,str) or not re.fullmatch('[0-9a-f]{64}',digest or ''):
        raise BackendReadiness('RET1_BACKEND_PIN_UNBOUND')
    p=Path(path)
    if p.is_symlink() or not p.is_file():raise BackendReadiness('RET1_BACKEND_SOURCE_TYPE')
    data=p.read_bytes()
    if hashlib.sha256(data).hexdigest()!=digest:raise BackendReadiness('RET1_BACKEND_PIN_MISMATCH')
    return data

class OwnedBackend:
    """Creation custody is concrete IDs plus unpredictable exclusive labels.

    Config/qualification semantic review is external. Matching a hash is not
    acceptance. This module has no default image, mutable pull or adoption.
    """
    def __init__(self, *, config_path, config_sha256, worker, source_sha256):
        if type(source_sha256) is not str or re.fullmatch('[0-9a-f]{64}',source_sha256) is None:
            raise BackendReadiness('RET1_BACKEND_SOURCE_UNBOUND')
        raw=_read_pin(config_path,config_sha256)
        c=json.loads(raw,object_pairs_hook=_object)
        keys={'version','worker','image_id','instance_id','docker_path','docker_host',
              'output_dir','sql_files','backend_qualification','installer_qualification'}
        if type(c) is not dict or set(c)!=keys or type(c['version']) is not int or c['version']!=1:
            raise BackendReadiness('RET1_BACKEND_CONFIG')
        if type(worker) is not int or worker<1 or type(c['worker']) is not int or c['worker']!=worker:
            raise BackendReadiness('RET1_BACKEND_WORKER')
        if c['image_id']!='sha256:be00fbbf7442f37197c6ae60ac62ba55782987850b884fc4190c2af98be030bd':raise BackendReadiness('RET1_BACKEND_IMAGE_UNBOUND')
        if str(uuid.UUID(c['instance_id']))!=c['instance_id']:raise BackendReadiness('RET1_BACKEND_INSTANCE')
        if c['docker_path']!='/usr/local/bin/docker' or c['docker_host']!='unix:///var/run/docker.sock':
            raise BackendReadiness('RET1_BACKEND_TRANSPORT_UNBOUND')
        admissions={}
        for name in ('backend_qualification','installer_qualification'):
            ref=c[name]
            if type(ref) is not dict or set(ref)!={'path','sha256'}:
                raise BackendReadiness('RET1_BACKEND_QUALIFICATION_UNBOUND')
            admission=json.loads(_read_pin(ref['path'],ref['sha256']),object_pairs_hook=_object)
            expected=({'version','kind','verdict','source_sha256','image_id','review_ref'}
                      if name=='backend_qualification' else
                      {'version','kind','verdict','baseline_manifest','preinstall_source',
                       'preinstall_kind','successor_sha256','ordered_sql','review_ref'})
            if type(admission) is not dict or set(admission)!=expected or type(admission['version']) is not int or admission['version']!=1:
                raise BackendReadiness('RET1_BACKEND_QUALIFICATION_SCHEMA')
            if admission['verdict']!='SOURCE_READY_FOR_NATIVE_QUALIFICATION':
                raise BackendReadiness('RET1_BACKEND_QUALIFICATION_SCOPE')
            refs=['review_ref'] if name=='backend_qualification' else ['review_ref','baseline_manifest','preinstall_source']
            for field in refs:
                r=admission[field]
                if type(r) is not dict or set(r)!={'path','sha256'}:
                    raise BackendReadiness('RET1_BACKEND_QUALIFICATION_UNBOUND')
                _read_pin(r['path'],r['sha256'])
            admissions[name]=admission
        backend=admissions['backend_qualification'];installer=admissions['installer_qualification']
        if backend['kind']!='BACKEND_ADMISSION' or backend['source_sha256']!=source_sha256 or backend['image_id']!=c['image_id']:
            raise BackendReadiness('RET1_BACKEND_QUALIFICATION_BINDING')
        if installer['kind']!='INSTALLER_ADMISSION' or installer['preinstall_kind']!='SQL':
            raise BackendReadiness('RET1_BACKEND_PREINSTALL_EXECUTOR_UNBOUND')
        # These are source-admission records, not proof of native ABI/import,
        # initialization, installer success, or authority. External dispatch
        # must authenticate the independent review and its exact input pins.
        if type(c['sql_files']) is not list or not c['sql_files']:raise BackendReadiness('RET1_BACKEND_INSTALLER_UNBOUND')
        self.sql=[]
        for ref in c['sql_files']:
            if type(ref) is not dict or set(ref)!={'path','sha256','phase'} or ref['phase'] not in ('base','legacy_fixture','successor'):
                raise BackendReadiness('RET1_BACKEND_INSTALLER_SCHEMA')
            if ref['sha256']=='5403b7b9d7bea4a8c612c72623b13c8d018cf77536128434ce1c24b2a1638190':
                raise BackendReadiness('RET1_BACKEND_REFUSED_SUCCESSOR')
            self.sql.append((ref['phase'],_read_pin(ref['path'],ref['sha256'])))
        phases=[p for p,_ in self.sql]
        if phases!=sorted(phases,key={'base':0,'legacy_fixture':1,'successor':2}.get) or phases.count('successor')!=1 or 'base' not in phases or 'legacy_fixture' not in phases:
            raise BackendReadiness('RET1_BACKEND_INSTALLER_ORDER')
        if installer['ordered_sql']!=c['sql_files'] or installer['successor_sha256']!=c['sql_files'][-1]['sha256']:
            raise BackendReadiness('RET1_BACKEND_INSTALLER_BINDING')
        if installer['successor_sha256']!='9ac2ae9518f10b79ccac435f24e7f2eb93a78132f2867a5d1ac1ef7054245432':
            raise BackendReadiness('RET1_BACKEND_SUCCESSOR_UNBOUND')
        legacy=[ref for ref in c['sql_files'] if ref['phase']=='legacy_fixture']
        if len(legacy)!=1 or {k:legacy[0][k] for k in ('path','sha256')}!=installer['preinstall_source']:
            raise BackendReadiness('RET1_BACKEND_PREINSTALL_BINDING')
        self.config=c;self.worker=worker;self.port=5501+worker
        if self.port>65535:raise BackendReadiness('RET1_BACKEND_PORT')
        self.token=c['instance_id'];suffix=self.token.replace('-','')
        self.name='ret1-fixture-'+str(worker)+'-'+suffix
        self.volume=self.name+'-data';self.network=self.name+'-net'
        self.resources=[];self.native=[];self.started=False
        self.creation_intents=[];self.failure_history=[];self.capture_buffers={}
        self.output=Path(c['output_dir'])
        if self.output.exists():raise BackendReadiness('RET1_BACKEND_CAPTURE_EXISTS')
        self.output.mkdir(mode=0o700,parents=False)
        self.client_config=self.output/'docker-config'
        self.client_config.mkdir(mode=0o700)
        self.prefix=(c['docker_path'],'--config',str(self.client_config),'--host',c['docker_host'])
        self.environment={'PATH':'/usr/bin:/bin','LANG':'C','LC_ALL':'C',
                          'DOCKER_CONFIG':str(self.client_config)}
        # No HOME, default Docker context, credentials, or client-state reads.


    @staticmethod
    def _utc():
        return datetime.now(timezone.utc).isoformat()

    @staticmethod
    def _write_new(path, data):
        fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())

    def _flush(self):
        # Per-command intent/result/streams are immutable. This is a replaceable
        # index only; it is not the sole copy of native evidence.
        data=json.dumps({'native':self.native,'creation_intents':self.creation_intents,
                         'failures':self.failure_history,'resources':self.resources},indent=2).encode()+b'\n'
        temporary=self.output/'NATIVE.next'
        self._write_new(temporary,data)
        os.replace(temporary,self.output/'NATIVE.json')

    def _run(self,*args,input=None,timeout=30,allowed=(0,),creation=None):
        """One actual command; retained bytes survive fallible disk reporting.

        A timeout has partial streams and no known native exit. Creation intent
        is durable before firing; received IDs enter custody before reporting.
        No native diagnostic is promoted to a success or outward exception.
        """
        sequence=len(self.native);argv=self.prefix+args
        row={'sequence':sequence,'argv':list(argv),'utc_start':self._utc(),
             'utc_end':None,'duration_seconds':None,'timeout_seconds':timeout,
             'returncode':None,'outcome':'NOT_STARTED','capture_outcome':'PENDING',
             'stdout_complete':False,'stderr_complete':False}
        intent=None
        if creation is not None:
            kind,name=creation
            intent={'kind':kind,'name':name,'label':self.token,'sequence':sequence,
                    'identity':None,'state':'UNRESOLVED'}
            self.creation_intents.append(intent)
            row['creation']=intent
        # Failure here has not fired a command. The in-memory row remains.
        self.native.append(row)
        self._write_new(self.output/f'{sequence:03d}.intent.json',
                        json.dumps(row,indent=2).encode()+b'\n')
        self._flush()
        started=time.monotonic();stdout=b'';stderr=b'';result=None
        if intent is not None:intent['state']='UNRESOLVED'
        try:
            result=subprocess.run(argv,input=input,capture_output=True,timeout=timeout,
                                  env=dict(self.environment))
            stdout=result.stdout;stderr=result.stderr
            row.update(returncode=result.returncode,outcome='EXITED',
                       stdout_complete=True,stderr_complete=True)
        except subprocess.TimeoutExpired as error:
            stdout=error.stdout or b'';stderr=error.stderr or b''
            row.update(outcome='TIMEOUT',failure_type='TimeoutExpired')
        except BaseException as error:
            row.update(outcome='SPAWN_OR_COMMUNICATION_FAILURE',failure_type=type(error).__name__)
        row['utc_end']=self._utc();row['duration_seconds']=time.monotonic()-started
        # subprocess is always in byte mode. Refuse an unexpected capture type.
        if type(stdout) is not bytes or type(stderr) is not bytes:
            row['outcome']='INVALID_CAPTURE';stdout=b'';stderr=b''
        self.capture_buffers[sequence]=(stdout,stderr)
        if intent is not None and result is not None and result.returncode==0:
            identity=stdout.decode('ascii',errors='replace').strip()
            valid=(identity==intent['name'] if intent['kind']=='volume'
                   else re.fullmatch('[0-9a-f]{64}',identity) is not None)
            if valid:
                intent.update(identity=identity,state='ACKNOWLEDGED')
                self.resources.append((intent['kind'],identity))
            else:row['outcome']='CREATION_ACK_INVALID'
        row.update(stdout_bytes=len(stdout),stderr_bytes=len(stderr),
                   stdout_sha256=hashlib.sha256(stdout).hexdigest(),
                   stderr_sha256=hashlib.sha256(stderr).hexdigest())
        capture_failed=False;capture_failures=[]
        # Attempt each stream independently: a stdout write failure must not
        # prevent retaining stderr. Both exact buffers also remain on the owner.
        for suffix,data in (('stdout',stdout),('stderr',stderr)):
            try:self._write_new(self.output/f'{sequence:03d}.{suffix}',data)
            except BaseException as error:
                capture_failed=True;capture_failures.append({'part':suffix,'type':type(error).__name__})
        row['capture_outcome']='FAILED' if capture_failed else 'SAVED'
        row['capture_failures']=capture_failures
        try:
            self._write_new(self.output/f'{sequence:03d}.result.json',
                            json.dumps(row,indent=2).encode()+b'\n')
            self._flush()
        except BaseException as error:
            row['capture_outcome']='FAILED'
            capture_failures.append({'part':'receipt','type':type(error).__name__})
            capture_failed=True
        # Raised outside native/capture handlers: fixed neutral projection.
        if capture_failed:raise BackendFailure('RET1_BACKEND_CAPTURE_FAILURE')
        if row['outcome']!='EXITED':
            raise BackendFailure('RET1_BACKEND_'+row['outcome'])
        if result.returncode not in allowed:raise BackendFailure('RET1_BACKEND_NATIVE_FAILURE')
        return result

    def _reconcile(self,intent):
        """Only an exact exclusive name plus the exact ownership label is adopted.

        Successful exact enumeration with no match establishes absence. Failed
        inspection/enumeration does not. A foreign label is never removed.
        """
        kind=intent['kind'];name=intent['name']
        if kind=='container':
            r=self._run('container','ls','-a','--no-trunc','--filter','name=^/'+name+'$',
                        '--format','{{.ID}}')
        elif kind=='network':
            r=self._run('network','ls','--no-trunc','--filter','name=^'+name+'$',
                        '--format','{{.ID}}')
        else:r=self._run('volume','ls','--filter','name=^'+name+'$','--format','{{.Name}}')
        lines=r.stdout.decode('ascii').splitlines()
        if not lines:
            intent['state']='PROVED_ABSENT';return
        if len(lines)!=1:raise BackendFailure('RET1_BACKEND_CUSTODY_UNRESOLVED')
        identity=lines[0]
        if kind=='volume':
            if identity!=name:raise BackendFailure('RET1_BACKEND_CUSTODY_UNRESOLVED')
        elif not re.fullmatch('[0-9a-f]{64}',identity):
            raise BackendFailure('RET1_BACKEND_CUSTODY_UNRESOLVED')
        self._label(kind,identity)
        intent.update(identity=identity,state='RECONCILED')
        if (kind,identity) not in self.resources:self.resources.append((kind,identity))
        self._flush()

    def _absent(self,kind,name):
        if kind=='container':
            r=self._run('container','ls','-a','--filter','name=^/'+name+'$','--format','{{.ID}}')
        elif kind=='volume':r=self._run('volume','ls','--filter','name=^'+name+'$','--format','{{.Name}}')
        else:r=self._run('network','ls','--filter','name=^'+name+'$','--format','{{.ID}}')
        if r.stdout.strip():raise BackendReadiness('RET1_BACKEND_FOREIGN_RESOURCE')

    def _label(self,kind,identity):
        if kind=='container':fmt='{{index .Config.Labels "libration.ret1.fixture"}}'
        else:fmt='{{index .Labels "libration.ret1.fixture"}}'
        r=self._run(kind,'inspect',identity,'--format',fmt)
        if r.stdout.decode().strip()!=self.token:raise BackendFailure('RET1_BACKEND_CUSTODY_CHANGED')

    def _create(self, name, label, *extra, entrypoint=None, command=()):
        # All storage is newly created below. No bind mount or existing PGDATA.
        argv=['create','--pull','never','--name',name,'--label',label,
              '--read-only','--cap-drop','ALL','--security-opt','no-new-privileges',
              '--user','70:70','--workdir','/',
              '--tmpfs','/tmp:rw,nosuid,nodev,noexec,uid=70,gid=70,mode=0700',
              '--tmpfs','/var/run/postgresql:rw,nosuid,nodev,noexec,uid=70,gid=70,mode=0700',
              '--mount',f'type=volume,source={self.volume},target=/var/lib/postgresql']
        argv.extend(extra)
        if entrypoint:argv.extend(['--entrypoint',entrypoint])
        argv.extend([self.config['image_id'],*command])
        cid=self._run(*argv,creation=('container',name)).stdout.decode().strip()
        if not re.fullmatch('[0-9a-f]{64}',cid):raise BackendFailure('RET1_BACKEND_CONTAINER_ID')
        self._label('container',cid)
        return cid

    def start(self):
        try:
            init_name=self.name+'-init'
            for kind,name in [('container',self.name),('container',init_name),
                              ('volume',self.volume),('network',self.network)]:self._absent(kind,name)
            image=self._run('image','inspect',self.config['image_id'],'--format',
                '{{json .Id}} {{json .Architecture}} {{json .Os}} {{json .Config.User}} {{json .Config.Entrypoint}}').stdout.decode().strip()
            expected='"'+self.config['image_id']+'" "arm64" "linux" "70:70" ["/usr/local/bin/postgres"]'
            if image!=expected:raise BackendReadiness('RET1_BACKEND_IMAGE_IDENTITY')
            label='libration.ret1.fixture='+self.token
            v=self._run('volume','create','--label',label,self.volume,creation=('volume',self.volume)).stdout.decode().strip()
            if v!=self.volume:raise BackendFailure('RET1_BACKEND_VOLUME_ID')
            self._label('volume',v)
            # Explicit initialization replaces the bypassed official entrypoint.
            # The new volume's copy-up must already belong to UID/GID70; never chown.
            script = r"""set -eu
[ "$(id -u)" = 70 ] && [ "$(id -g)" = 70 ]
[ -O /var/lib/postgresql ]
d=/var/lib/postgresql/18/docker
[ ! -e "$d" ]
/usr/local/bin/initdb -D "$d" --encoding=UTF8 --auth-local=trust --auth-host=scram-sha-256 --pwfile=/dev/stdin
[ -O "$d" ] && [ "$(cat "$d/PG_VERSION")" = 18 ]
foreign=$(find "$d" -xdev \( ! -user 70 -o ! -group 70 \) -print)
[ -z "$foreign" ]
printf '%s\n' 'local all all trust' 'host all all 0.0.0.0/0 scram-sha-256' 'host all all ::/0 reject' > "$d/pg_hba.conf"
[ -O "$d/pg_hba.conf" ]
"""
            init=self._create(init_name,label,'--network','none','-i',entrypoint='/bin/sh',command=('-c',script))
            self._run('start','-a','-i',init,input=b'test\n',timeout=120)
            exit_state=self._run('container','inspect',init,'--format','{{.State.ExitCode}} {{.State.Running}}').stdout.decode().strip()
            if exit_state!='0 false':raise BackendFailure('RET1_BACKEND_INITIALIZATION_FAILED')
            n=self._run('network','create','--internal','--label',label,self.network,creation=('network',self.network)).stdout.decode().strip()
            if not re.fullmatch('[0-9a-f]{64}',n):raise BackendFailure('RET1_BACKEND_NETWORK_ID')
            self._label('network',n)
            # This deliberate loopback-only host transport needs different review
            # and native qualification. It is not the image's socket-only default.
            cid=self._create(self.name,label,'--network',n,'--publish',f'127.0.0.1:{self.port}:5432',
                command=('-D','/var/lib/postgresql/18/docker','-c','listen_addresses=0.0.0.0',
                         '-c','unix_socket_directories=/var/run/postgresql','-c','max_connections=150'))
            self._run('start',cid)
            deadline=time.monotonic()+60
            while True:
                remaining=deadline-time.monotonic()
                if remaining<=0:raise BackendFailure('RET1_BACKEND_READY_TIMEOUT')
                r=self._run('exec',cid,'/usr/local/bin/pg_isready','-U','postgres',
                            timeout=min(30,remaining),allowed=(0,1,2))
                if time.monotonic()>=deadline:
                    raise BackendFailure('RET1_BACKEND_READY_LATE')
                if r.returncode==0:break
                time.sleep(min(1,max(0,deadline-time.monotonic())))
            for phase,data in self.sql:
                self._run('exec','-i',cid,'/usr/local/bin/psql','-X','-U','postgres','-d','postgres',
                          '-v','ON_ERROR_STOP=1','-q',input=data,timeout=120)
            self.started=True
        except BaseException as primary:
            primary_code=(str(primary) if isinstance(primary,(BackendReadiness,BackendFailure))
                          else 'RET1_BACKEND_SETUP_FAILURE')
            self.failure_history.append({'phase':'START','failure_type':type(primary).__name__,
                                         'code':primary_code})
            try:self.stop()
            except BaseException as cleanup:
                self.failure_history.append({'phase':'CLEANUP','failure_type':type(cleanup).__name__,
                                             'code':'RET1_BACKEND_CLEANUP_FAILURE'})
            try:self._flush()
            except BaseException:self.failure_history.append({'phase':'REPORT','code':'RET1_BACKEND_CAPTURE_FAILURE'})
        else:return None
        # Primary and cleanup facts remain together on the owner and in the
        # index when writable. No native/factory diagnostic escapes this handler.
        raise BackendFailure(primary_code)

    def stop(self):
        failures=[]
        for intent in self.creation_intents:
            if intent['state']=='UNRESOLVED':
                try:self._reconcile(intent)
                except BaseException as error:
                    failures.append({'phase':'RECONCILE','kind':intent['kind'],
                                     'name':intent['name'],'failure_type':type(error).__name__})
        for kind,identity in reversed(self.resources[:]):
            try:
                self._label(kind,identity)
                if kind=='container':self._run('container','rm','-f',identity)
                else:self._run(kind,'rm',identity)
                self.resources.remove((kind,identity))
                for intent in self.creation_intents:
                    if intent['kind']==kind and intent['identity']==identity:intent['state']='REMOVED'
            except BaseException as error:
                failures.append({'phase':'REMOVE','kind':kind,'identity':identity,
                                 'failure_type':type(error).__name__})
        self.started=False
        self.failure_history.extend(failures)
        if failures:raise BackendFailure('RET1_BACKEND_CLEANUP_FAILURE')
        self._flush()

_active=None

def start_owned(*, worker, config_path, config_sha256, source_sha256):
    global _active
    if _active is not None:raise BackendReadiness('RET1_BACKEND_ALREADY_OWNED')
    candidate=OwnedBackend(config_path=config_path,config_sha256=config_sha256,
                           worker=worker,source_sha256=source_sha256)
    _active=candidate
    candidate.start()
    return candidate


def stop_owned():
    global _active
    if _active is None:raise BackendReadiness('RET1_BACKEND_NOT_CREATED')
    _active.stop();_active=None
