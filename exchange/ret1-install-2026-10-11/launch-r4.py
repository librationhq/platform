"""One source-bound installer qualification. No runtime armed by this file."""
from __future__ import annotations
from pathlib import Path
import hashlib,json,os,platform,re,sys,time,types
from datetime import datetime,timezone
from uuid import UUID
CONFIG_PATH='/Users/deepankerseth/Work/.libration-platform-worktrees/ret1-install-4934/exchange/ret1-install-2026-10-11/CONFIG.json'
CONFIG_SHA='1bfbf9e61262e1dfd5f70792f3cc8c95119d7e3a7dde41a98e5608fa3d3d7cd5'
BACKEND_PATH='/Users/deepankerseth/Work/.libration-platform-worktrees/ret1-install-4934/exchange/ret1-install-2026-10-11/ret1_owned_backend_r4.py'
BACKEND_SHA='0404ca3028011f71accfd11eb27697d42b3ebb990effc061a5996f23b1846826'
OUTPUT=Path('/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4934/ret1-full-install-output-20261011')
class InvocationFailure(RuntimeError):pass

def pairs(items):
 out={}
 for k,v in items:
  if k in out:raise InvocationFailure('RET1_INSTALL_DUPLICATE_KEY')
  out[k]=v
 return out

def pinned(ref):
 if type(ref) is not dict or set(ref)!={'path','sha256'} or type(ref['sha256']) is not str or re.fullmatch('[0-9a-f]{64}',ref['sha256']) is None:raise InvocationFailure('RET1_INSTALL_REF')
 p=Path(ref['path'])
 if not p.is_absolute() or any(q.is_symlink() for q in (p,*p.parents)) or not p.is_file() or p.resolve(strict=True)!=p:raise InvocationFailure('RET1_INSTALL_PATH')
 b=p.read_bytes()
 if hashlib.sha256(b).hexdigest()!=ref['sha256']:raise InvocationFailure('RET1_INSTALL_DRIFT')
 return b

def uid(s):
 if type(s) is not str or str(UUID(s))!=s:raise InvocationFailure('RET1_INSTALL_UUID')
 return s

def quoted_uuid(s):return "'"+uid(s)+"'::uuid"

def utc():return datetime.now(timezone.utc).isoformat()

def postcondition(owner):
 allocation=json.loads(pinned(owner.case_allocation_ref),object_pairs_hook=pairs)
 rows=allocation['allocations']
 if len(rows)!=20 or len({uid(r['tenant_id']) for r in rows})!=20:raise InvocationFailure('RET1_INSTALL_CASE_SET')
 legacy=[r for r in rows if r['seed_required']]
 if len(legacy)!=1 or legacy[0]['method_name']!='test_legacy_and_foreign_authority_have_no_positive_default':raise InvocationFailure('RET1_INSTALL_LEGACY_CASE')
 seed=json.loads(pinned(legacy[0]['seed_ref']),object_pairs_hook=pairs)
 births=seed['rows'];tenant=uid(legacy[0]['tenant_id'])
 if seed['tenant_id']!=tenant or len(births)!=4 or len({uid(r['report_id']) for r in births})!=4:raise InvocationFailure('RET1_INSTALL_BIRTH_SET')
 # Use only the acknowledged actual server ID from this exact owner's ordered
 # creation list, then positively recheck its name/label/running state.
 cids=[identity for kind,identity in owner.resources if kind=='container']
 if len(cids)!=2:raise InvocationFailure('RET1_INSTALL_SERVER_CUSTODY')
 cid=cids[-1]
 if re.fullmatch('[0-9a-f]{64}',cid) is None:raise InvocationFailure('RET1_INSTALL_SERVER_ID')
 actual=owner._run('container','inspect',cid,'--format','{{.Name}} {{index .Config.Labels "libration.ret1.fixture"}} {{.State.Running}}',phase='POSTINSTALL_SERVER_IDENTITY').stdout.decode().strip()
 if actual!='/'+owner.name+' '+owner.token+' true':raise InvocationFailure('RET1_INSTALL_SERVER_CUSTODY')
 tenants=','.join(quoted_uuid(r['tenant_id']) for r in rows)
 reports=','.join(quoted_uuid(r['report_id']) for r in births)
 sql="""BEGIN READ ONLY;
SELECT jsonb_build_object(
 'database',current_database(),'server_version_num',current_setting('server_version_num')::int,
 'session_user',session_user,'current_user',current_user,
 'retention_schema_present',to_regnamespace('retention_private') IS NOT NULL,
 'functions',jsonb_build_object(
  'register_report_source',to_regprocedure('spine.register_report_source(uuid,uuid,uuid,uuid)') IS NOT NULL,
  'prepare_due_report_act',to_regprocedure('spine.prepare_due_report_act(uuid,uuid,bigint,bigint)') IS NOT NULL,
  'report_retention_work',to_regprocedure('spine.report_retention_work(uuid)') IS NOT NULL),
 'tenants',(SELECT coalesce(jsonb_agg(jsonb_build_object('tenant_id',tenant_id,'synthetic',synthetic,'slug',slug,'display_name',display_name,'activated_at',activated_at) ORDER BY tenant_id),'[]'::jsonb) FROM spine.tenants WHERE tenant_id=ANY(ARRAY["""+tenants+"""]::uuid[])),
 'legacy',(SELECT coalesce(jsonb_agg(jsonb_build_object('tenant_id',r.tenant_id,'report_id',r.report_id,'card_id',r.card_id,'received_at',r.received_at,'received_staging_id',st.staging_id,'source_dek_id',st.payload->'content_commitment'->>'dek_ref','retention_source_present',src.report_id IS NOT NULL,'eligibility_present',e.report_id IS NOT NULL) ORDER BY r.report_id,st.staging_id),'[]'::jsonb)
  FROM spine.reports r LEFT JOIN spine.event_staging st ON st.tenant_id=r.tenant_id AND st.card_id=r.card_id AND st.literal='report.received'
  LEFT JOIN retention_private.sources src ON src.tenant_id=r.tenant_id AND src.report_id=r.report_id
  LEFT JOIN spine.report_content_eligibility e ON e.tenant_id=r.tenant_id AND e.report_id=r.report_id
  WHERE r.tenant_id="""+quoted_uuid(tenant)+""" AND r.report_id=ANY(ARRAY["""+reports+"""]::uuid[])));
COMMIT;
"""
 owner._write_new(OUTPUT/'POSTINSTALL.sql',sql.encode())
 r=owner._run('exec','-i',cid,'/usr/local/bin/psql','-X','-U','postgres','-d','postgres','-v','ON_ERROR_STOP=1','-q','-A','-t',input=sql.encode(),phase='POSTINSTALL_SCOPED_READ')
 data=json.loads(r.stdout,object_pairs_hook=pairs)
 if type(data) is not dict or set(data)!={'database','server_version_num','session_user','current_user','retention_schema_present','functions','tenants','legacy'}:raise InvocationFailure('RET1_INSTALL_POST_SCHEMA')
 if (data['database'],data['server_version_num'],data['session_user'],data['current_user'],data['retention_schema_present'])!=('postgres',180006,'postgres','postgres',True):raise InvocationFailure('RET1_INSTALL_POST_IDENTITY')
 if data['functions']!={'register_report_source':True,'prepare_due_report_act':True,'report_retention_work':True}:raise InvocationFailure('RET1_INSTALL_FUNCTIONS')
 actual_tenants=data['tenants']
 if type(actual_tenants) is not list or len(actual_tenants)!=20 or len({r.get('tenant_id') for r in actual_tenants if type(r) is dict})!=20:raise InvocationFailure('RET1_INSTALL_TENANTS')
 by_tenant={r['tenant_id']:r for r in actual_tenants}
 for row in rows:
  want={'tenant_id':row['tenant_id'],'synthetic':True,'slug':row['slug'],'display_name':'Fictional RET1 preinstalled campus','activated_at':None}
  if by_tenant.get(row['tenant_id'])!=want:raise InvocationFailure('RET1_INSTALL_TENANT_BINDING')
 actual_births=data['legacy']
 if type(actual_births) is not list or len(actual_births)!=4 or len({r.get('report_id') for r in actual_births if type(r) is dict})!=4:raise InvocationFailure('RET1_INSTALL_LEGACY_JOIN')
 by_report={r['report_id']:r for r in actual_births}
 for row in births:
  got=by_report.get(row['report_id'])
  if type(got) is not dict or set(got)!={'tenant_id','report_id','card_id','received_at','received_staging_id','source_dek_id','retention_source_present','eligibility_present'}:raise InvocationFailure('RET1_INSTALL_LEGACY_SCHEMA')
  for key in ('tenant_id','report_id','card_id','received_staging_id','source_dek_id'):
   if uid(got[key])!=uid(row[key]):raise InvocationFailure('RET1_INSTALL_LEGACY_IDENTITY')
  # PostgreSQL JSON and Python datetime have different zero-offset spellings.
  if datetime.fromisoformat(got['received_at'])!=datetime.fromisoformat(row['received_at']):raise InvocationFailure('RET1_INSTALL_LEGACY_TIME')
  if got['retention_source_present'] is not False or got['eligibility_present'] is not False:raise InvocationFailure('RET1_INSTALL_LEGACY_BACKFILL')
 return {'actual':data,'case_allocation_ref':owner.case_allocation_ref,'preinstall_receipt_ref':owner.preinstall_receipt_ref,'legacy_seed_ref':legacy[0]['seed_ref']}

def main():
 started=time.monotonic();result={'version':1,'scope':'INSTALLATION_ONLY_PENDING_INDEPENDENT_REVIEW','status':'NOT_STARTED','utc_start':utc(),'utc_end':None,'duration_seconds':None,'primary_failure':None,'cleanup_failure':None,'cleanup_attempted_by_launcher':False,'remaining_resources':None,'creation_intents':None};owner=None;module=None;start_returned=False
 try:
  if sys.version_info[:3]!=(3,14,3) or platform.machine()!='arm64' or any(getattr(sys.flags,n)!=1 for n in ('isolated','no_site','no_user_site','dont_write_bytecode','safe_path')):raise InvocationFailure('RET1_INSTALL_INTERPRETER')
  required={'PATH':'/usr/bin:/bin','LANG':'C','LC_ALL':'C'}
  actual_environment=dict(os.environ);platform_key='__CF_USER_TEXT_ENCODING'
  if set(actual_environment) not in (set(required),set(required)|{platform_key}) or any(actual_environment.get(k)!=v for k,v in required.items()):raise InvocationFailure('RET1_INSTALL_ENVIRONMENT')
  if platform_key in actual_environment:
   # macOS can add this after the caller supplied only the three required
   # keys. Accept a bounded hexadecimal real-UID component and only the two
   # observed zero trailing components. This is process metadata, never an
   # account/product authority. Do not retain or publish the UID value.
   match=re.fullmatch(r'0x([0-9A-Fa-f]{1,8}):0x0:0x0',actual_environment[platform_key])
   if match is None or int(match.group(1),16)!=os.getuid():raise InvocationFailure('RET1_INSTALL_PLATFORM_ENVIRONMENT')
   os.environ.pop(platform_key)
  if dict(os.environ)!=required:raise InvocationFailure('RET1_INSTALL_ENVIRONMENT')
  if os.path.lexists(OUTPUT):raise InvocationFailure('RET1_INSTALL_OUTPUT_EXISTS')
  # The actual config and backend are checked, retained, then used. No subject
  # import machinery, module cache or path-based fallback is used by this parent.
  pinned({'path':CONFIG_PATH,'sha256':CONFIG_SHA})
  source=pinned({'path':BACKEND_PATH,'sha256':BACKEND_SHA})
  module=types.ModuleType('_ret1_install_owned_backend');module.__file__=BACKEND_PATH;module.__package__=''
  exec(compile(source,BACKEND_PATH,'exec',dont_inherit=True),module.__dict__)
  owner=module.OwnedBackend(config_path=CONFIG_PATH,config_sha256=CONFIG_SHA,worker=94,source_sha256=BACKEND_SHA)
  result['instance_id']=owner.token;result['worker']=94;result['host_port']=5595
  result['status']='STARTING';owner.start();start_returned=True
  result['status']='POSTINSTALL';result['installation_facts']=postcondition(owner)
  result['status']='OBSERVED_INSTALLATION'
 except BaseException as error:
  fixed=(isinstance(error,InvocationFailure) or (module is not None and isinstance(error,(module.BackendReadiness,module.BackendFailure))))
  result['primary_failure']={'type':type(error).__name__,'code':str(error) if fixed else 'RET1_INSTALL_FAILURE'}
  result['status']='FAILED'
 finally:
  # Failed start owns its own cleanup. Do not call stop twice or replay start.
  if owner is not None and start_returned:
   result['cleanup_attempted_by_launcher']=True
   try:
    owner.stop()
    if owner.resources:raise InvocationFailure('RET1_INSTALL_RESOURCES_REMAIN')
    absence=[]
    for kind,name in (('container',owner.name),('container',owner.name+'-init'),('volume',owner.volume),('network',owner.network)):
     owner._absent(kind,name);absence.append({'kind':kind,'name':name,'observed':'ABSENT'})
    result['final_absence']=absence
   except BaseException as error:
    result['cleanup_failure']={'type':type(error).__name__,'code':'RET1_INSTALL_CLEANUP_FAILURE'}
    result['status']='FAILED'
  if owner is not None:
   result['remaining_resources']=list(owner.resources);result['creation_intents']=owner.creation_intents;result['backend_failures']=owner.failure_history;result['installation_phase']=owner.installation_phase
 result['utc_end']=utc();result['duration_seconds']=time.monotonic()-started
 if result['status']=='OBSERVED_INSTALLATION' and result['cleanup_failure'] is None and result['remaining_resources']==[] and len(result.get('final_absence',[]))==4:result['status']='OBSERVED_COMPLETE'
 elif result['status']!='FAILED':result['status']='FAILED'
 # Result publication is separate from native work/cleanup. Failure is never
 # turned into a successful qualification, and native captures remain local.
 try:
  if owner is not None:
   owner._write_new(OUTPUT/'INSTALLATION-RESULT.json',json.dumps(result,sort_keys=True,indent=2,allow_nan=False).encode()+b'\n')
 except BaseException:
  print(json.dumps({'version':1,'status':'FAILED','code':'RET1_INSTALL_RESULT_CAPTURE_FAILURE'}));return 1
 print(json.dumps({'version':1,'status':result['status'],'result_path':str(OUTPUT/'INSTALLATION-RESULT.json') if owner is not None else None,'primary_failure':result['primary_failure'],'cleanup_failure':result['cleanup_failure']},sort_keys=True))
 return 0 if result['status']=='OBSERVED_COMPLETE' else 1
