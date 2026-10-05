"""One exact PR306 stage per retained original carrier. UNRUN source.
No application helper.start, migrations, fallback, hard kill or automatic retry.
"""
import hashlib
import errno
import json
import os
from pathlib import Path
import re
import socket
import stat
import subprocess
import threading
import time

from act0_admission import AdmissionRefused, bootstrap, closed, read_pin, loads, CONTROLS, IMAGE, config_fields, producer, native_fault, peer_mode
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


def creation_state(state, containers):
    """Actual guard shared by normal/fault custody; unit vectors earn no native fact."""
    if(type(state)is not dict or set(state)!={'attempted','native_entered','acknowledged','native_id'}or
       any(type(state[k])is not bool for k in ('attempted','native_entered','acknowledged'))or
       type(containers)is not list):raise CapabilityRefused('CREATION_STATE_INVALID')
    if not state['attempted']:
        if state['native_entered']or state['acknowledged']or state['native_id']is not None or containers:
            raise CapabilityRefused('CREATION_STATE_INVALID')
        return 'NO_CREATE_ATTEMPT'
    if not state['native_entered']:
        if state['acknowledged']or state['native_id']is not None or containers:
            raise CapabilityRefused('CREATION_STATE_INVALID')
        return 'PRE_NATIVE_FAILURE'
    native_id=state['native_id']
    if(not state['acknowledged']or type(native_id)is not str or
       re.fullmatch('[0-9a-f]{64}',native_id)is None or containers!=[native_id]):
        raise CapabilityRefused('CREATION_ACK_UNCERTAIN')
    return 'ACKNOWLEDGED_ID'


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
        self.handles=[];self.acquisition_entered=False;self.fault_observed=False;self.constructor_reaped=None;self.constructor_handle=None
        owner.commands.append(self) # before intent/file/process acquisition
        self.is_creation=name.split('-',1)[1]=='create'
        if self.is_creation:
            if not owner.creation['attempted']or owner.creation_command is not None:raise CapabilityRefused('CREATION_ATTEMPT_UNBOUND')
            owner.creation_command=self # retained before intent, streams or Popen
        try:
            intent = {'argv':argv,'env':owner.cfg['native_env'],'cwd':command_cwd,
                      'stdin_sha256':None if stdin is None else sha(stdin),'source':owner.cfg['source_pins']}
            record(owner.root/(name+'-intent.json'),intent)
            assert loads((owner.root/(name+'-intent.json')).read_bytes())==intent
            for suffix in ('stdout','stderr'):
                f=os.fdopen(os.open(owner.root/(name+'.'+suffix),os.O_RDWR|os.O_CREAT|os.O_EXCL|getattr(os,'O_NOFOLLOW',0),0o600),'w+b')
                self.handles.append(f)
            self.acquisition_entered=True
            if self.is_creation:owner.creation['native_entered']=True # before Popen may create any effect
            self.proc=subprocess.Popen(argv,stdin=subprocess.DEVNULL if stdin is None else subprocess.PIPE,
                      stdout=self.handles[0],stderr=self.handles[1],env=owner.cfg['native_env'],
                      cwd=command_cwd,close_fds=True)
            if stdin is not None:
                # Used only for a separately reviewed bounded command input, never source on relay stdin.
                self.proc.stdin.write(stdin);self.proc.stdin.close()
        except BaseException as exc:
            # Only the admitted exact CPython child-chdir ENOENT branch earns this distinction.
            proof=owner.constructor_proof
            if(self.proc is None and self.acquisition_entered and proof is not None and
               type(exc)is FileNotFoundError and exc.errno==errno.ENOENT and exc.filename==command_cwd and
               owner.cfg['control']=='acquisition-failure'):
                tb=exc.__traceback__;branch_handle=None;constructor_handles=[]
                while tb is not None:
                    if(tb.tb_frame.f_code is subprocess.Popen.__init__.__code__ and
                       tb.tb_frame.f_code.co_filename==proof['source']['path']):
                        constructor_handles.append(tb.tb_frame.f_locals.get('self'))
                    if(tb.tb_frame.f_code is subprocess.Popen._execute_child.__code__ and
                       tb.tb_frame.f_code.co_filename==proof['source']['path']and tb.tb_lineno==1989 and
                       tb.tb_frame.f_locals.get('cwd')==command_cwd):
                        branch_handle=tb.tb_frame.f_locals.get('self')
                    tb=tb.tb_next
                if type(branch_handle)is subprocess.Popen and any(h is branch_handle for h in constructor_handles):
                    self.constructor_handle=branch_handle # actual original, recovered from its own exception frames
                    self.constructor_reaped={'proof':proof,'errno':exc.errno,'filename':exc.filename,
                        'branch':'_execute_child:1989 after waitpid:1952','original_Popen_retained':True,
                        'pid':getattr(branch_handle,'pid',None),'constructor_returncode':getattr(branch_handle,'returncode',None),
                        'native_returncode_not_observed':True}
                    # Do not poll this already-reaped constructor and manufacture a native returncode.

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

    def fault_close(self):
        if self.fault_observed:raise CapabilityRefused('FAULT_COMMAND_OBSERVATION_REPEATED')
        self.fault_observed=True
        if self.proc is None:
            # A failed Popen acquisition is not evidence that no child exists.
            if self.acquisition_entered and self.constructor_reaped is None:raise CapabilityRefused('FAULT_ACQUISITION_UNCERTAIN')
        else:
            self.returncode=self.proc.poll()
            if self.returncode is None:raise CapabilityRefused('FAULT_COMMAND_LIVE')
        for h in self.handles:
            if not h.closed:h.flush();os.fsync(h.fileno());h.close()
        streams={}
        for k in ('stdout','stderr'):
            path=self.owner.root/(self.name+'.'+k)
            if not path.is_file():continue
            limit=1048576 if k=='stdout'else 4096
            try:streams[k]=file_pin(path,limit)
            except CapabilityRefused as exc:
                if str(exc)!='CAPTURE_BOUND':raise
                with path.open('rb')as stream:prefix=stream.read(limit+1)
                streams[k]={'status':'BOUND_EXCEEDED','prefix_bytes':len(prefix),'prefix_sha256':sha(prefix),
                            'actual_file_bytes':path.lstat().st_size,'complete':False}
                # Whole original file is preserved; overflow never becomes a complete stream/event.
        fact={'name':self.name,'returncode':self.returncode,'original_error_class':None if self.error is None else type(self.error).__name__,
              'original_terminal_complete':self.event is not None,'constructor_reaped':self.constructor_reaped,
              'streams':streams,'semantic_success':False}
        record(self.owner.root/(self.name+'-fault-closure.json'),fact)
        return fact

    def ok(self):
        event=self.wait()
        if event['returncode']!=0:
            exc=CapabilityRefused('NATIVE_NONZERO:'+self.name);self.owner.quarantine(exc);raise exc
        return read_capture(self.owner.root/(self.name+'.stdout'),1048576)


class Owner:
    def __init__(self,cfg,admission,read_file):
        self.cfg=cfg;self.admission=admission;self.root=Path(cfg['captures'])
        self.commands=[];self.containers=[];self.relays=[];self.actors=[]
        self.creation=dict(attempted=False,native_entered=False,acknowledged=False,native_id=None)
        self.creation_command=None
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
        self.clients=[];self.db_handles=[];self.fault_retirement_attempted=False
        self.fault_authorization=None;self.constructor_proof=None
        if cfg.get('fault_retirement')is not None:
            auth=loads(read_pin(cfg.get('fault_retirement'),read_file))
            closed(auth,('status','purpose','control','generation','run_id','container','source_pins','independent_door','constructor_proof'))
            if(auth['status']!='ROOT_AUTHORIZED_BOUNDED_FAULT_RETIREMENT'or auth['purpose']!=cfg['purpose']or
               any(auth[k]!=cfg[k]for k in ('control','generation','run_id','container','source_pins'))):
                raise CapabilityRefused('FAULT_RETIREMENT_BINDING')
            read_pin(auth['independent_door'],read_file)
            self.fault_authorization=auth
            if cfg['control']=='acquisition-failure':
                proof=loads(read_pin(auth['constructor_proof'],read_file))
                closed(proof,('status','source','runtime','independent_door','branch'))
                if(proof['status']!='ROOT_ACCEPTED_CWD_ENOENT_SOURCE_PROOF'or
                   proof['source']['bytes']!=90781 or proof['source']['sha256']!='26b3db4e83c14b624f11907ee81f1fc76d54c3bb56617d6888af60c066d21dcd'or
                   proof['branch']!=['non-null-cwd:1864','waitpid:1952','noexec:chdir:1977','filename=cwd:1980','raise:1989']):
                    raise CapabilityRefused('CONSTRUCTOR_SOURCE_UNQUALIFIED')
                if str(Path(subprocess.__file__).absolute())!=proof['source']['path']:raise CapabilityRefused('CONSTRUCTOR_SOURCE_LOCATION')
                import sys
                if str(Path(sys.executable).absolute())!=proof['runtime']['path']:raise CapabilityRefused('CONSTRUCTOR_RUNTIME_LOCATION')
                read_pin(proof['source'],read_file);read_pin(proof['runtime'],read_file);read_pin(proof['independent_door'],read_file)
                self.constructor_proof=proof
            elif auth['constructor_proof']is not None:raise CapabilityRefused('CONSTRUCTOR_PROOF_WRONG_CONTROL')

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

    def verify(self,row,native_id,profile,running,*,expected_image=IMAGE,expected_run_id=None):
        h,c,n=row['HostConfig'],row['Config'],row['NetworkSettings']
        if (row['Id']!=native_id or row['Image']!=expected_image or row['State']['Running'] is not running or
            c['Labels'].get('libration.act0.run')!=(self.cfg['run_id']if expected_run_id is None else expected_run_id) or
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

    def ensure_creation_identity(self):
        state=creation_state(self.creation,self.containers)
        command=self.creation_command
        if state=='ACKNOWLEDGED_ID':
            if(command is None or not any(c is command for c in self.commands)or
               not command.is_creation or not command.acquisition_entered or command.proc is None or
               command.event is None or command.event['returncode']!=0):
                raise CapabilityRefused('CREATION_ACK_UNCERTAIN')
        elif command is not None and(command.acquisition_entered or command.proc is not None):
            raise CapabilityRefused('CREATION_STATE_INVALID')
        return state

    def create(self,profile):
        if self.quarantined:raise CapabilityRefused('QUARANTINED_NO_CREATION')
        self.profile=profile
        name=self.cfg['container']
        if self.call('absence','container','ls','--all','--no-trunc','--filter','name=^/'+name+'$','--format','{{json .}}').ok().strip():raise CapabilityRefused('RESOURCE_OCCUPIED')
        if self.creation['attempted']:raise CapabilityRefused('CREATION_ALREADY_ATTEMPTED')
        image=loads(self.call('image','image','inspect',IMAGE).ok())[0]
        if image['Id']!=IMAGE or image['Os']!='linux'or image['Architecture']!='arm64'or image['Config']['Volumes']!={'/var/lib/postgresql':{}}:raise CapabilityRefused('IMAGE_CHANGED')
        args=['create','--pull=never','--platform','linux/arm64','--name',name,
              '--label','libration.act0.run='+self.cfg['run_id'],'--label','libration.act0.generation='+self.generation,
              '--network','none']
        if profile['kind']=='EXPLICIT_PERL':
            args+=['--user',profile['user'],'--entrypoint',profile['entrypoint'],
                   '--cap-drop','ALL','--security-opt','no-new-privileges']
            if profile['readonly']:args.append('--read-only')
        for path in profile['tmpfs']:args+=['--tmpfs',path]
        # SQL deliberately preserves E's image-default creation operands; strict inspection
        # checks the complete effective profile/Env, never an inferred numeric UID.
        env=self.admission['binding']['container_env']if profile['kind']=='EXPLICIT_PERL'else ['POSTGRES_PASSWORD=test']
        for value in env:args+=['--env',value]
        args+=[IMAGE,*profile['command']]
        self.creation=dict(attempted=True,native_entered=False,acknowledged=False,native_id=None)
        raw=self.call('create',*args).ok()
        if re.fullmatch(rb'[0-9a-f]{64}\n',raw)is None:raise CapabilityRefused('CREATION_UNCERTAIN')
        native_id=raw[:-1].decode();self.containers.append(native_id)
        self.creation.update(acknowledged=True,native_id=native_id) # only after exact full CID retention
        row=self.inspect(native_id,'created-inspect');self.verify(row,native_id,profile,False)
        if self.cfg['control']in ('wrong-image','wrong-label'):
            wrong='sha256:'+('0'if IMAGE[7]!='0'else '1')+IMAGE[8:]
            args={'expected_image':wrong}if self.cfg['control']=='wrong-image'else {'expected_run_id':self.cfg['run_id']+'-wrong'}
            adverse=refusal(lambda:self.verify(row,native_id,profile,False,**args),CapabilityRefused,'OWNERSHIP_MISMATCH')
            self.verify(row,native_id,profile,False)
            record(self.root/'IDENTITY-CONTROL.json',{'control':self.cfg['control'],'actual_inspection_sha256':sha(json.dumps(row,sort_keys=True).encode()),
                   'adverse_expected_identity':args,'refusal':adverse,'same_actual_inspection_restored':True,'acceptance':False})
        if self.cfg['control']=='occupied-container':
            before=len(self.commands)
            adverse=refusal(lambda:self.create(profile),CapabilityRefused,'RESOURCE_OCCUPIED')
            if len(self.commands)!=before+1 or self.commands[-1].name.split('-',1)[1]!='absence':raise CapabilityRefused('CONTAINER_COLLISION_AFTER_EFFECT')
            raw=read_capture(self.root/(self.commands[-1].name+'.stdout'),1048576)
            rows=[loads(line)for line in raw.splitlines()if line.strip()]
            if len(rows)!=1 or rows[0].get('ID')!=native_id or self.containers!=[native_id]:raise CapabilityRefused('CONTAINER_COLLISION_NOT_OWNED')
            self.verify(row,native_id,profile,False)
            record(self.root/'CONTAINER-COLLISION.json',{'actual_owned_id':native_id,'refusal':adverse,
                'only_absence_command_entered':True,'same_created_row_restored':True,'acceptance':False})
        return native_id

    def attach(self,native_id):return self.call('attached','start','-a',native_id)

    def relay(self,native_id,generation=None):
        if self.quarantined:raise CapabilityRefused('QUARANTINED_NO_RELAY')
        if native_id not in self.containers:raise CapabilityRefused('WRONG_OWNER')
        if generation is not None and generation!=self.generation:raise CapabilityRefused('WRONG_GENERATION')
        if threading.current_thread()is not self.thread:raise CapabilityRefused('WRONG_OWNER_THREAD')
        row=self.inspect(native_id,'running-inspect');self.verify(row,native_id,self.profile,True)
        r=BootstrapRelay(self.cfg,self.admission,self.program,native_id,self.generation)
        self.relays.append(r);r.start();return r

    def retire(self):
        if self.quarantined:raise CapabilityRefused('QUARANTINED_NO_RETIREMENT')
        if threading.current_thread()is not self.thread:raise CapabilityRefused('WRONG_OWNER_THREAD')
        self.ensure_creation_identity()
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

    def retire_fault(self):
        if not self.quarantined or self.original_error is None or self.fault_authorization is None:
            raise CapabilityRefused('FAULT_RETIREMENT_UNAUTHORIZED')
        if threading.current_thread()is not self.thread:raise CapabilityRefused('WRONG_OWNER_THREAD')
        if self.fault_retirement_attempted:raise CapabilityRefused('FAULT_RETIREMENT_ALREADY_ATTEMPTED')
        self.fault_retirement_attempted=True # any refused/partial attempt is never automatically retried
        primary=self.original_error
        # Unknown native creation blocks before any closure, capture-close or cleanup effect.
        creation_status=self.ensure_creation_identity()
        before={'commands':[{'name':c.name,'acquired':c.proc is not None,'returncode':c.returncode,
                 'original_error_class':None if c.error is None else type(c.error).__name__}for c in self.commands],
                'relays':[r.evidence()for r in self.relays],'primary_class':type(primary).__name__,
                'primary_code':str(primary)if isinstance(primary,(CapabilityRefused,RelayRefused,AdmissionRefused))else 'ORIGINAL_NATIVE_ERROR',
                'primary_errno':getattr(primary,'errno',None),
                'generation':self.generation,'containers':list(self.containers),'quarantined':True,
                'creation_status':creation_status,'creation':dict(self.creation)}
        record(self.root/'FAULT-RETIREMENT-INTENT.json',before)
        # The original Popen objects are observed, not substituted or waited again.
        end=time.monotonic()+self.cfg['bounds']['control_seconds']
        while any(c.proc is not None and c.proc.poll()is None for c in self.commands)and time.monotonic()<end:
            time.sleep(0.005)
        for actor in self.actors:actor.join(self.cfg['bounds']['join_seconds'])
        if any(t is not self.thread and t.is_alive()and not any(r.is_exact_thread(t)for r in self.relays)for t in threading.enumerate()):
            raise CapabilityRefused('FAULT_PARTICIPANT_LIVE')
        if any(not c.closed for c in self.db_handles):raise CapabilityRefused('FAULT_DRIVER_LIVE')
        diagnostics=[]
        for ri,relay in enumerate(self.relays):
            with relay._lock:
                for ci,child in enumerate(relay.records):
                    path=self.root/('fault-relay-'+str(ri)+'-'+str(ci)+'.stderr')
                    exclusive(path,bytes(child['stderr']))
                    diagnostics.append(dict(file_pin(path,4096),complete=False,
                        scope='original accumulated diagnostic prefix; unread pipe bytes unproved'))
        relay_facts=[r.fault_close(True)for r in self.relays]
        command_facts=[c.fault_close()for c in list(self.commands)]
        # Only after original threads/children are proved finished may owned host sockets close.
        for client in self.clients:
            if client.fileno()!=-1:client.close()
        for native_id in self.containers:
            self.verify(self.inspect(native_id,'fault-retirement-inspect'),native_id,self.profile,False)
            if native_id in self.removals:raise CapabilityRefused('REMOVAL_ALREADY_ATTEMPTED')
            self.removals[native_id]=None
            out=self.call('fault-remove','container','rm',native_id).ok()
            if out!=(native_id+'\n').encode():raise CapabilityRefused('REMOVAL_ACK')
            self.removals[native_id]=out
            if self.call('fault-retired-absence','container','ls','--all','--no-trunc','--filter','id='+native_id,'--format','{{json .}}').ok().strip():
                raise CapabilityRefused('REMOVAL_UNCERTAIN')
        if self.original_error is not primary or not self.quarantined:raise CapabilityRefused('FAULT_PRIMARY_REPLACED')
        result={'status':'OBSERVED_BOUNDED_FAULT_RETIREMENT_NOT_ACCEPTED','generation':self.generation,
                'primary_class':type(primary).__name__,'primary_code':before['primary_code'],
                'primary_errno':before['primary_errno'],'quarantine_preserved':True,'relays':relay_facts,'diagnostics':diagnostics,
                'commands':command_facts,'removed_ids':list(self.removals),'acceptance':False,
                'creation_status':creation_status,'creation':dict(self.creation)}
        record(self.root/'FAULT-RETIREMENT.json',result)
        return result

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
    profile=owner.admission['binding']['profile']
    peer_mode=('server-first'if mode=='broken-pipe'else 'refused-connect'if mode in ('nonzero-child','interrupted-recovery')
               else 'diagnostic-overflow'if mode=='diagnostic-failure'else mode)
    expected=['-e',peer_source,peer_mode,str(size),corr,str(delay)]
    if profile['command']!=expected:raise CapabilityRefused('PEER_ARGV_BINDING')
    native_id=owner.create(profile);peer=owner.attach(native_id)
    if mode=='diagnostic-failure':
        try:peer.ok()
        except CapabilityRefused as exc:
            raw=read_capture(owner.root/(peer.name+'.stderr'),4097)
            if str(exc)!='CAPTURE_BOUND'or raw!=b'X'*4097 or peer.returncode!=0:raise
            record(owner.root/'DIAGNOSTIC-CUT.json',{'actual_bytes':len(raw),'native_returncode':peer.returncode,
                'exact_peer_overflow':True,'original_class':type(exc).__name__,'acceptance':False})
            raise
        raise CapabilityRefused('DIAGNOSTIC_BOUND_CONTROL_ACCEPTED')
    marker=rb'ACTPEER '+(b'NO_LISTENER'if peer_mode=='refused-connect'else b'READY')+b' '+corr.encode()+rb' ([1-9][0-9]*)\n'
    ready(owner,peer,marker)
    relay=owner.relay(native_id)
    if mode in ('reset','refused-connect','nonzero-child','broken-pipe','interrupted-recovery'):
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
        owner.quarantine(relay.original_error) # retain the genuine first native/relay error
        if mode=='interrupted-recovery':
            originals=tuple(c.proc for c in owner.commands)
            live=[c for c in owner.commands if c.proc is not None and c.proc.poll()is None]
            if not live:raise CapabilityRefused('INTERRUPTED_RECOVERY_NOT_OBSERVED')
            controls={
              'normal_removal':refusal(owner.retire,CapabilityRefused,'QUARANTINED_NO_RETIREMENT'),
              'successor_creation':refusal(lambda:owner.create(profile),CapabilityRefused,'QUARANTINED_NO_CREATION'),
              'successor_relay':refusal(lambda:owner.relay(native_id),CapabilityRefused,'QUARANTINED_NO_RELAY')}
            if tuple(c.proc for c in owner.commands)!=originals:raise CapabilityRefused('RECOVERY_HANDLE_REPLACED')
            record(owner.root/'INTERRUPTED-RECOVERY.json',{'actual_live_command_names':[c.name for c in live],
                'refusals':controls,'same_original_Popen_objects':True,'quarantined':True,'acceptance':False})
        if mode=='broken-pipe':
            if not isinstance(relay.original_error,(BrokenPipeError,ConnectionResetError)):
                with relay._lock:
                    marked=any(b'ACT_RELAY_WRITE_HOST' in bytes(r['stderr']) for r in relay.records)
                if not marked:raise CapabilityRefused('BROKEN_PIPE_NOT_OBSERVED')
        elif not any(r['returncode']is not None and r['returncode']!=0 for r in snapshot['children']):raise CapabilityRefused('NONZERO_NOT_OBSERVED')
        complete=relay.closed_fault_diagnostics()
        children=relay.records
        if len(children)!=1 or len(complete)!=1 or complete[0]['complete']is not True:raise CapabilityRefused('FAULT_CHILD_COUNT')
        child=children[0];diagnostic=complete[0]['diagnostic']
        peer_diagnostic=read_capture(owner.root/(peer.name+'.stderr'),4096)
        # Both correlations are real and intentionally distinct: peer command vs relay uuid.
        native_fault(mode,diagnostic,child['corr'],peer_diagnostic,corr)
        exclusive(owner.root/'fault-child-diagnostic.bin',diagnostic)
        record(owner.root/'NATIVE-FAULT-BRANCH.json',{'control':mode,'correlation':child['corr'],'child_argv':child['argv'],'complete':True,
            'child_diagnostic':dict(file_pin(owner.root/'fault-child-diagnostic.bin',4096),path=str(owner.root/'fault-child-diagnostic.bin')),
            'peer_diagnostic':dict(file_pin(owner.root/(peer.name+'.stderr'),4096),path=str(owner.root/(peer.name+'.stderr'))),
            'child_returncode':child['returncode'],'child_source':owner.admission['binding']['child'],'peer_source':owner.cfg['peer']})
        record(owner.root/'FAULT.json',{'control':mode,'relay':snapshot,'acceptance':False,'retirement':'QUARANTINED; root independent disposition required'})
        raise CapabilityRefused('EXPECTED_FAULT_QUARANTINE')
    sent=bytes((i*37+11)%256 for i in range(size));received=bytearray();errors=[]
    client=socket.create_connection(('127.0.0.1',owner.cfg['port']),timeout=owner.cfg['bounds']['control_seconds'])
    owner.clients.append(client)
    first_write=threading.Event();release_write=threading.Event()
    def send():
        try:
            chunk=65536 if owner.cfg['control']=='over-queue-slow'else 113
            for at in range(0,len(sent),chunk):
                client.sendall(sent[at:at+chunk])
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
        events_pattern=rb'(?:ACTPEER EVENT '+corr.encode()+rb' [1-9][0-9]* (?:FIRST_READ|FIRST_WRITE|READ_EOF|WRITE_EOF|DELAY_ENTER|DELAY_EXIT)\n)*'
        m=re.fullmatch(marker+events_pattern+rb'ACTPEER END '+corr.encode()+rb' ([1-9][0-9]*) ([0-9]+) ([0-9]+)\n',peer_diag)
        if m is None or m[1]!=m[2]or tuple(map(int,m.groups()[2:]))!=(len(sent),size):raise CapabilityRefused('PEER_COUNTERS')
        expected_reverse=bytes((i*73+19)%256 for i in range(size))
        if peer_received!=sent or bytes(received)!=expected_reverse:raise CapabilityRefused('INDEPENDENT_PEER_BYTES')
        relay.stop();evidence=relay.evidence()
        if not evidence['terminal']or any(not r['retired']for r in evidence['children']):raise CapabilityRefused('RELAY_RETIREMENT')
        if owner.cfg['control']=='over-queue-slow':
            observations=[r['observations']for r in evidence['children']]
            if(sum(v['short_writes']for v in observations)<1 or
               sum(v['input_read_pauses']+v['output_read_pauses']for v in observations)<1):
                raise CapabilityRefused('PRESSURE_BRANCH_NOT_OBSERVED')
        exclusive(owner.root/'client-received.bin',bytes(received))
        record(owner.root/'BYTE-RESULT.json',{'mode':mode,'sent_sha256':sha(sent),'peer_received_sha256':sha(peer_received),
             'received_sha256':sha(bytes(received)),'peer_expected_sha256':sha(expected_reverse),'counts':[len(sent),len(peer_received),len(received)],
             'peer_events':[x.decode()for x in re.findall(rb'ACTPEER EVENT '+corr.encode()+rb' [1-9][0-9]* ([A-Z_]+)\n',peer_diag)],
             'relay':evidence,'peer_terminal':peer.event,'independent_acceptance':False})
    except BaseException as exc:
        owner.quarantine(exc);raise


def sql_case(owner,driver):
    # Actual driver binding/import is separately qualified; this function never fabricates a result.
    p=owner.admission['binding']['profile']
    if p['command']!=['-c','max_connections=150']:raise CapabilityRefused('SQL_PREPARATION_ARGV')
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
    owner.call('server-stop','exec','--user',owner.admission['binding']['sql_service_role']['user'],native_id,'pg_ctl','-D',owner.cfg['pgdata'],'stop','-m','fast','-w','-t',str(owner.cfg['bounds']['command_seconds'])).ok()


def startup(owner):
    p=owner.admission['binding']['profile']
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
            record(owner.root/'OCCUPIED.json',{'native_exception_class':type(exc).__name__,'native_errno':exc.errno,'relay':probe.evidence(),'independent_acceptance':False})
        else:raise CapabilityRefused('OCCUPIED_ACCEPTED')
    finally:occupant.close()
    # Successful occupant closure is not recovery of the failed relay owner.
    raise CapabilityRefused('EXPECTED_OCCUPIED_QUARANTINE')


def apparatus_cut(owner,kind):
    if kind=='stream-acquisition-failure':
        # Real exclusive-stream refusal before Popen; a distinct control, not the old unknown acquisition.
        name=str(len(owner.commands)+1).zfill(4)+'-stream-acquisition-cut'
        exclusive(owner.root/(name+'.stdout'),b'')
        try:owner.call('stream-acquisition-cut','image','inspect',IMAGE)
        except FileExistsError as exc:
            c=owner.commands[-1]
            if c.proc is not None or c.acquisition_entered:raise CapabilityRefused('STREAM_CUT_AFTER_ACQUISITION')
            record(owner.root/'STREAM-ACQUISITION-CUT.json',{'native_exception_class':type(exc).__name__,
                  'command_name':c.name,'Popen_entered':False,'registered':True,'acceptance':False})
            raise
        raise CapabilityRefused('STREAM_CUT_ACCEPTED')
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
                  'event_complete':c.event is not None,'same_exception_retained':True,'wait_not_replayed':True,'quarantined':owner.quarantined,'retirement':'UNRESOLVED'})
            raise
        raise CapabilityRefused('CAPTURE_CUT_ACCEPTED')
    raise CapabilityRefused('CUT_UNKNOWN')



def stage_observation(owner, execution, primary=None):
    closed(execution,('invocation','input','input_sha256','config_sha256','launcher_sha256','source_pins'))
    rows={}
    # Exact owned closed files only; no supplier/directory discovery or growing-stream read.
    for path in owner.root.iterdir():
        st=path.lstat()
        if not stat.S_ISREG(st.st_mode)or st.st_uid!=os.getuid()or stat.S_IMODE(st.st_mode)!=0o600:
            raise CapabilityRefused('OBSERVATION_CUSTODY')
        if path.suffix not in('.json','.bin','.stdout','.stderr'):continue
        if path.name=='OBSERVATION.json':raise CapabilityRefused('OBSERVATION_REPEATED')
        ref=dict(file_pin(path,1048576),path=str(path))
        command=next((c for c in owner.commands if path.name==c.name+'-terminal.json'),None)
        kind=('COLLISION'if command is not None and command.event is None else 'STRUCTURED'if path.suffix=='.json'else 'STREAM')
        rows[path.name]={'kind':kind,'ref':ref}
    fault=None
    if primary is not None:
        retirement=rows.get('FAULT-RETIREMENT.json',{}).get('ref')
        if retirement is None:raise CapabilityRefused('OBSERVATION_RETIREMENT_UNKNOWN')
        raised=primary;primary=owner.original_error
        if primary is None:raise CapabilityRefused('OBSERVATION_PRIMARY_MISSING')
        fault={'class':type(primary).__name__,'code':str(primary)if isinstance(primary,(CapabilityRefused,RelayRefused,AdmissionRefused))else 'ORIGINAL_NATIVE_ERROR',
               'errno':getattr(primary,'errno',None),'quarantined':owner.quarantined,'retirement':retirement,
               'raised_error':{'class':type(raised).__name__,'code':str(raised)if isinstance(raised,(CapabilityRefused,RelayRefused,AdmissionRefused))else 'ORIGINAL_NATIVE_ERROR','errno':getattr(raised,'errno',None)}}
    commands=[]
    for c in owner.commands:
        stored=rows.get(c.name+'-terminal.json')
        if c.event is not None:
            if stored is None or stored['kind']!='STRUCTURED'or loads(read_capture(owner.root/(c.name+'-terminal.json'),1048576))!=c.event:raise CapabilityRefused('OBSERVATION_EVENT_PROVENANCE')
            completion={'state':'COMPLETE','event':c.event,'terminal':stored['ref'],'collision':None,'closure':None}
        else:
            closure=rows.get(c.name+'-fault-closure.json')
            if closure is None:raise CapabilityRefused('OBSERVATION_COMMAND_CLOSURE_UNKNOWN')
            completion={'state':'INCOMPLETE','event':None,'terminal':None,'collision':None if stored is None else stored['ref'],'closure':closure['ref']}
        commands.append({'name':c.name,'argv':c.argv,'intent':rows[c.name+'-intent.json']['ref'],'completion':completion})
    record(owner.root/'OBSERVATION.json',{'schema_version':4,'status':'OBSERVED_STAGE_NOT_ACCEPTED',
        'purpose':owner.cfg['purpose'],'control':owner.cfg['control'],'producer':execution,
        'creation':dict(owner.creation),'commands':commands,'artifacts':rows,'fault':fault,'acceptance':False})


def run(cfg,admission,read_file,execution):
    closed(cfg,config_fields(cfg.get('purpose')))
    for key in ('run_id','generation','container'):
        if type(cfg[key])is not str or re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]{0,127}',cfg[key])is None:raise CapabilityRefused('RESOURCE_SCHEMA')
    for key in ('docker','client_config_root','task_root','captures')+ (('pgdata',)if cfg['purpose']=='SQL_CAPABILITY'else ()):
        if type(cfg[key])is not str or not Path(cfg[key]).is_absolute()or '..'in Path(cfg[key]).parts:raise CapabilityRefused('RESOURCE_PATH')
    if cfg['docker_host']!='unix:///var/run/docker.sock' or cfg['image']!=IMAGE:
        raise CapabilityRefused('FIXED_DOCKER_ENDPOINT')
    if type(cfg['port'])is not int or not 1024<=cfg['port']<=65535:raise CapabilityRefused('PORT_UNBOUND')
    if type(cfg['native_env'])is not dict or set(cfg['native_env'])not in ({'PATH','LC_ALL'},{'PATH','LC_ALL','TMPDIR'}) or cfg['native_env'].get('LC_ALL')!='C':
        raise CapabilityRefused('HOST_ENV')
    if re.fullmatch('[a-f0-9]{32}',cfg['correlation'])is None:raise CapabilityRefused('CORRELATION')
    if cfg['purpose']=='BYTE_CAPABILITY'and(type(cfg['transfer_bytes'])is not int or not 0<=cfg['transfer_bytes']<=262144 or type(cfg['delay_ms'])is not int or not 0<=cfg['delay_ms']<=1000):
        raise CapabilityRefused('TRANSFER_BOUND')
    if cfg['purpose']=='BYTE_CAPABILITY'and cfg['control']not in CONTROLS:raise CapabilityRefused('CONTROL_UNKNOWN')
    if cfg['purpose']=='STARTUP'and cfg['control']!='compile-startup':raise CapabilityRefused('CONTROL_PURPOSE')
    if cfg['purpose']=='SQL_CAPABILITY'and cfg['control']!='genuine-positive-refused-restored':raise CapabilityRefused('CONTROL_PURPOSE')
    if cfg['control']=='overlap-stop'and cfg['transfer_bytes']==0:raise CapabilityRefused('OVERLAP_SIZE')
    if cfg['control']=='restored-positive':
        restored=loads(read_pin(cfg['restoration'],read_file))
        closed(restored,('status','previous_generation','new_generation','previous_fault','previous_retirement','independent_door'))
        if restored['status']!='ROOT_VERIFIED_BOUNDED_RETIREMENT'or restored['new_generation']!=cfg['generation']or restored['previous_generation']==cfg['generation']:raise CapabilityRefused('RESTORATION_UNQUALIFIED')
        read_pin(restored['previous_fault'],read_file);read_pin(restored['independent_door'],read_file)
        closed_fact=loads(read_pin(restored['previous_retirement'],read_file))
        if(closed_fact.get('status')!='OBSERVED_BOUNDED_FAULT_RETIREMENT_NOT_ACCEPTED'or
           closed_fact.get('generation')!=restored['previous_generation']or
           closed_fact.get('quarantine_preserved')is not True or closed_fact.get('acceptance')is not False):
            raise CapabilityRefused('RESTORATION_CLOSURE_UNPROVED')
    elif cfg.get('restoration')is not None:raise CapabilityRefused('RESTORATION_WRONG_PURPOSE')
    expected_faults=('reset','refused-connect','nonzero-child','broken-pipe','occupied','acquisition-failure','capture-failure','stream-acquisition-failure','diagnostic-failure','interrupted-recovery')
    if cfg['control']in expected_faults and cfg.get('fault_retirement')is None:raise CapabilityRefused('FAULT_ROAD_UNQUALIFIED')
    if cfg['control']not in expected_faults and cfg.get('fault_retirement')is not None:raise CapabilityRefused('FAULT_ROAD_WRONG_PURPOSE')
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
            if control=='wrong-module-pin':
                target=next(r for r in cfg['source_pins']if r['path'].endswith('/act0_relay.py'))
                original=read_pin(target,read_file)
                wrong=dict(target,sha256=('0'if target['sha256'][0]!='0'else '1')+target['sha256'][1:])
                adverse=refusal(lambda:read_pin(wrong,read_file),AdmissionRefused,'ADMISSION_PIN')
                if read_pin(target,read_file)!=original:raise CapabilityRefused('MODULE_RESTORATION')
                record(o.root/'MODULE-CONTROL.json',{'original':target,'wrong_expected_pin':wrong,'refusal':adverse,'same_source_bytes_restored':True,'acceptance':False})
            if control in ('acquisition-failure','capture-failure','stream-acquisition-failure'):apparatus_cut(o,control)
            else:
                mode=control if control in ('broken-pipe','nonzero-child','interrupted-recovery','diagnostic-failure')else peer_mode(control)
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
        stage_observation(o,execution)
        return 0
    except BaseException as exc:
        o.quarantine(exc)
        try:
            record(o.root/'STAGE-FAILURE.json',{'exception_class':type(exc).__name__,
                   'code':str(exc)if isinstance(exc,(CapabilityRefused,RelayRefused,AdmissionRefused))else 'ORIGINAL_NATIVE_ERROR',
                   'commands':[{'name':c.name,'returncode':c.returncode,'complete':c.event is not None}for c in o.commands],
                   'relays':[r.evidence()for r in o.relays],
                   'creation':dict(o.creation),
                   'retirement':'QUARANTINED','acceptance':False})
        except BaseException as capture:
            exc.capture_error=capture
        # Separately authorized error-resource closure; original failure/quarantine never clear.
        if o.fault_authorization is not None:
            try:o.retire_fault()
            except BaseException as recovery:
                exc.fault_retirement_error=recovery
                try:record(o.root/'FAULT-RETIREMENT-REFUSED.json',{'primary_class':type(exc).__name__,
                    'recovery_class':type(recovery).__name__,'code':str(recovery)if isinstance(recovery,(CapabilityRefused,RelayRefused))else 'ORIGINAL_NATIVE_ERROR',
                    'creation':dict(o.creation),'quarantined':True,'acceptance':False})
                except BaseException as capture:exc.fault_retirement_capture_error=capture
                o.retain()
            else:
                try:stage_observation(o,execution,exc)
                except BaseException as capture:
                    exc.observation_capture_error=capture;o.retain()
                raise # preserve original nonzero after independently reviewable closure
        # No authorization or unproved safe closure retains original owner forever.
        o.retain()
        raise


def main():
    raise CapabilityRefused('PINNED_NO_SITE_CHILD_REQUIRED')

if __name__=='__main__':raise SystemExit(main())
