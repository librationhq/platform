"""Opt-in, exclusively created fictional backend. SOURCE ONLY; no runtime grant."""
from __future__ import annotations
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
    def __init__(self, *, config_path, config_sha256, worker):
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
        for name in ('backend_qualification','installer_qualification'):
            ref=c[name]
            if type(ref) is not dict or set(ref)!={'path','sha256'}:raise BackendReadiness('RET1_BACKEND_QUALIFICATION_UNBOUND')
            _read_pin(ref['path'],ref['sha256'])
        if type(c['sql_files']) is not list or not c['sql_files']:raise BackendReadiness('RET1_BACKEND_INSTALLER_UNBOUND')
        self.sql=[]
        for ref in c['sql_files']:
            if type(ref) is not dict or set(ref)!={'path','sha256','phase'} or ref['phase'] not in ('base','legacy_fixture','successor'):
                raise BackendReadiness('RET1_BACKEND_INSTALLER_SCHEMA')
            if ref['sha256']=='5403b7b9d7bea4a8c612c72623b13c8d018cf77536128434ce1c24b2a1638190':
                raise BackendReadiness('RET1_BACKEND_REFUSED_SUCCESSOR')
            self.sql.append((ref['phase'],_read_pin(ref['path'],ref['sha256'])))
        phases=[p for p,_ in self.sql]
        if phases!=sorted(phases,key={'base':0,'legacy_fixture':1,'successor':2}.get) or phases.count('successor')!=1:
            raise BackendReadiness('RET1_BACKEND_INSTALLER_ORDER')
        self.config=c;self.worker=worker;self.port=5501+worker
        if self.port>65535:raise BackendReadiness('RET1_BACKEND_PORT')
        self.token=c['instance_id'];suffix=self.token.replace('-','')
        self.name='ret1-fixture-'+str(worker)+'-'+suffix
        self.volume=self.name+'-data';self.network=self.name+'-net'
        self.resources=[];self.native=[];self.started=False
        self.output=Path(c['output_dir'])
        if self.output.exists():raise BackendReadiness('RET1_BACKEND_CAPTURE_EXISTS')
        self.output.mkdir(mode=0o700,parents=False)
        self.prefix=(c['docker_path'],'--host',c['docker_host'])

    def _run(self,*args,input=None,timeout=30,allowed=(0,)):
        """Capture literal native results locally; never report stderr as success."""
        sequence=len(self.native)
        argv=self.prefix+args
        try:
            r=subprocess.run(argv,input=input,capture_output=True,timeout=timeout,
                             env={'PATH':'/usr/bin:/bin','HOME':str(self.output)})
        except BaseException as error:
            self.native.append({'argv':list(argv),'failure_type':type(error).__name__})
            self._flush()
            raise
        (self.output/f'{sequence:03d}.stdout').write_bytes(r.stdout)
        (self.output/f'{sequence:03d}.stderr').write_bytes(r.stderr)
        self.native.append({'argv':list(argv),'returncode':r.returncode,
                            'stdout_sha256':hashlib.sha256(r.stdout).hexdigest(),
                            'stderr_sha256':hashlib.sha256(r.stderr).hexdigest()})
        self._flush()
        if r.returncode not in allowed:raise BackendFailure('RET1_BACKEND_NATIVE_FAILURE')
        return r

    def _flush(self):
        (self.output/'NATIVE.json').write_text(json.dumps(self.native,indent=2)+'\n')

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
        cid=self._run(*argv).stdout.decode().strip()
        if not re.fullmatch('[0-9a-f]{64}',cid):raise BackendFailure('RET1_BACKEND_CONTAINER_ID')
        self.resources.append(('container',cid));self._label('container',cid)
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
            v=self._run('volume','create','--label',label,self.volume).stdout.decode().strip()
            if v!=self.volume:raise BackendFailure('RET1_BACKEND_VOLUME_ID')
            self.resources.append(('volume',v));self._label('volume',v)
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
            n=self._run('network','create','--internal','--label',label,self.network).stdout.decode().strip()
            if not re.fullmatch('[0-9a-f]{64}',n):raise BackendFailure('RET1_BACKEND_NETWORK_ID')
            self.resources.append(('network',n));self._label('network',n)
            # This deliberate loopback-only host transport needs different review
            # and native qualification. It is not the image's socket-only default.
            cid=self._create(self.name,label,'--network',n,'--publish',f'127.0.0.1:{self.port}:5432',
                command=('-D','/var/lib/postgresql/18/docker','-c','listen_addresses=0.0.0.0',
                         '-c','unix_socket_directories=/var/run/postgresql','-c','max_connections=150'))
            self._run('start',cid)
            deadline=time.monotonic()+60
            while True:
                r=self._run('exec',cid,'/usr/local/bin/pg_isready','-U','postgres',allowed=(0,1,2))
                if r.returncode==0:break
                if time.monotonic()>=deadline:raise BackendFailure('RET1_BACKEND_READY_TIMEOUT')
                time.sleep(1)
            for phase,data in self.sql:
                self._run('exec','-i',cid,'/usr/local/bin/psql','-X','-U','postgres','-d','postgres',
                          '-v','ON_ERROR_STOP=1','-q',input=data,timeout=120)
            self.started=True
        except BaseException:
            try:self.stop()
            except BaseException as cleanup:
                (self.output/'CLEANUP-FAILURE.txt').write_text(type(cleanup).__name__+'\n')
            raise

    def stop(self):
        failures=[]
        for kind,identity in reversed(self.resources[:]):
            try:
                self._label(kind,identity)
                if kind=='container':self._run('container','rm','-f',identity)
                else:self._run(kind,'rm',identity)
                self.resources.remove((kind,identity))
            except BaseException as error:failures.append(type(error).__name__)
        self.started=False
        if failures:raise BackendFailure('RET1_BACKEND_CLEANUP_FAILURE:'+','.join(failures))

_active=None

def start_owned(*, worker):
    global _active
    if _active is not None:raise BackendReadiness('RET1_BACKEND_ALREADY_OWNED')
    path=os.environ.get('RET1_OWNED_BACKEND_BINDING');pin=os.environ.get('RET1_OWNED_BACKEND_SHA256')
    if not path or not pin:raise BackendReadiness('RET1_BACKEND_BINDING_UNBOUND')
    candidate=OwnedBackend(config_path=path,config_sha256=pin,worker=worker)
    _active=candidate
    candidate.start()


def stop_owned():
    global _active
    if _active is None:raise BackendReadiness('RET1_BACKEND_NOT_CREATED')
    _active.stop();_active=None
