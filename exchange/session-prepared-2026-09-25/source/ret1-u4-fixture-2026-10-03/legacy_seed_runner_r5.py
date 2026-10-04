"""Isolated pre-R2 producer. Source only; future execution requires dispatch.

One owned loopback database, checked original project bytes and pinned binary
psycopg. No candidate module, site startup, ambient DSN, replay or R2 execution.
"""
from __future__ import annotations
import hashlib
import importlib.abc
import importlib.machinery
import importlib.metadata
import importlib.util
import json
import os
from pathlib import Path
import platform
import re
import sys
import types
from datetime import datetime, timezone
from email.parser import Parser
from uuid import UUID

MAIN='f05c1bc6be77437b03643cf3e9b7aac83a8eb36b'
BASE='ddb88213c582ab115743c82b82dec6d626c2c63a0a2f2c37d21fe59bd876706b'
SQL='9ac2ae9518f10b79ccac435f24e7f2eb93a78132f2867a5d1ac1ef7054245432'
SEED='0b63417159389878986e96d2a04153fc51bbdcf8cceb282ae2cd3b6c5eabcf22'
ALLOC='41053e0311632b40d48941fb80774ae1736c3b37a4e9d77e5ee996b92e4ccc63'
SITE='/Users/deepankerseth/Library/Python/3.14/lib/python/site-packages'
DEPENDENCIES='706d9c48e1397164d03efc74fc52eb09e0ab42539d25758710fb031e008d91c3'
LOAD_HOME='/private/tmp/libration-ret1-u4-driver-load-only-r4-20261003'
METADATA={
 'psycopg-3.3.4.dist-info/METADATA':('psycopg',4313,'daef30765d48b6c646bffb62457da8e1e969f0ff3bacf563c14da60f185c253d'),
 'psycopg_binary-3.3.4.dist-info/METADATA':('psycopg-binary',2658,'aa15ed5714933c326b24ccf796938f174968e2cb1d35d59656adee697657d437')}
PROJECT={
 'packages/__init__.py':(0,'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'),
 'packages/spine/__init__.py':(0,'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'),
 'packages/spine/intake/__init__.py':(0,'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'),
 'packages/spine/store/__init__.py':(0,'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'),
 'packages/spine/intake/intake.py':(9666,'a824b638ede717a63996de2ae8636d4e2e7bf4467bdc7edb4ad92898928b2844'),
 'packages/spine/intake/tripwire.py':(17517,'6343f1e52ebc8e9929973ddd06a50111f3615b2be0357fa5c11640433e38eac8'),
 'packages/spine/reasons.py':(5974,'0ff984fe38264793bc4f9cba3f7ed12436f51ab33514a0abfda49aa7f90e411f'),
 'packages/spine/store/envelope.py':(10417,'ff55ac9dd6558a7230a49b770bcba06852ba469488015bc803adb26aae2e3382'),
 'packages/spine/tenancy.py':(8226,'8a116a7e9e44466a6a98cfa536f26842429a2e69e4fc1dfc7bbcb88d94afda24')}
class SeedFailure(RuntimeError):pass

def pairs(items):
 d={}
 for k,v in items:
  if k in d:raise SeedFailure('RET1_PREINSTALL_DUPLICATE_KEY')
  d[k]=v
 return d

def pinned(ref):
 if type(ref) is not dict or set(ref)!={'path','sha256'} or type(ref['path']) is not str or type(ref['sha256']) is not str or re.fullmatch('[0-9a-f]{64}',ref['sha256']) is None:raise SeedFailure('RET1_PREINSTALL_REF')
 p=Path(ref['path'])
 if not p.is_absolute() or any(x.is_symlink() for x in (p,*p.parents)) or not p.is_file() or p.resolve(strict=True)!=p:raise SeedFailure('RET1_PREINSTALL_PATH')
 data=p.read_bytes()
 if hashlib.sha256(data).hexdigest()!=ref['sha256']:raise SeedFailure('RET1_PREINSTALL_DRIFT')
 return data

def save(path,data):
 fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 with os.fdopen(fd,'wb') as f:f.write(data);f.flush();os.fsync(f.fileno())
 return {'path':str(path),'sha256':hashlib.sha256(data).hexdigest()}

def encoded(value):return json.dumps(value,sort_keys=True,ensure_ascii=False,allow_nan=False,indent=2).encode()+b'\n'

def canonical(value):
 if type(value) is not str or str(UUID(value))!=value:raise SeedFailure('RET1_PREINSTALL_UUID')
 return value

class FrozenLoader(importlib.abc.Loader):
 def __init__(self,data,path):self.data=data;self.path=path
 def create_module(self,spec):return None
 def exec_module(self,module):
  module.__file__=self.path
  exec(compile(self.data,self.path,'exec',dont_inherit=True),module.__dict__)

class FrozenDistribution(importlib.metadata.Distribution):
 """Only authenticated METADATA is readable; no filesystem search capability."""
 def __init__(self,raw,binding):
  self._raw=raw;self._text=raw.decode('utf-8');self.binding=types.MappingProxyType(dict(binding))
 def read_text(self,filename):return self._text if filename=='METADATA' else None
 def locate_file(self,path):raise SeedFailure('RET1_PREINSTALL_METADATA_LOCATION_FORBIDDEN')

class SpecOnlyFinder(importlib.abc.MetaPathFinder):
 """Keep normal module resolution, excluding ambient distribution hooks."""
 def __init__(self,finder):self.finder=finder
 def find_spec(self,fullname,path=None,target=None):
  method=getattr(self.finder,'find_spec',None)
  return None if method is None else method(fullname,path,target)

class ClosedFinder(importlib.abc.MetaPathFinder):
 def __init__(self,python,native,distributions):
  self.python=python;self.native=native;self.distributions=distributions
  self.discovery={'psycopg':0,'psycopg-binary':0,'unnamed':0,'not_bound':0}
 def find_distributions(self,context=None):
  name=None if context is None else context.name
  if name is None:
   self.discovery['unnamed']+=1
   return iter(tuple(self.distributions.values()))
  normalized=re.sub(r'[-_.]+','-',name).lower() if type(name) is str else None
  if normalized not in self.distributions:
   self.discovery['not_bound']+=1;return iter(())
  self.discovery[normalized]+=1
  return iter((self.distributions[normalized],))
 def find_spec(self,fullname,path=None,target=None):
  if fullname in self.python:
   data,logical,package=self.python[fullname]
   return importlib.util.spec_from_loader(fullname,FrozenLoader(data,logical),is_package=package)
  if fullname in self.native:
   physical=self.native[fullname]
   return importlib.util.spec_from_file_location(fullname,physical,loader=importlib.machinery.ExtensionFileLoader(fullname,str(physical)))
  if fullname.split('.')[0] in ('packages','psycopg','psycopg_binary'):
   raise ModuleNotFoundError('RET1_PREINSTALL_MODULE_NOT_BOUND')
  return None

def module_name(relative):
 if relative.endswith('/__init__.py'):return relative[:-12].replace('/','.'),True
 return relative[:-3].replace('/','.'),False

def load_private(data,logical,name):
 m=types.ModuleType(name);m.__file__=logical;m.__package__=''
 exec(compile(data,logical,'exec',dont_inherit=True),m.__dict__)
 return m

def prepare_loader(p,home):
 if any(n.split('.')[0] in ('packages','psycopg','psycopg_binary') for n in sys.modules):raise SeedFailure('RET1_PREINSTALL_CACHE_PRESENT')
 python={};native={};seen=set()
 for row in p['project_modules']:
  if type(row) is not dict or set(row)!={'source_path','path','sha256','bytes'}:raise SeedFailure('RET1_PREINSTALL_PROJECT_ROW')
  logical=row['source_path']
  if logical in seen or logical not in PROJECT or (row['bytes'],row['sha256'])!=PROJECT[logical]:raise SeedFailure('RET1_PREINSTALL_PROJECT_BINDING')
  seen.add(logical);data=pinned({'path':row['path'],'sha256':row['sha256']})
  if len(data)!=row['bytes']:raise SeedFailure('RET1_PREINSTALL_PROJECT_SIZE')
  name,package=module_name(logical);python[name]=(data,logical,package)
 if seen!=set(PROJECT):raise SeedFailure('RET1_PREINSTALL_PROJECT_CLOSURE')
 if p['dependency_manifest']['sha256']!=DEPENDENCIES:raise SeedFailure('RET1_PREINSTALL_DEPENDENCY_BINDING')
 manifest=json.loads(pinned(p['dependency_manifest']),object_pairs_hook=pairs)
 driver=manifest['driver']
 if type(driver) is not dict or set(driver)!={'site','version','implementation','files','metadata'} or (driver['site'],driver['version'],driver['implementation'])!=(SITE,'3.3.4','binary'):raise SeedFailure('RET1_PREINSTALL_DRIVER_BINDING')
 # Retain every explicitly inventoried driver byte before any module executes.
 # Native extensions/libs are materialized from those same retained buffers in
 # a new owned projection; dlopen never points back at mutable user-site files.
 retained={}
 for row in driver['files']:
  if type(row) is not dict or set(row)!={'relative_path','bytes','sha256'}:raise SeedFailure('RET1_PREINSTALL_DRIVER_ROW')
  rel=row['relative_path'];q=Path(rel)
  if q.is_absolute() or '..' in q.parts or q.parts[0] not in ('psycopg','psycopg_binary') or rel in retained or '__pycache__' in q.parts:raise SeedFailure('RET1_PREINSTALL_DRIVER_PATH')
  data=pinned({'path':str(Path(SITE)/q),'sha256':row['sha256']})
  if len(data)!=row['bytes']:raise SeedFailure('RET1_PREINSTALL_DRIVER_SIZE')
  retained[rel]=data
 if len(retained)!=105 or sum(len(v) for v in retained.values())!=17462037 or 'psycopg/__init__.py' not in retained or 'psycopg_binary/__init__.py' not in retained:raise SeedFailure('RET1_PREINSTALL_DRIVER_EMPTY')
 if type(driver['metadata']) is not list or len(driver['metadata'])!=2 or {r.get('relative_path') for r in driver['metadata'] if type(r) is dict}!=set(('psycopg-3.3.4.dist-info/METADATA','psycopg_binary-3.3.4.dist-info/METADATA')):raise SeedFailure('RET1_PREINSTALL_METADATA_CLOSURE')
 distributions={}
 for row in driver['metadata']:
  if type(row) is not dict or set(row)!={'relative_path','bytes','sha256'}:raise SeedFailure('RET1_PREINSTALL_METADATA')
  if row['relative_path'] not in ('psycopg-3.3.4.dist-info/METADATA','psycopg_binary-3.3.4.dist-info/METADATA'):raise SeedFailure('RET1_PREINSTALL_METADATA_PATH')
  raw=pinned({'path':str(Path(SITE)/row['relative_path']),'sha256':row['sha256']})
  name,size,digest=METADATA[row['relative_path']]
  if (row['bytes'],row['sha256'])!=(size,digest) or len(raw)!=size:raise SeedFailure('RET1_PREINSTALL_METADATA_SIZE')
  try:headers=Parser().parsestr(raw.decode('utf-8'))
  except (UnicodeError,ValueError):raise SeedFailure('RET1_PREINSTALL_METADATA_FORMAT') from None
  if headers.get_all('Name')!=[name] or headers.get_all('Version')!=['3.3.4']:raise SeedFailure('RET1_PREINSTALL_METADATA_IDENTITY')
  distributions[name]=FrozenDistribution(raw,{'relative_path':row['relative_path'],'bytes':size,'sha256':digest,'name':name,'version':'3.3.4'})
 # R5 creates each native-projection ancestor itself; never chmod/adopt.
 if not home.is_absolute() or any(x.is_symlink() for x in (home,*home.parents)) or home.resolve(strict=True)!=home:raise SeedFailure('RET1_PREINSTALL_NATIVE_DIRECTORY')
 root=home/'driver';root.mkdir(mode=0o700)
 directory=root.lstat()
 if not root.is_dir() or root.is_symlink() or root.resolve(strict=True)!=root or directory.st_uid!=os.getuid() or directory.st_mode & 0o7777!=0o700:raise SeedFailure('RET1_PREINSTALL_NATIVE_DIRECTORY')
 created_directories={root}
 for rel,data in retained.items():
  q=Path(rel)
  if q.suffix=='.py':
   name,package=module_name(rel);python[name]=(data,str(Path(SITE)/q),package)
  elif rel.endswith('.so') or rel.endswith('.dylib'):
   if str(q)!=rel or any(part in ('','.','..') for part in q.parts):raise SeedFailure('RET1_PREINSTALL_NATIVE_DIRECTORY')
   parent=root
   for part in q.parts[:-1]:
    parent=parent/part
    if parent not in created_directories:
     parent.mkdir(mode=0o700)
     created_directories.add(parent)
    directory=parent.lstat()
    if not parent.is_dir() or parent.is_symlink() or parent.resolve(strict=True)!=parent or directory.st_uid!=os.getuid() or directory.st_mode & 0o7777!=0o700:raise SeedFailure('RET1_PREINSTALL_NATIVE_DIRECTORY')
   dst=root/q;save(dst,data)
   if rel.endswith('.so'):
    suffix='.cpython-314-darwin.so'
    if not rel.endswith(suffix):raise SeedFailure('RET1_PREINSTALL_NATIVE_ABI')
    native[rel[:-len(suffix)].replace('/','.')]=dst
 finder=ClosedFinder(python,native,distributions)
 # Distribution.discover consults all meta-path distribution hooks. Only this
 # private finder has that capability; other finders retain module lookup only.
 sys.meta_path[:]=[finder]+[SpecOnlyFinder(f) for f in sys.meta_path]
 return finder,driver


def observed_text(value,kind):
 if value is None:return {'state':'UNAVAILABLE','value':None}
 if type(value) is not str:return {'state':'INVALID_TYPE','value':None}
 allowed=(re.fullmatch(r'[0-9]{1,4}(?:\.[0-9]{1,4}){1,3}(?:(?:a|b|rc|\.post|\.dev)[0-9]{1,4})?',value) is not None) if kind=='version' else value in ('binary','c','python')
 return {'state':'OBSERVED','value':value} if allowed else {'state':'INVALID_FORMAT','value':None}

def failure_kind(error):
 if isinstance(error,SeedFailure):return 'CONTRACT'
 if isinstance(error,ImportError):return 'IMPORT'
 if isinstance(error,OSError):return 'NATIVE_OR_FILESYSTEM'
 if isinstance(error,(MemoryError,RecursionError)):return 'RESOURCE'
 if isinstance(error,(KeyboardInterrupt,SystemExit)):return 'CANCELLED'
 return 'UNEXPECTED'

def load_driver(p,home,facts):
 """Shared full-preinstall/load-only path; all operands precede the guard."""
 facts['driver']={'import_state':'NOT_STARTED','guard':'NOT_REACHED',
  'package_version':{'state':'UNAVAILABLE','value':None},
  'binary_version':{'state':'UNAVAILABLE','value':None},
  'implementation':{'state':'UNAVAILABLE','value':None},
  'distributions':[], 'private_lookup_counts':None,
  'python':platform.python_version(),'machine':platform.machine(),
  'isolated':sys.flags.isolated,'no_site':sys.flags.no_site,
  'dont_write_bytecode':sys.flags.dont_write_bytecode,
  'requested_implementation':observed_text(os.environ.get('PSYCOPG_IMPL'),'implementation')}
 finder,driver=prepare_loader(p,home)
 facts['driver_inputs']={'dependency_manifest':dict(p['dependency_manifest']),
  'project_modules':[dict(row) for row in p['project_modules']],
  'files':[dict(row) for row in driver['files']],
  'metadata':[dict(row) for row in driver['metadata']]}
 facts['driver']['import_state']='STARTED'
 try:
  import psycopg
  import psycopg_binary
 except BaseException as error:
  facts['driver']['import_state']='FAILED'
  facts['driver']['import_failure_kind']=failure_kind(error)
  facts['driver']['private_lookup_counts']=dict(finder.discovery)
  raise SeedFailure('RET1_PREINSTALL_DRIVER_IMPORT') from None
 facts['driver']['import_state']='RETURNED'
 package=getattr(psycopg,'__version__',None)
 binary=getattr(psycopg_binary,'__version__',None)
 implementation=getattr(psycopg.pq,'__impl__',None)
 facts['driver']['package_version']=observed_text(package,'version')
 facts['driver']['binary_version']=observed_text(binary,'version')
 facts['driver']['implementation']=observed_text(implementation,'implementation')
 valid_lookup=True
 for name in ('psycopg','psycopg-binary'):
  item={'requested_name':name,'state':'UNAVAILABLE','version':{'state':'UNAVAILABLE','value':None},'binding':None}
  try:
   distribution=importlib.metadata.distribution(name)
   value=importlib.metadata.version(name)
   if distribution is not finder.distributions[name]:
    item['state']='NOT_PRIVATE';valid_lookup=False
   else:
    item.update(state='PRIVATE_RETAINED',version=observed_text(value,'version'),binding=dict(distribution.binding))
    if type(value) is not str or value!='3.3.4':valid_lookup=False
  except BaseException as error:
   item['state']='LOOKUP_FAILED';item['failure_kind']=failure_kind(error);valid_lookup=False
  facts['driver']['distributions'].append(item)
 facts['driver']['private_lookup_counts']=dict(finder.discovery)
 if any(item['state']=='LOOKUP_FAILED' for item in facts['driver']['distributions']):
  raise SeedFailure('RET1_PREINSTALL_METADATA_LOOKUP')
 facts['driver']['guard']='CHECKING'
 if type(package) is not str or package!='3.3.4' or type(binary) is not str or binary!='3.3.4' or type(implementation) is not str or implementation!='binary' or os.environ.get('PSYCOPG_IMPL')!='binary' or not valid_lookup:
  facts['driver']['guard']='REFUSED'
  raise SeedFailure('RET1_PREINSTALL_DRIVER')
 facts['driver']['guard']='PASSED'
 return psycopg

def load_only_environment():
 required={'PATH':'/usr/bin:/bin','LANG':'C','LC_ALL':'C','PSYCOPG_IMPL':'binary'}
 actual=dict(os.environ);optional='__CF_USER_TEXT_ENCODING'
 if optional in actual:
  value=actual.pop(optional)
  match=re.fullmatch(r'0x([0-9A-Fa-f]{1,8}):0x0:0x0',value)
  if match is None or int(match.group(1),16)!=os.getuid():raise SeedFailure('RET1_DRIVER_ENVIRONMENT')
  del os.environ[optional]
 if actual!=required or dict(os.environ)!=required:raise SeedFailure('RET1_DRIVER_ENVIRONMENT')

def load_only(request):
 """Closed driver check. No call to main, producer, allocator or connection."""
 home=None;facts={'version':1,'kind':'RET1_DRIVER_LOAD_ONLY_R4',
  'status':'NOT_STARTED','phase':'AUTHENTICATE','scope':'DRIVER_LOAD_ONLY',
  'connect_attempted':False,'seed_executed':False,'allocator_executed':False,
  'failures':[]};failed=False
 try:
  if type(request) is not dict or set(request)!={'version','runner','output_dir','project_modules','dependency_manifest'} or type(request['version']) is not int or request['version']!=1:raise SeedFailure('RET1_DRIVER_REQUEST')
  digest=globals().get('__ret1_authenticated_source_sha256__')
  if type(digest) is not str or re.fullmatch('[0-9a-f]{64}',digest) is None or request['runner']!={'path':__file__,'sha256':digest}:raise SeedFailure('RET1_DRIVER_ENTRY_BINDING')
  if type(request['project_modules']) is not list:raise SeedFailure('RET1_DRIVER_PROJECT_REQUEST')
  if request['output_dir']!=LOAD_HOME:raise SeedFailure('RET1_DRIVER_OUTPUT_BINDING')
  load_only_environment()
  if not (sys.version_info[:2]==(3,14) and platform.machine()=='arm64' and sys.flags.isolated==1 and sys.flags.no_site==1 and sys.flags.dont_write_bytecode==1):raise SeedFailure('RET1_PREINSTALL_INTERPRETER')
  target=Path(LOAD_HOME);parent=target.parent
  if any(x.is_symlink() for x in (target,*target.parents)) or not parent.is_dir() or parent.resolve(strict=True)!=parent:raise SeedFailure('RET1_DRIVER_OUTPUT')
  target.mkdir(mode=0o700);home=target
  if home.stat().st_mode & 0o777!=0o700 or home.stat().st_uid!=os.getuid():raise SeedFailure('RET1_DRIVER_OUTPUT_CUSTODY')
  facts.update(phase='LOAD',utc_start=datetime.now(timezone.utc).isoformat(),
   runner_ref=dict(request['runner']),output_dir=str(home),replay='FORBIDDEN')
  load_driver(request,home,facts)
  facts['phase']='COMPLETE';facts['status']='DRIVER_LOAD_COMPLETE'
 except BaseException as error:
  failed=True;facts['status']='DRIVER_LOAD_FAILED'
  facts['failures'].append({'phase':facts['phase'],'kind':failure_kind(error),
   'code':str(error) if type(error) is SeedFailure else 'RET1_DRIVER_LOAD_FAILURE'})
 if home is None:
  print(json.dumps({'version':1,'status':'DRIVER_LOAD_FAILED','code':'RET1_DRIVER_SETUP_FAILURE'}));return 1
 facts['utc_end']=datetime.now(timezone.utc).isoformat()
 try:receipt=save(home/'RECEIPT.json',encoded(facts))
 except BaseException:
  print(json.dumps({'version':1,'status':'DRIVER_LOAD_FAILED','code':'RET1_DRIVER_CAPTURE_FAILURE'}));return 1
 print(json.dumps({'version':1,'status':facts['status'],'receipt_ref':receipt},sort_keys=True))
 return 1 if failed else 0

# Wordless native identities. Equal counts alone do not prove seed lineage.
def inventory(conn,tenant_ids):
 result=[]
 for tenant in tenant_ids:
  canonical(tenant);conn.execute("SELECT set_config('app.tenant_id',%s,false)",(tenant,))
  rows=conn.execute("SELECT r.report_id,r.card_id,r.received_at,s.staging_id,s.payload->'content_commitment'->>'dek_ref',d.dek_id FROM spine.reports r LEFT JOIN spine.event_staging s ON s.tenant_id=r.tenant_id AND s.card_id=r.card_id AND s.literal='report.received' LEFT JOIN spine.dek_registry d ON d.tenant_id=r.tenant_id AND d.card_id=r.card_id AND d.dek_id::text=s.payload->'content_commitment'->>'dek_ref' AND d.data_class='report_content' WHERE r.tenant_id=%s ORDER BY r.report_id,s.staging_id",(tenant,)).fetchall()
  for r in rows:
   result.append({'tenant_id':tenant,'report_id':str(r[0]),'card_id':str(r[1]),'received_at':r[2].isoformat(),'received_staging_id':str(r[3]) if r[3] is not None else None,'source_dek_id':str(r[4]) if r[4] is not None else None,'native_dek_id':str(r[5]) if r[5] is not None else None})
 return result

def validate_allocation(conn,draft,seeds,allocator):
 if type(draft) is not dict or set(draft)!={'version','main_commit','baseline_manifest_sha256','sql_successor_sha256','allocations'} or type(draft['version']) is not int or draft['version']!=1 or (draft['main_commit'],draft['baseline_manifest_sha256'],draft['sql_successor_sha256'])!=(MAIN,BASE,SQL):raise SeedFailure('RET1_PREINSTALL_MAP')
 rows=draft['allocations'];expected=list(allocator.METHODS)+([allocator.PUBLIC_U3] if _include else [])
 if type(rows) is not list or [r.get('method_name') for r in rows if type(r) is dict]!=expected:raise SeedFailure('RET1_PREINSTALL_MEMBERSHIP')
 tenants=[]
 for r in rows:
  if set(r)!={'method_name','tenant_id','slug','seed_required'} or type(r['seed_required']) is not bool:raise SeedFailure('RET1_PREINSTALL_MAP_ROW')
  tenant=canonical(r['tenant_id']);tenants.append(tenant)
  if r['slug']!='ret1-pre-'+tenant or r['seed_required']!=(r['method_name']=='test_legacy_and_foreign_authority_have_no_positive_default'):raise SeedFailure('RET1_PREINSTALL_MAP_SCOPE')
  actual=conn.execute('SELECT synthetic,slug,display_name,activated_at FROM spine.tenants WHERE tenant_id=%s',(tenant,)).fetchall()
  if actual!=[(True,r['slug'],'Fictional RET1 preinstalled campus',None)]:raise SeedFailure('RET1_PREINSTALL_TENANT_NATIVE')
 if len(tenants)!=len(set(tenants)):raise SeedFailure('RET1_PREINSTALL_DUPLICATE_TENANT')
 legacy='test_legacy_and_foreign_authority_have_no_positive_default'
 if type(seeds) is not dict or set(seeds)!={legacy}:raise SeedFailure('RET1_PREINSTALL_SEEDS')
 seed=seeds[legacy];tenant=rows[expected.index(legacy)]['tenant_id']
 if type(seed) is not dict or set(seed)!={'version','basis','tenant_id','rows'} or type(seed['version']) is not int or seed['version']!=1 or seed['tenant_id']!=tenant or seed['basis']!='fixed-main-before-successor':raise SeedFailure('RET1_PREINSTALL_SEED_RESULT')
 if type(seed['rows']) is not list or [r.get('kind') for r in seed['rows'] if type(r) is dict]!=['legacy_receipt','foreign_receipt','foreign_policy','missing_version']:raise SeedFailure('RET1_PREINSTALL_SEED_MEMBERSHIP')
 native=inventory(conn,tenants)
 if len(native)!=4 or len({r['report_id'] for r in native})!=4:raise SeedFailure('RET1_PREINSTALL_FOUR_NATIVE_BIRTHS')
 if any(len({r[key] for r in native})!=4 or any(r[key] is None for r in native) for key in ('card_id','received_staging_id','source_dek_id','native_dek_id')):raise SeedFailure('RET1_PREINSTALL_NATIVE_IDENTITY_UNIQUENESS')
 if any(len({r.get(key) for r in seed['rows'] if type(r) is dict})!=4 for key in ('report_id','card_id','received_staging_id','source_dek_id')) or {r.get('report_id') for r in seed['rows'] if type(r) is dict}!={r['report_id'] for r in native}:raise SeedFailure('RET1_PREINSTALL_SEED_IDENTITY_UNIQUENESS')
 by_id={r['report_id']:r for r in native}
 for r in seed['rows']:
  if type(r) is not dict or set(r)!={'kind','tenant_id','report_id','card_id','received_staging_id','source_dek_id','received_at','source_marker','person_ref'}:raise SeedFailure('RET1_PREINSTALL_SEED_ROW')
  for key in ('tenant_id','report_id','card_id','received_staging_id','source_dek_id'):canonical(r[key])
  actual=by_id.get(r['report_id'])
  conn.execute("SELECT set_config('app.tenant_id',%s,false)",(r['tenant_id'],))
  birth=conn.execute("SELECT r.reporter_ref,r.content_text,r.source_channel,d.person_ref,d.shredded_at FROM spine.reports r JOIN spine.dek_registry d ON d.tenant_id=r.tenant_id AND d.card_id=r.card_id AND d.dek_id=%s WHERE r.tenant_id=%s AND r.report_id=%s",(r['source_dek_id'],r['tenant_id'],r['report_id'])).fetchall()
  if birth!=[(r['person_ref'],r['source_marker'],'member_web',r['person_ref'],None)]:raise SeedFailure('RET1_PREINSTALL_NATIVE_SOURCE_BINDING')
  if actual is None or any(actual[k]!=r[k] for k in ('tenant_id','report_id','card_id','received_at','received_staging_id','source_dek_id')) or actual['native_dek_id']!=r['source_dek_id']:raise SeedFailure('RET1_PREINSTALL_NATIVE_JOIN')
 return native

_include=False

def main(request):
 global _include
 home=None;conn=None;before=None;facts={'version':1,'status':'NOT_STARTED','phase':'AUTHENTICATE','partial_state':'NOT_OBSERVED','failures':[]};failed=False;draft=None;seeds=None;map_ref=None
 try:
  if type(request) is not dict or set(request)!={'version','worker','port','output_dir','preinstall'} or type(request['version']) is not int or request['version']!=1:raise SeedFailure('RET1_PREINSTALL_REQUEST')
  if type(request['worker']) is not int or request['worker']<1 or type(request['port']) is not int or request['port']!=5501+request['worker'] or request['port']>65535:raise SeedFailure('RET1_PREINSTALL_TRANSPORT')
  p=request['preinstall']
  if type(p) is not dict or set(p)!={'kind','runner','seed','allocator','project_modules','dependency_manifest','include_public_u3','timeout_seconds'} or p['kind']!='PYTHON' or type(p['include_public_u3']) is not bool or type(p['timeout_seconds']) is not int or p['timeout_seconds']!=120:raise SeedFailure('RET1_PREINSTALL_CONFIG')
  _include=p['include_public_u3']
  if p['seed']['sha256']!=SEED or p['allocator']['sha256']!=ALLOC:raise SeedFailure('RET1_PREINSTALL_SUPPLIER')
  seed_bytes=pinned(p['seed']);alloc_bytes=pinned(p['allocator'])
  if not (sys.version_info[:2]==(3,14) and platform.machine()=='arm64' and sys.flags.isolated==1 and sys.flags.no_site==1 and sys.flags.dont_write_bytecode==1):raise SeedFailure('RET1_PREINSTALL_INTERPRETER')
  parent=Path(request['output_dir'])
  if not parent.is_absolute() or any(x.is_symlink() for x in (parent,*parent.parents)) or parent.resolve(strict=True)!=parent or not parent.is_dir():raise SeedFailure('RET1_PREINSTALL_OUTPUT')
  home=parent/'preinstall';home.mkdir(mode=0o700)
  facts.update(phase='LOAD',source_pins=p,utc_start=datetime.now(timezone.utc).isoformat(),commit_model='PER_TENANT_AND_PER_INTAKE_CALL',replay='FORBIDDEN')
  psycopg=load_driver(p,home,facts)
  from psycopg.pq import TransactionStatus
  seed=load_private(seed_bytes,p['seed']['path'],'_ret1_original_seed')
  allocator=load_private(alloc_bytes,p['allocator']['path'],'_ret1_original_allocation')
  facts['phase']='CONNECT'
  conn=psycopg.connect(host='127.0.0.1',port=request['port'],dbname='postgres',user='postgres',password='test',autocommit=True,connect_timeout=5,sslmode='disable',gssencmode='disable',passfile='/dev/null')
  identity=conn.execute('SELECT session_user,current_user,inet_server_addr()::text,inet_server_port(),current_database()').fetchone()
  if identity!=('postgres','postgres','127.0.0.1/32',5432,'postgres') and identity!=('postgres','postgres','127.0.0.1',5432,'postgres'):
   # Docker forwarding may expose a bridge address, but it may not change
   # server/role identity; retain actual address rather than invent loopback.
   if identity is None or identity[0:2]!=('postgres','postgres') or identity[3:]!=(5432,'postgres'):raise SeedFailure('RET1_PREINSTALL_OWNER')
  facts['native_owner']={'session_user':identity[0],'current_user':identity[1],'server_addr':identity[2],'server_port':identity[3],'database':identity[4]}
  before={str(r[0]) for r in conn.execute('SELECT tenant_id FROM spine.tenants').fetchall()}
  facts['phase']='PREPARE_CASES'
  draft,seeds=allocator.prepare_cases(conn=conn,seed_legacy=seed.seed_legacy,include_public_u3=_include)
  facts['phase']='VERIFY_NATIVE'
  facts['native_births']=validate_allocation(conn,draft,seeds,allocator)
  if conn.closed or not conn.autocommit or conn.info.transaction_status!=TransactionStatus.IDLE or conn.execute("SELECT to_regnamespace('retention_private')").fetchone()!=(None,):raise SeedFailure('RET1_PREINSTALL_COMPLETE_STATE')
  facts['partial_state']='COMPLETE_NATIVE_OBSERVATION';facts['phase']='CLOSE'
 except BaseException as error:
  failed=True;facts['failures'].append({'phase':facts['phase'],'type':type(error).__name__,'code':str(error) if type(error) is SeedFailure else 'RET1_PREINSTALL_FAILURE'})
  # The producer may have committed earlier births. Inspect the SAME real
  # still-idle owner only; no reconnect, repeated seed, or count-based mapping.
  if conn is not None and before is not None:
   try:
    if conn.closed or not conn.autocommit or conn.info.transaction_status!=TransactionStatus.IDLE:raise SeedFailure('RET1_PREINSTALL_PARTIAL_UNKNOWN')
    new=[str(r[0]) for r in conn.execute('SELECT tenant_id FROM spine.tenants').fetchall() if str(r[0]) not in before]
    facts['committed_new_tenants']=new;facts['native_births']=inventory(conn,new)
    facts['partial_state']='OBSERVED_SAME_OWNER_COMMITTED_IDENTITIES'
   except BaseException as partial:
    facts['partial_state']='UNKNOWN';facts['failures'].append({'phase':'PARTIAL_OBSERVATION','type':type(partial).__name__,'code':'RET1_PREINSTALL_PARTIAL_UNKNOWN'})
 finally:
  if conn is not None:
   try:
    conn.close()
    if not conn.closed:raise SeedFailure('RET1_PREINSTALL_CLOSE_UNCONFIRMED')
    facts['owner_cleanup']='CLOSED'
   except BaseException as error:
    failed=True;facts['owner_cleanup']='UNKNOWN';facts['failures'].append({'phase':'CLOSE','type':type(error).__name__,'code':'RET1_PREINSTALL_CLOSE_FAILURE'})
 if home is None:
  print(json.dumps({'version':1,'status':'PREINSTALL_FAILED','code':'RET1_PREINSTALL_FAILURE'}));return 1
 try:
  if not failed:
   legacy='test_legacy_and_foreign_authority_have_no_positive_default'
   seed_ref=save(home/'LEGACY-SEED.json',encoded(seeds[legacy]))
   for row in draft['allocations']:row['seed_ref']=seed_ref if row['seed_required'] else None
   map_ref=save(home/'CASE-ALLOCATION.json',encoded(draft))
  facts['status']='PREINSTALL_FAILED' if failed else 'PREINSTALL_COMPLETE'
  facts['utc_end']=datetime.now(timezone.utc).isoformat()
  facts['case_allocation_ref']=map_ref
  receipt=save(home/'RECEIPT.json',encoded(facts))
 except BaseException:
  print(json.dumps({'version':1,'status':'PREINSTALL_FAILED','code':'RET1_PREINSTALL_CAPTURE_FAILURE'}));return 1
 print(json.dumps({'version':1,'status':facts['status'],'case_allocation_ref':map_ref,'receipt_ref':receipt},sort_keys=True))
 return 1 if failed else 0
