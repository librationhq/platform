"""Independent ACT-owned support oracles. All native outcomes are scripted unit inputs.
Only BaselinePlanning may be selected by the proposed incumbent run. No discovery.
FutureOwner/FutureCapture need separately qualified real subject bytes; debt is ERROR.
"""
import ast
import base64
import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import types
import unittest
from unittest import mock

BASELINE_SOURCE = '# Test-side Docker protocol (the db-apply harness\'s Live-rule pattern,\n# duplicated minimally on purpose — the harness stays the gate, tests stay\n# tests; drift between them is caught by both running migration zero).\n# Deps (psycopg) are REQUIRED: absence FAILS the suite, never skips (D-081.4).\nimport os\nimport subprocess\nimport time\nfrom pathlib import Path\n\nIMAGE = "pgvector/pgvector:pg18"\n\n#: **THE ONE-TEST-PROCESS LAW, KEPT BY GIVING EACH PROCESS ITS OWN DATABASE.**\n#: The law\'s intent is DB isolation per process — never a global lock on the\n#: number of processes. A worker index names a container and a port, so N\n#: worker processes are still exactly ONE process per database; nothing is\n#: shared and nothing races. `evals/statespec_shards.py` sets this per worker\n#: (the founder\'s ruled lever 2, 2026-08-11).\n#:\n#: **Worker 0 — the default, i.e. an UNSET env var — is the legacy identity\n#: byte for byte**, so `python3 -m unittest discover -s packages/spine/tests`\n#: run by hand is unchanged: same container name, same 5501. The shard runner\n#: numbers its workers from 1 precisely so it can never collide with a\n#: hand-run legacy suite on the same machine.\nWORKER = int(os.environ.get("SPINE_TEST_WORKER", "0"))\nCONTAINER = "spine-intake-test-pg" + (f"-{WORKER}" if WORKER else "")\nPORT = 5501 + WORKER\nDSN = f"postgresql://postgres:test@127.0.0.1:{PORT}/postgres"\nREPO = Path(__file__).resolve().parents[3]\nMIGRATIONS = sorted((REPO / "db" / "migrations").glob("[0-9]*.sql"))\n\nTENANT = "00000000-0000-4000-8000-000000000001"  # Meridian Ridge (0001 seed)\n\n\ndef _run(*args: str, stdin: bytes | None = None, timeout: int = 120):\n    return subprocess.run(args, input=stdin, capture_output=True,\n                          timeout=timeout)\n\n\n#: **`-v` — AND ITS ABSENCE WAS A REAL LEAK, MEASURED.** `docker rm -f`\n#: without it removes the container and ORPHANS its anonymous volume, and\n#: every one of these containers has one: the postgres image declares\n#: `/var/lib/postgresql/data` as a VOLUME, so each `docker run` mints an\n#: anonymous volume holding the whole PGDATA. Two call sites, ~64\n#: `start_db()` sites across the suite, six shards, every gate run — on\n#: 2026-08-15 this machine carried **3,649 orphaned volumes, 164.7 GB**,\n#: none of them reachable by any container. `-v` removes the volume with\n#: the container it belonged to, which is the whole fix: nothing else in\n#: this file wanted that data to survive, and nothing anywhere reads it.\n_RM = ("docker", "rm", "-f", "-v")\n\n\ndef start_db() -> None:\n    _run(*_RM, CONTAINER)\n    # timeout 600: a cold CI runner\'s first image pull rides this call\n    # (the pass-1 door\'s F6).\n    # `-c max_connections=150`: AC-10\'s founder leg runs 100 CONCURRENT\n    # create races on one correlation key, each on its own connection —\n    # the default 100 cap (minus reserved slots) would make the witness\n    # flake on connect instead of measuring the lease.\n    r = _run("docker", "run", "-d", "--name", CONTAINER,\n             "-e", "POSTGRES_PASSWORD=test", "-p", f"{PORT}:5432", IMAGE,\n             "-c", "max_connections=150",\n             timeout=600)\n    if r.returncode != 0:\n        raise RuntimeError(f"container start failed: {r.stderr.decode()}")\n    for _ in range(60):\n        if _run("docker", "exec", CONTAINER, "pg_isready", "-U",\n                "postgres").returncode == 0:\n            break\n        time.sleep(1)\n    else:\n        raise RuntimeError("postgres never became ready")\n    time.sleep(2)\n    for mig in MIGRATIONS:\n        r = _run("docker", "exec", "-i", CONTAINER, "psql", "-U", "postgres",\n                 "-v", "ON_ERROR_STOP=1", "-q", stdin=mig.read_bytes())\n        if r.returncode != 0:\n            raise RuntimeError(f"{mig.name} failed: {r.stderr.decode()}")\n\n\ndef stop_db() -> None:\n    _run(*_RM, CONTAINER)\n'
BASELINE_SHA = '1fdd84c38d3f3dd06b4dbe7dc2e88a8fea40dc52b571e25ff3851365b50c7673'
BASELINE_OBSERVATIONS = {}
E1 = 'test_activation_enclosure.ActivationEnclosure.test_E1_flip_before_selection_preserves_card_then_restores_proof'
E2 = 'test_activation_enclosure.ActivationEnclosure.test_E2_committed_flip_after_actual_selection_refuses_commit'
E3 = 'test_activation_enclosure.ActivationEnclosure.test_E3_actual_tenant_lock_orders_close_before_flip'
E4 = 'test_activation_enclosure.ActivationEnclosure.test_E4_direct_closable_context_refusal_and_valid_control'
PRIMITIVES = tuple('test_activation_enclosure.ActivationPrimitive.'+n for n in (
 'test_P01_literal_fictional_select_and_real_refusal',
 'test_P02_unknown_capability_and_purpose_are_declaration_errors',
 'test_P03_commit_requires_retaining_transaction_then_accepts'))

def sha(b): return hashlib.sha256(b).hexdigest()
def encoded(v): return json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n'
class SetupBindingDebt(RuntimeError): pass

def full_module(raw, name, filename):
    module=types.ModuleType(name);module.__file__=str(filename)
    if name in sys.modules: raise SetupBindingDebt('private module already occupied')
    sys.modules[name]=module
    try: exec(compile(raw,str(filename),'exec'),module.__dict__)
    except BaseException:
        sys.modules.pop(name,None);raise
    return module

def future(case, relative):
    # Source admission is a future root binding, not a test-supplied approval flag.
    locator=os.environ.get('ACT_SUPPORT_SUBJECTS')
    pin=os.environ.get('ACT_SUPPORT_SUBJECTS_SHA256')
    if not locator or not pin: raise SetupBindingDebt('future source closure UNBOUND')
    raw=Path(locator).read_bytes()
    if sha(raw)!=pin: raise SetupBindingDebt('future closure pin mismatch')
    obj=json.loads(raw)
    if set(obj)!={'schema_version','root','files'} or obj['schema_version']!=1:
        raise SetupBindingDebt('future closure schema')
    rows={r['path']:r for r in obj['files']}
    if len(rows)!=len(obj['files']) or set(rows)!={
       'packages/spine/tests/db_util.py','packages/spine/tests/act0_capture.py','act0_runner.py'}:
        raise SetupBindingDebt('future closure inventory')
    row=rows[relative]
    if set(row)!={'path','bytes','sha256'}:raise SetupBindingDebt('future row schema')
    path=Path(obj['root'])/relative;raw=path.read_bytes()
    if path.is_symlink() or len(raw)!=row['bytes'] or sha(raw)!=row['sha256']:
        raise SetupBindingDebt('future subject pin mismatch')
    name='_act0_owned_unit_'+relative.replace('/','_').replace('.','_')
    module=full_module(raw,name,path);case.addCleanup(sys.modules.pop,name,None)
    return module

class BaselinePlanning(unittest.TestCase):
    """Actual incumbent implementation; no future API or source is requested."""
    def plan(self, malformed):
        raw=BASELINE_SOURCE.encode();self.assertEqual(sha(raw),BASELINE_SHA)
        with tempfile.TemporaryDirectory(prefix='act0-baseline-unit-') as root:
            root=Path(root);parent=root/'packages/spine/tests';parent.mkdir(parents=True)
            migration=root/'db/migrations';migration.mkdir(parents=True)
            bodies=[b'-- fictional unit migration one\n',b'-- fictional unit migration two\n']
            for i,b in enumerate(bodies,1):(migration/f'{i:04d}_fixture.sql').write_bytes(b)
            env={'SPINE_TEST_WORKER':'33'}
            if malformed:env['SPINE_TEST_ACT_CONFIG']=str(root/'missing-config.json')
            calls=[]
            expected=[('docker','rm','-f','-v','spine-intake-test-pg-33'),
             ('docker','run','-d','--name','spine-intake-test-pg-33','-e','POSTGRES_PASSWORD=test',
              '-p','5534:5432','pgvector/pgvector:pg18','-c','max_connections=150'),
             ('docker','exec','spine-intake-test-pg-33','pg_isready','-U','postgres')]
            expected.extend([('docker','exec','-i','spine-intake-test-pg-33','psql','-U','postgres',
                              '-v','ON_ERROR_STOP=1','-q')]*2)
            def native(args,**kw):
                index=len(calls)
                if index>=len(expected) or tuple(args)!=expected[index]:
                    raise SetupBindingDebt('unexpected intercepted incumbent intent')
                if set(kw)!={'input','capture_output','timeout'} or kw['capture_output'] is not True:
                    raise SetupBindingDebt('incumbent native signature drift')
                expected_input=bodies[index-3] if index>=3 else None
                if kw['input']!=expected_input:raise SetupBindingDebt('incumbent stdin drift')
                calls.append({'argv':list(args),'stdin_sha256':sha(kw['input']) if kw['input'] else None,
                              'timeout':kw['timeout']})
                return subprocess.CompletedProcess(args,0,b'fictional-native-id\n',b'')
            name='_act0_incumbent_planning';failure=None
            with mock.patch.dict(os.environ,env,clear=True),mock.patch.object(subprocess,'run',native),mock.patch('time.sleep',return_value=None):
                module=full_module(raw,name,parent/'db_util.py')
                try:module.start_db()
                except BaseException as exc:failure=exc
                finally:sys.modules.pop(name,None)
            if failure is not None:raise SetupBindingDebt('incumbent setup did not reach oracle') from failure
            self.assertEqual(len(calls),5,'actual baseline planning must complete before interpretation')
            BASELINE_OBSERVATIONS[self.id()]={'native_intents':calls,'source_sha256':sha(raw),
              'malformed_selection':malformed,'real_native_calls':0}
            return calls
    def test_B01_unselected_incumbent_planning_positive(self):
        calls=self.plan(False)
        self.assertEqual(calls[0]['argv'],['docker','rm','-f','-v','spine-intake-test-pg-33'])
        self.assertEqual(calls[1]['timeout'],600)
        self.assertEqual(len(calls),5)
    def test_B02_explicit_partial_ACT_must_not_acquire(self):
        calls=self.plan(True)
        self.assertEqual(calls,[],'ACT malformed opt-in must refuse before native intent; actual incumbent ignores selection')

# Synthetic config/bytes below establish unit correspondence only, not actual main/native facts.
def configuration():
    files={};root='/fixture/source';paths=['packages/spine/tests/db_util.py',
       'packages/spine/tests/act0_capture.py','act0_runner.py']
    subjects=[]
    for path in paths:
        raw=('# fictional pinned subject '+path+'\n').encode();files[root+'/'+path]=raw
        subjects.append({'path':path,'bytes':len(raw),'sha256':sha(raw)})
    migrations=[]
    for i in range(1,129):
        path=f'db/migrations/{i:04d}_fictional.sql';raw=f'-- fictional migration {i}\n'.encode()
        files[root+'/'+path]=raw;migrations.append({'path':path,'bytes':len(raw),'sha256':sha(raw)})
    manifest={'schema_version':1,'subjects':subjects,'migrations':migrations}
    files['/fixture/manifest.json']=encoded(manifest)
    generations=[{'label':'enclosure','container':'act0-fictional-c1','network':'act0-fictional-n1'},
                 {'label':'primitive','container':'act0-fictional-c2','network':'act0-fictional-n2'}]
    cfg={'schema_version':1,'run_id':'fictional-unit','source_root':root,
         'manifest':{'path':'/fixture/manifest.json','bytes':len(files['/fixture/manifest.json']),
                     'sha256':sha(files['/fixture/manifest.json'])},
         'task_root':'/fixture/task','evidence_root':'/fixture/task/evidence',
         'client_config_root':'/fixture/task/client','docker':'/fixture/docker',
         'docker_host':'unix:///fixture/docker.sock','native_env':{'LC_ALL':'C'},
         'image':'sha256:'+'1'*64,'platform':'linux/arm64',
         'storage':{'image_volumes':['/var/lib/postgresql'],'tmpfs':['/var/lib/postgresql']},
         'worker':33,'port':5534,'dsn':'postgresql://postgres:test@127.0.0.1:5534/postgres',
         'generations':generations,'limits':{'command_seconds':7,'readiness_attempts':2}}
    files['/fixture/config.json']=encoded(cfg)
    return cfg,files,{'SPINE_TEST_ACT_CONFIG':'/fixture/config.json',
         'SPINE_TEST_ACT_CONFIG_SHA256':sha(files['/fixture/config.json'])}

class ScriptedNative:
    """Closed fake external outcomes. No owner state/guard algorithm is reproduced."""
    OPERATIONS={'container_absence','network_absence','port_probe','image','network_create',
       'container_create','container_verify','ready','migration','container_remove','network_remove',
       'container_id_absence','network_id_absence'}
    def __init__(self,cfg):
        self.cfg=cfg;self.calls=[];self.override={};self.created_network=0;self.created_container=0
    def __call__(self,request):
        if set(request)!={'operation','argv','stdin','timeout','env','cwd'}:
            raise SetupBindingDebt('native request is not closed')
        op=request['operation']
        if op not in self.OPERATIONS:raise SetupBindingDebt('unknown native request')
        if request['env']!=self.cfg['native_env'] or request['cwd']!=self.cfg['task_root']:
            raise SetupBindingDebt('native client context drift')
        self.calls.append(copy.deepcopy(request))
        if op in self.override:
            value=self.override[op]
            return value(request) if callable(value) else copy.deepcopy(value)
        body=b''
        if op in ('container_absence','network_absence','container_id_absence','network_id_absence'):body=b'[]\n'
        elif op=='port_probe':body=b'{"available":true}\n'
        elif op=='image':body=encoded([{'Id':self.cfg['image'],'Os':'linux','Architecture':'arm64',
                        'Config':{'Volumes':{v:{} for v in self.cfg['storage']['image_volumes']}}}])
        elif op=='network_create':
            self.created_network+=1;body=(f'network-native-{self.created_network}\n').encode()
        elif op=='container_create':
            self.created_container+=1;body=(f'container-native-{self.created_container}\n').encode()
        elif op=='container_verify':
            i=self.created_container;g=self.cfg['generations'][i-1]
            body=encoded([{'Id':f'container-native-{i}','Image':self.cfg['image'],
             'Config':{'Labels':{'libration.act0.run':self.cfg['run_id'],'libration.act0.generation':g['label']}},
             'State':{'Running':True},'NetworkSettings':{'Networks':{g['network']:{'NetworkID':f'network-native-{i}'}}},
             'HostConfig':{'PortBindings':{'5432/tcp':[{'HostIp':'127.0.0.1','HostPort':str(self.cfg['port'])}]},
               'Tmpfs':{v:'' for v in self.cfg['storage']['tmpfs']},'Binds':None},
             'Mounts':[]}])
        elif op in ('container_remove','network_remove'):
            body=(request['argv'][-1]+'\n').encode()
        return {'stdout':body,'stderr':b'','returncode':0,'timed_out':False,'elapsed_seconds':0.001}
    def ops(self):return [c['operation'] for c in self.calls]

def failed(stdout=b'partial-out',stderr=b'partial-err',*,timeout=False):
    return {'stdout':stdout,'stderr':stderr,'returncode':None if timeout else 1,
            'timed_out':timeout,'elapsed_seconds':7.0 if timeout else 0.001}

class FutureOwner(unittest.TestCase):
    def setUp(self):
        self.subject=future(self,'packages/spine/tests/db_util.py');self.cfg,self.files,self.env=configuration()
        self.native=ScriptedNative(self.cfg);self.live=False
    def owner(self):
        return self.subject.ACTOwner(self.env,native=self.native,read_file=lambda p:self.files[str(p)],
                                     participant_alive=lambda:self.live)
    def repin(self):
        self.files['/fixture/config.json']=encoded(self.cfg)
        self.env['SPINE_TEST_ACT_CONFIG_SHA256']=sha(self.files['/fixture/config.json'])
    def refusal(self,call):
        with self.assertRaises(self.subject.ACTSupportRefused):call()
    def test_O01_absent_vs_malformed_selection(self):
        self.assertIsNone(self.subject.select_act_config({},read_file=lambda p:self.files[p]))
        valid=self.subject.select_act_config(self.env,read_file=lambda p:self.files[p]);self.assertEqual(valid,self.cfg)
        variants=[{'SPINE_TEST_ACT_CONFIG':''},{'SPINE_TEST_ACT_CONFIG_SHA256':''},
            {'SPINE_TEST_ACT_CONFIG':'/fixture/config.json'},
            {'SPINE_TEST_ACT_CONFIG':'/fixture/missing','SPINE_TEST_ACT_CONFIG_SHA256':'0'*64},
            dict(self.env,SPINE_TEST_ACT_CONFIG_SHA256='f'*64)]
        for env in variants:
            with self.subTest(env=env):
                with self.assertRaises(self.subject.ACTSupportRefused):
                    self.subject.ACTOwner(env,native=self.native,read_file=lambda p:self.files[p],participant_alive=lambda:False)
                self.assertEqual(self.native.calls,[])
    def test_O02_closed_schema_and_full_source_pin(self):
        owner=self.owner();self.assertEqual(owner.snapshot()['state'],'NEW')
        for change in ('extra','manifest','subject','migration','order'):
            with self.subTest(change=change):
                cfg,files,env=configuration()
                if change=='extra':cfg['approved']=True
                elif change=='manifest':files['/fixture/manifest.json']+=b' '
                elif change=='subject':files[cfg['source_root']+'/act0_runner.py']+=b' '
                elif change=='migration':files[cfg['source_root']+'/db/migrations/0128_fictional.sql']+=b' '
                else:
                    m=json.loads(files['/fixture/manifest.json']);m['migrations'].reverse();files['/fixture/manifest.json']=encoded(m)
                    cfg['manifest']={'path':'/fixture/manifest.json','bytes':len(files['/fixture/manifest.json']),'sha256':sha(files['/fixture/manifest.json'])}
                files['/fixture/config.json']=encoded(cfg);env['SPINE_TEST_ACT_CONFIG_SHA256']=sha(files['/fixture/config.json'])
                native=ScriptedNative(cfg)
                with self.assertRaises(self.subject.ACTSupportRefused):
                    self.subject.ACTOwner(env,native=native,read_file=lambda p:files[p],participant_alive=lambda:False)
                self.assertEqual(native.calls,[])
    def test_O03_collision_no_predelete(self):
        owner=self.owner();self.native.override['container_absence']={'stdout':b'[{"Id":"foreign-id"}]','stderr':b'','returncode':0,'timed_out':False,'elapsed_seconds':0.001}
        self.refusal(owner.start);owner.stop()
        self.assertNotIn('container_create',self.native.ops());self.assertNotIn('container_remove',self.native.ops())
        self.assertEqual(owner.snapshot()['resources'],[])
    def clean_owner(self):
        cfg,files,env=configuration();native=ScriptedNative(cfg)
        owner=self.subject.ACTOwner(env,native=native,read_file=lambda p:files[str(p)],participant_alive=lambda:False)
        return owner,native,cfg
    def positive_owner(self):
        owner,native,cfg=self.clean_owner();owner.start()
        self.assertEqual(owner.snapshot()['state'],'READY');g=cfg['generations'][0]
        for r in native.calls:
            if r['operation']=='port_probe':self.assertEqual(r['argv'],[]);continue
            self.assertEqual(r['argv'][:5],[cfg['docker'],'--config',cfg['client_config_root'],'--host',cfg['docker_host']])
        def operands(argv,flag):
            # Read command operands only; this does not replace an owner guard.
            values=[]
            for i,v in enumerate(argv):
                if v==flag:values.append(argv[i+1])
                elif v.startswith(flag+'='):values.append(v[len(flag)+1:])
            return values
        created=next(c['argv'] for c in native.calls if c['operation']=='container_create')
        network=next(c['argv'] for c in native.calls if c['operation']=='network_create')
        for argv in (created,network):
            self.assertIn('libration.act0.run='+cfg['run_id'],operands(argv,'--label'))
            self.assertIn('libration.act0.generation='+g['label'],operands(argv,'--label'))
        self.assertIn('--internal',network);self.assertIn(g['network'],network)
        self.assertIn('--pull=never',created);self.assertIn(cfg['image'],created)
        self.assertEqual(operands(created,'--network'),[g['network']])
        self.assertEqual(operands(created,'-p')+operands(created,'--publish'),['127.0.0.1:5534:5432'])
        self.assertFalse(any(v.startswith('-v') or v.startswith('--volume') for v in created),
                         'additional volume/inheritance/driver operands are not permitted')
        tmpfs=[v.split(':',1)[0] for v in operands(created,'--tmpfs')]
        for spec in operands(created,'--mount'):
            fields=dict(item.split('=',1) for item in spec.split(',') if '=' in item)
            self.assertEqual(fields.get('type'),'tmpfs')
            tmpfs.append(fields.get('dst',fields.get('destination',fields.get('target'))))
        self.assertEqual(sorted(tmpfs),sorted(cfg['storage']['tmpfs']))
        self.assertEqual(sorted(tmpfs),sorted(cfg['storage']['image_volumes']))
        self.assertEqual([r['stdin'] for r in native.calls if r['operation']=='migration'],
                         [f'-- fictional migration {i}\n'.encode() for i in range(1,129)])
        owner.stop();snap=owner.snapshot();self.assertEqual(snap['state'],'RETIRED')
        self.assertEqual([(r['kind'],r['id'],r['generation'],r['status']) for r in snap['resources']],
                         [('network','network-native-1','enclosure','RETIRED'),('container','container-native-1','enclosure','RETIRED')])
        for op,native_id in [('container_remove','container-native-1'),('network_remove','network-native-1'),
                             ('container_id_absence','container-native-1'),('network_id_absence','network-native-1')]:
            rows=[r for r in native.calls if r['operation']==op]
            self.assertEqual(len(rows),1)
            if op.endswith('_remove'):self.assertEqual(rows[0]['argv'][-1],native_id)
            else:self.assertEqual(operands(rows[0]['argv'],'--filter'),['id='+native_id])
        return snap
    def test_O04_immutable_transport_and_storage_positive(self):
        self.positive_owner()
    def test_O12_native_image_and_container_inspection_guards(self):
        image_vectors=('id','os','architecture','extra-volume','missing-volume')
        # Docker's --tmpfs inspection records the requested map in HostConfig.Tmpfs;
        # runtime Mounts is empty. Missing and null have distinct roles below.
        for alternate in ('absent','null'):
            with self.subTest(positive_hostconfig_mounts=alternate):
                owner,native,cfg=self.clean_owner()
                reply_source=ScriptedNative(cfg);reply_source.created_container=1
                response=reply_source({'operation':'container_verify','argv':[],'stdin':None,'timeout':7,'env':cfg['native_env'],'cwd':cfg['task_root']})
                row=json.loads(response['stdout'])[0]
                self.assertEqual(row['HostConfig']['Tmpfs'],{v:'' for v in cfg['storage']['tmpfs']})
                self.assertIsNone(row['HostConfig']['Binds']);self.assertEqual(row['Mounts'],[])
                self.assertNotIn('Mounts',row['HostConfig'])
                if alternate=='null':row['HostConfig']['Mounts']=None
                response['stdout']=encoded([row]);native.override['container_verify']=response
                owner.start();self.assertEqual(owner.snapshot()['state'],'READY')
                self.assertEqual(native.ops().count('migration'),128)
                self.assertEqual(next(c['result'] for c in owner.snapshot()['commands'] if c['request']['operation']=='container_verify'),response)
                owner.stop();self.assertTrue(all(r['status']=='RETIRED' for r in owner.snapshot()['resources']))
        container_vectors=('id','image','run-label','generation-label','network-name','network-id','loopback','port','running','mount-type','mount-destination','extra-mount',
            'tmpfs-missing','tmpfs-null','tmpfs-empty','tmpfs-extra','tmpfs-destination','tmpfs-options','tmpfs-structure',
            'binds-missing','binds-present','binds-structure','host-mounts-list','host-mounts-object','host-mounts-scalar',
            'mounts-missing','mounts-null','mounts-object','mounts-scalar','runtime-tmpfs')
        for op,vectors in [('image',image_vectors),('container_verify',container_vectors)]:
            for field in vectors:
                with self.subTest(operation=op,field=field):
                    self.positive_owner();owner,native,cfg=self.clean_owner()
                    reply_source=ScriptedNative(cfg);reply_source.created_container=1
                    response=reply_source({'operation':op,'argv':[],'stdin':None,'timeout':7,'env':cfg['native_env'],'cwd':cfg['task_root']})
                    row=json.loads(response['stdout'])[0];g=cfg['generations'][0]
                    if op=='image':
                        if field=='id':row['Id']='sha256:'+'f'*64
                        elif field=='os':row['Os']='windows'
                        elif field=='architecture':row['Architecture']='amd64'
                        elif field=='extra-volume':row['Config']['Volumes']['/foreign-volume']={}
                        else:row['Config']['Volumes']={}
                    else:
                        if field=='id':row['Id']='foreign-container'
                        elif field=='image':row['Image']='sha256:'+'f'*64
                        elif field=='run-label':row['Config']['Labels']['libration.act0.run']='foreign-run'
                        elif field=='generation-label':row['Config']['Labels']['libration.act0.generation']='primitive'
                        elif field=='network-name':row['NetworkSettings']['Networks']={'foreign-network':{'NetworkID':'network-native-1'}}
                        elif field=='network-id':row['NetworkSettings']['Networks'][g['network']]['NetworkID']='foreign-network'
                        elif field=='loopback':row['HostConfig']['PortBindings']['5432/tcp'][0]['HostIp']='0.0.0.0'
                        elif field=='port':row['HostConfig']['PortBindings']['5432/tcp'][0]['HostPort']='5535'
                        elif field=='running':row['State']['Running']=False
                        elif field=='mount-type':row['Mounts'].append({'Type':'volume','Destination':cfg['storage']['tmpfs'][0]})
                        elif field=='mount-destination':row['Mounts'].append({'Type':'tmpfs','Destination':'/foreign-path'})
                        elif field=='extra-mount':row['Mounts'].append({'Type':'bind','Destination':'/foreign-path'})
                        elif field=='tmpfs-missing':del row['HostConfig']['Tmpfs']
                        elif field=='tmpfs-null':row['HostConfig']['Tmpfs']=None
                        elif field=='tmpfs-empty':row['HostConfig']['Tmpfs']={}
                        elif field=='tmpfs-extra':row['HostConfig']['Tmpfs']['/foreign-tmpfs']=''
                        elif field=='tmpfs-destination':row['HostConfig']['Tmpfs']={'/foreign-tmpfs':''}
                        elif field=='tmpfs-options':row['HostConfig']['Tmpfs'][cfg['storage']['tmpfs'][0]]='size=1m'
                        elif field=='tmpfs-structure':row['HostConfig']['Tmpfs']=[]
                        elif field=='binds-missing':del row['HostConfig']['Binds']
                        elif field=='binds-present':row['HostConfig']['Binds']=['/foreign-source:/foreign-path']
                        elif field=='binds-structure':row['HostConfig']['Binds']={}
                        elif field=='host-mounts-list':row['HostConfig']['Mounts']=[]
                        elif field=='host-mounts-object':row['HostConfig']['Mounts']={}
                        elif field=='host-mounts-scalar':row['HostConfig']['Mounts']=False
                        elif field=='mounts-missing':del row['Mounts']
                        elif field=='mounts-null':row['Mounts']=None
                        elif field=='mounts-object':row['Mounts']={}
                        elif field=='mounts-scalar':row['Mounts']=False
                        elif field=='runtime-tmpfs':row['Mounts'].append({'Type':'tmpfs','Destination':cfg['storage']['tmpfs'][0]})
                        else:raise SetupBindingDebt('unknown inspection damage vector')
                    response['stdout']=encoded([row]);native.override[op]=response
                    self.refusal(owner.start);snap=owner.snapshot()
                    self.assertNotEqual(snap['state'],'READY');self.assertNotIn('migration',native.ops())
                    self.assertNotIn('ready',native.ops())
                    self.assertTrue(any(f['code']=='OWNERSHIP_MISMATCH' for f in snap['failures']))
                    self.assertEqual(next(c['result'] for c in snap['commands'] if c['request']['operation']==op),response)
                    if op=='image':
                        self.assertEqual(snap['resources'],[]);self.assertNotIn('network_create',native.ops());self.assertNotIn('container_create',native.ops())
                    else:
                        self.assertEqual({r['id'] for r in snap['resources']},{'network-native-1','container-native-1'})
                        self.assertEqual(snap['state'],'QUARANTINED')
                        before=copy.deepcopy(native.calls);self.refusal(owner.start);self.assertEqual(native.calls,before)
                    owner.stop()
                    for r in native.calls:
                        if r['operation'] in ('container_remove','network_remove'):
                            self.assertIn(r['argv'][-1],('container-native-1','network-native-1'))
                    # Fresh owner restores operands; the damaged owner is never rearmed.
                    self.positive_owner()
    def test_O13_native_collision_error_and_malformed_absence(self):
        vectors=[('container_absence','collision'),('network_absence','collision'),('port_probe','collision')]
        vectors += [(op,kind) for op in ('container_absence','network_absence','port_probe') for kind in ('native-error','malformed')]
        for op,kind in vectors:
            with self.subTest(operation=op,kind=kind):
                self.positive_owner();owner,native,cfg=self.clean_owner()
                response=failed(stdout=b'{"available":true}\n' if op=='port_probe' else b'[]\n') if kind=='native-error' else {'stdout':b'not-json' if kind=='malformed' else (b'{"available":false}\n' if op=='port_probe' else b'[{"Id":"foreign-id"}]\n'),
                    'stderr':b'','returncode':0,'timed_out':False,'elapsed_seconds':0.001}
                native.override[op]=response;self.refusal(owner.start);snap=owner.snapshot()
                self.assertNotEqual(snap['state'],'READY');self.assertEqual(snap['resources'],[])
                self.assertFalse({'network_create','container_create','migration','container_remove','network_remove'} & set(native.ops()))
                self.assertEqual(next(c['result'] for c in snap['commands'] if c['request']['operation']==op),response)
                self.assertTrue(snap['failures']);self.assertTrue(all(f['code'] in ('OWNERSHIP_MISMATCH','NATIVE_FAILURE','NATIVE_TIMEOUT') for f in snap['failures']))
                owner.stop();self.assertFalse({'container_remove','network_remove'} & set(native.ops()))
                self.positive_owner()
    def test_O14_final_absence_and_removal_ack_custody(self):
        vectors=[(op,kind) for op in ('container_id_absence','network_id_absence') for kind in ('still-present','native-error','malformed')]
        vectors += [(op,kind) for op in ('container_remove','network_remove') for kind in ('native-error','malformed-ack')]
        for op,kind in vectors:
            with self.subTest(operation=op,kind=kind):
                self.positive_owner();owner,native,cfg=self.clean_owner();owner.start()
                native_id='container-native-1' if op.startswith('container') else 'network-native-1'
                response=failed(stdout=b'[]\n' if op.endswith('_absence') else (native_id+'\n').encode()) if kind=='native-error' else {'stdout':encoded([{'Id':native_id}]) if kind=='still-present' else (b'foreign-id\n' if kind=='malformed-ack' else b'not-json'),
                    'stderr':b'','returncode':0,'timed_out':False,'elapsed_seconds':0.001}
                native.override[op]=response;self.refusal(owner.stop);snap=owner.snapshot()
                self.assertEqual(snap['state'],'QUARANTINED');self.assertTrue(any(f['code']=='REMOVAL_UNCERTAIN' for f in snap['failures']))
                self.assertEqual(next(c['result'] for c in snap['commands'] if c['request']['operation']==op),response)
                self.assertEqual({r['id'] for r in snap['resources']},{'network-native-1','container-native-1'})
                kind_resource='container' if op.startswith('container') else 'network'
                self.assertEqual(next(r['status'] for r in snap['resources'] if r['kind']==kind_resource),'OWNED')
                before=copy.deepcopy(native.calls);self.refusal(owner.start);self.assertEqual(native.calls,before)
                for r in native.calls:
                    if r['operation'] in ('container_remove','network_remove'):
                        self.assertIn(r['argv'][-1],('container-native-1','network-native-1'))
                self.positive_owner()
    def test_O05_reject_tag_host_scope_worker_storage(self):
        for key,value in [('image','pgvector/pgvector:pg18'),('docker_host','tcp://fictional.invalid:2375'),
                          ('worker',0),('dsn','postgresql://postgres:test@0.0.0.0:5534/postgres'),
                          ('storage',{'image_volumes':['/x'],'tmpfs':[]})]:
            with self.subTest(key=key):
                cfg,files,env=configuration();cfg[key]=value;files['/fixture/config.json']=encoded(cfg);env['SPINE_TEST_ACT_CONFIG_SHA256']=sha(files['/fixture/config.json'])
                n=ScriptedNative(cfg)
                with self.assertRaises(self.subject.ACTSupportRefused):
                    self.subject.ACTOwner(env,native=n,read_file=lambda p:files[p],participant_alive=lambda:False)
                self.assertEqual(n.calls,[])
    def test_O06_complete_install_and_failure_stop(self):
        owner=self.owner();owner.start();mig=[r for r in self.native.calls if r['operation']=='migration']
        self.assertEqual([r['stdin'] for r in mig],[self.files[f'/fixture/source/db/migrations/{i:04d}_fictional.sql'] for i in range(1,129)])
        owner.stop()
        cfg,files,env=configuration();native=ScriptedNative(cfg);count=[]
        def fail_third(request):
            count.append(request);return failed() if len(count)==3 else {'stdout':b'','stderr':b'','returncode':0,'timed_out':False,'elapsed_seconds':0.001}
        native.override['migration']=fail_third
        bad=self.subject.ACTOwner(env,native=native,read_file=lambda p:files[p],participant_alive=lambda:False)
        self.refusal(bad.start);self.assertEqual(len(count),3);self.assertNotEqual(bad.snapshot()['state'],'READY')
        bad.stop();self.assertEqual(len(count),3)
    def test_O07_timeout_retains_partial_and_unknown_creation(self):
        owner=self.owner();self.native.override['container_create']=failed(timeout=True)
        self.refusal(owner.start);snap=owner.snapshot();self.assertEqual(snap['state'],'QUARANTINED')
        result=next(c['result'] for c in snap['commands'] if c['request']['operation']=='container_create')
        self.assertEqual(result,failed(timeout=True));self.refusal(owner.start)
        owner.stop();self.assertEqual(owner.snapshot()['state'],'QUARANTINED')
        self.assertNotIn('container_remove',self.native.ops())
        # The separately acknowledged network may retire; unknown container ownership cannot vanish.
        self.assertTrue(any(f['code']=='CREATION_UNCERTAIN' for f in owner.snapshot()['failures']))
    def test_O08_exact_id_retirement_and_repeated_stop(self):
        owner=self.owner();owner.start();owner.stop();before=copy.deepcopy(self.native.calls);owner.stop()
        self.assertEqual(self.native.calls,before)
        removals=[r for r in before if r['operation'] in ('container_remove','network_remove')]
        self.assertEqual(len(removals),2)
        self.assertIn('container-native-1',removals[0]['argv']);self.assertIn('network-native-1',removals[1]['argv'])
        self.assertNotIn(self.cfg['generations'][0]['container'],removals[0]['argv'])
        self.assertEqual(owner.snapshot()['state'],'RETIRED')
    def test_O09_generation_and_live_owner_quarantine(self):
        owner=self.owner();owner.start();before=copy.deepcopy(self.native.calls);self.refusal(owner.start)
        self.assertEqual(self.native.calls,before)
        self.live=True;self.refusal(owner.stop);self.assertEqual(owner.snapshot()['state'],'QUARANTINED')
        self.assertEqual(self.native.calls,before)
        self.live=False;owner.stop();self.assertEqual(owner.snapshot()['state'],'QUARANTINED')
        self.refusal(owner.start) # late exit cannot rearm a journey
    def test_O10_sequential_generation_and_removal_failure(self):
        owner=self.owner();owner.start();dsn=self.subject.DSN;owner.stop();owner.start()
        self.assertEqual(self.subject.DSN,dsn);self.assertEqual(owner.snapshot()['generation'],'primitive')
        self.assertIn('act0-fictional-c2',next(r['argv'] for r in reversed(self.native.calls) if r['operation']=='container_create'))
        self.native.override['container_remove']=failed();self.refusal(owner.stop)
        self.assertEqual(owner.snapshot()['state'],'QUARANTINED');self.refusal(owner.start)

class FakeTest:
    def __init__(self,identity):self.identity=identity;self.conn=object()
    def id(self):return self.identity

class FutureCapture(unittest.TestCase):
    def setUp(self):
        self.subject=future(self,'packages/spine/tests/act0_capture.py')
        self.temp=tempfile.TemporaryDirectory(prefix='act0-capture-unit-');self.addCleanup(self.temp.cleanup)
        self.head='1:'+'ab'*32;self.files={'/fixture/python':b'fictional interpreter','/fixture/verifier.py':b'# fictional verifier\n','/fixture/ca.pem':b'fictional PUBLIC CA\n'}
        self.body=encoded({'events':[{'seq':1,'row_hash':base64.b64encode(bytes.fromhex('ab'*32)).decode()}]})
        self.files['/fixture/export.json']=self.body
        def ref(path):return {'path':path,'bytes':len(self.files[path]),'sha256':sha(self.files[path])}
        self.provenance={'run_id':'fictional-capture','source_manifest_sha256':'2'*64,
              'module_sha256':'32163f196525d504b88169e639840daf8380332d3f7231242b5eb0d5d0f0fcd3',
              'interpreter':ref('/fixture/python'),'verifier':ref('/fixture/verifier.py')}
        self.registry=[{'test_id':E1,'labels':['primary'],'phases':['response','call-start','call-result']},
                       {'test_id':E2,'labels':[],'phases':[]}]
        self.cap=self.subject.ACTCapture(Path(self.temp.name)/'evidence',registry=self.registry,
            provenance=self.provenance,read_file=lambda p:self.files[str(p)],read_head=lambda conn,tenant:self.head)
        self.test=FakeTest(E1)
    def begin(self):self.cap.observe('startTestRun',None,{});self.cap.observe('startTest',E1,{})
    def response(self):
        served=types.SimpleNamespace(content=self.body,status_code=200)
        self.cap.retain_response(self.test,'primary',served,'/fixture/ca.pem',{'story':E1,'tenant':'00000000-0000-4000-8000-000000000001','head':self.head})
    def argv(self):return ['/fixture/python','/fixture/verifier.py','/fixture/export.json','--ca','/fixture/ca.pem','--head',self.head]
    def result(self,code=0):return subprocess.CompletedProcess(self.argv(),code,'GREEN: head pinned and reached\n' if code==0 else 'RED [chain]: fictional defect\n','')
    def complete(self,code=0):self.begin();self.response();self.cap.start_call(self.test,'primary',self.argv());self.cap.retain_call(self.test,'primary',self.result(code))
    def finish(self,kind='addSuccess',data=None):
        self.cap.observe(kind,E1,data or {});self.cap.observe('stopTest',E1,{})
        self.cap.observe('startTest',E2,{});self.cap.observe('addSuccess',E2,{});self.cap.observe('stopTest',E2,{})
        self.cap.observe('stopTestRun',None,{});return self.cap.finish()
    def refuse(self,call):
        with self.assertRaises(self.subject.ACTCaptureRefused):call()
    def test_C01_exact_registry_lifecycle_and_original_bytes_positive(self):
        self.begin();self.response();args=self.argv();self.cap.start_call(self.test,'primary',args)
        # Later chain advancement cannot change this already retained/pinned export.
        self.head='2:'+'cd'*32
        self.cap.retain_call(self.test,'primary',subprocess.CompletedProcess(args,0,'GREEN: head pinned and reached\n',''))
        out=self.finish();self.assertEqual(out['decision'],'COMPLETE_SUCCESS')
        self.assertEqual(out['tests_run'],2);self.assertEqual(out['calls'],1)
        snap=self.cap.snapshot();self.assertEqual(snap['errors'],[])
        for ref in snap['blobs']:
            actual=(Path(self.temp.name)/'evidence'/ref['path']).read_bytes()
            self.assertEqual(len(actual),ref['bytes']);self.assertEqual(sha(actual),ref['sha256'])
        response=next(e['data'] for e in snap['events'] if e['kind']=='response')
        self.assertEqual((Path(self.temp.name)/'evidence'/response['body']['path']).read_bytes(),self.body)
    def fresh_capture(self,name,registry=None):
        return self.subject.ACTCapture(Path(self.temp.name)/name,registry=[self.registry[0]] if registry is None else registry,provenance=self.provenance,
            read_file=lambda p:self.files[str(p)],read_head=lambda conn,tenant:self.head)
    def capture_begin(self,cap):cap.observe('startTestRun',None,{});cap.observe('startTest',E1,{})
    def capture_response(self,cap):
        cap.retain_response(self.test,'primary',types.SimpleNamespace(content=self.body,status_code=200),'/fixture/ca.pem',
            {'story':E1,'tenant':'00000000-0000-4000-8000-000000000001','head':self.head})
    def capture_complete(self,cap):
        self.capture_begin(cap);self.capture_response(cap);cap.start_call(self.test,'primary',self.argv());cap.retain_call(self.test,'primary',self.result())
    def capture_finish(self,cap):
        cap.observe('stopTest',E1,{});cap.observe('stopTestRun',None,{});return cap.finish()
    def capture_positive(self,name):
        cap=self.fresh_capture(name);self.capture_complete(cap);cap.check_story(self.test)
        cap.observe('addSuccess',E1,{});out=self.capture_finish(cap)
        self.assertEqual(out['decision'],'COMPLETE_SUCCESS');self.assertEqual(cap.snapshot()['errors'],[])
    def test_C02_wrong_id_phase_label_and_inactive(self):
        for vector in ('inactive','wrong-current','unknown-id','wrong-label'):
            with self.subTest(vector=vector):
                self.capture_positive('C02-'+vector+'-before');cap=self.fresh_capture('C02-'+vector+'-bad',self.registry if vector=='wrong-current' else None)
                self.capture_begin(cap);cap.check_story(self.test);self.assertEqual(cap.snapshot()['errors'],[])
                if vector=='inactive':
                    self.capture_response(cap);cap.start_call(self.test,'primary',self.argv());cap.retain_call(self.test,'primary',self.result())
                    cap.observe('addSuccess',E1,{});cap.observe('stopTest',E1,{})
                    self.assertEqual(cap.snapshot()['errors'],[],'inactive guard must not inherit a missing-phase error')
                with self.assertRaises(self.subject.ACTCaptureRefused):
                    if vector=='inactive':cap.check_story(self.test)
                    elif vector=='wrong-current':cap.check_story(FakeTest(E2))
                    elif vector=='unknown-id':cap.check_story(FakeTest('fictional.invalid.C01'))
                    else:cap.retain_response(self.test,'secondary',types.SimpleNamespace(content=self.body,status_code=200),'/fixture/ca.pem',{'story':E1,'tenant':'00000000-0000-4000-8000-000000000001','head':self.head})
                self.assertTrue(cap.snapshot()['errors']);self.assertEqual(cap.finish()['decision'],'INSTRUMENT_FAILURE')
                self.capture_positive('C02-'+vector+'-restored')
    def test_C03_changed_operand_CA_head_argv_source(self):
        for changed in ('operand','ca','head','argv','source','interpreter'):
            with self.subTest(changed=changed):
                # Each mutation owns a new positive base; baseline and retained start are real collector calls.
                cap=self.subject.ACTCapture(Path(self.temp.name)/changed,registry=[self.registry[0]],provenance=self.provenance,
                   read_file=lambda p:self.files[str(p)],read_head=lambda conn,tenant:self.head)
                cap.observe('startTestRun',None,{});cap.observe('startTest',E1,{})
                served=types.SimpleNamespace(content=self.body,status_code=200)
                cap.retain_response(self.test,'primary',served,'/fixture/ca.pem',{'story':E1,'tenant':'t','head':self.head})
                args=self.argv();cap.start_call(self.test,'primary',args)
                old=copy.deepcopy(self.files);oldhead=self.head
                if changed=='operand':self.files['/fixture/export.json']+=b' '
                elif changed=='ca':self.files['/fixture/ca.pem']+=b' '
                elif changed=='head':args[-1]='2:'+'cd'*32
                elif changed=='source':self.files['/fixture/verifier.py']+=b' '
                elif changed=='interpreter':self.files['/fixture/python']+=b' '
                else:args.append('--explain')
                with self.assertRaises(self.subject.ACTCaptureRefused):cap.retain_call(self.test,'primary',subprocess.CompletedProcess(args,0,'GREEN: head pinned and reached\n',''))
                self.assertTrue(cap.snapshot()['errors']);self.files=old;self.head=oldhead
    def test_C04_duplicate_missing_start_result_and_success_capture_gap(self):
        self.begin();self.response();self.cap.start_call(self.test,'primary',self.argv())
        self.refuse(lambda:self.cap.start_call(self.test,'primary',self.argv()))
        self.assertEqual(self.finish()['decision'],'INSTRUMENT_FAILURE')
        for name in ('no-start','duplicate-result','no-response'):
            with self.subTest(name=name):
                cap=self.subject.ACTCapture(Path(self.temp.name)/name,registry=[self.registry[0]],provenance=self.provenance,read_file=lambda p:self.files[str(p)],read_head=lambda conn,tenant:self.head)
                cap.observe('startTestRun',None,{});cap.observe('startTest',E1,{})
                if name!='no-response':cap.retain_response(self.test,'primary',types.SimpleNamespace(content=self.body,status_code=200),'/fixture/ca.pem',{'story':E1,'tenant':'t','head':self.head})
                if name=='duplicate-result':cap.start_call(self.test,'primary',self.argv());cap.retain_call(self.test,'primary',self.result())
                with self.assertRaises(self.subject.ACTCaptureRefused):
                    if name=='no-response':cap.start_call(self.test,'primary',self.argv())
                    else:cap.retain_call(self.test,'primary',self.result())
                self.assertTrue(cap.snapshot()['errors'])
    def test_C05_native_failure_and_early_semantic_vs_setup(self):
        self.complete(1);out=self.finish('addFailure',{'exception_type':'AssertionError','phase':'body'})
        self.assertEqual(out['decision'],'NATIVE_FAILURE')
        call=next(e['data'] for e in self.cap.snapshot()['events'] if e['kind']=='call-result')
        self.assertEqual(call['returncode'],1);self.assertEqual(call['stdout'],'RED [chain]: fictional defect\n')
        for kind,decision in [('addFailure','SEMANTIC_FAILURE_PARTIAL'),('addError','SETUP_FAILURE')]:
            with self.subTest(kind=kind):
                cap=self.subject.ACTCapture(Path(self.temp.name)/kind,registry=[self.registry[0]],provenance=self.provenance,read_file=lambda p:self.files[str(p)],read_head=lambda conn,tenant:self.head)
                cap.observe('startTestRun',None,{});cap.observe('startTest',E1,{})
                cap.observe(kind,E1,{'exception_type':'AssertionError' if kind=='addFailure' else 'RuntimeError','phase':'body' if kind=='addFailure' else 'setup'})
                cap.observe('stopTest',E1,{});cap.observe('stopTestRun',None,{})
                result=cap.finish();self.assertEqual(result['decision'],decision);self.assertEqual(result['calls'],0)
                self.assertFalse(result['complete_phases']);self.assertEqual(cap.snapshot()['errors'],[])
    def test_C06_subtest_cleanup_and_IO_failure_not_success(self):
        self.complete();self.cap.observe('addSubTest',E1,{'params':{'fictional':'one'},'error':{'exception_type':'AssertionError'}})
        self.refuse(lambda:self.cap.observe('addSuccess',E1,{}))
        self.cap.observe('stopTest',E1,{})
        self.cap.observe('startTest',E2,{});self.cap.observe('addSuccess',E2,{})
        self.cap.observe('stopTest',E2,{});self.cap.observe('stopTestRun',None,{})
        self.assertEqual(self.cap.finish()['decision'],'INSTRUMENT_FAILURE')
        # Unknown ordinary lifecycle callbacks and incomplete lifecycle cannot pass.
        other=self.subject.ACTCapture(Path(self.temp.name)/'bad-callback',registry=[self.registry[0]],provenance=self.provenance,read_file=lambda p:self.files[str(p)],read_head=lambda conn,tenant:self.head)
        with self.assertRaises(self.subject.ACTCaptureRefused):other.observe('fabricated-success',E1,{})
        self.assertEqual(other.finish()['decision'],'INSTRUMENT_FAILURE')
        existing=Path(self.temp.name)/'collision';existing.mkdir()
        with self.assertRaises(self.subject.ACTCaptureRefused):
            self.subject.ACTCapture(existing,registry=[self.registry[0]],provenance=self.provenance,read_file=lambda p:self.files[str(p)],read_head=lambda conn,tenant:self.head)

    def test_C07_clean_success_missing_capture_phases(self):
        vectors=[('response',[],['response','call-start','call-result']),
                 ('call-start',['response'],['call-start','call-result']),
                 ('call-result',['response','call-start'],['call-result'])]
        for name,reached,missing in vectors:
            with self.subTest(missing=name):
                self.capture_positive('C07-'+name+'-before');cap=self.fresh_capture('C07-'+name+'-bad')
                self.capture_begin(cap)
                if 'response' in reached:self.capture_response(cap)
                if 'call-start' in reached:cap.start_call(self.test,'primary',self.argv())
                self.assertEqual(cap.snapshot()['errors'],[],'no earlier refusal may mask completeness')
                cap.observe('addSuccess',E1,{})
                out=self.capture_finish(cap)
                self.assertEqual(out['decision'],'INSTRUMENT_FAILURE');self.assertFalse(out['complete_phases'])
                self.assertEqual(out['missing_phases'],[{'test_id':E1,'phase':v} for v in missing])
                self.assertFalse(any(e['kind']=='call-result' for e in cap.snapshot()['events']))
                self.capture_positive('C07-'+name+'-restored')
    def test_C08_ordinary_cleanup_error_and_failure_preserve_evidence(self):
        for kind in ('addError','addFailure'):
            with self.subTest(callback=kind):
                self.capture_positive('C08-'+kind+'-before');cap=self.fresh_capture('C08-'+kind+'-bad')
                self.capture_complete(cap);before=copy.deepcopy(cap.snapshot());cap.observe('addSuccess',E1,{})
                data={'exception_type':'RuntimeError' if kind=='addError' else 'AssertionError','phase':'cleanup'}
                cap.observe(kind,E1,data);out=self.capture_finish(cap);after=cap.snapshot()
                self.assertEqual(out['decision'],'SETUP_FAILURE');self.assertEqual(out['calls'],1)
                self.assertEqual(after['events'][:len(before['events'])],before['events'])
                self.assertTrue(all(ref in after['blobs'] for ref in before['blobs']));self.assertEqual(after['errors'],[])
                observed=[e for e in after['events'] if e['kind']==kind]
                self.assertEqual(len(observed),1);self.assertEqual(observed[0]['data'],data);self.assertEqual(observed[0]['test_id'],E1)
                self.capture_positive('C08-'+kind+'-restored')
    def test_C09_owned_blob_corruption_final_audit(self):
        self.capture_positive('C09-before');cap=self.fresh_capture('C09-bad');self.capture_complete(cap)
        before=copy.deepcopy(cap.snapshot());self.assertTrue(before['blobs'])
        ref=before['blobs'][0];path=Path(self.temp.name)/'C09-bad'/ref['path'];original=path.read_bytes()
        self.assertEqual(len(original),ref['bytes']);self.assertEqual(sha(original),ref['sha256'])
        # Real owned fixture-file alteration; no substituted collector/audit result.
        path.write_bytes(original+b'fictional corruption\n');cap.observe('addSuccess',E1,{})
        out=self.capture_finish(cap);after=cap.snapshot()
        self.assertEqual(out['decision'],'INSTRUMENT_FAILURE');self.assertTrue(after['errors'])
        self.assertEqual(after['events'][:len(before['events'])],before['events']);self.assertTrue(all(ref in after['blobs'] for ref in before['blobs']))
        self.assertNotEqual(sha(path.read_bytes()),ref['sha256']);self.capture_positive('C09-restored')

class FuturePublic(unittest.TestCase):
    def test_O11_actual_public_malformed_opt_in_no_fallback(self):
        # Intercept before full module initialization, not just before start_db.
        import socket
        env={k:os.environ[k] for k in ('ACT_SUPPORT_SUBJECTS','ACT_SUPPORT_SUBJECTS_SHA256') if k in os.environ}
        if len(env)!=2:raise SetupBindingDebt('future source closure UNBOUND')
        env['SPINE_TEST_ACT_CONFIG']='';intents=[];caught=None
        def block(*args,**kwargs):
            intents.append({'args':repr(args),'kwargs':repr(kwargs)})
            raise RuntimeError('FORBIDDEN_NATIVE_INTENT')
        with mock.patch.dict(os.environ,env,clear=True),mock.patch.object(subprocess,'run',block),mock.patch.object(subprocess,'Popen',block),mock.patch.object(socket,'socket',block):
            try:
                helper=future(self,'packages/spine/tests/db_util.py')
                helper.start_db()
            except BaseException as exc:caught=exc
        self.assertEqual(intents,[],'actual malformed public import/start must reach no native boundary')
        self.assertIsInstance(caught,RuntimeError)
        self.assertEqual(str(caught),'ACT_CONFIG_REFUSED')

    def test_O15_actual_public_valid_preimport_DSN(self):
        import socket
        locator=os.environ.get('ACT_SUPPORT_SUBJECTS');pin=os.environ.get('ACT_SUPPORT_SUBJECTS_SHA256')
        if not locator or not pin:raise SetupBindingDebt('future source closure UNBOUND')
        closure_raw=Path(locator).read_bytes()
        if sha(closure_raw)!=pin:raise SetupBindingDebt('future closure pin mismatch')
        closure=json.loads(closure_raw)
        if set(closure)!={'schema_version','root','files'} or closure['schema_version']!=1:raise SetupBindingDebt('future closure schema')
        rows={r['path']:r for r in closure['files']}
        expected={'packages/spine/tests/db_util.py','packages/spine/tests/act0_capture.py','act0_runner.py'}
        if set(rows)!=expected or len(rows)!=len(closure['files']):raise SetupBindingDebt('future closure inventory')
        buffers={}
        for relative,row in rows.items():
            if set(row)!={'path','bytes','sha256'}:raise SetupBindingDebt('future row schema')
            path=Path(closure['root'])/relative;raw=path.read_bytes()
            if path.is_symlink() or len(raw)!=row['bytes'] or sha(raw)!=row['sha256']:raise SetupBindingDebt('future subject pin mismatch')
            buffers[relative]=raw
        with tempfile.TemporaryDirectory(prefix='act0-public-config-unit-') as temp:
            root=Path(temp);source=root/'source';task=root/'task';client=task/'client';evidence=task/'evidence'
            source.mkdir();task.mkdir();client.mkdir() # evidence stays absent until a collector owns it.
            subjects=[]
            for relative,raw in sorted(buffers.items()):
                path=source/relative;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
                subjects.append({'path':relative,'bytes':len(raw),'sha256':sha(raw)})
            migrations=[]
            for i in range(1,129):
                relative=f'db/migrations/{i:04d}_fictional.sql';raw=f'-- fictional migration {i}\n'.encode()
                path=source/relative;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
                migrations.append({'path':relative,'bytes':len(raw),'sha256':sha(raw)})
            manifest_raw=encoded({'schema_version':1,'subjects':subjects,'migrations':migrations})
            manifest_path=root/'manifest.json';manifest_path.write_bytes(manifest_raw)
            cfg,unused_files,unused_env=configuration();cfg.update(source_root=str(source),task_root=str(task),evidence_root=str(evidence),client_config_root=str(client),
                manifest={'path':str(manifest_path),'bytes':len(manifest_raw),'sha256':sha(manifest_raw)})
            config_raw=encoded(cfg);config_path=root/'config.json';config_path.write_bytes(config_raw)
            admission_raw=encoded({'schema_version':1,'root':str(source),'files':subjects})
            admission_path=root/'subjects.json';admission_path.write_bytes(admission_raw)
            env={'ACT_SUPPORT_SUBJECTS':str(admission_path),'ACT_SUPPORT_SUBJECTS_SHA256':sha(admission_raw),
                 'SPINE_TEST_ACT_CONFIG':str(config_path),'SPINE_TEST_ACT_CONFIG_SHA256':sha(config_raw)}
            intents=[]
            def block(*args,**kwargs):intents.append((args,kwargs));raise SetupBindingDebt('FORBIDDEN_NATIVE_INTENT')
            with mock.patch.dict(os.environ,env,clear=True),mock.patch.object(subprocess,'run',block),mock.patch.object(subprocess,'Popen',block),mock.patch.object(socket,'socket',block):
                helper=future(self,'packages/spine/tests/db_util.py')
                self.assertEqual(helper.DSN,cfg['dsn']);self.assertTrue(callable(helper.start_db));self.assertTrue(callable(helper.stop_db))
                self.assertEqual(intents,[],'valid selected public import must perform no native acquisition')
            self.assertFalse(evidence.exists(),'public import must not acquire collector evidence')
