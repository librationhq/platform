"""PR306 closed inputs. Approval is external; no record is approved here."""
import hashlib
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


def binding(value, cfg, read_file):
    closed(value, ('image_chain','executable','child','host_closure','container_env',
                   'profiles','queue_bytes','stderr_bytes','join_seconds'))
    chain = closed(value['image_chain'], ('image','platform','index','manifest','config','layers','source_fact'))
    if chain['image'] != IMAGE or cfg['image'] != IMAGE or chain['platform'] != 'linux/arm64':
        raise AdmissionRefused('ADMISSION_IMAGE')
    for k in ('index','manifest','config','source_fact'): ref(chain[k])
    layers = chain['layers']
    if type(layers) is not list or len(layers) != 15:
        raise AdmissionRefused('ADMISSION_CHAIN')
    for row in layers:
        closed(row, ('compressed_sha256','decoded_sha256','compressed_bytes','decoded_bytes'))
        for k in ('compressed_sha256','decoded_sha256'):
            if type(row[k]) is not str or re.fullmatch('[0-9a-f]{64}',row[k]) is None:
                raise AdmissionRefused('ADMISSION_CHAIN')
        for k in ('compressed_bytes','decoded_bytes'):
            if type(row[k]) is not int or row[k] < 1: raise AdmissionRefused('ADMISSION_CHAIN')
    # This chain is externally reviewed cached integrity, not per-file semantic audit.
    if value['executable'] != PERL: raise AdmissionRefused('ADMISSION_EXECUTABLE')
    raw = read_pin(value['child'],read_file)
    if len(raw) > 8192: raise AdmissionRefused('ADMISSION_CHILD_BOUND')
    program = raw.decode('ascii')
    host = value['host_closure']
    if type(host) is not list or not host or len({ref(v)['path'] for v in host}) != len(host):
        raise AdmissionRefused('ADMISSION_HOST_CLOSURE')
    if cfg['docker'] not in {r['path'] for r in host}:raise AdmissionRefused('ADMISSION_DOCKER_UNBOUND')
    for r in host: read_pin(r,read_file)
    env = value['container_env']
    if type(env) is not list or any(type(s) is not str or '=' not in s or '\0' in s for s in env):
        raise AdmissionRefused('ADMISSION_CONTAINER_ENV')
    names = [s.split('=',1)[0] for s in env]
    if len(names) != len(set(names)) or any(n.startswith(('PERL','LD_','DYLD_')) for n in names):
        raise AdmissionRefused('ADMISSION_STARTUP_HOOK')
    profiles = closed(value['profiles'], ('STARTUP','BYTE_CAPABILITY','SQL_CAPABILITY'))
    for stage,p in profiles.items():
        closed(p, ('user','tmpfs','readonly','entrypoint','cap_drop','security_opt','command'))
        if type(p['user']) is not str or re.fullmatch('[0-9]+:[0-9]+',p['user']) is None:
            raise AdmissionRefused('ADMISSION_USER')
        if type(p['tmpfs']) is not list or not p['tmpfs'] or any(type(v) is not str or not v.startswith('/') or '..' in v.split('/') or ':' in v for v in p['tmpfs']):
            raise AdmissionRefused('ADMISSION_STORAGE')
        if '/var/lib/postgresql'not in p['tmpfs']or len(p['tmpfs']) != len(set(p['tmpfs'])) or type(p['readonly']) is not bool:
            raise AdmissionRefused('ADMISSION_STORAGE')
        if p['cap_drop'] != ['ALL'] or p['security_opt'] != ['no-new-privileges']:
            raise AdmissionRefused('ADMISSION_SECURITY')
        if type(p['command']) is not list or any(type(v) is not str or '\0' in v for v in p['command']):
            raise AdmissionRefused('ADMISSION_COMMAND')
        if stage != 'SQL_CAPABILITY' and p['entrypoint'] != '/usr/bin/perl':
            raise AdmissionRefused('ADMISSION_ENTRYPOINT')
        if stage == 'SQL_CAPABILITY' and p['entrypoint'] != 'docker-entrypoint.sh':
            raise AdmissionRefused('ADMISSION_ENTRYPOINT')
    if type(value['queue_bytes']) is not int or value['queue_bytes'] != 65536:
        raise AdmissionRefused('ADMISSION_QUEUE')
    if type(value['stderr_bytes']) is not int or value['stderr_bytes'] != 4096:
        raise AdmissionRefused('ADMISSION_STDERR')
    n = value['join_seconds']
    if type(n) not in (int,float) or not math.isfinite(n) or n <= 0:
        raise AdmissionRefused('ADMISSION_JOIN')
    return program


def bootstrap(record, purpose, cfg, read_file):
    closed(record, ('schema_version','status','purpose','binding','operation'))
    if (type(record['schema_version']) is not int or record['schema_version'] != 3 or
            record['status'] != 'ROOT_APPROVED_BOOTSTRAP' or record['purpose'] != purpose or purpose not in PURPOSES):
        raise AdmissionRefused('BOOTSTRAP_REFUSED')
    op = closed(record['operation'], ('source_manifest','resources','captures','bounds','literal_commands','review'))
    ref(op['source_manifest']);ref(op['review'])
    resources=closed(op['resources'],('container','port','run_id','generation','correlation','control'))
    captures=closed(op['captures'],('task_root','captures','client_config_root'))
    if any(resources[k]!=cfg[k]for k in resources)or any(captures[k]!=cfg[k]for k in captures)or op['bounds']!=cfg['bounds']:
        raise AdmissionRefused('BOOTSTRAP_ACTUAL_BINDING')
    read_pin(op['source_manifest'],read_file);read_pin(op['review'],read_file)
    if type(op['bounds']) is not dict or type(op['literal_commands']) is not list or not op['literal_commands']:
        raise AdmissionRefused('BOOTSTRAP_OPERATION_UNBOUND')
    for command in op['literal_commands']:
        closed(command,('name','argv','env','cwd'))
        expected_cwd=cfg['captures']+'/absent-acquisition-cwd'if cfg['control']=='acquisition-failure'else cfg['task_root']
        if type(command['argv'])is not list or command['env']!=cfg['native_env']or command['cwd']!=expected_cwd:
            raise AdmissionRefused('BOOTSTRAP_COMMAND_BINDING')
    return binding(record['binding'],cfg,read_file)


def operational(record, cfg, read_file):
    closed(record, ('schema_version','status','purpose','binding','results'))
    if (type(record['schema_version']) is not int or record['schema_version'] != 3 or
            record['status'] != 'ROOT_APPROVED_OPERATIONAL' or record['purpose'] != 'ACT_E_TRANSPORT'):
        raise AdmissionRefused('FINAL_ADMISSION_REFUSED')
    program = binding(record['binding'],cfg,read_file)
    subject = hashlib.sha256(json.dumps(record['binding'],sort_keys=True,separators=(',',':')).encode()).hexdigest()
    results = closed(record['results'], ('startup','bytes_faults','sql'))
    required = {'startup':('STARTUP',()), 'bytes_faults':('BYTE_CAPABILITY',CONTROLS),
                'sql':('SQL_CAPABILITY',('genuine-positive','refused-connection','restored-positive'))}
    for kind,r in results.items():
        observed = loads(read_pin(r,read_file))
        closed(observed, ('status','purpose','binding_sha256','controls','independent_door','limitations'))
        purpose, controls = required[kind]
        if (observed['status'] != 'ROOT_ACCEPTED_RESULT' or observed['purpose'] != purpose or
                observed['binding_sha256'] != subject or observed['controls'] != list(controls)):
            raise AdmissionRefused('FINAL_RESULTS_INCOMPLETE')
        read_pin(observed['independent_door'],read_file)
        if type(observed['limitations']) is not list: raise AdmissionRefused('FINAL_RESULT_SCHEMA')
    return program


def final_door_controls(record, cfg, read_file, adverse_records):
    """Future qualification with independently prepared closed final records.
    The three adverse records are pinned source inputs, not fabricated exceptions
    or edits of accepted doors. No root/different-checker acceptance is issued.
    """
    closed(adverse_records,('missing','wrong-size','wrong-hash'))
    operational(record,cfg,read_file)
    good=loads(read_pin(record['results']['startup'],read_file))['independent_door']
    raw=read_pin(good,read_file);facts=[]
    for name,entry in adverse_records.items():
        candidate=loads(read_pin(entry,read_file))
        expected=dict(record,results=dict(record['results'],startup=candidate.get('results',{}).get('startup')))
        if candidate!=expected:raise AdmissionRefused('FINAL_DOOR_CONTROL_SETUP')
        observed=loads(read_pin(record['results']['startup'],read_file))
        altered=loads(read_pin(candidate['results']['startup'],read_file))
        bad=ref(altered.get('independent_door'))
        if altered!=dict(observed,independent_door=bad):raise AdmissionRefused('FINAL_DOOR_CONTROL_SETUP')
        if(name=='missing'and(bad['path']==good['path']or bad['bytes']!=good['bytes']or bad['sha256']!=good['sha256'])or
           name=='wrong-size'and bad!=dict(good,bytes=good['bytes']+1)or
           name=='wrong-hash'and bad!=dict(good,sha256=('0'if good['sha256'][0]!='0'else '1')+good['sha256'][1:])):
            raise AdmissionRefused('FINAL_DOOR_CONTROL_SETUP')
        try:operational(candidate,cfg,read_file)
        except (FileNotFoundError,AdmissionRefused) as exc:
            if(name=='missing'and not isinstance(exc,FileNotFoundError)or
               name!='missing'and(not isinstance(exc,AdmissionRefused)or str(exc)!='ADMISSION_PIN')):raise
            facts.append({'case':name,'actual_exception_class':type(exc).__name__,'record':entry})
        else:raise AdmissionRefused('FINAL_DOOR_CONTROL_ACCEPTED')
        if read_pin(good,read_file)!=raw:raise AdmissionRefused('FINAL_DOOR_RESTORATION')
        operational(record,cfg,read_file)
    return {'controls':facts,'same_independent_bytes_restored':True,'acceptance':False}
