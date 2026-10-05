"""PR306 closed inputs. Approval is external; no record is approved here."""
import hashlib
import errno
import json
import math
import re

IMAGE = 'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
PERL = {'path':'/usr/bin/perl','bytes':3681928,'sha256':'a87e4138d1e33d240bd31be3dd5ec59017f729b7aa9bd6b3dc012dfcab85d69b'}
PURPOSES = ('STARTUP','BYTE_CAPABILITY','SQL_CAPABILITY')
CONTROLS = ('all-octets','over-queue-slow','empty','client-first','server-first',
            'simultaneous','delayed-reverse','reset','refused-connect','broken-pipe',
            'nonzero-child','wrong-owner','wrong-generation','wrong-thread',
            'occupied','live-witness','overlap-stop','acquisition-failure',
            'capture-failure','stream-acquisition-failure','wrong-image','wrong-label','wrong-module-pin','occupied-container','diagnostic-failure','interrupted-recovery','restored-positive')

class AdmissionRefused(RuntimeError):
    pass


def closed(value, fields):
    if type(value) is not dict or set(value) != set(fields):
        raise AdmissionRefused('ADMISSION_SCHEMA')
    return value


def ref(value):
    closed(value, ('path','bytes','sha256'))
    if (type(value['path']) is not str or not value['path'] or
            type(value['bytes']) is not int or value['bytes'] < 1 or
            type(value['sha256']) is not str or re.fullmatch('[0-9a-f]{64}',value['sha256']) is None):
        raise AdmissionRefused('ADMISSION_PIN')
    return value


def read_pin(value, read_file):
    ref(value); raw = read_file(value['path'])
    if type(raw) is not bytes or len(raw) != value['bytes'] or hashlib.sha256(raw).hexdigest() != value['sha256']:
        raise AdmissionRefused('ADMISSION_PIN')
    return raw


def loads(raw):
    def pairs(items):
        v = {}
        for k,x in items:
            if k in v: raise AdmissionRefused('ADMISSION_DUPLICATE')
            v[k] = x
        return v
    return json.loads(raw,object_pairs_hook=pairs,
                      parse_constant=lambda _: (_ for _ in ()).throw(AdmissionRefused('ADMISSION_NONFINITE')))


# PR307: full stage identities stay separate. None of these functions grants dispatch.
FAULTS = ('reset','refused-connect','nonzero-child','broken-pipe','occupied',
          'acquisition-failure','capture-failure','stream-acquisition-failure',
          'diagnostic-failure','interrupted-recovery')
PROFILE_FIELDS = ('kind','user','tmpfs','readonly','entrypoint','cap_drop','security_opt','command')
BINDING_FIELDS = ('image_chain','executable','child','transport_sources','host_closure',
                  'container_suppliers','container_env','profile','queue_bytes','stderr_bytes','join_seconds')
COMMON = ('image_chain','executable','child','transport_sources','container_env','queue_bytes','stderr_bytes')


def identity(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def refs(rows):
    if type(rows) is not list or not rows or len({ref(r)['path'] for r in rows}) != len(rows):
        raise AdmissionRefused('ADMISSION_CLOSURE')
    return {r['path']:r for r in rows}


def profile(value, purpose):
    closed(value,PROFILE_FIELDS)
    paths=value['tmpfs']
    if (type(paths)is not list or not paths or len(set(paths))!=len(paths)or
        any(type(p)is not str or not p.startswith('/')or '..'in p.split('/')or ':'in p for p in paths)or
        '/var/lib/postgresql'not in paths or type(value['readonly'])is not bool):
        raise AdmissionRefused('ADMISSION_STORAGE')
    if type(value['command'])is not list or not value['command']or any(type(s)is not str or '\0'in s for s in value['command']):
        raise AdmissionRefused('ADMISSION_COMMAND')
    if purpose=='SQL_CAPABILITY':
        # Exact image-default E operands; empty Config.User is NOT a numeric UID fact.
        if(value['kind']!='IMAGE_DEFAULT_POSTGRES'or value['user']!=''or value['readonly']is not False or
           value['entrypoint']!='docker-entrypoint.sh'or value['cap_drop']is not None or
           value['security_opt']is not None or value['command']!=['-c','max_connections=150']):
            raise AdmissionRefused('ADMISSION_E_PROFILE')
    elif purpose in ('STARTUP','BYTE_CAPABILITY'):
        if(value['kind']!='EXPLICIT_PERL'or type(value['user'])is not str or
           re.fullmatch('[0-9]+:[0-9]+',value['user'])is None or value['entrypoint']!='/usr/bin/perl'or
           value['cap_drop']!=['ALL']or value['security_opt']!=['no-new-privileges']):
            raise AdmissionRefused('ADMISSION_SECURITY')
    else:raise AdmissionRefused('ADMISSION_PURPOSE')
    return value


def member_identity(value, role, archive):
    closed(value,('kind','archive_sha256','member','bytes','sha256'))
    if(value['kind']!='ARCHIVE_MEMBER_IDENTITY'or value['archive_sha256']!=archive or type(value['bytes'])is not int or value['bytes']<1 or type(value['sha256'])is not str or re.fullmatch('[0-9a-f]{64}',value['sha256'])is None):raise AdmissionRefused('ADMISSION_ARCHIVE_MEMBER')
    if role not in('index','manifest','config'):raise AdmissionRefused('ADMISSION_ARCHIVE_MEMBER')
    # Selected image index, not the top-level archive index.json.
    expected='blobs/sha256/'+value['sha256']
    if value['member']!=expected:raise AdmissionRefused('ADMISSION_ARCHIVE_MEMBER')
    return value


def binding(value, cfg, read_file):
    closed(value,BINDING_FIELDS+(('sql_service_role',)if cfg['purpose']=='SQL_CAPABILITY'else ()))
    chain=closed(value['image_chain'],('archive','image','platform','index','manifest','config','layers','source_fact','integrity_record'))
    if chain['image']!=IMAGE or cfg['image']!=IMAGE or chain['platform']!='linux/arm64':
        raise AdmissionRefused('ADMISSION_IMAGE')
    if chain['archive']!={'bytes':156818432,'sha256':'2e0be6b5d6158faf5bf257dee67b234674c10e27fd3571e460507cb35f1b2700'}:raise AdmissionRefused('ADMISSION_ARCHIVE')
    for k in('index','manifest','config'):member_identity(chain[k],k,chain['archive']['sha256'])
    for k in('source_fact','integrity_record'):ref(chain[k])
    layers=chain['layers']
    if type(layers)is not list or len(layers)!=15:raise AdmissionRefused('ADMISSION_CHAIN')
    for row in layers:
        closed(row,('compressed_sha256','decoded_sha256'))
        if any(type(v)is not str or re.fullmatch('[0-9a-f]{64}',v)is None for v in row.values()):
            raise AdmissionRefused('ADMISSION_CHAIN')
    proof=loads(read_pin(chain['integrity_record'],read_file))
    closed(proof,('status','chain','independent_door'))
    expected={k:v for k,v in chain.items()if k!='integrity_record'}
    if proof['status']!='ROOT_ACCEPTED_IMAGE_INTEGRITY'or proof['chain']!=expected:
        raise AdmissionRefused('ADMISSION_INTEGRITY')
    read_pin(proof['independent_door'],read_file);read_pin(chain['source_fact'],read_file)
    if value['executable']!=PERL:raise AdmissionRefused('ADMISSION_EXECUTABLE')
    raw=read_pin(value['child'],read_file)
    if len(raw)>8192:raise AdmissionRefused('ADMISSION_CHILD_BOUND')
    transport=closed(value['transport_sources'],('admission','relay','child','capability','launcher','operation_plan'))
    if transport['child']!=value['child']:raise AdmissionRefused('ADMISSION_CHILD_JOIN')
    for r in transport.values():read_pin(r,read_file)
    host=refs(value['host_closure'])
    if cfg['docker']not in host:raise AdmissionRefused('ADMISSION_DOCKER_UNBOUND')
    for r in host.values():read_pin(r,read_file)
    # Image suppliers are source-qualified archive references, NOT host file reads/import traces.
    boundary=closed(value['container_suppliers'],('image','source_objects','dynamic_dependencies'))
    if boundary!={'image':IMAGE,'source_objects':[PERL],'dynamic_dependencies':'NOT_ENUMERATED_FIXED_IMAGE_BEHAVIORAL_SCOPE'}:raise AdmissionRefused('ADMISSION_CONTAINER_BOUNDARY')
    env=value['container_env']
    if type(env)is not list or not env or any(type(s)is not str or '='not in s or '\0'in s for s in env):
        raise AdmissionRefused('ADMISSION_CONTAINER_ENV')
    names=[s.split('=',1)[0]for s in env]
    if len(set(names))!=len(names)or any(n.startswith(('PERL','LD_','DYLD_'))for n in names):
        raise AdmissionRefused('ADMISSION_STARTUP_HOOK')
    profile(value['profile'],cfg['purpose'])
    if cfg['purpose']=='SQL_CAPABILITY':
        # Proposed exact operand, authorized by the existing whole literal operation review.
        # No UID/presence/service ownership is inferred; actual stop must succeed in SQL.
        role=closed(value['sql_service_role'],('user',))
        if role['user']!='postgres':raise AdmissionRefused('SQL_STOP_ROLE')
    if value['queue_bytes']!=65536 or type(value['queue_bytes'])is not int or value['stderr_bytes']!=4096 or type(value['stderr_bytes'])is not int:
        raise AdmissionRefused('ADMISSION_WIRE_BOUNDS')
    n=value['join_seconds']
    if type(n)not in(int,float)or not math.isfinite(n)or n<=0:raise AdmissionRefused('ADMISSION_JOIN')
    return raw.decode('ascii')


def config_fields(purpose):
    common=('purpose','control','image','docker','client_config_root','docker_host','native_env',
            'task_root','captures','source_pins','generation','run_id','container','correlation','port','bounds')
    extra={'STARTUP':(), 'BYTE_CAPABILITY':('peer','transfer_bytes','delay_ms','restoration','fault_retirement'),
           'SQL_CAPABILITY':('driver','pgdata')}
    if purpose not in extra:raise AdmissionRefused('ADMISSION_PURPOSE')
    return common+extra[purpose]


def bootstrap(record, purpose, cfg, read_file):
    closed(cfg,config_fields(purpose))
    closed(record,('schema_version','status','purpose','binding','operation'))
    if type(record['schema_version'])is not int or record['schema_version']!=4 or record['status']!='ROOT_APPROVED_BOOTSTRAP'or record['purpose']!=purpose:
        raise AdmissionRefused('BOOTSTRAP_REFUSED')
    op=closed(record['operation'],('source_manifest','resources','captures','bounds','literal_commands','review'))
    resources=closed(op['resources'],('container','port','run_id','generation','correlation','control'))
    captures=closed(op['captures'],('task_root','captures','client_config_root'))
    if any(resources[k]!=cfg[k]for k in resources)or any(captures[k]!=cfg[k]for k in captures)or op['bounds']!=cfg['bounds']:
        raise AdmissionRefused('BOOTSTRAP_ACTUAL_BINDING')
    read_pin(op['source_manifest'],read_file);read_pin(op['review'],read_file)
    if type(op['literal_commands'])is not list or not op['literal_commands']:raise AdmissionRefused('BOOTSTRAP_OPERATION_UNBOUND')
    if len({row['name']for row in op['literal_commands']})!=len(op['literal_commands']):raise AdmissionRefused('BOOTSTRAP_DUPLICATE_COMMAND')
    for command in op['literal_commands']:
        closed(command,('name','argv','env','cwd'))
        cwd=cfg['captures']+'/absent-acquisition-cwd'if cfg['control']=='acquisition-failure'else cfg['task_root']
        if type(command['argv'])is not list or command['env']!=cfg['native_env']or command['cwd']!=cwd:
            raise AdmissionRefused('BOOTSTRAP_COMMAND_BINDING')
    program=binding(record['binding'],cfg,read_file)
    from act0_operation_plan import literal_plan
    if op['literal_commands']!=literal_plan(cfg,record['binding']):raise AdmissionRefused('BOOTSTRAP_LITERAL_PLAN')
    source=refs(cfg['source_pins'])
    if any(source.get(r['path'])!=r for r in record['binding']['transport_sources'].values()):raise AdmissionRefused('BOOTSTRAP_SOURCE_JOIN')
    p=record['binding']['profile']
    if purpose=='STARTUP'and p['command']!=['-c','-e',program,cfg['correlation']]:raise AdmissionRefused('STARTUP_COMMAND')
    if purpose=='BYTE_CAPABILITY':
        mode=peer_mode(cfg['control'])
        source=read_pin(cfg['peer'],read_file).decode('ascii')
        if p['command']!=['-e',source,mode,str(cfg['transfer_bytes']),cfg['correlation'],str(cfg['delay_ms'])]:
            raise AdmissionRefused('BYTE_COMMAND')
    return program


def peer_mode(control):
    modes=('client-first','server-first','simultaneous','delayed-reverse','empty','reset','refused-connect')
    if control=='broken-pipe':return 'server-first'
    if control in('nonzero-child','interrupted-recovery'):return 'refused-connect'
    if control=='diagnostic-failure':return 'diagnostic-overflow'
    return control if control in modes else 'simultaneous'


def stage_key(purpose, control):
    if purpose=='STARTUP'and control=='compile-startup':return 'STARTUP'
    if purpose=='SQL_CAPABILITY'and control=='genuine-positive-refused-restored':return 'SQL_CAPABILITY'
    if purpose=='BYTE_CAPABILITY'and control in CONTROLS:return 'BYTE:'+control
    raise AdmissionRefused('STAGE_PURPOSE_CONTROL')


def producer(invocation_ref, invocation, bootstrap_record):
    # Passed by the pinned child after exact argv/source/environment checks, before operation.
    return {'invocation':ref(invocation_ref),'input':ref(invocation['bootstrap']),
            'input_sha256':identity(bootstrap_record),'config_sha256':identity(invocation['config']),
            'launcher_sha256':identity(invocation['launcher']),
            'source_pins':invocation['config']['source_pins']}


def artifact(value, read_file):
    closed(value,('kind','ref'))
    if value['kind']in('STREAM','COLLISION'):return read_stream(value['ref'],read_file)
    if value['kind']=='STRUCTURED':
        raw=read_pin(value['ref'],read_file)
        if type(loads(raw))is not dict:raise AdmissionRefused('OBSERVATION_STRUCTURED')
        return raw
    raise AdmissionRefused('OBSERVATION_ARTIFACT_TYPE')


def artifacts(rows, read_file):
    if type(rows)is not dict or not rows:raise AdmissionRefused('OBSERVATION_ARTIFACTS')
    return {name:artifact(value,read_file)for name,value in rows.items()}


def fact(rows, name, read_file):
    if name not in rows:raise AdmissionRefused('OBSERVATION_MISSING:'+name)
    if rows[name]['kind']!='STRUCTURED':raise AdmissionRefused('OBSERVATION_ARTIFACT_TYPE')
    return loads(artifact(rows[name],read_file))


def command_event(command, rows, read_file, cfg, allow_incomplete):
    completion=closed(command['completion'],('state','event','terminal','collision','closure'))
    if completion['state']=='COMPLETE':
        if completion['collision']is not None or completion['closure']is not None or completion['terminal']is None:raise AdmissionRefused('COMMAND_EVENT_PROVENANCE')
        terminal=rows.get(command['name']+'-terminal.json')
        if terminal is None or terminal['kind']!='STRUCTURED'or terminal['ref']!=completion['terminal']:raise AdmissionRefused('COMMAND_EVENT_PROVENANCE')
        event=closed(loads(read_pin(completion['terminal'],read_file)),('returncode','streams','monotonic_ns'))
        if event!=completion['event']or type(event['returncode'])is not int or (event['returncode']!=0 and not(allow_incomplete and command['name'].endswith('-attached'))) or type(event['monotonic_ns'])is not int or event['monotonic_ns']<1:raise AdmissionRefused('COMMAND_EVENT_DISAGREEMENT')
        closed(event['streams'],('stdout','stderr'))
        for suffix,r in event['streams'].items():
            stream=rows.get(command['name']+'.'+suffix)
            if stream is None or stream['kind']!='STREAM':raise AdmissionRefused('COMMAND_STREAM')
            expected=dict(stream['ref'],path=command['name']+'.'+suffix)
            if r!=expected:raise AdmissionRefused('COMMAND_STREAM')
            read_stream(stream['ref'],read_file)
        return event
    if completion['state']!='INCOMPLETE'or not allow_incomplete or completion['event']is not None or completion['terminal']is not None or completion['closure']is None:raise AdmissionRefused('COMMAND_INCOMPLETE')
    collision=rows.get(command['name']+'-terminal.json')
    if collision is not None:
        if collision['kind']!='COLLISION'or collision['ref']!=completion['collision']:raise AdmissionRefused('COMMAND_COLLISION_PROMOTED')
        read_stream(completion['collision'],read_file)
    elif completion['collision']is not None:raise AdmissionRefused('COMMAND_COLLISION_UNKNOWN')
    stored_closure=rows.get(command['name']+'-fault-closure.json')
    if stored_closure is None or stored_closure['kind']!='STRUCTURED'or stored_closure['ref']!=completion['closure']:raise AdmissionRefused('COMMAND_FAULT_CLOSURE')
    closure=loads(read_pin(completion['closure'],read_file))
    if(closure.get('name')!=command['name']or closure.get('original_terminal_complete')is not False or closure.get('semantic_success')is not False):raise AdmissionRefused('COMMAND_FAULT_CLOSURE')
    code=closure.get('returncode')
    if code is None and not closure.get('constructor_reaped')and cfg['control']!='stream-acquisition-failure':raise AdmissionRefused('COMMAND_FAULT_LIVE_OR_UNKNOWN')
    if code is not None and type(code)is not int:raise AdmissionRefused('COMMAND_FAULT_CLOSURE')
    return None


def native_fault(control, diagnostic, correlation, peer_diagnostic, peer_correlation):
    # Complete fixed diagnostics; a client/loader/setup nonzero cannot earn the branch.
    if type(diagnostic)is not bytes or type(peer_diagnostic)is not bytes:raise AdmissionRefused('FAULT_DIAGNOSTIC')
    c=correlation.encode();p=peer_correlation.encode()
    start=rb'ACTRELAY1 START '+c+rb' [1-9][0-9]*\n'
    if control in('refused-connect','nonzero-child','interrupted-recovery'):
        if re.fullmatch(rb'ACTPEER NO_LISTENER '+p+rb' [1-9][0-9]*\n',peer_diagnostic)is None or diagnostic!=b'ACT_RELAY_CONNECT\n':
            raise AdmissionRefused('FAULT_BRANCH')
    elif control=='reset':
        if re.fullmatch(rb'ACTPEER READY '+p+rb' ([1-9][0-9]*)\nACTPEER RESET '+p+rb' \1\n',peer_diagnostic)is None or re.fullmatch(start+rb'ACT_RELAY_(READ_DB|WRITE_DB|ZERO_WRITE_DB)\n',diagnostic)is None:
            raise AdmissionRefused('FAULT_BRANCH')
    elif control=='broken-pipe':
        if re.match(rb'ACTPEER READY '+p+rb' [1-9][0-9]*\n',peer_diagnostic)is None or re.fullmatch(start+rb'ACT_RELAY_(WRITE_HOST|ZERO_WRITE_HOST)\n',diagnostic)is None:
            raise AdmissionRefused('FAULT_BRANCH')
    else:raise AdmissionRefused('FAULT_BRANCH_PURPOSE')


def check_observation(observation, invocation, inp, terminal, read_file):
    closed(observation,('schema_version','status','purpose','control','producer','creation','commands','artifacts','fault','acceptance'))
    cfg=invocation['config'];purpose=cfg['purpose'];control=cfg['control']
    if(observation['schema_version']!=4 or type(observation['schema_version'])is not int or
       observation['status']!='OBSERVED_STAGE_NOT_ACCEPTED'or observation['acceptance']is not False or
       observation['purpose']!=purpose or observation['control']!=control):raise AdmissionRefused('OBSERVATION_PURPOSE')
    expected=producer(observation['producer']['invocation'],invocation,inp)
    if observation['producer']!=expected:raise AdmissionRefused('OBSERVATION_INPUT_IDENTITY')
    rows=observation['artifacts'];artifacts(rows,read_file)
    commands=observation['commands']
    if type(commands)is not list:raise AdmissionRefused('OBSERVATION_COMMANDS')
    plans=inp['operation']['literal_commands']
    if len(commands)!=len(plans):raise AdmissionRefused('OBSERVATION_COMMANDS')
    actual_events=[]
    expected_fault=cfg['purpose']=='BYTE_CAPABILITY'and cfg['control']in FAULTS
    for cmd,plan in zip(commands,plans):
        closed(cmd,('name','argv','intent','completion'))
        intent=loads(read_pin(cmd['intent'],read_file))
        expected_argv=[v.replace('{OWNED_ID}',observation['creation']['native_id'])if type(v)is str and observation['creation']['native_id']is not None else v for v in plan['argv']]
        if cmd['name']!=plan['name']or cmd['argv']!=expected_argv or intent!={'argv':expected_argv,'env':plan['env'],'cwd':plan['cwd'],'stdin_sha256':None,'source':cfg['source_pins']}:raise AdmissionRefused('OBSERVATION_LITERAL_COMMAND')
        actual_events.append(command_event(cmd,rows,read_file,cfg,expected_fault))
    creation=closed(observation['creation'],('attempted','native_entered','acknowledged','native_id'))
    if any(type(creation[k])is not bool for k in('attempted','native_entered','acknowledged')):raise AdmissionRefused('CREATION_UNCERTAIN')
    if not creation['attempted']and(creation['native_entered']or creation['acknowledged']or creation['native_id']is not None):raise AdmissionRefused('CREATION_UNCERTAIN')
    if creation['native_entered']and(not creation['acknowledged']or type(creation['native_id'])is not str or re.fullmatch('[0-9a-f]{64}',creation['native_id'])is None):
        raise AdmissionRefused('CREATION_UNCERTAIN')
    if not creation['native_entered']and(creation['acknowledged']or creation['native_id']is not None):raise AdmissionRefused('CREATION_UNCERTAIN')
    closed(terminal,('invocation','returncode','timed_out','signals','reaped','stdout','stderr','original_error','raised_error'))
    if terminal['invocation']!=observation['producer']['invocation']or terminal['timed_out']is not False or terminal['signals']!=[]or terminal['reaped']is not True or type(terminal['returncode'])is not int:
        raise AdmissionRefused('STAGE_TERMINAL')
    for k in('stdout','stderr'):read_stream(terminal[k],read_file)
    if purpose=='BYTE_CAPABILITY'and control in FAULTS:
        if terminal['returncode']==0 or observation['fault']is None:raise AdmissionRefused('FAULT_PROMOTED')
        fault=closed(observation['fault'],('class','code','errno','quarantined','retirement','raised_error'))
        retirement=loads(read_pin(fault['retirement'],read_file))
        if(fault['quarantined']is not True or retirement.get('status')!='OBSERVED_BOUNDED_FAULT_RETIREMENT_NOT_ACCEPTED'or
           retirement.get('generation')!=cfg['generation']or retirement.get('quarantine_preserved')is not True or
           retirement.get('acceptance')is not False or retirement.get('creation')!=creation or
           retirement.get('primary_class')!=fault['class']or retirement.get('primary_code')!=fault['code']or retirement.get('primary_errno')!=fault['errno']):raise AdmissionRefused('FAULT_RETIREMENT')
        for cmd in commands:
            completion=cmd['completion']
            if completion['state']=='INCOMPLETE':
                closure=loads(read_pin(completion['closure'],read_file))
                joined=[c for c in retirement['commands']if c.get('name')==cmd['name']]
                if len(joined)!=1 or joined[0]!=closure:raise AdmissionRefused('COMMAND_RETIREMENT_JOIN')
            elif cmd['name']+'-fault-closure.json'in rows:
                closure=fact(rows,cmd['name']+'-fault-closure.json',read_file)
                if closure.get('name')!=cmd['name']or closure.get('original_terminal_complete')is not True or closure.get('returncode')!=completion['event']['returncode']:raise AdmissionRefused('COMMAND_RETIREMENT_JOIN')
        if retirement.get('removed_ids')!=([creation['native_id']]if creation['native_entered']else []):raise AdmissionRefused('FAULT_REMOVAL_UNKNOWN')
        if any(r['after']['thread_alive']or r['after']['pending_accepted']or any(c['returncode']is None or c['fault_retired']is not True for c in r['after']['children'])for r in retirement['relays']):raise AdmissionRefused('FAULT_LIVE_OR_UNKNOWN')
        if terminal['raised_error']!=fault['raised_error']:raise AdmissionRefused('FAULT_RAISED_ERROR')
        if terminal['original_error']!={k:fault[k]for k in('class','code','errno')}:raise AdmissionRefused('FAULT_ORIGINAL_ERROR')
        if control in('reset','refused-connect','nonzero-child','broken-pipe','interrupted-recovery'):
            f=fact(rows,'FAULT.json',read_file)
            if f['control']!=control or fault['raised_error']!={'class':'CapabilityRefused','code':'EXPECTED_FAULT_QUARANTINE','errno':None}:raise AdmissionRefused('FAULT_CONTROL')
            ds=fact(rows,'NATIVE-FAULT-BRANCH.json',read_file)
            closed(ds,('control','correlation','child_argv','complete','child_diagnostic','peer_diagnostic','child_returncode','child_source','peer_source'))
            if ds['complete']is not True or ds['control']!=control or ds['child_source']!=inp['binding']['child']or ds['peer_source']!=cfg['peer']or type(ds['child_returncode'])is not int or ds['child_returncode']==0:raise AdmissionRefused('FAULT_CHILD_JOIN')
            native_fault(control,read_stream(ds['child_diagnostic'],read_file),ds['correlation'],read_stream(ds['peer_diagnostic'],read_file),cfg['correlation'])
            argv=[cfg['docker'],'--config',cfg['client_config_root'],'--host',cfg['docker_host'],'exec','-i',creation['native_id'],'/usr/bin/perl','-e',read_pin(inp['binding']['child'],read_file).decode('ascii'),ds['correlation']]
            if ds['child_argv']!=argv:raise AdmissionRefused('FAULT_CHILD_COMMAND')
            if control=='interrupted-recovery':
                cut=fact(rows,'INTERRUPTED-RECOVERY.json',read_file)
                if not cut['actual_live_command_names']or cut['same_original_Popen_objects']is not True or cut['quarantined']is not True:raise AdmissionRefused('INTERRUPTED_CONTROL')
        else:
            expected={'occupied':('CapabilityRefused','EXPECTED_OCCUPIED_QUARANTINE'),'acquisition-failure':('FileNotFoundError','ORIGINAL_NATIVE_ERROR'),'capture-failure':('FileExistsError','ORIGINAL_NATIVE_ERROR'),'stream-acquisition-failure':('FileExistsError','ORIGINAL_NATIVE_ERROR'),'diagnostic-failure':('CapabilityRefused','CAPTURE_BOUND')}
            if(fault['class'],fault['code'])!=expected[control]:raise AdmissionRefused('FAULT_CONTROL')
            names={'occupied':'OCCUPIED.json','acquisition-failure':'ACQUISITION-CUT.json','capture-failure':'CAPTURE-CUT.json',
                   'stream-acquisition-failure':'STREAM-ACQUISITION-CUT.json','diagnostic-failure':'DIAGNOSTIC-CUT.json'}
            f=fact(rows,names[control],read_file)
            required={'occupied':('native_exception_class','OSError'), 'acquisition-failure':('native_exception_class','FileNotFoundError'),
                      'capture-failure':('native_exception_class','FileExistsError'),'stream-acquisition-failure':('native_exception_class','FileExistsError'),
                      'diagnostic-failure':('actual_bytes',4097)}
            k,v=required[control]
            if f.get(k)!=v:raise AdmissionRefused('FAULT_CONTROL')
            if control=='diagnostic-failure'and(f.get('native_returncode')!=0 or f.get('exact_peer_overflow')is not True or fault['code']!='CAPTURE_BOUND'):raise AdmissionRefused('FAULT_DIAGNOSTIC')
            if control=='occupied'and f.get('native_errno')!=errno.EADDRINUSE:raise AdmissionRefused('FAULT_OCCUPIED') # qualified macOS host EADDRINUSE, not image errno
            if control=='acquisition-failure':
                proofs=[c.get('constructor_reaped')for c in retirement['commands']if c.get('constructor_reaped')is not None]
                if len(proofs)!=1 or type(proofs[0])is not dict or fault['errno']!=errno.ENOENT:raise AdmissionRefused('FAULT_CONSTRUCTOR')
                p=proofs[0];source=p['proof']['source']
                if(source['bytes']!=90781 or source['sha256']!='26b3db4e83c14b624f11907ee81f1fc76d54c3bb56617d6888af60c066d21dcd'or p['errno']!=errno.ENOENT or p['filename']!=cfg['captures']+'/absent-acquisition-cwd'or p['branch']!='_execute_child:1989 after waitpid:1952'or p['original_Popen_retained']is not True or p['native_returncode_not_observed']is not True):raise AdmissionRefused('FAULT_CONSTRUCTOR')
                read_pin(p['proof']['independent_door'],read_file)
                read_pin(p['proof']['runtime'],read_file);read_pin(source,read_file)
            if control=='stream-acquisition-failure'and f.get('Popen_entered')is not False:raise AdmissionRefused('FAULT_PRE_ENTRY')
            if control=='capture-failure'and(f.get('observed_returncode')!=0 or fault['class']!='FileExistsError'or f.get('same_exception_retained')is not True or f.get('wait_not_replayed')is not True):raise AdmissionRefused('FAULT_CAPTURE')
        return
    if terminal['returncode']!=0 or terminal['original_error']is not None or observation['fault']is not None or terminal['raised_error']is not None:raise AdmissionRefused('STAGE_NONZERO')
    stage=fact(rows,'STAGE-RESULT.json',read_file)
    if stage['purpose']!=purpose or stage['control']!=control or stage['status']!='OBSERVED_ONLY'or stage['independent_acceptance']is not False or stage['command_events']!=actual_events or any(e is None or e['returncode']!=0 for e in actual_events):raise AdmissionRefused('STAGE_EVENTS')
    if purpose=='STARTUP':
        f=fact(rows,'STARTUP-RESULT.json',read_file)
        if f['terminal']['returncode']!=0:raise AdmissionRefused('STARTUP_NATIVE')
    elif purpose=='SQL_CAPABILITY':
        for name in('SQL-POSITIVE.json','SQL-RESTORED.json'):
            f=fact(rows,name,read_file)
            if f['row']!=[42,'postgres','127.0.0.1']or f['actual_driver']!=cfg['driver']:raise AdmissionRefused('SQL_RESULT')
        if fact(rows,'SQL-NEGATIVE.json',read_file).get('connection_refused')is not True:raise AdmissionRefused('SQL_REFUSAL')
    else:
        f=fact(rows,'BYTE-RESULT.json',read_file);size=cfg['transfer_bytes']
        sent=bytes((i*37+11)%256 for i in range(size));reverse=bytes((i*73+19)%256 for i in range(size))
        if(f['mode']!=peer_mode(control)or f['counts']!=[size,size,size]or
           f['sent_sha256']!=hashlib.sha256(sent).hexdigest()or f['peer_received_sha256']!=f['sent_sha256']or
           f['received_sha256']!=hashlib.sha256(reverse).hexdigest()or f['peer_expected_sha256']!=f['received_sha256']or
           f['peer_terminal']['returncode']!=0 or f['relay']['terminal']is not True or
           any(c['retired']is not True or c['acknowledged']is not True or c['returncode']!=0 for c in f['relay']['children'])):raise AdmissionRefused('BYTE_RESULT')
        events=f['peer_events']
        if type(events)is not list or len(events)!=len(set(events))or set(events)-{'FIRST_READ','FIRST_WRITE','READ_EOF','WRITE_EOF','DELAY_ENTER','DELAY_EXIT'}or not {'READ_EOF','WRITE_EOF'}<=set(events):raise AdmissionRefused('BYTE_EOF_ORDER')
        if size and not {'FIRST_READ','FIRST_WRITE'}<=set(events):raise AdmissionRefused('BYTE_EOF_ORDER')
        if control=='client-first'and size and events.index('READ_EOF')>events.index('FIRST_WRITE'):raise AdmissionRefused('BYTE_EOF_ORDER')
        if control=='server-first'and size and events.index('WRITE_EOF')>events.index('FIRST_READ'):raise AdmissionRefused('BYTE_EOF_ORDER')
        if control=='delayed-reverse'and (not {'DELAY_ENTER','DELAY_EXIT'}<=set(events)or events.index('READ_EOF')>events.index('DELAY_ENTER')or events.index('DELAY_ENTER')>events.index('DELAY_EXIT')or size and events.index('DELAY_EXIT')>events.index('FIRST_WRITE')):raise AdmissionRefused('BYTE_EOF_ORDER')
        if control=='over-queue-slow':
            obs=[c['observations']for c in f['relay']['children']]
            if sum(o['short_writes']for o in obs)<1 or sum(o['input_read_pauses']+o['output_read_pauses']for o in obs)<1:raise AdmissionRefused('BYTE_PRESSURE')
        required={'wrong-owner':'OWNER-CONTROLS.json','wrong-generation':'OWNER-CONTROLS.json','wrong-thread':'OWNER-CONTROLS.json',
                  'live-witness':'OWNER-CONTROLS.json','overlap-stop':'OVERLAP.json','wrong-image':'IDENTITY-CONTROL.json',
                  'wrong-label':'IDENTITY-CONTROL.json','wrong-module-pin':'MODULE-CONTROL.json','occupied-container':'CONTAINER-COLLISION.json'}
        if control in required:
            proof=fact(rows,required[control],read_file)
            if control in('wrong-owner','wrong-generation','wrong-thread','live-witness'):
                codes={'wrong-owner':'WRONG_OWNER','wrong-generation':'WRONG_GENERATION','wrong-thread':'WRONG_OWNER_THREAD','live-witness':'LIVE_WITNESS'}
                if proof.get('restored_participant_join')is not True or proof['results'][control]['code']!=codes[control]:raise AdmissionRefused('PREDICATE_CONTROL')
            elif control=='overlap-stop':
                if proof.get('actual_first_write')is not True or proof.get('writer_alive')is not True or proof['refusal']['code']!='LIVE_WITNESS':raise AdmissionRefused('PREDICATE_CONTROL')
            elif control in('wrong-image','wrong-label'):
                if proof.get('control')!=control or proof.get('same_actual_inspection_restored')is not True or proof['refusal']['code']!='OWNERSHIP_MISMATCH':raise AdmissionRefused('PREDICATE_CONTROL')
            elif control=='wrong-module-pin':
                if proof.get('same_source_bytes_restored')is not True or proof['refusal']['code']!='ADMISSION_PIN':raise AdmissionRefused('PREDICATE_CONTROL')
            elif control=='occupied-container':
                if proof.get('actual_owned_id')!=creation['native_id']or proof.get('only_absence_command_entered')is not True or proof.get('same_created_row_restored')is not True or proof['refusal']['code']!='RESOURCE_OCCUPIED':raise AdmissionRefused('PREDICATE_CONTROL')
        if control=='restored-positive':
            r=loads(read_pin(cfg['restoration'],read_file));read_pin(r['independent_door'],read_file)
            old=loads(read_pin(r['previous_retirement'],read_file))
            if r['new_generation']!=cfg['generation']or r['previous_generation']==cfg['generation']or old['generation']!=r['previous_generation']or old['quarantine_preserved']is not True:raise AdmissionRefused('RESTORATION_JOIN')


def read_stream(value, read_file):
    # A complete empty stream is legal, unlike a positive-size input record.
    closed(value,('path','bytes','sha256'))
    if type(value['bytes'])is not int or value['bytes']<0:raise AdmissionRefused('STREAM_PIN')
    raw=read_file(value['path'])
    if type(raw)is not bytes or len(raw)!=value['bytes']or hashlib.sha256(raw).hexdigest()!=value['sha256']:raise AdmissionRefused('STREAM_PIN')
    return raw


def compatible(bindings, invocations=None):
    first=bindings[0];host={}
    container=first['container_suppliers']
    for b in bindings:
        if any(b[k]!=first[k]for k in COMMON):raise AdmissionRefused('COMMON_TRANSPORT_CHANGED')
        if b['container_suppliers']!=container:raise AdmissionRefused('IMAGE_BOUNDARY_CHANGED')
        for path,r in refs(b['host_closure']).items():
            if path in host and host[path]!=r:raise AdmissionRefused('SHARED_SUPPLIER_CHANGED')
            host[path]=r
    hardened=[b['profile']for b in bindings if b['profile']['kind']=='EXPLICIT_PERL']
    for p in hardened:
        if any(p[k]!=hardened[0][k]for k in PROFILE_FIELDS if k!='command'):raise AdmissionRefused('HARDENED_PROFILE_CHANGED')
    if invocations is not None:
        first=invocations[0]
        for inv in invocations:
            if inv['launcher']['runtime']!=first['launcher']['runtime']:raise AdmissionRefused('STAGE_RUNTIME_CHANGED')
            a=inv['config']['native_env'];b=first['config']['native_env']
            if {k:v for k,v in a.items()if k!='TMPDIR'}!={k:v for k,v in b.items()if k!='TMPDIR'}:raise AdmissionRefused('STAGE_HOST_ENV_CHANGED')
    # Purpose roles are explicitly distinct; final E role is matched to genuine SQL below.
    return host,container


def _operational(record, cfg, read_file):
    closed(record,('schema_version','status','purpose','binding','e_sources','e_host_closure','e_container_suppliers','entries'))
    if type(record['schema_version'])is not int or record['schema_version']!=4 or record['status']!='ROOT_APPROVED_OPERATIONAL'or record['purpose']!='ACT_E_TRANSPORT':raise AdmissionRefused('FINAL_ADMISSION_REFUSED')
    entries=record['entries']
    expected={'STARTUP','SQL_CAPABILITY'}|{'BYTE:'+c for c in CONTROLS}
    if type(entries)is not list or len(entries)!=len(expected):raise AdmissionRefused('FINAL_RESULTS_INCOMPLETE')
    keys=[];bindings=[];invocations=[];sql=None;sql_cfg=None
    for e in entries:
        closed(e,('key','input','invocation','observation','terminal','acceptance'))
        inv=loads(read_pin(e['invocation'],read_file));closed(inv,('config','bootstrap','launcher'))
        inp=loads(read_pin(e['input'],read_file));purpose=inv['config']['purpose'];control=inv['config']['control']
        key=stage_key(purpose,control);keys.append(key)
        if e['key']!=key or inv['bootstrap']!=e['input']:raise AdmissionRefused('FINAL_PURPOSE_JOIN')
        bootstrap(inp,purpose,inv['config'],read_file)
        observed=loads(read_pin(e['observation'],read_file));terminal=loads(read_pin(e['terminal'],read_file))
        if observed['producer']['invocation']!=e['invocation']:raise AdmissionRefused('OBSERVATION_INPUT_IDENTITY')
        check_observation(observed,inv,inp,terminal,read_file)
        accepted=loads(read_pin(e['acceptance'],read_file))
        closed(accepted,('status','key','input','invocation','observation','terminal','independent_door'))
        if accepted['status']!='ROOT_ACCEPTED_STAGE'or any(accepted[k]!=e[k]for k in('key','input','invocation','observation','terminal')):raise AdmissionRefused('FINAL_ACCEPTANCE_JOIN')
        read_pin(accepted['independent_door'],read_file)
        bindings.append(inp['binding']);invocations.append(inv)
        if key=='SQL_CAPABILITY':sql=inp['binding'];sql_cfg=inv['config']
    if set(keys)!=expected or len(keys)!=len(set(keys)):raise AdmissionRefused('FINAL_RESULTS_INCOMPLETE')
    compatible(bindings,invocations)
    if record['binding']!=sql:raise AdmissionRefused('E_SQL_PROFILE_UNEXERCISED')
    # Exact actual E source/closure binding is external to transport behavioral claims.
    if cfg['transport_host_closure']!=record['e_host_closure']or cfg['transport_container_suppliers']!=record['e_container_suppliers']:raise AdmissionRefused('E_CLOSURE_UNBOUND')
    if record['e_container_suppliers']!=sql['container_suppliers']:raise AdmissionRefused('E_CONTAINER_SUPPLIER_CHANGED')
    ehost=refs(record['e_host_closure']);shared,_=compatible(bindings+[record['binding']])
    for path,r in ehost.items():
        read_pin(r,read_file)
        if path in shared and shared[path]!=r:raise AdmissionRefused('E_SUPPLIER_CHANGED')
    if not set(refs(sql['host_closure']))<=set(ehost):raise AdmissionRefused('E_SQL_CLOSURE_MISSING')
    sources=refs(record['e_sources'])
    for r in sources.values():read_pin(r,read_file)
    for role in('admission','relay','child'):
        r=sql['transport_sources'][role]
        if sources.get(r['path'])!=r:raise AdmissionRefused('E_TRANSPORT_SOURCE_CHANGED')
    if {k:v for k,v in cfg['native_env'].items()if k!='TMPDIR'}!={k:v for k,v in sql_cfg['native_env'].items()if k!='TMPDIR'}:raise AdmissionRefused('E_HOST_ENV_CHANGED')
    if cfg['image']!=IMAGE or cfg['storage']['tmpfs']!=sql['profile']['tmpfs']:raise AdmissionRefused('E_STORAGE_CHANGED')
    required={'packages/spine/tests/db_util.py','packages/spine/tests/act0_capture.py','act0_runner.py','act0_relay.py','act0_relay_child.pl','act0_admission.py'}
    if set(sources)!={cfg['source_root']+'/'+p for p in required}:raise AdmissionRefused('E_SOURCE_CLOSURE')
    return read_pin(sql['child'],read_file).decode('ascii')


def operational(record, cfg, read_file):
    try:return _operational(record,cfg,read_file)
    except (KeyError,IndexError,TypeError,ValueError,UnicodeError) as exc:
        raise AdmissionRefused('FINAL_EVIDENCE_SCHEMA') from exc


def final_door_controls(record, cfg, read_file, adverse_records):
    raise AdmissionRefused('HISTORICAL_PR306_CONTROL_SCHEMA; use PR307 consumer witnesses')
