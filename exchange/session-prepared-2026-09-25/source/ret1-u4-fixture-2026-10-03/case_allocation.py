"""Same-case pre-R2 tenant adoption. SOURCE ONLY / UNRUN.
A reviewed future setup successor calls this instead of creating a different
post-install tenant. Allocation bytes are custody inputs, never self-approval.
"""
from pathlib import Path
import hashlib,json
from uuid import UUID,uuid4
import psycopg
from psycopg.pq import TransactionStatus

MAIN='f05c1bc6be77437b03643cf3e9b7aac83a8eb36b'
BASELINE_SHA256='ddb88213c582ab115743c82b82dec6d626c2c63a0a2f2c37d21fe59bd876706b'
SQL_SHA256='9ac2ae9518f10b79ccac435f24e7f2eb93a78132f2867a5d1ac1ef7054245432'
METHODS=(
 'test_real_birth_installed_policy_scope_and_prose','test_missing_policy_and_scope_preserve_admission',
 'test_legacy_and_foreign_authority_have_no_positive_default','test_receipt_precedes_actual_admission_wait',
 'test_protected_complete_identity_and_registration_order','test_correction_and_new_prose_keep_original_receipt',
 'test_abort_each_creation_finish_and_registration_boundary','test_valid_runtime_denied_direct_authority_mutation',
 'test_no_echo_driver_errors_and_privacy_projection','test_real_nonzero_expiry_erases_entire_slice_at_commit',
 'test_later_nonzero_member_refusal_rolls_back_all_facts','test_open_pause_past_stored_projection_retains_running_lifetime',
 'test_overlap_close_one_and_repeat_resume_do_not_double_extend','test_all_four_late_causes_preserve_expired_debt_without_revival',
 'test_projection_revision_mismatch_withholds_without_read_repair','test_real_two_connection_races_revalidate_each_winner',
 'test_source_erase_prevents_later_first_prose','test_prepared_outer_abort_late_commit_and_unknown_reconcile',
 'test_world_failure_not_poison_and_poison_requires_owner_exit','test_erased_words_cannot_return_through_controls_or_correction')
PUBLIC_U3='test_public_u3_projection_has_no_native_object_or_echo'
class AllocationReadiness(RuntimeError):pass

def pairs(items):
 d={}
 for k,v in items:
  if k in d:raise AllocationReadiness('RET1_ALLOCATION_DUPLICATE_KEY')
  d[k]=v
 return d

def pinned(path,digest):
 p=Path(path)
 if not p.is_absolute() or p.resolve(strict=True)!=p or any(x.is_symlink() for x in (p,*p.parents)) or not p.is_file():raise AllocationReadiness('RET1_ALLOCATION_PATH')
 raw=p.read_bytes()
 if hashlib.sha256(raw).hexdigest()!=digest:raise AllocationReadiness('RET1_ALLOCATION_DRIFT')
 return raw

def prepare_cases(*,conn,seed_legacy,include_public_u3=False):
 """FUTURE isolated baseline process; return actual allocation and seed data.
 The supplied callable must be the separately pinned original-intake seed, not
 a candidate import. Installer must authenticate/store exact returned bytes
 and supply explicit paths/hashes after real native COMMIT.
 """
 if conn.closed or not conn.autocommit or conn.info.transaction_status!=TransactionStatus.IDLE:
  raise AllocationReadiness('RET1_PREINSTALL_OWNER_NOT_IDLE')
 if conn.execute("SELECT to_regnamespace('retention_private')").fetchone()!=(None,):raise AllocationReadiness('RET1_PREINSTALL_ALREADY_SUCCESSOR')
 methods=METHODS+((PUBLIC_U3,) if include_public_u3 else ())
 allocations=[];seeds={}
 for method in methods:
  tenant=str(uuid4());slug='ret1-pre-'+tenant
  with conn.transaction():
   conn.execute("SELECT set_config('app.tenant_id',%s,true)",(tenant,))
   conn.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,'Fictional RET1 preinstalled campus',true)",(tenant,slug))
  conn.execute("SELECT set_config('app.tenant_id',%s,false)",(tenant,))
  seed=None
  if method=='test_legacy_and_foreign_authority_have_no_positive_default':
   seed=seed_legacy(conn=conn,tenant_id=tenant);seeds[method]=seed
  # Paths/hashes are assigned only by the later authenticated custody writer.
  allocations.append({'method_name':method,'tenant_id':tenant,'slug':slug,'seed_required':seed is not None})
 if conn.execute("SELECT to_regnamespace('retention_private')").fetchone()!=(None,):raise AllocationReadiness('RET1_PREINSTALL_SOURCE_CHANGED')
 return {'version':1,'main_commit':MAIN,'baseline_manifest_sha256':BASELINE_SHA256,
  'sql_successor_sha256':SQL_SHA256,'allocations':allocations},seeds

def adopt_case(*,case,method_name,allocation_path,allocation_sha256):
 from packages.spine.tests import db_util
 d=json.loads(pinned(allocation_path,allocation_sha256),object_pairs_hook=pairs)
 if type(d) is not dict or set(d)!={'version','main_commit','baseline_manifest_sha256','sql_successor_sha256','allocations'} or type(d['version']) is not int or d['version']!=1:
  raise AllocationReadiness('RET1_ALLOCATION_SCHEMA')
 if (d['main_commit'],d['baseline_manifest_sha256'],d['sql_successor_sha256'])!=(MAIN,BASELINE_SHA256,SQL_SHA256):raise AllocationReadiness('RET1_ALLOCATION_SOURCE_BINDING')
 rows=d['allocations']
 if type(rows) is not list:raise AllocationReadiness('RET1_ALLOCATION_ROWS')
 names=[];tenants=[]
 for r in rows:
  if type(r) is not dict or set(r)!={'method_name','tenant_id','slug','seed_required','seed_ref'} or type(r['seed_required']) is not bool:raise AllocationReadiness('RET1_ALLOCATION_ROW_SCHEMA')
  if str(UUID(r['tenant_id']))!=r['tenant_id'] or r['slug']!='ret1-pre-'+r['tenant_id']:raise AllocationReadiness('RET1_ALLOCATION_TENANT')
  if r['seed_required']!=(r['method_name']=='test_legacy_and_foreign_authority_have_no_positive_default'):raise AllocationReadiness('RET1_ALLOCATION_SEED_SCOPE')
  if r['seed_required']:
   ref=r['seed_ref']
   if type(ref) is not dict or set(ref)!={'path','sha256'}:raise AllocationReadiness('RET1_ALLOCATION_SEED_REF')
   seed=json.loads(pinned(ref['path'],ref['sha256']),object_pairs_hook=pairs)
   if seed.get('tenant_id')!=r['tenant_id'] or seed.get('basis')!='fixed-main-before-successor':raise AllocationReadiness('RET1_ALLOCATION_SEED_TENANT')
  elif r['seed_ref'] is not None:raise AllocationReadiness('RET1_ALLOCATION_UNEXPECTED_SEED')
  names.append(r['method_name']);tenants.append(r['tenant_id'])
 expected=set(METHODS)|({PUBLIC_U3} if PUBLIC_U3 in names else set())
 if set(names)!=expected or len(names)!=len(set(names)) or len(tenants)!=len(set(tenants)):raise AllocationReadiness('RET1_ALLOCATION_MEMBERSHIP')
 selected=[r for r in rows if r['method_name']==method_name]
 if len(selected)!=1:raise AllocationReadiness('RET1_ALLOCATION_CASE_ABSENT')
 r=selected[0];case.tenant=r['tenant_id'];case.ret1_legacy_seed_ref=r['seed_ref']
 case.owner=psycopg.connect(db_util.DSN,autocommit=True);case.addCleanup(case.owner.close)
 case.owner.execute("SELECT set_config('app.tenant_id',%s,false)",(case.tenant,))
 actual=case.owner.execute('SELECT synthetic,slug,display_name,activated_at FROM spine.tenants WHERE tenant_id=%s',(case.tenant,)).fetchall()
 if actual!=[(True,r['slug'],'Fictional RET1 preinstalled campus',None)]:raise AllocationReadiness('RET1_ALLOCATION_NATIVE_TENANT_CUSTODY')
 case.app=case.app_connection();case.addCleanup(case.app.close)
 case.assert_runtime_principal(case.app)
