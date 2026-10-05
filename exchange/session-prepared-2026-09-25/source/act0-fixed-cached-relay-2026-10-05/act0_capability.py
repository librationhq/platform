"""One exact PR306 stage per retained original carrier. UNRUN source.
No application helper.start, migrations, fallback, hard kill or automatic retry.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import socket
import stat
import subprocess
import threading
import time

from act0_admission import AdmissionRefused, bootstrap, closed, read_pin, loads, CONTROLS, IMAGE
from act0_relay import Relay, RelayRefused

class CapabilityRefused(RuntimeError):
    pass


def sha(raw): return hashlib.sha256(raw).hexdigest()


def read_capture(path,limit):
    with path.open('rb')as f:raw=f.read(limit+1)
    if len(raw)>limit:raise CapabilityRefused('CAPTURE_BOUND')
    return raw


def file_pin(path,limit):
    raw=read_capture(path,limit)
    return {'path':path.name,'bytes':len(raw),'sha256':sha(raw)}


def exclusive(path, raw):
    with os.fdopen(os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|getattr(os,'O_NOFOLLOW',0),0o600),'wb') as f:
        f.write(raw);f.flush();os.fsync(f.fileno())


def record(path, value):
    exclusive(path,(json.dumps(value,sort_keys=True,allow_nan=False)+'\n').encode())


class BootstrapRelay(Relay):
    """Distinct control owner; it can never be used by the ordinary E helper."""
    def _accept_admission(self, admission):
        if admission['status'] != 'ROOT_APPROVED_BOOTSTRAP' or admission['purpose'] not in ('BYTE_CAPABILITY','SQL_CAPABILITY'):
            raise CapabilityRefused('BOOTSTRAP_RELAY_PURPOSE')


class Command:
    def __init__(self, owner, name, argv, stdin=None):
        self.owner,self.name,self.argv = owner,str(len(owner.commands)+1).zfill(4)+'-'+name,argv
        name=self.name
        candidates=[v for v in owner.admission['operation']['literal_commands'] if v['name']==name]
        if len(candidates)!=1:raise CapabilityRefused('COMMAND_NOT_QUALIFIED')
        plan=candidates[0]
        expected=[v.replace('{OWNED_ID}',owner.containers[0]) if type(v)is str and len(owner.containers)==1 else v for v in plan['argv']]
        command_cwd=owner.cfg['task_root']
        if owner.cfg['control']=='acquisition-failure':command_cwd=str(owner.root/'absent-acquisition-cwd')
        if expected!=argv or plan['env']!=owner.cfg['native_env']or plan['cwd']!=command_cwd:raise CapabilityRefused('COMMAND_BINDING')
        self.proc=None;self.returncode=None;self.event=None;self.error=None
        self.handles=[];self.acquisition_entered=False
        owner.commands.append(self) # before intent/file/process acquisition
        try:
            intent = {'argv':argv,'env':owner.cfg['native_env'],'cwd':command_cwd,
                      'stdin_sha256':None if stdin is None else sha(stdin),'source':owner.cfg['source_pins']}
            record(owner.root/(name+'-intent.json'),intent)
            assert loads((owner.root/(name+'-intent.json')).read_bytes())==intent
            for suffix in ('stdout','stderr'):
                f=os.fdopen(os.open(owner.root/(name+'.'+suffix),os.O_RDWR|os.O_CREAT|os.O_EXCL|getattr(os,'O_NOFOLLOW',0),0o600),'w+b')
                self.handles.append(f)
            self.acquisition_entered=True
            self.proc=subprocess.Popen(argv,stdin=subprocess.DEVNULL if stdin is None else subprocess.PIPE,
                      stdout=self.handles[0],stderr=self.handles[1],env=owner.cfg['native_env'],
                      cwd=command_cwd,close_fds=True)
            if stdin is not None:
                # Used only for a separately reviewed bounded command input, never source on relay stdin.
                self.proc.stdin.write(stdin);self.proc.stdin.close()
        except BaseException as exc:
            self.error=exc;owner.quarantine(exc);raise

    def wait(self):
        if self.error is not None: raise self.error
        if self.event is not None: return self.event
        try:
            self.returncode=self.proc.wait(timeout=self.owner.cfg['bounds']['command_seconds'])
            for h in self.handles:h.flush();os.fsync(h.fileno());h.close()
            streams={k:file_pin(self.owner.root/(self.name+'.'+k),1048576 if k=='stdout'else 4096) for k in ('stdout','stderr')}
            event={'returncode':self.returncode,'streams':streams,'monotonic_ns':time.monotonic_ns()}
            record(self.owner.root/(self.name+'-terminal.json'),event)
            self.event=event
            return event
        except BaseException as exc:
            self.error=exc;self.owner.quarantine(exc);raise

    def ok(self):
        event=self.wait()
        if event['returncode']!=0:
            exc=CapabilityRefused('NATIVE_NONZERO:'+self.name);self.owner.quarantine(exc);raise exc
        return read_capture(self.owner.root/(self.name+'.stdout'),1048576)


class Owner:
    def __init__(self,cfg,admission,read_file):
        self.cfg=cfg;self.admission=admission;self.root=Path(cfg['captures'])
        self.commands=[];self.containers=[];self.relays=[];self.actors=[]
        self.quarantined=False;self.original_error=None;self.removals={}
        self.program=bootstrap(admission,cfg['purpose'],cfg,read_file)
        if len(cfg['source_pins'])<4:raise CapabilityRefused('SOURCE_UNBOUND')
        source_rows={r['path']:r for r in cfg['source_pins']}
        if len(source_rows)!=len(cfg['source_pins']):raise CapabilityRefused('SOURCE_DUPLICATE')
        for r in cfg['source_pins']:read_pin(r,read_file)
        child=admission['binding']['child']
        if source_rows.get(child['path'])!=child:raise CapabilityRefused('CHILD_SUBJECT_JOIN')
        if cfg['purpose']=='BYTE_CAPABILITY'and source_rows.get(cfg['peer']['path'])!=cfg['peer']:raise CapabilityRefused('PEER_SUBJECT_JOIN')
        if cfg['purpose']=='SQL_CAPABILITY'and cfg['driver']not in admission['binding']['host_closure']:raise CapabilityRefused('DRIVER_SUBJECT_JOIN')
        # Actual proposal supplies all three closed bound values; no universal timeout.
        closed(cfg['bounds'],('command_seconds','control_seconds','join_seconds'))
        for n in cfg['bounds'].values():
            if type(n)is not int or not 0<n:raise CapabilityRefused('BOUND_UNREGISTERED')
        if cfg['bounds']['join_seconds']!=admission['binding']['join_seconds']:raise CapabilityRefused('JOIN_BINDING')
        st=self.root.lstat()
        if not stat.S_ISDIR(st.st_mode) or stat.S_IMODE(st.st_mode)!=0o700 or st.st_uid!=os.getuid():raise CapabilityRefused('CAPTURE_CUSTODY')
        if any(self.root.iterdir()):raise CapabilityRefused('CAPTURE_ADOPTION')
        self.generation=cfg['generation'];self.thread=threading.current_thread()
        self.clients=[];self.db_handles=[]

    def quarantine(self,exc):
        if self.original_error is None:self.original_error=exc
        self.quarantined=True

    def argv(self,*parts):
        return [self.cfg['docker'],'--config',self.cfg['client_config_root'],'--host',self.cfg['docker_host'],*parts]

    def call(self,name,*parts):return Command(self,name,self.argv(*parts))

    def inspect(self,native_id,name):
        rows=loads(self.call(name,'container','inspect',native_id).ok())
        if type(rows)is not list or len(rows)!=1:raise CapabilityRefused('INSPECT_SHAPE')
        return rows[0]

    def verify(self,row,native_id,profile,running):
        h,c,n=row['HostConfig'],row['Config'],row['NetworkSettings']
        if (row['Id']!=native_id or row['Image']!=IMAGE or row['State']['Running'] is not running or
            c['Labels'].get('libration.act0.run')!=self.cfg['run_id'] or
            c['Labels'].get('libration.act0.generation')!=self.generation or
            c['Env']!=self.admission['binding']['container_env'] or c['User']!=profile['user'] or
            c['Entrypoint']!=[profile['entrypoint']] or c['Cmd']!=profile['command'] or
            h['NetworkMode']!='none' or set(n['Networks'])!={'none'} or
            n['Networks']['none'].get('IPAddress') not in ('',None) or
            h['PortBindings'] not in (None,{}) or any(v not in (None,[])for v in n['Ports'].values()) or
            h['Tmpfs']!={p:''for p in profile['tmpfs']} or h['Binds']is not None or
            h.get('Mounts')is not None or row['Mounts']!=[] or
            h['ReadonlyRootfs'] is not profile['readonly'] or h['CapDrop']!=profile['cap_drop'] or
            h['SecurityOpt']!=profile['security_opt']):raise CapabilityRefused('OWNERSHIP_MISMATCH')

    def create(self,profile):
        self.profile=profile
        name=self.cfg['container']
        if self.call('absence','container','ls','--all','--no-trunc','--filter','name=^/'+name+'$','--format','{{json .}}').ok().strip():raise CapabilityRefused('RESOURCE_OCCUPIED')
        image=loads(self.call('image','image','inspect',IMAGE).ok())[0]
        if image['Id']!=IMAGE or image['Os']!='linux'or image['Architecture']!='arm64'or image['Config']['Volumes']!={'/var/lib/postgresql':{}}:raise CapabilityRefused('IMAGE_CHANGED')
        args=['create','--pull=never','--platform','linux/arm64','--name',name,
              '--label','libration.act0.run='+self.cfg['run_id'],'--label','libration.act0.generation='+self.generation,
              '--network','none','--user',profile['user'],'--entrypoint',profile['entrypoint'],
              '--cap-drop','ALL','--security-opt','no-new-privileges']
        if profile['readonly']:args.append('--read-only')
        for path in profile['tmpfs']:args+=['--tmpfs',path]
        # Image env plus this one declared fictional value must equal approved array.
        args+=['--env','POSTGRES_PASSWORD=test',IMAGE,*profile['command']]
        raw=self.call('create',*args).ok()
        if re.fullmatch(rb'[0-9a-f]{64}\n',raw)is None:raise CapabilityRefused('CREATION_UNCERTAIN')
        native_id=raw[:-1].decode();self.containers.append(native_id)
        row=self.inspect(native_id,'created-inspect');self.verify(row,native_id,profile,False)
        return native_id

    def attach(self,native_id):return self.call('attached','start','-a',native_id)

    def relay(self,native_id,generation=None):
        if native_id not in self.containers:raise CapabilityRefused('WRONG_OWNER')
        if generation is not None and generation!=self.generation:raise CapabilityRefused('WRONG_GENERATION')
        if threading.current_thread()is not self.thread:raise CapabilityRefused('WRONG_OWNER_THREAD')
        row=self.inspect(native_id,'running-inspect');self.verify(row,native_id,self.profile,True)
        r=BootstrapRelay(self.cfg,self.admission,self.program,native_id,self.generation)
        self.relays.append(r);r.start();return r

    def retire(self):
        if self.quarantined:raise CapabilityRefused('QUARANTINED_NO_RETIREMENT')
        if threading.current_thread()is not self.thread:raise CapabilityRefused('WRONG_OWNER_THREAD')
        if any(t is not threading.current_thread() and t.is_alive() and not any(r.is_exact_thread(t) for r in self.relays) for t in threading.enumerate()):raise CapabilityRefused('LIVE_WITNESS')
        if any(c.fileno()!=-1 for c in self.clients):raise CapabilityRefused('LIVE_CLIENT')
        if any(not c.closed for c in self.db_handles):raise CapabilityRefused('LIVE_DRIVER')
        for r in self.relays:r.stop()
        if any(c.error is not None or c.event is None for c in self.commands):raise CapabilityRefused('COMMAND_UNCERTAIN')
        for native_id in self.containers:
            self.verify(self.inspect(native_id,'retirement-inspect'),native_id,self.profile,False)
            if native_id in self.removals:raise CapabilityRefused('REMOVAL_ALREADY_ATTEMPTED')
            self.removals[native_id]=None # before destructive boundary
            out=self.call('remove','container','rm',native_id).ok()
            if out!=(native_id+'\n').encode():raise CapabilityRefused('REMOVAL_ACK')
            self.removals[native_id]=out
            if self.call('retired-absence','container','ls','--all','--no-trunc','--filter','id='+native_id,'--format','{{json .}}').ok().strip():raise CapabilityRefused('REMOVAL_UNCERTAIN')

    def retain(self):
        # Failure never clears quarantine. Outer original carrier must remain retained.
        # This source deliberately has no kill, uncertain socket cleanup or approval.
        while self.quarantined:
            time.sleep(0.05)


def ready(owner,command,marker):
    end=time.monotonic()+owner.cfg['bounds']['control_seconds']
    path=owner.root/(command.name+'.stderr')
    while time.monotonic()<end:
        raw=read_capture(path,4096)
        if len(raw)>4096:raise CapabilityRefused('PEER_DIAGNOSTIC_BOUND')
        if re.fullmatch(marker,raw):return raw
        if command.proc.poll()is not None:raise CapabilityRefused('PEER_SETUP_EXIT')
        time.sleep(0.005)
    raise CapabilityRefused('PEER_READINESS_BOUND')


def bytes_case(owner,peer_source,mode,size,delay):
    corr=owner.cfg['correlation']
    profile=owner.admission['binding']['profiles']['BYTE_CAPABILITY']
    peer_mode='server-first' if mode=='broken-pipe' else 'refused-connect' if mode=='nonzero-child' else mode
    expected=['-e',peer_source,peer_mode,str(size),corr,str(delay)]
    if profile['command']!=expected:raise CapabilityRefused('PEER_ARGV_BINDING')
    native_id=owner.create(profile);peer=owner.attach(native_id)
    marker=rb'ACTPEER '+(b'NO_LISTENER'if peer_mode=='refused-connect'else b'READY')+b' '+corr.encode()+rb' ([1-9][0-9]*)\n'
    ready(owner,peer,marker)
    relay=owner.relay(native_id)
    if mode in ('reset','refused-connect','nonzero-child','broken-pipe'):
        client=socket.create_connection(('127.0.0.1',owner.cfg['port']),timeout=owner.cfg['bounds']['control_seconds'])
        owner.clients.append(client)
        if mode=='broken-pipe':
            import struct
            client.setsockopt(socket.SOL_SOCKET,socket.SO_LINGER,struct.pack('ii',1,0))
            client.sendall(b'fictional broken-pipe control');client.close()
        else:
            with client:
                try:
                    client.sendall(b'fictional transport control');client.shutdown(socket.SHUT_WR)
                    client.settimeout(0.05)
                    end=time.monotonic()+owner.cfg['bounds']['control_seconds']
                    while not relay.quarantined and time.monotonic()<end:
                        try:
                            if not client.recv(997):break
                        except socket.timeout:continue
                except (ConnectionResetError,BrokenPipeError):
                    pass # Only subsequent actual relay/native evidence can count the fault.
        # Actual exit, error and retained registry determine this fault. No fake exception.
        end=time.monotonic()+owner.cfg['bounds']['control_seconds']
        while not relay.quarantined and time.monotonic()<end:time.sleep(0.005)
        if not relay.quarantined:raise CapabilityRefused('FAULT_NOT_OBSERVED')
        snapshot=relay.evidence()
        if mode=='broken-pipe':
            if not isinstance(relay.original_error,(BrokenPipeError,ConnectionResetError)):
                with relay._lock:
                    marked=any(b'ACT_RELAY_WRITE_HOST' in bytes(r['stderr']) for r in relay.records)
                if not marked:raise CapabilityRefused('BROKEN_PIPE_NOT_OBSERVED')
        elif not any(r['returncode']is not None and r['returncode']!=0 for r in snapshot['children']):raise CapabilityRefused('NONZERO_NOT_OBSERVED')
        record(owner.root/'FAULT.json',{'control':mode,'relay':snapshot,'acceptance':False,'retirement':'QUARANTINED; root independent disposition required'})
        raise CapabilityRefused('EXPECTED_FAULT_QUARANTINE')
    sent=bytes((i*37+11)%256 for i in range(size));received=bytearray();errors=[]
    client=socket.create_connection(('127.0.0.1',owner.cfg['port']),timeout=owner.cfg['bounds']['control_seconds'])
    owner.clients.append(client)
    first_write=threading.Event();release_write=threading.Event()
    def send():
        try:
            for at in range(0,len(sent),113):
                client.sendall(sent[at:at+113])
                if at==0 and owner.cfg['control']=='overlap-stop':
                    first_write.set();release_write.wait()
            client.shutdown(socket.SHUT_WR)
        except BaseException as exc:errors.append(exc);owner.quarantine(exc)
    actor=threading.Thread(target=send,name='act-peer-client-writer',daemon=False);owner.actors.append(actor);actor.start()
    try:
        if owner.cfg['control']=='overlap-stop':
            try:
                if not first_write.wait(owner.cfg['bounds']['control_seconds']):raise CapabilityRefused('OVERLAP_SETUP')
                cut=refusal(owner.retire,CapabilityRefused,'LIVE_WITNESS')
                record(owner.root/'OVERLAP.json',{'actual_first_write':True,'refusal':cut,'writer_alive':actor.is_alive(),'independent_acceptance':False})
            finally:release_write.set()
        while True:
            raw=client.recv(997)
            if not raw:break
            received.extend(raw)
            if len(received)>262144:raise CapabilityRefused('CLIENT_CAPTURE_BOUND')
            if delay:time.sleep(delay/1000)
        actor.join(owner.cfg['bounds']['join_seconds'])
        if actor.is_alive()or errors:raise CapabilityRefused('CLIENT_OWNER_UNCERTAIN')
        client.close()
        peer.ok();peer_received=read_capture(owner.root/(peer.name+'.stdout'),262144)
        peer_diag=read_capture(owner.root/(peer.name+'.stderr'),4096)
        m=re.fullmatch(marker+rb'ACTPEER END '+corr.encode()+rb' ([1-9][0-9]*) ([0-9]+) ([0-9]+)\n',peer_diag)
        if m is None or m[1]!=m[2]or tuple(map(int,m.groups()[2:]))!=(len(sent),size):raise CapabilityRefused('PEER_COUNTERS')
        expected_reverse=bytes((i*73+19)%256 for i in range(size))
        if peer_received!=sent or bytes(received)!=expected_reverse:raise CapabilityRefused('INDEPENDENT_PEER_BYTES')
        relay.stop();evidence=relay.evidence()
        if not evidence['terminal']or any(not r['retired']for r in evidence['children']):raise CapabilityRefused('RELAY_RETIREMENT')
        exclusive(owner.root/'client-received.bin',bytes(received))
        record(owner.root/'BYTE-RESULT.json',{'mode':mode,'sent_sha256':sha(sent),'peer_received_sha256':sha(peer_received),
             'received_sha256':sha(bytes(received)),'peer_expected_sha256':sha(expected_reverse),'counts':[len(sent),len(peer_received),len(received)],
             'relay':evidence,'peer_terminal':peer.event,'independent_acceptance':False})
    except BaseException as exc:
        owner.quarantine(exc);raise


def sql_case(owner,driver):
    # Actual driver binding/import is separately qualified; this function never fabricates a result.
    p=owner.admission['binding']['profiles']['SQL_CAPABILITY']
    if p['command']!=['postgres','-c','max_connections=20']:raise CapabilityRefused('SQL_PREPARATION_ARGV')
    native_id=owner.create(p)
    owner.call('server-start','start',native_id).ok()
    owner.verify(owner.inspect(native_id,'server-running'),native_id,p,True)
    # Genuine in-container readiness only; it does not substitute for host connection.
    owner.call('server-ready','exec',native_id,'pg_isready','-U','postgres').ok()
    r=owner.relay(native_id)
    def query(label):
        conn=driver.connect(host='127.0.0.1',port=owner.cfg['port'],dbname='postgres',user='postgres',password='test',sslmode='disable',connect_timeout=owner.cfg['bounds']['control_seconds'])
        owner.db_handles.append(conn)
        with conn:
            with conn.cursor()as cur:
                cur.execute("SELECT 41 + 1, current_database(), inet_server_addr()::text")
                row=cur.fetchone()
        if row!=(42,'postgres','127.0.0.1'):raise CapabilityRefused('GENUINE_SQL_RESULT')
        record(owner.root/(label+'.json'),{'row':list(row),'actual_driver':owner.cfg['driver'],'independent_acceptance':False})
    query('SQL-POSITIVE');r.stop()
    try:
        unexpected=driver.connect(host='127.0.0.1',port=owner.cfg['port'],dbname='postgres',user='postgres',password='test',sslmode='disable',connect_timeout=owner.cfg['bounds']['control_seconds'])
        owner.db_handles.append(unexpected)
    except driver.OperationalError as exc:
        # Require an actual host ECONNREFUSED, not arbitrary auth/driver/server failure.
        text=str(exc)
        if 'Connection refused'not in text and 'connection refused'not in text:raise CapabilityRefused('SQL_NEGATIVE_NOT_REFUSED')from exc
        record(owner.root/'SQL-NEGATIVE.json',{'native_class':type(exc).__name__,'connection_refused':True,'raw_exception_not_exported':True})
    else:
        primary=CapabilityRefused('SQL_NEGATIVE_ACCEPTED')
        try:unexpected.close()
        except BaseException as cleanup:primary.cleanup_error=cleanup
        raise primary
    # Fresh successor listener after genuine prior retirement; same owned server.
    r2=owner.relay(native_id);query('SQL-RESTORED');r2.stop()
    if any(not c.closed for c in owner.db_handles):raise CapabilityRefused('LIVE_DRIVER')
    owner.call('server-stop','exec',native_id,'pg_ctl','-D',owner.cfg['pgdata'],'stop','-m','fast','-w','-t',str(owner.cfg['bounds']['command_seconds'])).ok()


def startup(owner):
    p=owner.admission['binding']['profiles']['STARTUP']
    if p['command']!=['-c','-e',owner.program,owner.cfg['correlation']]:raise CapabilityRefused('STARTUP_ARGV')
    native_id=owner.create(p);command=owner.attach(native_id);command.ok()
    record(owner.root/'STARTUP-RESULT.json',{'terminal':command.event,'scope':'reached fixed BEGIN/use only; deferred branches unproved','independent_acceptance':False})


def refusal(call, exception_type, code):
    try:call()
    except exception_type as exc:
        if str(exc)!=code:raise
        return {'actual_exception_class':type(exc).__name__,'code':code}
    raise CapabilityRefused('CONTROL_ACCEPTED:'+code)


def owner_controls(owner,native_id):
    # Genuine predicates of this owner, not a caller-supplied liveness boolean.
    results={}
    other=('1'if native_id[0]=='0'else '0')+native_id[1:]
    results['wrong-owner']=refusal(lambda:owner.relay(other),CapabilityRefused,'WRONG_OWNER')
    results['wrong-generation']=refusal(lambda:owner.relay(native_id,owner.generation+'-wrong'),CapabilityRefused,'WRONG_GENERATION')
    errors=[]
    def wrong_thread():
        try:results['wrong-thread']=refusal(owner.retire,CapabilityRefused,'WRONG_OWNER_THREAD')
        except BaseException as exc:errors.append(exc)
    actor=threading.Thread(target=wrong_thread,name='act-wrong-owner',daemon=False)
    owner.actors.append(actor);actor.start();actor.join(owner.cfg['bounds']['join_seconds'])
    if actor.is_alive()or errors:raise CapabilityRefused('WRONG_THREAD_CONTROL_SETUP')
    release=threading.Event();entered=threading.Event()
    def participant():entered.set();release.wait()
    live=threading.Thread(target=participant,name='act-live-participant',daemon=False)
    owner.actors.append(live);live.start()
    try:
        if not entered.wait(owner.cfg['bounds']['control_seconds']):raise CapabilityRefused('LIVE_CONTROL_SETUP')
        results['live-witness']=refusal(owner.retire,CapabilityRefused,'LIVE_WITNESS')
        results['overlap-stop']=refusal(owner.retire,CapabilityRefused,'LIVE_WITNESS')
    finally:
        release.set();live.join(owner.cfg['bounds']['join_seconds'])
        if live.is_alive():owner.quarantine(CapabilityRefused('LIVE_CONTROL_JOIN'))
    record(owner.root/'OWNER-CONTROLS.json',{'results':results,'restored_participant_join':not live.is_alive(),'independent_acceptance':False})


def occupied_control(owner,native_id):
    # The occupant is this exact separately registered host socket, never adopted.
    occupant=socket.socket(socket.AF_INET,socket.SOCK_STREAM);owner.clients.append(occupant)
    occupant.bind(('127.0.0.1',owner.cfg['port']));occupant.listen(1)
    probe=BootstrapRelay(owner.cfg,owner.admission,owner.program,native_id,owner.generation)
    owner.relays.append(probe)
    try:
        try:probe.start()
        except OSError as exc:
            import errno
            if exc.errno!=errno.EADDRINUSE:raise
            record(owner.root/'OCCUPIED.json',{'native_errno':exc.errno,'relay':probe.evidence(),'independent_acceptance':False})
        else:raise CapabilityRefused('OCCUPIED_ACCEPTED')
    finally:occupant.close()
    # Successful occupant closure is not recovery of the failed relay owner.
    raise CapabilityRefused('EXPECTED_OCCUPIED_QUARANTINE')


def apparatus_cut(owner,kind):
    if kind=='acquisition-failure':
        absent=owner.root/'absent-acquisition-cwd'
        if absent.exists()or absent.is_symlink():raise CapabilityRefused('CUT_PATH_OCCUPIED')
        try:owner.call('acquisition-cut','image','inspect',IMAGE)
        except FileNotFoundError as exc:
            record(owner.root/'ACQUISITION-CUT.json',{'native_exception_class':type(exc).__name__,
                  'commands':len(owner.commands),'quarantined':owner.quarantined,'retirement':'UNRESOLVED'})
            raise
        raise CapabilityRefused('ACQUISITION_CUT_ACCEPTED')
    if kind=='capture-failure':
        c=owner.call('capture-cut','image','inspect',IMAGE)
        exclusive(owner.root/(c.name+'-terminal.json'),b'owned capture refusal control\n')
        try:c.wait()
        except FileExistsError as exc:
            before=c.returncode
            try:c.wait()
            except FileExistsError as again:
                if again is not exc:raise CapabilityRefused('CAPTURE_PRIMARY_REPLACED')
            else:raise CapabilityRefused('CAPTURE_RETRIED')
            record(owner.root/'CAPTURE-CUT.json',{'native_exception_class':type(exc).__name__,'observed_returncode':before,
                  'event_complete':c.event is not None,'quarantined':owner.quarantined,'retirement':'UNRESOLVED'})
            raise
        raise CapabilityRefused('CAPTURE_CUT_ACCEPTED')
    raise CapabilityRefused('CUT_UNKNOWN')


def run(cfg,admission,read_file):
    closed(cfg,('purpose','control','image','docker','client_config_root','docker_host','native_env',
                'task_root','captures','source_pins','generation','run_id','container','correlation','port',
                'bounds','peer','driver','pgdata','transfer_bytes','delay_ms','restoration'))
    for key in ('run_id','generation','container'):
        if type(cfg[key])is not str or re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]{0,127}',cfg[key])is None:raise CapabilityRefused('RESOURCE_SCHEMA')
    for key in ('docker','client_config_root','task_root','captures','pgdata'):
        if type(cfg[key])is not str or not Path(cfg[key]).is_absolute()or '..'in Path(cfg[key]).parts:raise CapabilityRefused('RESOURCE_PATH')
    if cfg['docker_host']!='unix:///var/run/docker.sock' or cfg['image']!=IMAGE:
        raise CapabilityRefused('FIXED_DOCKER_ENDPOINT')
    if type(cfg['port'])is not int or not 1024<=cfg['port']<=65535:raise CapabilityRefused('PORT_UNBOUND')
    if type(cfg['native_env'])is not dict or set(cfg['native_env'])not in ({'PATH','LC_ALL'},{'PATH','LC_ALL','TMPDIR'}) or cfg['native_env'].get('LC_ALL')!='C':
        raise CapabilityRefused('HOST_ENV')
    if re.fullmatch('[a-f0-9]{32}',cfg['correlation'])is None:raise CapabilityRefused('CORRELATION')
    if type(cfg['transfer_bytes'])is not int or not 0<=cfg['transfer_bytes']<=262144 or type(cfg['delay_ms'])is not int or not 0<=cfg['delay_ms']<=1000:
        raise CapabilityRefused('TRANSFER_BOUND')
    if cfg['purpose']=='BYTE_CAPABILITY'and cfg['control']not in CONTROLS:raise CapabilityRefused('CONTROL_UNKNOWN')
    if cfg['purpose']=='STARTUP'and cfg['control']!='compile-startup':raise CapabilityRefused('CONTROL_PURPOSE')
    if cfg['purpose']=='SQL_CAPABILITY'and cfg['control']!='genuine-positive-refused-restored':raise CapabilityRefused('CONTROL_PURPOSE')
    if cfg['control']=='overlap-stop'and cfg['transfer_bytes']==0:raise CapabilityRefused('OVERLAP_SIZE')
    if cfg['control']=='restored-positive':
        restored=loads(read_pin(cfg['restoration'],read_file))
        closed(restored,('status','previous_generation','new_generation','previous_fault','independent_door'))
        if restored['status']!='ROOT_VERIFIED_BOUNDED_RETIREMENT'or restored['new_generation']!=cfg['generation']or restored['previous_generation']==cfg['generation']:raise CapabilityRefused('RESTORATION_UNQUALIFIED')
        read_pin(restored['previous_fault'],read_file);read_pin(restored['independent_door'],read_file)
    elif cfg['restoration']is not None:raise CapabilityRefused('RESTORATION_WRONG_PURPOSE')
    o=Owner(cfg,admission,read_file)
    try:
        if cfg['purpose']=='STARTUP':startup(o)
        elif cfg['purpose']=='SQL_CAPABILITY':
            # Actual cached psycopg package location and its full startup/native closure
            # are required external pins. Import failure is apparatus failure, never red.
            read_pin(cfg['driver'],read_file)
            import psycopg
            if str(Path(psycopg.__file__).absolute())!=cfg['driver']['path']or read_file(psycopg.__file__)!=read_pin(cfg['driver'],read_file):raise CapabilityRefused('DRIVER_LOCATION')
            sql_case(o,psycopg)
        elif cfg['purpose']=='BYTE_CAPABILITY':
            peer=read_pin(cfg['peer'],read_file).decode('ascii')
            control=cfg['control']
            if control in ('acquisition-failure','capture-failure'):apparatus_cut(o,control)
            else:
                mode=control if control in ('client-first','server-first','simultaneous','delayed-reverse','empty','reset','refused-connect','broken-pipe','nonzero-child')else 'simultaneous'
                size=cfg['transfer_bytes']
                if control=='empty'and size!=0:raise CapabilityRefused('EMPTY_CONTROL_SIZE')
                if control in ('all-octets','over-queue-slow')and(size<256 or control=='over-queue-slow'and(size<=65536 or cfg['delay_ms']<1)):raise CapabilityRefused('PATTERN_CONTROL_SIZE')
                bytes_case(o,peer,mode,size,cfg['delay_ms'])
                native_id=o.containers[0]
                if control in ('wrong-owner','wrong-generation','wrong-thread','live-witness','overlap-stop'):owner_controls(o,native_id)
                elif control=='occupied':occupied_control(o,native_id)
        else:raise CapabilityRefused('PURPOSE_UNKNOWN')
        o.retire()
        record(o.root/'STAGE-RESULT.json',{'purpose':cfg['purpose'],'control':cfg['control'],
               'command_events':[c.event for c in o.commands],'removed_ids':list(o.removals),
               'relays':[r.evidence()for r in o.relays],'status':'OBSERVED_ONLY','independent_acceptance':False})
        return 0
    except BaseException as exc:
        o.quarantine(exc)
        try:
            record(o.root/'STAGE-FAILURE.json',{'exception_class':type(exc).__name__,
                   'code':str(exc)if isinstance(exc,(CapabilityRefused,RelayRefused,AdmissionRefused))else 'ORIGINAL_NATIVE_ERROR',
                   'commands':[{'name':c.name,'returncode':c.returncode,'complete':c.event is not None}for c in o.commands],
                   'retirement':'QUARANTINED','acceptance':False})
        except BaseException as capture:
            exc.capture_error=capture
        # Preserve original outer/Popen/Thread/socket objects; no native replay or kill.
        o.retain()
        raise


def main():
    import sys
    from act0_runner import read_file
    if len(sys.argv)!=4:raise CapabilityRefused('INVOCATION_ARGUMENTS')
    raw=read_pin({'path':sys.argv[1],'bytes':int(sys.argv[2]),'sha256':sys.argv[3]},read_file)
    invocation=loads(raw);closed(invocation,('config','bootstrap'))
    admission=loads(read_pin(invocation['bootstrap'],read_file))
    return run(invocation['config'],admission,read_file)

if __name__=='__main__':raise SystemExit(main())
