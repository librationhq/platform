"""Fictional, memory-only PR307 validator witnesses; UNRUN source.
No fixture is native evidence, root approval, or a real independent accepting door.
Expected predicates below are manually specified from the brief/fixed wire contract.
No Owner/Relay/driver/native function is invoked. Actual operational() is the subject.
"""
import copy
import errno
import hashlib
import json
import unittest
import act0_admission as api

NAMES=('all-octets','over-queue-slow','empty','client-first','server-first','simultaneous',
 'delayed-reverse','reset','refused-connect','broken-pipe','nonzero-child','wrong-owner',
 'wrong-generation','wrong-thread','occupied','live-witness','overlap-stop','acquisition-failure',
 'capture-failure','stream-acquisition-failure','wrong-image','wrong-label','wrong-module-pin',
 'occupied-container','diagnostic-failure','interrupted-recovery','restored-positive')
BAD=('reset','refused-connect','nonzero-child','broken-pipe','occupied','acquisition-failure',
 'capture-failure','stream-acquisition-failure','diagnostic-failure','interrupted-recovery')


class Fixture:
    def __init__(self, constructor_source):
        self.files={};self.serial=0;self.constructor_raw=constructor_source
        if len(constructor_source)!=90781 or hashlib.sha256(constructor_source).hexdigest()!='26b3db4e83c14b624f11907ee81f1fc76d54c3bb56617d6888af60c066d21dcd':raise ValueError('witness constructor source setup')
        self.door=self.raw('/fictional/independent-door',b'fictional independent acceptance; not real evidence')
        self.child=self.raw('/fictional/source/act0_relay_child.pl',b'fictional pinned relay child')
        roles={'admission':'act0_admission.py','relay':'act0_relay.py','child':'act0_relay_child.pl',
               'capability':'act0_capability.py','launcher':'act0_capability_child.py','operation_plan':'act0_operation_plan.py'}
        transport={role:self.child if role=='child'else self.raw('/fictional/source/'+name,('fictional '+name).encode())for role,name in roles.items()}
        docker=self.raw('/fictional/docker',b'fictional docker source')
        runtime=self.raw('/fictional/python',b'fictional interpreter')
        driver=self.raw('/fictional/driver',b'fictional SQL supplier')
        self.host=[docker,runtime];self.driver=driver
        suppliers={'image':api.IMAGE,'source_objects':[dict(api.PERL)],'dynamic_dependencies':'NOT_ENUMERATED_FIXED_IMAGE_BEHAVIORAL_SCOPE'}
        archive={'bytes':156818432,'sha256':'2e0be6b5d6158faf5bf257dee67b234674c10e27fd3571e460507cb35f1b2700'}
        def member(role,raw):
            digest=hashlib.sha256(raw).hexdigest()
            return {'kind':'ARCHIVE_MEMBER_IDENTITY','archive_sha256':archive['sha256'],
                    'member':'blobs/sha256/'+digest,'bytes':len(raw),'sha256':digest}
        chain={'archive':archive,'image':api.IMAGE,'platform':'linux/arm64','index':member('index',b'i'),
               'manifest':member('manifest',b'm'),'config':member('config',b'c'),
               'layers':[{'compressed_sha256':format(i+1,'064x'),'decoded_sha256':format(i+101,'064x')}for i in range(15)],
               'source_fact':self.door}
        chain['integrity_record']=self.obj({'status':'ROOT_ACCEPTED_IMAGE_INTEGRITY','chain':copy.deepcopy(chain),'independent_door':self.door})
        common={'image_chain':chain,'executable':dict(api.PERL),'child':self.child,'transport_sources':transport,
                'host_closure':self.host,'container_suppliers':suppliers,'container_env':['PATH=/usr/bin','POSTGRES_PASSWORD=test'],
                'queue_bytes':65536,'stderr_bytes':4096,'join_seconds':2}
        self.entries=[]
        for purpose,control in [('STARTUP','compile-startup'),('SQL_CAPABILITY','genuine-positive-refused-restored')]+[('BYTE_CAPABILITY',v)for v in NAMES]:
            self.entries.append(self.stage(purpose,control,copy.deepcopy(common)))
        sql=self.load(self.entries[1]['input'])['binding']
        e_sources=[transport[k]for k in('admission','relay','child')]
        for path in('packages/spine/tests/db_util.py','packages/spine/tests/act0_capture.py','act0_runner.py'):
            e_sources.append(self.raw('/fictional/source/'+path,('fictional '+path).encode()))
        self.cfg={'image':api.IMAGE,'docker':docker['path'],'source_root':'/fictional/source',
                  'native_env':{'PATH':'/usr/bin:/bin','LC_ALL':'C'},'storage':{'tmpfs':['/var/lib/postgresql']},'transport_host_closure':self.host+[driver],
                  'transport_container_suppliers':suppliers}
        self.record={'schema_version':4,'status':'ROOT_APPROVED_OPERATIONAL','purpose':'ACT_E_TRANSPORT','binding':sql,
                     'e_sources':e_sources,'e_host_closure':self.host+[driver],'e_container_suppliers':suppliers,'entries':self.entries}

    def raw(self,path,raw):
        self.files[path]=raw
        return {'path':path,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}

    def obj(self,value):
        self.serial+=1
        return self.raw('/fictional/record-'+str(self.serial),json.dumps(value,sort_keys=True,allow_nan=False).encode())

    def load(self,r):return json.loads(self.files[r['path']])
    def read(self,path):
        if path not in self.files:raise FileNotFoundError(path)
        return self.files[path]

    def stage(self,purpose,control,b):
        cfg={'purpose':purpose,'control':control,'image':api.IMAGE,'docker':'/fictional/docker',
             'client_config_root':'/fictional/config-root','docker_host':'unix:///var/run/docker.sock',
             'native_env':{'PATH':'/usr/bin:/bin','LC_ALL':'C'},'task_root':'/fictional/task-'+control,
             'captures':'/fictional/captures-'+control,'source_pins':list(b['transport_sources'].values()),
             'generation':'fictional-'+control,'run_id':'fictional','container':'fictional-'+control,
             'correlation':'0'*32,'port':5544,'bounds':{'command_seconds':30,'control_seconds':30,'join_seconds':2}}
        profile={'kind':'EXPLICIT_PERL','user':'65534:65534','tmpfs':['/var/lib/postgresql'],'readonly':True,
                 'entrypoint':'/usr/bin/perl','cap_drop':['ALL'],'security_opt':['no-new-privileges'],'command':['-c','-e',self.read(self.child['path']).decode(),'0'*32]}
        mode=control if control in('client-first','server-first','simultaneous','delayed-reverse','empty','reset','refused-connect')else 'simultaneous'
        if control=='broken-pipe':mode='server-first'
        if control in('nonzero-child','interrupted-recovery'):mode='refused-connect'
        if control=='diagnostic-failure':mode='diagnostic-overflow'
        if purpose=='BYTE_CAPABILITY':
            peer=self.raw('/fictional/source/peer.pl',b'fictional pinned peer')
            size=0 if control=='empty'else 65537 if control=='over-queue-slow'else 256
            cfg.update(peer=peer,transfer_bytes=size,delay_ms=1,restoration=None,fault_retirement=None)
            cfg['source_pins'].append(peer)
            profile['command']=['-e','fictional pinned peer',mode,str(size),'0'*32,'1']
            if control=='restored-positive':
                previous=self.obj({'generation':'fictional-old','quarantine_preserved':True})
                cfg['restoration']=self.obj({'new_generation':cfg['generation'],'previous_generation':'fictional-old','previous_retirement':previous,'independent_door':self.door})
        if purpose=='SQL_CAPABILITY':
            cfg.update(driver=self.driver,pgdata='/var/lib/postgresql/18/docker')
            b['sql_service_role']={'user':'postgres'} # proposed role; not a runtime UID/presence fact
            b['host_closure']=self.host+[self.driver]
            profile.update(kind='IMAGE_DEFAULT_POSTGRES',user='',readonly=False,entrypoint='docker-entrypoint.sh',cap_drop=None,security_opt=None,command=['-c','max_connections=150'])
        b['profile']=profile
        # Independent literal constructor, matching the documented fixed command grammar.
        prefix=['/fictional/docker','--config',cfg['client_config_root'],'--host',cfg['docker_host']]
        plans=[]
        def add(name,args,cwd=None):plans.append({'name':str(len(plans)+1).zfill(4)+'-'+name,'argv':prefix+args,'env':cfg['native_env'],'cwd':cwd or cfg['task_root']})
        if control in('acquisition-failure','capture-failure','stream-acquisition-failure'):
            name={'acquisition-failure':'acquisition-cut','capture-failure':'capture-cut','stream-acquisition-failure':'stream-acquisition-cut'}[control]
            add(name,['image','inspect',api.IMAGE],cfg['captures']+'/absent-acquisition-cwd'if control=='acquisition-failure'else None)
        else:
            add('absence',['container','ls','--all','--no-trunc','--filter','name=^/'+cfg['container']+'$','--format','{{json .}}'])
            add('image',['image','inspect',api.IMAGE])
            args=['create','--pull=never','--platform','linux/arm64','--name',cfg['container'],'--label','libration.act0.run=fictional','--label','libration.act0.generation='+cfg['generation'],'--network','none']
            if purpose!='SQL_CAPABILITY':args+=['--user','65534:65534','--entrypoint','/usr/bin/perl','--cap-drop','ALL','--security-opt','no-new-privileges','--read-only']
            args+=['--tmpfs','/var/lib/postgresql']
            for env in(b['container_env']if purpose!='SQL_CAPABILITY'else ['POSTGRES_PASSWORD=test']):args+=['--env',env]
            add('create',args+[api.IMAGE]+profile['command']);add('created-inspect',['container','inspect','{OWNED_ID}'])
            if control=='occupied-container':add('absence',['container','ls','--all','--no-trunc','--filter','name=^/'+cfg['container']+'$','--format','{{json .}}'])
            if purpose=='SQL_CAPABILITY':
                add('server-start',['start','{OWNED_ID}']);add('server-running',['container','inspect','{OWNED_ID}']);add('server-ready',['exec','{OWNED_ID}','pg_isready','-U','postgres'])
                add('running-inspect',['container','inspect','{OWNED_ID}']);add('running-inspect',['container','inspect','{OWNED_ID}'])
                add('server-stop',['exec','--user','postgres','{OWNED_ID}','pg_ctl','-D',cfg['pgdata'],'stop','-m','fast','-w','-t','30'])
            else:
                add('attached',['start','-a','{OWNED_ID}'])
                if purpose=='BYTE_CAPABILITY'and control!='diagnostic-failure':add('running-inspect',['container','inspect','{OWNED_ID}'])
            fault=control in BAD
            add('fault-retirement-inspect'if fault else 'retirement-inspect',['container','inspect','{OWNED_ID}'])
            add('fault-remove'if fault else 'remove',['container','rm','{OWNED_ID}'])
            add('fault-retired-absence'if fault else 'retired-absence',['container','ls','--all','--no-trunc','--filter','id={OWNED_ID}','--format','{{json .}}'])
        inp={'schema_version':4,'status':'ROOT_APPROVED_BOOTSTRAP','purpose':purpose,'binding':b,'operation':{
            'source_manifest':self.door,'resources':{k:cfg[k]for k in('container','port','run_id','generation','correlation','control')},
            'captures':{k:cfg[k]for k in('task_root','captures','client_config_root')},'bounds':cfg['bounds'],'literal_commands':plans,'review':self.door}}
        input_ref=self.obj(inp);inv={'config':cfg,'bootstrap':input_ref,'launcher':{'subject_root':'/fictional/source','import_directories':['/fictional/source'],'environment':cfg['native_env'],'runtime':self.host[1]}}
        invref=self.obj(inv);rows={}
        def artifact(name,value):
            r=self.obj(value);rows[name]={'kind':'STRUCTURED','ref':r};return r
        cid='a'*64;entered=control not in('acquisition-failure','capture-failure','stream-acquisition-failure')
        creation={'attempted':entered,'native_entered':entered,'acknowledged':entered,'native_id':cid if entered else None}
        events=[];commands=[]
        for plan in plans:
            argv=[x.replace('{OWNED_ID}',cid)for x in plan['argv']]
            intent=self.obj({'argv':argv,'env':plan['env'],'cwd':plan['cwd'],'stdin_sha256':None,'source':cfg['source_pins']})
            rows[plan['name']+'-intent.json']={'kind':'STRUCTURED','ref':intent}
            streams={}
            for suffix in('stdout','stderr'):
                r=self.raw('/fictional/'+control+'/'+plan['name']+'.'+suffix,b'')
                rows[plan['name']+'.'+suffix]={'kind':'STREAM','ref':r}
                streams[suffix]=dict(r,path=plan['name']+'.'+suffix)
            event={'returncode':0,'streams':streams,'monotonic_ns':1}
            terminal_ref=artifact(plan['name']+'-terminal.json',event)
            completion={'state':'COMPLETE','event':event,'terminal':terminal_ref,'collision':None,'closure':None}
            if control in('acquisition-failure','capture-failure','stream-acquisition-failure'):
                collision=None
                if control=='capture-failure':
                    collision=self.raw('/fictional/'+control+'/'+plan['name']+'-terminal.json',b'occupied terminal; not native evidence')
                    rows[plan['name']+'-terminal.json']={'kind':'COLLISION','ref':collision}
                else:del rows[plan['name']+'-terminal.json']
                closure={'name':plan['name'],'returncode':0 if control=='capture-failure'else None,
                         'original_terminal_complete':False,'semantic_success':False,'constructor_reaped':None}
                closure_ref=artifact(plan['name']+'-fault-closure.json',closure)
                completion={'state':'INCOMPLETE','event':None,'terminal':None,'collision':collision,'closure':closure_ref}
                event=None
            events.append(event)
            commands.append({'name':plan['name'],'argv':argv,'intent':intent,'completion':completion})
        if control not in BAD:artifact('STAGE-RESULT.json',{'purpose':purpose,'control':control,'status':'OBSERVED_ONLY','independent_acceptance':False,'command_events':events})
        else:artifact('STAGE-FAILURE.json',{'exception_class':'fictional retained fault','commands':[{'name':c['name'],'returncode':None if c['completion']['event']is None else c['completion']['event']['returncode'],'complete':c['completion']['event']is not None}for c in commands],'retirement':'QUARANTINED','acceptance':False})
        if purpose=='STARTUP':artifact('STARTUP-RESULT.json',{'terminal':{'returncode':0}})
        elif purpose=='SQL_CAPABILITY':
            for name in('SQL-POSITIVE.json','SQL-RESTORED.json'):artifact(name,{'row':[42,'postgres','127.0.0.1'],'actual_driver':self.driver})
            artifact('SQL-NEGATIVE.json',{'connection_refused':True})
        elif control not in BAD:
            sent=bytes((i*37+11)%256 for i in range(size));reverse=bytes((i*73+19)%256 for i in range(size))
            order=['FIRST_READ','READ_EOF','FIRST_WRITE','WRITE_EOF']if control=='client-first'else ['FIRST_WRITE','WRITE_EOF','FIRST_READ','READ_EOF']if control=='server-first'else ['READ_EOF','WRITE_EOF']if not size else ['FIRST_READ','FIRST_WRITE','READ_EOF','WRITE_EOF']
            if control=='delayed-reverse':order=['FIRST_READ','READ_EOF','DELAY_ENTER','DELAY_EXIT','FIRST_WRITE','WRITE_EOF']
            artifact('BYTE-RESULT.json',{'mode':mode,'counts':[size]*3,'sent_sha256':hashlib.sha256(sent).hexdigest(),'peer_received_sha256':hashlib.sha256(sent).hexdigest(),
                'received_sha256':hashlib.sha256(reverse).hexdigest(),'peer_expected_sha256':hashlib.sha256(reverse).hexdigest(),'peer_terminal':{'returncode':0},'peer_events':order,
                'relay':{'terminal':True,'children':[{'retired':True,'acknowledged':True,'returncode':0,'observations':{'short_writes':1,'input_read_pauses':1,'output_read_pauses':0}}]}})
            names={'wrong-owner':'OWNER-CONTROLS.json','wrong-generation':'OWNER-CONTROLS.json','wrong-thread':'OWNER-CONTROLS.json','live-witness':'OWNER-CONTROLS.json','overlap-stop':'OVERLAP.json','wrong-image':'IDENTITY-CONTROL.json','wrong-label':'IDENTITY-CONTROL.json','wrong-module-pin':'MODULE-CONTROL.json','occupied-container':'CONTAINER-COLLISION.json'}
            if control in names:
                if control in('wrong-owner','wrong-generation','wrong-thread','live-witness'):
                    code={'wrong-owner':'WRONG_OWNER','wrong-generation':'WRONG_GENERATION','wrong-thread':'WRONG_OWNER_THREAD','live-witness':'LIVE_WITNESS'}[control]
                    proof={'restored_participant_join':True,'results':{control:{'code':code}}}
                elif control=='overlap-stop':proof={'actual_first_write':True,'writer_alive':True,'refusal':{'code':'LIVE_WITNESS'}}
                elif control in('wrong-image','wrong-label'):proof={'control':control,'same_actual_inspection_restored':True,'refusal':{'code':'OWNERSHIP_MISMATCH'}}
                elif control=='wrong-module-pin':proof={'same_source_bytes_restored':True,'refusal':{'code':'ADMISSION_PIN'}}
                else:proof={'actual_owned_id':cid,'only_absence_command_entered':True,'same_created_row_restored':True,'refusal':{'code':'RESOURCE_OCCUPIED'}}
                artifact(names[control],proof)
        fault=None
        if control in BAD:
            fault={'class':'CapabilityRefused','code':'EXPECTED_FAULT_QUARANTINE','errno':None,'quarantined':True}
            if control=='occupied':fault['code']='EXPECTED_OCCUPIED_QUARANTINE'
            if control in('acquisition-failure','capture-failure','stream-acquisition-failure'):
                fault.update({'class':'FileNotFoundError'if control=='acquisition-failure'else 'FileExistsError','code':'ORIGINAL_NATIVE_ERROR'})
            if control=='diagnostic-failure':fault['code']='CAPTURE_BOUND'
            ret=artifact('FAULT-RETIREMENT.json',{'status':'OBSERVED_BOUNDED_FAULT_RETIREMENT_NOT_ACCEPTED','generation':cfg['generation'],'quarantine_preserved':True,'acceptance':False,'creation':creation,'primary_class':fault['class'],'primary_code':fault['code'],'primary_errno':fault['errno'],'removed_ids':[cid]if entered else [],'relays':[],'commands':[{'constructor_reaped':None}]})
            if control=='acquisition-failure':
                fault['errno']=errno.ENOENT
                source=self.raw('/fictional/subprocess.py',self.constructor_raw)
                # Explicit admitted constructor source is supplied by the qualified pure-test loader.
                self.constructor_source=source
                proof={'source':source,'runtime':self.host[1],'independent_door':self.door}
                retirement=self.load(ret);retirement['primary_errno']=errno.ENOENT;retirement['commands']=[{'constructor_reaped':{'proof':proof,'errno':errno.ENOENT,'filename':cfg['captures']+'/absent-acquisition-cwd','branch':'_execute_child:1989 after waitpid:1952','original_Popen_retained':True,'native_returncode_not_observed':True}}]
                closure=self.load(commands[0]['completion']['closure'])
                closure['constructor_reaped']=retirement['commands'][0]['constructor_reaped']
                commands[0]['completion']['closure']=artifact(commands[0]['name']+'-fault-closure.json',closure)
                retirement['commands']=[closure]
                ret=self.obj(retirement)
            if control in('capture-failure','stream-acquisition-failure'):
                retirement=self.load(ret)
                retirement['commands']=[self.load(commands[0]['completion']['closure'])]
                ret=self.obj(retirement)
            fault['raised_error']={k:fault[k]for k in('class','code','errno')}
            fault['retirement']=ret
            if control in('reset','refused-connect','nonzero-child','broken-pipe','interrupted-recovery'):
                artifact('FAULT.json',{'control':control})
                peer_diag=(b'ACTPEER READY '+b'0'*32+b' 7\nACTPEER RESET '+b'0'*32+b' 7\n')if control=='reset'else (b'ACTPEER READY '+b'0'*32+b' 7\n')if control=='broken-pipe'else b'ACTPEER NO_LISTENER '+b'0'*32+b' 7\n'
                diag=b'ACT_RELAY_CONNECT\n'if control in('refused-connect','nonzero-child','interrupted-recovery')else b'ACTRELAY1 START '+b'1'*32+b' 8\n'+(b'ACT_RELAY_READ_DB\n'if control=='reset'else b'ACT_RELAY_WRITE_HOST\n')
                artifact('NATIVE-FAULT-BRANCH.json',{'control':control,'correlation':'1'*32,'complete':True,
                    'child_argv':['/fictional/docker','--config',cfg['client_config_root'],'--host',cfg['docker_host'],'exec','-i',cid,'/usr/bin/perl','-e',self.read(self.child['path']).decode(),'1'*32],
                    'child_diagnostic':self.raw('/fictional/child-diag-'+control,diag),'peer_diagnostic':self.raw('/fictional/peer-diag-'+control,peer_diag),
                    'child_returncode':1,'child_source':self.child,'peer_source':cfg['peer']})
                if control=='interrupted-recovery':artifact('INTERRUPTED-RECOVERY.json',{'actual_live_command_names':['0005-attached'],'same_original_Popen_objects':True,'quarantined':True})
            else:
                names={'occupied':'OCCUPIED.json','acquisition-failure':'ACQUISITION-CUT.json','capture-failure':'CAPTURE-CUT.json','stream-acquisition-failure':'STREAM-ACQUISITION-CUT.json','diagnostic-failure':'DIAGNOSTIC-CUT.json'}
                artifact(names[control],{'native_exception_class':'OSError'if control=='occupied'else 'FileNotFoundError'if control=='acquisition-failure'else 'FileExistsError','Popen_entered':False,'observed_returncode':0,'actual_bytes':4097,'native_returncode':0,'same_exception_retained':True,'wait_not_replayed':True,'exact_peer_overflow':True,'native_errno':__import__('errno').EADDRINUSE})
        # Manual canonical identity expectations, not subject producer() output.
        digest=lambda v:hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
        observation={'schema_version':4,'status':'OBSERVED_STAGE_NOT_ACCEPTED','purpose':purpose,'control':control,'creation':creation,'commands':commands,'artifacts':rows,'fault':fault,'acceptance':False,
            'producer':{'invocation':invref,'input':input_ref,'input_sha256':digest(inp),'config_sha256':digest(cfg),'launcher_sha256':digest(inv['launcher']),'source_pins':cfg['source_pins']}}
        obsref=self.obj(observation);empty=self.raw('/fictional/empty',b'')
        term=self.obj({'invocation':invref,'returncode':1 if fault else 0,'timed_out':False,'signals':[],'reaped':True,'stdout':empty,'stderr':empty,'original_error':{k:fault[k]for k in('class','code','errno')}if fault else None,'raised_error':fault['raised_error']if fault else None})
        key=purpose if purpose!='BYTE_CAPABILITY'else 'BYTE:'+control
        entry={'key':key,'input':input_ref,'invocation':invref,'observation':obsref,'terminal':term}
        entry['acceptance']=self.obj(dict(entry,status='ROOT_ACCEPTED_STAGE',independent_door=self.door))
        return entry

    def amend(self,index,field,change):
        e=self.record['entries'][index];value=self.load(e[field]);change(value);e[field]=self.obj(value)
        a=self.load(e['acceptance']);a[field]=e[field];e['acceptance']=self.obj(a)


class StageComposition(unittest.TestCase):
    constructor_source=None # must be actual admitted bytes supplied by the qualified no-site loader
    def fixture(self):
        if type(self.constructor_source)is not bytes:raise ValueError('CONSTRUCTOR_SOURCE_NOT_ADMITTED')
        return Fixture(self.constructor_source)

    def good(self,f):self.assertEqual(api.operational(f.record,f.cfg,f.read),'fictional pinned relay child')
    def adverse(self,f,change,code=None):
        before=copy.deepcopy(f.record);self.good(f);change()
        with self.assertRaises((api.AdmissionRefused,FileNotFoundError))as caught:api.operational(f.record,f.cfg,f.read)
        if code:self.assertEqual(str(caught.exception),code)
        f.record=before;self.good(f)

    def test_distinct_commands_and_minimal_closures(self):
        f=self.fixture();self.good(f)
        self.assertNotIn('driver',f.load(f.entries[0]['invocation'])['config'])
        self.assertNotEqual(f.load(f.entries[0]['input'])['binding']['profile'],f.load(f.entries[1]['input'])['binding']['profile'])

    def test_missing_duplicate_extra_control_and_restoration(self):
        for variant in('missing','duplicate','extra'):
            with self.subTest(variant=variant):
                f=self.fixture()
                def change():
                    if variant=='missing':f.record['entries'].pop()
                    elif variant=='extra':f.record['entries'].append(copy.deepcopy(f.record['entries'][-1]))
                    else:f.record['entries'][-1]=copy.deepcopy(f.record['entries'][-2])
                self.adverse(f,change,'FINAL_RESULTS_INCOMPLETE')

    def test_wrong_purpose_and_observed_input_identity(self):
        for field in('purpose','producer'):
            f=self.fixture()
            def change(v):
                if field=='purpose':v['purpose']='SQL_CAPABILITY'
                else:v['producer']['config_sha256']='0'*64
            self.adverse(f,lambda:f.amend(2,'observation',change),'OBSERVATION_PURPOSE'if field=='purpose'else 'OBSERVATION_INPUT_IDENTITY')

    def test_native_failure_cannot_be_promoted(self):
        f=self.fixture();i=next(i for i,e in enumerate(f.entries)if e['key']=='BYTE:reset')
        self.adverse(f,lambda:f.amend(i,'terminal',lambda v:v.update(returncode=0)),'FAULT_PROMOTED')

    def test_unknown_creation_and_retirement(self):
        f=self.fixture();self.adverse(f,lambda:f.amend(2,'observation',lambda v:v['creation'].update(acknowledged=False)),'CREATION_UNCERTAIN')
        f=self.fixture();i=next(i for i,e in enumerate(f.entries)if e['key']=='BYTE:reset')
        self.adverse(f,lambda:f.amend(i,'observation',lambda v:v['fault'].update(quarantined=False)),'FAULT_RETIREMENT')

    def test_missing_or_stale_accepting_door(self):
        for kind in('missing','stale'):
            f=self.fixture()
            def change():
                a=f.load(f.entries[0]['acceptance']);r=dict(a['independent_door'])
                if kind=='missing':r['path']='/fictional/absent'
                else:r['sha256']='0'*64
                a['independent_door']=r;f.entries[0]['acceptance']=f.obj(a)
            self.adverse(f,change)

    def test_incompatible_actual_e_profile(self):
        f=self.fixture();self.adverse(f,lambda:f.record.update(binding=dict(f.record['binding'],profile=dict(f.record['binding']['profile'],command=['-c','max_connections=20']))),'E_SQL_PROFILE_UNEXERCISED')

    def test_changed_common_source_and_unlisted_shared_supplier(self):
        f=self.fixture();self.good(f)
        # Direct closed relation is also exercised, without fabricated native output.
        a=f.load(f.entries[0]['input'])['binding'];b=copy.deepcopy(a)
        b['transport_sources']['relay']=dict(b['transport_sources']['relay'],sha256='0'*64)
        with self.assertRaisesRegex(api.AdmissionRefused,'COMMON_TRANSPORT_CHANGED'):api.compatible([a,b])
        b=copy.deepcopy(a);b['host_closure'][0]['sha256']='0'*64
        with self.assertRaisesRegex(api.AdmissionRefused,'SHARED_SUPPLIER_CHANGED'):api.compatible([a,b])
        self.good(f)

    def test_wrong_mode_and_unrelated_diagnostic_refuse(self):
        f=self.fixture();i=next(i for i,e in enumerate(f.entries)if e['key']=='BYTE:client-first')
        def change(v):
            r=v['artifacts']['BYTE-RESULT.json']['ref'];fact=f.load(r);fact['mode']='server-first';v['artifacts']['BYTE-RESULT.json']={'kind':'STRUCTURED','ref':f.obj(fact)}
        self.adverse(f,lambda:f.amend(i,'observation',change),'BYTE_RESULT')
        with self.assertRaisesRegex(api.AdmissionRefused,'FAULT_BRANCH'):
            api.native_fault('refused-connect',b'Docker executable not found\n','0'*32,b'ACTPEER NO_LISTENER '+b'0'*32+b' 7\n','0'*32)

    def test_false_or_missing_control_artifact_and_restoration(self):
        for control in('wrong-owner','wrong-generation','wrong-thread','live-witness','overlap-stop','wrong-image','wrong-label','wrong-module-pin','occupied-container'):
            for missing in(False,True):
                with self.subTest(control=control,missing=missing):
                    f=self.fixture();i=next(i for i,e in enumerate(f.entries)if e['key']=='BYTE:'+control)
                    name={'wrong-owner':'OWNER-CONTROLS.json','wrong-generation':'OWNER-CONTROLS.json','wrong-thread':'OWNER-CONTROLS.json','live-witness':'OWNER-CONTROLS.json','overlap-stop':'OVERLAP.json','wrong-image':'IDENTITY-CONTROL.json','wrong-label':'IDENTITY-CONTROL.json','wrong-module-pin':'MODULE-CONTROL.json','occupied-container':'CONTAINER-COLLISION.json'}[control]
                    def change(v):
                        if missing:del v['artifacts'][name]
                        else:v['artifacts'][name]={'kind':'STRUCTURED','ref':f.obj({})}
                    self.adverse(f,lambda:f.amend(i,'observation',change))

    def test_empty_raw_stream_and_nonempty_structured_restoration(self):
        f=self.fixture();self.good(f)
        obs=f.load(f.entries[0]['observation']);name=obs['commands'][0]['name']
        self.assertEqual(obs['artifacts'][name+'.stderr']['ref']['bytes'],0)
        for structured in(False,True):
            f=self.fixture()
            def change(v):
                name=v['commands'][0]['name'];row=v['artifacts'][name+'.stderr']
                if structured:row['kind']='STRUCTURED'
                else:row['ref']=dict(row['ref'],sha256='0'*64)
            self.adverse(f,lambda:f.amend(0,'observation',change),'ADMISSION_PIN'if structured else 'STREAM_PIN')

    def test_command_terminal_missing_nonzero_disagreement_and_restoration(self):
        for variant in('missing','nonzero','event-disagreement','aggregate-disagreement','stream-disagreement'):
            with self.subTest(variant=variant):
                f=self.fixture()
                def change(v):
                    cmd=v['commands'][0];completion=cmd['completion'];name=cmd['name']
                    if variant=='missing':completion['terminal']=None
                    elif variant=='aggregate-disagreement':
                        row=v['artifacts']['STAGE-RESULT.json'];body=f.load(row['ref']);body['command_events'][0]['monotonic_ns']=2;row['ref']=f.obj(body)
                    elif variant=='event-disagreement':completion['event']=dict(completion['event'],monotonic_ns=2)
                    elif variant=='stream-disagreement':
                        body=f.load(completion['terminal']);body['streams']['stdout']['bytes']=1
                        completion['event']=body;completion['terminal']=f.obj(body);v['artifacts'][name+'-terminal.json']['ref']=completion['terminal']
                    else:
                        body=f.load(completion['terminal']);body['returncode']=1
                        completion['event']=body;completion['terminal']=f.obj(body);v['artifacts'][name+'-terminal.json']['ref']=completion['terminal']
                self.adverse(f,lambda:f.amend(0,'observation',change))

    def test_collision_is_incomplete_and_cannot_be_promoted(self):
        for variant in('promoted','missing-closure','unknown-native','different-collision'):
            with self.subTest(variant=variant):
                f=self.fixture();i=next(i for i,e in enumerate(f.entries)if e['key']=='BYTE:capture-failure')
                self.good(f);original=f.load(f.entries[i]['observation'])
                self.assertEqual(original['commands'][0]['completion']['state'],'INCOMPLETE')
                def change(v):
                    cmd=v['commands'][0];c=cmd['completion'];name=cmd['name']
                    if variant=='promoted':
                        c.update(state='COMPLETE',event={'returncode':0},terminal=c['collision'],collision=None,closure=None)
                    elif variant=='missing-closure':c['closure']=None
                    elif variant=='different-collision':c['collision']=dict(c['collision'],sha256='0'*64)
                    else:
                        body=f.load(c['closure']);body['returncode']=None;c['closure']=f.obj(body)
                        v['artifacts'][name+'-fault-closure.json']['ref']=c['closure']
                self.adverse(f,lambda:f.amend(i,'observation',change))

    def test_peer_transition_missing_and_wrong_order_restoration(self):
        for control,event in(('all-octets','FIRST_READ'),('empty','READ_EOF'),('delayed-reverse','DELAY_ENTER'),('delayed-reverse','DELAY_EXIT')):
            f=self.fixture();i=next(i for i,e in enumerate(f.entries)if e['key']=='BYTE:'+control)
            def change(v):
                row=v['artifacts']['BYTE-RESULT.json'];body=f.load(row['ref']);body['peer_events'].remove(event);row['ref']=f.obj(body)
            self.adverse(f,lambda:f.amend(i,'observation',change),'BYTE_EOF_ORDER')
        f=self.fixture();i=next(i for i,e in enumerate(f.entries)if e['key']=='BYTE:delayed-reverse')
        def change(v):
            row=v['artifacts']['BYTE-RESULT.json'];body=f.load(row['ref']);body['peer_events']=['FIRST_READ','DELAY_ENTER','READ_EOF','DELAY_EXIT','FIRST_WRITE','WRITE_EOF'];row['ref']=f.obj(body)
        self.adverse(f,lambda:f.amend(i,'observation',change),'BYTE_EOF_ORDER')

    def test_archive_member_descriptor_refusal_and_restoration(self):
        f=self.fixture();self.good(f)
        chain=f.load(f.entries[0]['input'])['binding']['image_chain'];archive=chain['archive']['sha256']
        for role in('index','manifest','config'):
            row=chain[role]
            for field,value in(('kind','HOST_FILE'),('member','index.json'),('archive_sha256','0'*64),('bytes',0),('sha256','not-a-digest')):
                with self.subTest(role=role,field=field):
                    bad=dict(row);bad[field]=value
                    with self.assertRaisesRegex(api.AdmissionRefused,'ADMISSION_ARCHIVE_MEMBER'):api.member_identity(bad,role,archive)
                    self.assertEqual(api.member_identity(row,role,archive),row)
        self.good(f)

    def test_sql_stop_operand_and_literal_review_restoration(self):
        for variant in('missing','extra','wrong-role','wrong-literal'):
            f=self.fixture();self.good(f);inp=f.load(f.entries[1]['input']);cfg=f.load(f.entries[1]['invocation'])['config'];original=copy.deepcopy(inp)
            if variant=='missing':del inp['binding']['sql_service_role']['user']
            elif variant=='extra':inp['binding']['sql_service_role']['uid']=0
            elif variant=='wrong-role':inp['binding']['sql_service_role']['user']='root'
            else:
                cmd=next(c for c in inp['operation']['literal_commands']if c['name'].endswith('-server-stop'))
                cmd['argv'].remove('--user')
            with self.assertRaises(api.AdmissionRefused):api.bootstrap(inp,'SQL_CAPABILITY',cfg,f.read)
            self.assertEqual(api.bootstrap(original,'SQL_CAPABILITY',cfg,f.read),'fictional pinned relay child');self.good(f)
