\set ON_ERROR_STOP on
CREATE EXTENSION pgcrypto;
CREATE EXTENSION plpython3u;
DO $block$ BEGIN
 IF current_setting('server_version_num')::integer <> 180006 THEN
  RAISE EXCEPTION 'PROBE_POSTGRES_VERSION_MISMATCH';
 END IF;
END $block$;
SELECT json_build_object('postgres_version',version(),'server_version_num',current_setting('server_version_num'),
 'listen_addresses',current_setting('listen_addresses'),'unix_socket_directories',current_setting('unix_socket_directories'),
 'extensions',(SELECT json_agg(json_build_object('name',extname,'version',extversion) ORDER BY extname)
 FROM pg_extension WHERE extname IN ('pgcrypto','plpython3u')),
 'pgcrypto_digest',encode(digest('fictional-native-probe','sha256'),'hex'));
CREATE FUNCTION public.ret1_native_facts() RETURNS jsonb LANGUAGE plpython3u AS $python$
import json, uuid, sys, os, hashlib

def identity(module):
    path=getattr(module,'__file__',None)
    if path is None:return {'name':module.__name__,'path':None,'sha256':None,'builtin_or_frozen':True}
    actual=os.path.realpath(path)
    with open(actual,'rb') as stream:data=stream.read()
    return {'name':module.__name__,'path':path,'real_path':actual,'bytes':len(data),
            'sha256':hashlib.sha256(data).hexdigest(),'builtin_or_frozen':False}
if tuple(sys.version_info[:3])!=(3,14,8):raise ValueError('PROBE_PYTHON_VERSION_MISMATCH')
modules=[identity(module) for module in (json,json.encoder,json.decoder,json.scanner,uuid)]
uid=identity(uuid)
if uid['bytes']!=38315 or uid['sha256']!='83529261c33ec06057420d8142fa9f8d35a50232bc011ff33d9f442d056cbd9e':
    raise ValueError('PROBE_UUID_SOURCE_MISMATCH')
optional=getattr(uuid,'_uuid',None)
optional_fact={'present':optional is not None,'identity':identity(optional) if optional is not None else None}
libraries=[]
with open('/proc/self/maps','r',encoding='ascii') as stream:
    for line in stream:
        parts=line.rstrip().split(None,5)
        if len(parts)!=6:continue
        path=parts[5]
        if path.endswith(('/plpython3.so','/pgcrypto.so')) or '/libpython3.14.so' in path:
            if not any(item['path']==path for item in libraries):
                with open(path,'rb') as library:data=library.read()
                libraries.append({'path':path,'real_path':os.path.realpath(path),'bytes':len(data),
                                  'sha256':hashlib.sha256(data).hexdigest()})
if not any(item['path'].endswith('/pgcrypto.so') for item in libraries):raise ValueError('PROBE_PGCRYPTO_MAPPING_MISSING')
if not any(item['path'].endswith('/plpython3.so') for item in libraries):raise ValueError('PROBE_PLPYTHON_MAPPING_MISSING')
if not any('/libpython3.14.so' in item['path'] for item in libraries):raise ValueError('PROBE_LIBPYTHON_MAPPING_MISSING')
example={'b':[None,True,'é'],'a':1,'n':1.0}
canonical=json.dumps(example,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
if canonical!='{"a":1,"b":[null,true,"é"],"n":1.0}':raise ValueError('PROBE_JSON_VALUE_MISMATCH')
return json.dumps({'python_version':sys.version,'version_info':list(sys.version_info),
 'executable':sys.executable,'prefix':sys.prefix,'base_prefix':sys.base_prefix,'sys_path':sys.path,
 'flags':{name:getattr(sys.flags,name) for name in ('isolated','no_site','no_user_site','dont_write_bytecode','utf8_mode','safe_path')},
 'uid':os.getuid(),'gid':os.getgid(),'modules':modules,'optional_uuid':optional_fact,
 'loaded_libraries':libraries,'canonical_json':canonical},sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
$python$;
SELECT public.ret1_native_facts();
CREATE FUNCTION public.ret1_native_uuid_array(values_in text[]) RETURNS uuid[] LANGUAGE plpython3u AS $python$
import uuid
return [str(uuid.UUID(value)) for value in values_in]
$python$;
SELECT public.ret1_native_uuid_array(ARRAY[
 '00000000-0000-4000-8000-000000000001',
 '{ABCDEFAB-CDEF-4ABC-8DEF-ABCDEFABCDEF}',
 'abcdefabcdef4abc8defabcdefabcdef',
 'urn:uuid:abcdefab-cdef-4abc-8def-abcdefabcdef']) AS native_uuid_array;
DO $block$
DECLARE actual uuid[];
BEGIN
 actual:=public.ret1_native_uuid_array(ARRAY['00000000-0000-4000-8000-000000000001',
 '{ABCDEFAB-CDEF-4ABC-8DEF-ABCDEFABCDEF}','abcdefabcdef4abc8defabcdefabcdef',
 'urn:uuid:abcdefab-cdef-4abc-8def-abcdefabcdef']);
 IF actual IS DISTINCT FROM ARRAY['00000000-0000-4000-8000-000000000001'::uuid,
 'abcdefab-cdef-4abc-8def-abcdefabcdef'::uuid,'abcdefab-cdef-4abc-8def-abcdefabcdef'::uuid,
 'abcdefab-cdef-4abc-8def-abcdefabcdef'::uuid] THEN RAISE EXCEPTION 'PROBE_UUID_ARRAY_MISMATCH'; END IF;
END
$block$;
DO $block$
DECLARE error_state text; error_message text; refused boolean:=false;
BEGIN
 BEGIN
  PERFORM public.ret1_native_uuid_array(ARRAY['not-a-uuid']);
 EXCEPTION WHEN OTHERS THEN
  GET STACKED DIAGNOSTICS error_state=RETURNED_SQLSTATE,error_message=MESSAGE_TEXT;
  refused:=true;
  RAISE NOTICE 'PROBE_MALFORMED_UUID %',json_build_object('sqlstate',error_state,'message',error_message);
 END;
 IF NOT refused THEN RAISE EXCEPTION 'PROBE_MALFORMED_UUID_ACCEPTED'; END IF;
END
$block$;
