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
    if not p.is_absolute() or any(x.is_symlink() for x in (p,*p.parents)) or not p.is_file() or p.resolve(strict=True)!=p:raise BackendReadiness('RET1_BACKEND_SOURCE_TYPE')
    data=p.read_bytes()
    if hashlib.sha256(data).hexdigest()!=digest:raise BackendReadiness('RET1_BACKEND_PIN_MISMATCH')
    return data

class OwnedBackend:
    """Creation custody is concrete IDs plus unpredictable exclusive labels.

    Config/qualification semantic review is external. Matching a hash is not
    acceptance. This module has no default image, mutable pull or adoption.
    """
    def __init__(self, *, config_path, config_sha256, worker, source_sha256):
        failure=None
        try:
            self._initialize(config_path=config_path,config_sha256=config_sha256,
                             worker=worker,source_sha256=source_sha256)
        except BackendReadiness as error:
            failure=str(error)
        except BaseException:
            failure='RET1_BACKEND_CONFIGURATION_FAILURE'
        if failure is not None:raise BackendReadiness(failure)

    def _initialize(self, *, config_path, config_sha256, worker, source_sha256):
        if type(source_sha256) is not str or re.fullmatch('[0-9a-f]{64}',source_sha256) is None:
            raise BackendReadiness('RET1_BACKEND_SOURCE_UNBOUND')
        raw=_read_pin(config_path,config_sha256)
        c=json.loads(raw,object_pairs_hook=_object)
        keys={'version','worker','image_id','instance_id','docker_path','docker_host',
              'output_dir','sql_files','preinstall','backend_qualification','installer_qualification'}
        if type(c) is not dict or set(c)!=keys or type(c['version']) is not int or c['version']!=2:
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
                       'preinstall_kind','preinstall','successor_sha256','ordered_sql','review_ref'})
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
        if installer['kind']!='INSTALLER_ADMISSION' or installer['preinstall_kind']!='PYTHON':
            raise BackendReadiness('RET1_BACKEND_PREINSTALL_EXECUTOR_UNBOUND')
        # Admission bytes bind the independent source review only. No JSON
        # verdict establishes native installation or grants execution.
        base_ref=installer['baseline_manifest']
        if base_ref['sha256']!='ddb88213c582ab115743c82b82dec6d626c2c63a0a2f2c37d21fe59bd876706b':
            raise BackendReadiness('RET1_BACKEND_BASELINE_UNBOUND')
        baseline=json.loads(_read_pin(base_ref['path'],base_ref['sha256']),object_pairs_hook=_object)
        if baseline['main_commit']!='f05c1bc6be77437b03643cf3e9b7aac83a8eb36b' or baseline['count']!=128 or baseline['total_source_bytes']!=973880:
            raise BackendReadiness('RET1_BACKEND_BASELINE_BINDING')
        if type(c['sql_files']) is not list or len(c['sql_files'])!=129:
            raise BackendReadiness('RET1_BACKEND_INSTALLER_ORDER')
        self.sql=[]
        for index,ref in enumerate(c['sql_files']):
            if type(ref) is not dict or set(ref)!={'path','sha256','phase','source_path','bytes'}:
                raise BackendReadiness('RET1_BACKEND_INSTALLER_SCHEMA')
            if type(ref['bytes']) is not int or ref['bytes']<0:
                raise BackendReadiness('RET1_BACKEND_INSTALLER_SIZE')
            if index<128:
                expected=baseline['files'][index]
                if ref['phase']!='base' or (ref['source_path'],ref['sha256'],ref['bytes'])!=(expected['path'],expected['sha256'],expected['bytes']):
                    raise BackendReadiness('RET1_BACKEND_BASELINE_ORDER')
            elif ref['phase']!='successor' or ref['sha256']!='e85fab91fa141d0a134ccd87f746fb94531c8e36773e66d279132cb05d53d6de' or ref['bytes']!=206569 or ref['source_path']!='exchange/ret1-install-2026-10-11/R2-c.sql':  # ponytail: R2-c here, but :499 keeps R2's digest because P's frozen allocator and runner emit and check it; a new allocator and runner outside P, with their own admission, if the allocation must name R2-c
                raise BackendReadiness('RET1_BACKEND_SUCCESSOR_UNBOUND')
            data=_read_pin(ref['path'],ref['sha256'])
            if len(data)!=ref['bytes']:raise BackendReadiness('RET1_BACKEND_INSTALLER_SIZE')
            self.sql.append((ref['phase'],data))
        if installer['ordered_sql']!=c['sql_files'] or installer['successor_sha256']!=c['sql_files'][-1]['sha256']:
            raise BackendReadiness('RET1_BACKEND_INSTALLER_BINDING')
        pre=c['preinstall']
        if type(pre) is not dict or set(pre)!={'kind','runner','seed','allocator','project_modules','dependency_manifest','include_public_u3','timeout_seconds'} or pre['kind']!='PYTHON' or type(pre['include_public_u3']) is not bool or type(pre['timeout_seconds']) is not int or pre['timeout_seconds']!=120:
            raise BackendReadiness('RET1_BACKEND_PYTHON_PHASE')
        if installer['preinstall']!=pre or installer['preinstall_source']!=pre['seed']:
            raise BackendReadiness('RET1_BACKEND_PREINSTALL_BINDING')
        for name in ('runner','seed','allocator','dependency_manifest'):
            ref=pre[name]
            if type(ref) is not dict or set(ref)!={'path','sha256'}:raise BackendReadiness('RET1_BACKEND_PREINSTALL_REF')
            _read_pin(ref['path'],ref['sha256'])
        if pre['seed']['sha256']!='0b63417159389878986e96d2a04153fc51bbdcf8cceb282ae2cd3b6c5eabcf22' or pre['allocator']['sha256']!='41053e0311632b40d48941fb80774ae1736c3b37a4e9d77e5ee996b92e4ccc63':
            raise BackendReadiness('RET1_BACKEND_SUPPLIER_UNBOUND')
        dependency=json.loads(_read_pin(pre['dependency_manifest']['path'],pre['dependency_manifest']['sha256']),object_pairs_hook=_object)
        expected_project={r['source_path']:(r['bytes'],r['sha256']) for r in dependency['original_project_modules']}
        if len(expected_project)!=9 or type(pre['project_modules']) is not list or len(pre['project_modules'])!=9:
            raise BackendReadiness('RET1_BACKEND_PROJECT_CLOSURE')
        seen=set()
        for ref in pre['project_modules']:
            if type(ref) is not dict or set(ref)!={'source_path','path','sha256','bytes'} or ref['source_path'] in seen or expected_project.get(ref['source_path'])!=(ref['bytes'],ref['sha256']):raise BackendReadiness('RET1_BACKEND_PROJECT_BINDING')
            seen.add(ref['source_path']);data=_read_pin(ref['path'],ref['sha256'])
            if len(data)!=ref['bytes']:raise BackendReadiness('RET1_BACKEND_PROJECT_SIZE')
        if seen!=set(expected_project):raise BackendReadiness('RET1_BACKEND_PROJECT_CLOSURE')
        driver=dependency['driver']
        if (driver['site'],driver['version'],driver['implementation'])!=('/Users/deepankerseth/Library/Python/3.14/lib/python/site-packages','3.3.4','binary'):
            raise BackendReadiness('RET1_BACKEND_DRIVER_UNBOUND')
        driver_seen=set()
        for row in driver['files']+driver['metadata']:
            if type(row) is not dict or set(row)!={'relative_path','bytes','sha256'}:raise BackendReadiness('RET1_BACKEND_DRIVER_SCHEMA')
            rel=Path(row['relative_path'])
            if rel.is_absolute() or '..' in rel.parts or row['relative_path'] in driver_seen or rel.parts[0] not in ('psycopg','psycopg_binary','psycopg-3.3.4.dist-info','psycopg_binary-3.3.4.dist-info'):raise BackendReadiness('RET1_BACKEND_DRIVER_PATH')
            driver_seen.add(row['relative_path']);data=_read_pin(str(Path(driver['site'])/rel),row['sha256'])
            if len(data)!=row['bytes']:raise BackendReadiness('RET1_BACKEND_DRIVER_SIZE')
        if len(driver['files'])!=105 or len(driver['metadata'])!=2:
            raise BackendReadiness('RET1_BACKEND_DRIVER_CLOSURE')
        self.preinstall=pre;self.case_allocation_ref=None;self.preinstall_receipt_ref=None
        self.installation_phase='NOT_STARTED'
        self.config=c;self.worker=worker;self.port=5501+worker
        if self.port>65535:raise BackendReadiness('RET1_BACKEND_PORT')
        self.token=c['instance_id'];suffix=self.token.replace('-','')
        self.name='ret1-fixture-'+str(worker)+'-'+suffix
        self.volume=self.name+'-data';self.network=self.name+'-net'
        self.resources=[];self.native=[];self.started=False
        self.creation_intents=[];self.failure_history=[];self.capture_buffers={}
        self.output=Path(c['output_dir'])
        if not self.output.is_absolute() or any(x.is_symlink() for x in (self.output,*self.output.parents)) or self.output.parent.resolve(strict=True)!=self.output.parent:raise BackendReadiness('RET1_BACKEND_CAPTURE_PATH')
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

    def _run(self,*args,input=None,timeout=30,allowed=(0,),creation=None,child_argv=None,child_env=None,phase='DOCKER'):
        """One actual command; retained bytes survive fallible disk reporting.

        A timeout has partial streams and no known native exit. Creation intent
        is durable before firing; received IDs enter custody before reporting.
        No native diagnostic is promoted to a success or outward exception.
        """
        sequence=len(self.native);argv=self.prefix+args if child_argv is None else tuple(child_argv)
        environment=self.environment if child_env is None else child_env
        row={'sequence':sequence,'phase':phase,'argv':list(argv),'environment':dict(environment),'utc_start':self._utc(),
             'utc_end':None,'duration_seconds':None,'timeout_seconds':timeout,
             'returncode':None,'outcome':'NOT_STARTED','capture_outcome':'PENDING',
             'stdout_complete':False,'stderr_complete':False,
             'stdin_bytes':len(input) if input is not None else 0,
             'stdin_sha256':hashlib.sha256(input).hexdigest() if input is not None else None}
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
                                  env=dict(environment))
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
            self.installation_phase='INITIALIZATION'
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
            # R4: a labelled, non-internal bridge for this one instance. An
            # --internal network gets no effective port publication, so the host
            # preinstall could never connect (gap record 2026-10-05).
            # ponytail: the container keeps bridge egress; no ruling found requires
            # denying it (INV-M section 2). Upgrade path if one does: keep --internal
            # and add a host-reachable relay, or a masquerade-off bridge option
            # (com.docker.network.bridge.enable_ip_masquerade=false, unmeasured).
            n=self._run('network','create','--label',label,self.network,creation=('network',self.network)).stdout.decode().strip()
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
            # R4: the effective publication, not the requested HostConfig, is the
            # host path: exactly 5432/tcp -> 127.0.0.1:<port>, or stop before any
            # migration. Then one authenticated host-driver connection.
            self.installation_phase='HOST_TRANSPORT'
            raw=self._run('container','inspect',cid,'--format','{{json .NetworkSettings.Ports}}',phase='HOST_PORTS').stdout
            try:ports=json.loads(raw,object_pairs_hook=_object)
            except (ValueError,BackendReadiness):ports=None
            if ports!={'5432/tcp':[{'HostIp':'127.0.0.1','HostPort':str(self.port)}]}:
                raise BackendFailure('RET1_BACKEND_PORTS_UNPUBLISHED')
            self.host_identity=self._host_identity()
            for index,(phase,data) in enumerate(self.sql[:-1]):
                self.installation_phase='BASELINE_'+str(index+1)
                self._run('exec','-i',cid,'/usr/local/bin/psql','-X','-U','postgres','-d','postgres',
                          '-v','ON_ERROR_STOP=1','-q',input=data,timeout=120,phase='BASELINE_'+str(index+1))
            self.installation_phase='PYTHON_PREINSTALL'
            self._preinstall()
            # A nonzero/timeout/capture/native verification/owner-close failure
            # above stops here. No R2 continuation, automatic repair, or replay.
            self.installation_phase='SUCCESSOR'
            self._run('exec','-i',cid,'/usr/local/bin/psql','-X','-U','postgres','-d','postgres',
                      '-v','ON_ERROR_STOP=1','-q',input=self.sql[-1][1],timeout=120,phase='SUCCESSOR')
            self.started=True
            self.installation_phase='INSTALLATION_EXITED_ZERO'
        except BaseException as primary:
            primary_code=(str(primary) if isinstance(primary,(BackendReadiness,BackendFailure))
                          else 'RET1_BACKEND_SETUP_FAILURE')
            self.failure_history.append({'phase':'START','failure_type':type(primary).__name__,
                                         'code':primary_code,'installation_phase':self.installation_phase,
                                         'seed_commit_state':('UNKNOWN' if self.installation_phase.startswith('PYTHON_') else ('OBSERVED_COMPLETED_SEED' if self.case_allocation_ref is not None else 'NOT_COMPLETED'))})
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

    def _host_identity(self):
        # The runner's own authenticated driver loader, credentials shape and
        # identity query (legacy_seed_runner_r5.py main, CONNECT), in a fresh
        # isolated child under the preinstall's registered bound. No seed,
        # allocator or project import; no SQL but the one identity SELECT.
        bootstrap = """import hashlib,json,pathlib,sys
p=pathlib.Path(sys.argv[1])
if not p.is_absolute() or any(x.is_symlink() for x in (p,*p.parents)) or not p.is_file() or p.resolve(strict=True)!=p:raise SystemExit('RET1_TRANSPORT_RUNNER_PATH')
b=p.read_bytes()
if hashlib.sha256(b).hexdigest()!=sys.argv[2]:raise SystemExit('RET1_TRANSPORT_RUNNER_DRIFT')
n={'__name__':'_ret1_transport_probe_private','__file__':str(p),'__package__':''}
exec(compile(b,str(p),'exec',dont_inherit=True),n)
r=json.loads(sys.stdin.buffer.read(),object_pairs_hook=n['pairs'])
h=pathlib.Path(r['home']);h.mkdir(mode=0o700)
psycopg=n['load_driver'](r['preinstall'],h,{})
c=psycopg.connect(host='127.0.0.1',port=r['port'],dbname='postgres',user='postgres',password='test',autocommit=True,connect_timeout=5,sslmode='disable',gssencmode='disable',passfile='/dev/null')
try:i=c.execute('SELECT session_user,current_user,inet_server_addr()::text,inet_server_port(),current_database()').fetchone()
finally:c.close()
print(json.dumps(list(i)))
"""
        ref=self.preinstall['runner']
        argv=('/opt/homebrew/bin/python3','-I','-S','-B','-c',bootstrap,ref['path'],ref['sha256'])
        env={'PATH':'/usr/bin:/bin','LANG':'C','LC_ALL':'C','PSYCOPG_IMPL':'binary'}
        request=json.dumps({'port':self.port,'home':str(self.output/'transport'),'preinstall':self.preinstall},allow_nan=False,sort_keys=True).encode()+b'\n'
        r=self._run(input=request,timeout=self.preinstall['timeout_seconds'],
                    child_argv=argv,child_env=env,phase='HOST_TRANSPORT')
        try:identity=json.loads(r.stdout)
        except ValueError:identity=None
        # The runner's own acceptance: role, port and database are exact; a
        # Docker bridge server address is retained, never rewritten to loopback.
        if type(identity) is not list or len(identity)!=5 or identity[0:2]!=['postgres','postgres'] or type(identity[2]) is not str or identity[3:]!=[5432,'postgres']:
            raise BackendFailure('RET1_BACKEND_HOST_IDENTITY')
        return identity

    def _preinstall(self):
        # The child authenticates its retained runner buffer before execution.
        # It has no site/PYTHONPATH/candidate path or original-module cache from
        # the later witness process. Fixed binary driver selection has no
        # ctypes/c implementation fallback.
        bootstrap = """import hashlib,json,pathlib,sys
p=pathlib.Path(sys.argv[1])
if not p.is_absolute() or any(x.is_symlink() for x in (p,*p.parents)) or not p.is_file() or p.resolve(strict=True)!=p:raise SystemExit('RET1_PREINSTALL_RUNNER_PATH')
b=p.read_bytes()
if hashlib.sha256(b).hexdigest()!=sys.argv[2]:raise SystemExit('RET1_PREINSTALL_RUNNER_DRIFT')
n={'__name__':'_ret1_seed_runner_private','__file__':str(p),'__package__':''}
exec(compile(b,str(p),'exec',dont_inherit=True),n)
r=json.loads(sys.stdin.buffer.read(),object_pairs_hook=n['pairs'])
raise SystemExit(n['main'](r))
"""
        ref=self.preinstall['runner']
        argv=('/opt/homebrew/bin/python3','-I','-S','-B','-c',bootstrap,ref['path'],ref['sha256'])
        env={'PATH':'/usr/bin:/bin','LANG':'C','LC_ALL':'C','PSYCOPG_IMPL':'binary'}
        request={'version':1,'worker':self.worker,'port':self.port,'output_dir':str(self.output),'preinstall':self.preinstall}
        request_bytes=json.dumps(request,allow_nan=False,sort_keys=True).encode()+b'\n'
        self._write_new(self.output/'PREINSTALL-REQUEST.json',request_bytes)
        r=self._run(input=request_bytes,timeout=self.preinstall['timeout_seconds'],
                    child_argv=argv,child_env=env,phase='PYTHON_PREINSTALL')
        self.installation_phase='PYTHON_PREINSTALL_VERIFY'
        out=json.loads(r.stdout,object_pairs_hook=_object)
        if type(out) is not dict or set(out)!={'version','status','case_allocation_ref','receipt_ref'} or type(out['version']) is not int or out['version']!=1 or out['status']!='PREINSTALL_COMPLETE':
            raise BackendFailure('RET1_BACKEND_PREINSTALL_FAILED')
        values={}
        for field,filename in (('case_allocation_ref','CASE-ALLOCATION.json'),('receipt_ref','RECEIPT.json')):
            ref=out[field]
            if type(ref) is not dict or set(ref)!={'path','sha256'} or ref['path']!=str(self.output/'preinstall'/filename):raise BackendFailure('RET1_BACKEND_PREINSTALL_RECEIPT')
            values[field]=json.loads(_read_pin(ref['path'],ref['sha256']),object_pairs_hook=_object)
        facts=values['receipt_ref'];allocation=values['case_allocation_ref']
        if facts.get('status')!='PREINSTALL_COMPLETE' or facts.get('owner_cleanup')!='CLOSED' or facts.get('case_allocation_ref')!=out['case_allocation_ref'] or facts.get('source_pins')!=self.preinstall or facts.get('failures')!=[]:
            raise BackendFailure('RET1_BACKEND_PREINSTALL_NATIVE_STATE')
        if type(allocation) is not dict or set(allocation)!={'version','main_commit','baseline_manifest_sha256','sql_successor_sha256','allocations'} or type(allocation['version']) is not int or allocation['version']!=1 or (allocation['main_commit'],allocation['baseline_manifest_sha256'],allocation['sql_successor_sha256'])!=('f05c1bc6be77437b03643cf3e9b7aac83a8eb36b','ddb88213c582ab115743c82b82dec6d626c2c63a0a2f2c37d21fe59bd876706b','9ac2ae9518f10b79ccac435f24e7f2eb93a78132f2867a5d1ac1ef7054245432'):
            raise BackendFailure('RET1_BACKEND_PREINSTALL_MAP')
        # The separately checked supplier supplies exact method membership.
        # Read its literal constant through AST only; never execute it here.
        import ast
        code=ast.parse(_read_pin(self.preinstall['allocator']['path'],self.preinstall['allocator']['sha256']))
        constants={}
        for node in code.body:
            if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name) and node.targets[0].id in ('METHODS','PUBLIC_U3'):
                constants[node.targets[0].id]=ast.literal_eval(node.value)
        expected=list(constants['METHODS'])+([constants['PUBLIC_U3']] if self.preinstall['include_public_u3'] else [])
        rows=allocation['allocations'];tenants=[]
        if type(rows) is not list or len(rows)!=len(expected):raise BackendFailure('RET1_BACKEND_PREINSTALL_MEMBERSHIP')
        for method,row in zip(expected,rows):
            if type(row) is not dict or set(row)!={'method_name','tenant_id','slug','seed_required','seed_ref'} or row['method_name']!=method or type(row['seed_required']) is not bool or str(uuid.UUID(row['tenant_id']))!=row['tenant_id'] or row['slug']!='ret1-pre-'+row['tenant_id'] or row['seed_required']!=(method=='test_legacy_and_foreign_authority_have_no_positive_default'):
                raise BackendFailure('RET1_BACKEND_PREINSTALL_ROW')
            tenants.append(row['tenant_id'])
            if row['seed_required']:
                ref=row['seed_ref']
                if type(ref) is not dict or set(ref)!={'path','sha256'} or ref['path']!=str(self.output/'preinstall'/'LEGACY-SEED.json'):raise BackendFailure('RET1_BACKEND_PREINSTALL_SEED')
                seed=json.loads(_read_pin(ref['path'],ref['sha256']),object_pairs_hook=_object)
                if seed.get('tenant_id')!=row['tenant_id'] or seed.get('basis')!='fixed-main-before-successor':raise BackendFailure('RET1_BACKEND_PREINSTALL_SEED')
            elif row['seed_ref'] is not None:raise BackendFailure('RET1_BACKEND_PREINSTALL_SEED')
        if len(tenants)!=len(set(tenants)):raise BackendFailure('RET1_BACKEND_PREINSTALL_DUPLICATE_TENANT')
        self.case_allocation_ref=dict(out['case_allocation_ref']);self.preinstall_receipt_ref=dict(out['receipt_ref'])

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
