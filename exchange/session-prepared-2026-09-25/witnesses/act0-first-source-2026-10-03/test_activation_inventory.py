"""Independent ACT0-I parser/instrument witnesses. Future APIs are proposed.
Synthetic local Git objects are test data, never production acceptance. UNRUN.
No subprocess, product import or object construction occurs at collection.
"""
import ast
import copy
import hashlib
import importlib
import json
from pathlib import Path
import tempfile
import unittest
import zlib
from contextlib import contextmanager

IDS = (
 'common_enclosure','campus_activation','campus_timezone','campus_values',
 'retained_registry','words','published_seat_names','shield_seats',
 'after_hours_handoff','campus_contacts','crisis_resources','ses','sms',
 'emergency_relay_reveal','timestamps','real_mind','hidden_twin','pager','voice',
 'coordinator_outage','purpose_keys','access_identity','superseded_exports',
 'presence','canonical_format','retention_keys','deployment_database',
 'procurement_outside_seats','handoff_fictional','ride_back_eligibility_answer',
 'ride_back.terminal','mb1_receipt','reentered_triage','dev_member_author')
PURPOSES = ('inventory','fictional_only','controlled_founder_rehearsal','real_campus',
            'terminal_select','terminal_commit','ratified_policy','unverified_source')
CENSUS = ('packages/spine/enclosure.py','packages/spine/ride_back.py',
          'packages/spine/worker.py','packages/spine/triage/handoff.py')
IMPLEMENTATION = ('packages/spine/enclosure.py','packages/spine/enclosure_declarations.py',
                  'packages/spine/ride_back.py','packages/spine/worker.py',
                  'tools/activation_inventory.py')
WITNESS = ('packages/spine/tests/test_activation_enclosure.py',
           'packages/spine/tests/test_activation_inventory.py')
SCHEMA = ('exchange/ACTIVATION_DECLARATION_SCHEMA.json','exchange/ACTIVATION_RECEIPT_SCHEMA.json')
DEPENDENCIES = ('packages/spine/tests/test_verification.py','packages/spine/tests/db_util.py')
STATES = {'common_enclosure':'infrastructure','ride_back.terminal':'shared_enforced'}
LIMITATIONS = ['ACT1_OWED','WS1_OWED','OTHER_INTEGRATIONS_OWED','REAL_USE_UNAUTHORIZED','BOUNDED_CENSUS_ONLY']
RANKS = {'RUN':1,'SABOTAGE':2,'ORDINARY':3,'BYPASS':4,'LANDING':5,'PROVENANCE':6,'ADMISSION_MANIFEST':7}
SITES = (
 'handoff._start->_fictional','handoff.sweep->_fictional',
 'ride_back.askable->_fictional','ride_back.approve->_fictional',
 'ride_back.receivable:synthetic_sql','ride_back._LIVE_TOKEN:synthetic_sql',
 'ride_back.closable->enclosure.require_enclosure:terminal_select',
 'worker._terminal->ride_back.closable',
 'worker._terminal->_close_ride_back_unverified',
 'worker._close_ride_back_unverified->enclosure.require_enclosure:terminal_commit',
 'enclosure.require_enclosure:terminal_select_read',
 'enclosure.require_enclosure:terminal_commit_share_read')
E_CASES = ['E-ACT0-1','E-ACT0-2','E-ACT0-3','E-ACT0-4']
C_CASES = ['C1','C2','C3','C4']
CONTROL_CASES=['P'+str(i).zfill(2) for i in range(1,4)]+['I'+str(i).zfill(2) for i in range(1,7)]+['FP'+str(i).zfill(2) for i in range(1,8)]+['RC'+str(i).zfill(2) for i in range(1,20)]

INITIAL_STATES={i:('incumbent_separate' if i in ('campus_timezone','retained_registry','timestamps','real_mind','pager','canonical_format','procurement_outside_seats','handoff_fictional','ride_back_eligibility_answer') else 'unverified' if i in ('deployment_database','mb1_receipt','reentered_triage','dev_member_author') else 'planned') for i in IDS}


def cjson(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf-8')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def fileset(files,paths):
    rows=[{'path':p,'sha256':sha(files[p])} for p in sorted(paths,key=lambda p:p.encode())]
    return rows,sha(cjson(rows))


def declarations():
    result= {'schema_version':1,'rows':[
        {'schema_version':1,'id':i,'owner':'ACT0-fixture','purposes':(['terminal_commit','terminal_select'] if i=='ride_back.terminal' else ['inventory']),
         'state':INITIAL_STATES[i],'source_anchors':[],'consumer_sites':[],
         'gate_names':[],'authority_refs':[],'evidence_refs':[],
         'next_owned_plan':'exchange/ACT0-FIXTURE-OWED.md'} for i in IDS]}

    by_id={row['id']:row for row in result['rows']}
    for capability,sites in fixture_sites().items():
        by_id[capability]['source_anchors']=copy.deepcopy(sites)
        by_id[capability]['consumer_sites']=copy.deepcopy(sites)
        by_id[capability]['purposes']=sorted(set(site['purpose'] for site in sites))
    return result


def policy(decl):
    projected=[]
    for row in decl['rows']:
        projected.append({k:copy.deepcopy(row[k]) for k in ('id','owner','purposes','source_anchors','consumer_sites','gate_names','authority_refs','next_owned_plan')})
    return {'schema_version':1,'runtime':{'capability_id':'ride_back.terminal',
        'purposes':['terminal_select','terminal_commit'],'predicate':'STORED_SYNTHETIC_TRUE'},
        'rows':sorted(projected,key=lambda r:r['id'].encode())}


# Actual SQL/AST text fixtures, never executed. Independent concrete sources.
SOURCE_FIXTURE = {
 CENSUS[0]: b"def require_enclosure(cur, *, tenant_id, capability, purpose):\n    if purpose == 'terminal_commit':\n        cur.execute('SELECT synthetic FROM spine.tenants WHERE tenant_id=%s FOR SHARE', (tenant_id,))\n    else:\n        cur.execute('SELECT synthetic FROM spine.tenants WHERE tenant_id=%s', (tenant_id,))\n",
 CENSUS[1]: b"from packages.spine import enclosure\n_NEWEST_ASK = ' ORDER BY a.created_at DESC, a.ask_id DESC LIMIT 1'\n_LIVE_TOKEN = 'SELECT t.synthetic FROM spine.tenants t WHERE t.synthetic'\ndef _fictional(cur, tenant_id):\n    cur.execute('SELECT synthetic FROM spine.tenants WHERE tenant_id=%s', (tenant_id,))\n    return True\ndef askable(cur, tenant_id, card_id, *, at):\n    return _fictional(cur, tenant_id)\ndef approve(cur, tenant_id):\n    return _fictional(cur, tenant_id)\ndef receivable(cur, tenant_id):\n    cur.execute('SELECT t.synthetic FROM spine.tenants t', (tenant_id,))\ndef closable(cur, tenant_id):\n    enclosure.require_enclosure(cur, tenant_id=tenant_id, capability='ride_back.terminal', purpose='terminal_select')\n    cur.execute('SELECT card_id FROM spine.cards' + _NEWEST_ASK, (tenant_id,))\n",
 CENSUS[2]: b"from packages.spine import ride_back, enclosure\ndef _close_ride_back_unverified(conn, tenant_id, card_id):\n    with conn.transaction():\n        enclosure.require_enclosure(conn.cursor(), tenant_id=tenant_id, capability='ride_back.terminal', purpose='terminal_commit')\ndef _terminal(conn, tenant_id):\n    closing=ride_back.closable(conn.cursor(), tenant_id)\n    for card in closing:\n        _close_ride_back_unverified(conn, tenant_id, card)\n",
 CENSUS[3]: b"def _fictional(cur, tenant_id):\n    cur.execute('SELECT synthetic FROM spine.tenants WHERE tenant_id=%s', (tenant_id,))\ndef _start(cur, tenant_id):\n    for table in ('emergency_handoff_settings','send_policy','tenant_send_freeze','releases','graph_releases','operators','tenants'):\n        cur.execute('LOCK TABLE spine.' + table + ' IN SHARE MODE')\n    _fictional(cur, tenant_id)\ndef sweep(cur, tenant_id):\n    _fictional(cur, tenant_id)\n",
}


# Independent named-site registration from the fixed text fixture above.
# This builder uses only that literal source; it never sees subject output.
def fixture_sites(sources=None):
    sources=SOURCE_FIXTURE if sources is None else sources
    descriptions=[
      (CENSUS[3],'_start','_fictional(cur, tenant_id)','direct_local','_fictional','handoff_fictional','fictional_only',1),
      (CENSUS[3],'sweep','_fictional(cur, tenant_id)','direct_local','_fictional','handoff_fictional','fictional_only',1),
      (CENSUS[1],'askable','_fictional(cur, tenant_id)','direct_local','_fictional','ride_back_eligibility_answer','fictional_only',1),
      (CENSUS[1],'approve','_fictional(cur, tenant_id)','direct_local','_fictional','ride_back_eligibility_answer','fictional_only',1),
      (CENSUS[1],'receivable',"cur.execute('SELECT t.synthetic FROM spine.tenants t', (tenant_id,))",'literal_sql','cur.execute','ride_back_eligibility_answer','fictional_only',1),
      (CENSUS[1],'<module>',"_LIVE_TOKEN = 'SELECT t.synthetic FROM spine.tenants t WHERE t.synthetic'",'named_sql','_LIVE_TOKEN','ride_back_eligibility_answer','fictional_only',1),
      (CENSUS[1],'closable',"enclosure.require_enclosure(cur, tenant_id=tenant_id, capability='ride_back.terminal', purpose='terminal_select')",'qualified','enclosure.require_enclosure','ride_back.terminal','terminal_select',1),
      (CENSUS[2],'_terminal','ride_back.closable(conn.cursor(), tenant_id)','qualified','ride_back.closable','ride_back.terminal','terminal_select',1),
      (CENSUS[2],'_terminal','_close_ride_back_unverified(conn, tenant_id, card)','direct_local','_close_ride_back_unverified','ride_back.terminal','terminal_commit',1),
      (CENSUS[2],'_close_ride_back_unverified',"enclosure.require_enclosure(conn.cursor(), tenant_id=tenant_id, capability='ride_back.terminal', purpose='terminal_commit')",'qualified','enclosure.require_enclosure','ride_back.terminal','terminal_commit',1),
      (CENSUS[0],'require_enclosure',"cur.execute('SELECT synthetic FROM spine.tenants WHERE tenant_id=%s', (tenant_id,))",'literal_sql','cur.execute','common_enclosure','inventory',2),
      (CENSUS[0],'require_enclosure',"cur.execute('SELECT synthetic FROM spine.tenants WHERE tenant_id=%s FOR SHARE', (tenant_id,))",'literal_sql','cur.execute','common_enclosure','inventory',1)]
    grouped={}
    for path,function,expression,form,callee,cap,purpose,occurrence in descriptions:
        raw=sources[path];text=raw.decode();nodes=ast.parse(raw).body
        node=next((n for n in nodes if isinstance(n,ast.FunctionDef) and n.name==function),None)
        if function=='<module>':binding=raw
        else:binding=ast.get_source_segment(text,node).encode()
        base=raw.index(binding) if function!='<module>' else 0
        begin=raw.index(expression.encode(),base);end=begin+len(expression.encode())
        row={'path':path,'enclosing_function':function,'form':form,'callee_binding':callee,'call_occurrence':occurrence,
             'source_span':{'start_byte':begin,'end_byte':end},'source_expression_sha256':sha(raw[begin:end]),
             'binding_fingerprint':sha(binding),'dependency_fingerprints':[],'capability_id':cap,'purpose':purpose}
        if function=='closable':
            assignment=b"_NEWEST_ASK = ' ORDER BY a.created_at DESC, a.ask_id DESC LIMIT 1'"
            expr=b"' ORDER BY a.created_at DESC, a.ask_id DESC LIMIT 1'"
            row['dependency_fingerprints']=[{'binding':'_NEWEST_ASK','assignment_sha256':sha(assignment),
                'expression_sha256':sha(expr),'resolved_sha256':sha(b' ORDER BY a.created_at DESC, a.ask_id DESC LIMIT 1')}]
        grouped.setdefault(cap,[]).append(row)
    return grouped


def fixture_lock_context():
    return {'path':CENSUS[3],'enclosing_function':'_start','loop_target':'table',
      'tables':['emergency_handoff_settings','send_policy','tenant_send_freeze','releases','graph_releases','operators','tenants'],
      'iterator_sha256':sha(b"('emergency_handoff_settings','send_policy','tenant_send_freeze','releases','graph_releases','operators','tenants')"),
      'expression_sha256':sha(b"'LOCK TABLE spine.' + table + ' IN SHARE MODE'")}


class SetupBindingDebt(RuntimeError):
    """Missing future module/interface/source closure is an ERROR, never a red."""


class GitObjects:
    """Genuine immutable local SHA1 Git objects; no native command or remote.
    Fixed test-only author, mode and timestamps. Raw bodies are retained.
    The subject must resolve actual objects; this builder is not its resolver.
    """
    def __init__(self,root):
        self.root=Path(root);g=self.root/'.git';g.mkdir()
        (g/'objects').mkdir();(g/'refs').mkdir();(g/'refs'/'heads').mkdir()
        (g/'HEAD').write_bytes(b'ref: refs/heads/fixture\n')
        (g/'config').write_bytes(b'[core]\nrepositoryformatversion = 0\nbare = false\n')
        self.files={};self.head=None;self.raw={};self.commits={}

    def object(self,kind,raw):
        whole=kind.encode()+b' '+str(len(raw)).encode()+b'\0'+raw
        oid=hashlib.sha1(whole).hexdigest()
        d=self.root/'.git'/'objects'/oid[:2];d.mkdir(exist_ok=True)
        path=d/oid[2:]
        if not path.exists():path.write_bytes(zlib.compress(whole))
        self.raw[oid]=(kind,raw)
        return oid

    def tree(self,flat):
        nested={}
        for path,(mode,oid) in flat.items():
            cursor=nested;parts=path.split('/')
            for part in parts[:-1]:cursor=cursor.setdefault(part,{})
            cursor[parts[-1]]=(mode,oid)
        def emit(node):
            rows=[]
            for name,item in node.items():
                mode,oid=('40000',emit(item)) if isinstance(item,dict) else item
                rows.append((name.encode()+ (b'/' if mode=='40000' else b''),mode,name,oid))
            rows.sort()
            return self.object('tree',b''.join(mode.encode()+b' '+name.encode()+b'\0'+bytes.fromhex(oid) for _key,mode,name,oid in rows))
        return emit(nested)

    def commit(self,updates):
        for path,value in updates.items():
            if value is None:self.files.pop(path,None)
            else:
                mode,raw=value if isinstance(value,tuple) else ('100644',value)
                self.files[path]=(mode,self.object('blob',raw))
        tree=self.tree(self.files)
        raw=(f'tree {tree}\n'+(f'parent {self.head}\n' if self.head else '')+
             'author Fixture <fixture@example.edu> 1785542400 +0000\ncommitter Fixture <fixture@example.edu> 1785542400 +0000\n\nACT0 instrument fixture only\n').encode()
        oid=self.object('commit',raw);self.head=oid;self.commits[oid]=dict(self.files)
        (self.root/'.git'/'refs'/'heads'/'fixture').write_text(oid+'\n')
        return oid

    def ref(self,path,value,mode='100644'):
        raw=value if isinstance(value,bytes) else cjson(value)
        commit=self.commit({path:(mode,raw)})
        return {'commit':commit,'path':path,'sha256':sha(raw)}

    def replace_ref(self,ref,value,mode='100644'):
        return self.ref(ref['path'],value,mode)


def closed(properties):
    return {'type':'object','additionalProperties':False,'required':list(properties),'properties':properties}


def runtime_schema():
    # Independent literal schema fixture: the final maker must bind its exact
    # nested span/dependency serialization before graph controls are runnable.
    text={'type':'string'}; digest={'type':'string','pattern':'^[0-9a-f]{64}$'}
    span=closed({'start_byte':{'type':'integer','minimum':0},'end_byte':{'type':'integer','minimum':1}})
    dependency=closed({'binding':text,'assignment_sha256':digest,'expression_sha256':digest,'resolved_sha256':digest})
    site=closed({'path':{'enum':list(CENSUS)},'enclosing_function':text,'form':text,'callee_binding':text,
       'call_occurrence':{'type':'integer','minimum':1},'source_span':span,'source_expression_sha256':digest,
       'binding_fingerprint':digest,'dependency_fingerprints':{'type':'array','items':dependency},
       'capability_id':{'enum':list(IDS)},'purpose':{'enum':list(PURPOSES)}})
    row=closed({'id':{'enum':list(IDS)},'owner':text,'purposes':{'type':'array','items':{'enum':list(PURPOSES)},'uniqueItems':True},
      'source_anchors':{'type':'array','items':site},'consumer_sites':{'type':'array','items':site},
      'gate_names':{'type':'array','items':text,'uniqueItems':True},
      'authority_refs':{'type':'array','items':closed({'path':text,'section':text})},'next_owned_plan':text})
    return closed({'schema_version':{'const':1},'runtime':closed({'capability_id':{'const':'ride_back.terminal'},
        'purposes':{'const':['terminal_select','terminal_commit']},'predicate':{'const':'STORED_SYNTHETIC_TRUE'}}),
        'rows':{'type':'array','minItems':34,'maxItems':34,'items':row}})


def package_bytes(decl):
    pj=cjson(policy(decl)); rj=cjson(runtime_schema())
    pairs=(('POLICY_JSON',pj.decode()),('POLICY_SHA256',sha(pj)),
           ('RUNTIME_SCHEMA_JSON',rj.decode()),('RUNTIME_SCHEMA_SHA256',sha(rj)))
    # Header is independently proposed fixture layout, not a claimed incumbent.
    return ('# ACT0 generated policy; bookkeeping excluded.\n'+''.join(
        key+' = '+json.dumps(value,ensure_ascii=True)+'\n' for key,value in pairs)).encode('ascii')


COMMON_KEYS=['schema_version','role','decision','target','scope','claims','residual_limitations','author','product_maker','witness_maker']
ROLE_KEYS={
 'RUN':COMMON_KEYS+['run_kind','phase','subject_commit','mutation_ref','source_manifest_ref','invocation_ref','result_ref','stdout_ref','stderr_ref','started_at','ended_at','native_exit','case_results','cleanup_ref'],
 'SABOTAGE':COMMON_KEYS+['hunks','cases','pristine_run_refs','mutation_run_refs','restored_run_refs'],
 'ORDINARY':COMMON_KEYS+['built_nothing','run_refs','sabotage_ref','requirements','source_review_ref','register_binding'],
 'BYPASS':COMMON_KEYS+['built_nothing','ordinary_ref','control_case_ids','control_run_refs','sabotage_ref','register_ref','joint_revert_ref'],
 'LANDING':COMMON_KEYS+['built_nothing','checker','ordinary_ref','bypass_ref','oracle_ref','ci_ref','real_clock_ref','clone_ref','landing_ref','same_operatives_ref'],
 'PROVENANCE':COMMON_KEYS+['built_nothing','landing_refs','judgment_record_ref','checked_participants','judgment'],
 'ADMISSION_MANIFEST':['schema_version','role','decision','target','main_anchor','requested_states','run_refs','sabotage_ref','ordinary_ref','bypass_ref','landing_refs','provenance_ref']}


def receipt_schema_fixture():
    # Fully closed role/nested schemas are independent fixture data. They are
    # not imported from the product and are not an actual admission schema.
    string={'type':'string'}; integer={'type':'integer'}; boolean={'type':'boolean'}
    sha_schema={'type':'string','pattern':'^[0-9a-f]{64}$'}
    oid={'type':'string','pattern':'^[0-9a-f]{40}$'}
    ref=closed({'commit':oid,'path':string,'sha256':sha_schema})
    participant=closed({'schema_version':{'type':'integer','const':1},'label':{'type':'string','pattern':'^[A-Za-z0-9][A-Za-z0-9._/-]*$','minLength':1,'maxLength':128},'authorship_ref':ref})
    array=lambda item:{'type':'array','items':item}
    files=array(closed({'path':string,'sha256':sha_schema}))
    target=closed({'unit':{'const':'ACT0-I-T'},'product_commit':oid,'landed_commit':{'anyOf':[oid,{'type':'null'}]},
       **{k:sha_schema for k in ('policy_sha256','runtime_schema_sha256','schema_sha256','implementation_sha256','witness_sha256')},
       **{k:files for k in ('schema_files','implementation_files','witness_files','census_files')}})
    decision={'enum':['ACCEPTED','REFUSED','INCOMPLETE','UNKNOWN']}
    reg=closed({'commit':oid,'path':{'const':'exchange/CHECKER_CHANGES.md'},'sha256':sha_schema,
       'entry_id':participant['properties']['label'],'start_byte':integer,'end_byte':integer,'entry_sha256':sha_schema})
    common={'schema_version':{'type':'integer','const':1},'role':string,'decision':decision,'target':target,
      'scope':{'enum':['ACT0-I','ACT0-T','ACT0-I-T','ACT0-ADMISSION']},'claims':array({'enum':['INFRA_IMPLEMENTED','TERMINAL_FICTIONAL_ENFORCED','ADMISSION_VALIDATED']}),
      'residual_limitations':{'const':LIMITATIONS},'author':participant,'product_maker':participant,'witness_maker':participant}
    role_fields={
      'RUN':{'run_kind':{'enum':['BEHAVIOR','REGRESSION','ORACLE','CI','REAL_CLOCK','CLONE']},'phase':{'enum':['FIRST_RED','GREEN','SABOTAGE','RESTORED']},
        'subject_commit':oid,'mutation_ref':{'anyOf':[ref,{'type':'null'}]},**{k:ref for k in ('source_manifest_ref','invocation_ref','result_ref','stdout_ref','stderr_ref','cleanup_ref')},
        'started_at':string,'ended_at':string,'native_exit':integer,'case_results':array(closed({'case_id':string,'outcome':{'enum':['PASS','INTENDED_ASSERTION_FAILURE','SETUP_FAILURE','TIMEOUT','ERROR','NOT_RUN']},'observation_ref':ref}))},
      'SABOTAGE':{'hunks':array(closed({'path':string,'hunk_sha256':sha_schema,'case_ids':array(string),'essential_reach':{'anyOf':[array(string),{'const':'NONE'}]}})),
        'cases':array(closed({'case_id':string,'hunk_sha256':sha_schema,'mutation_ref':ref,'expected_assertion':string,'actual_run_ref':ref,'restored_run_ref':ref,'effective':boolean})),
        **{k:array(ref) for k in ('pristine_run_refs','mutation_run_refs','restored_run_refs')}},
      'ORDINARY':{'built_nothing':{'const':True},'run_refs':array(ref),'sabotage_ref':ref,'requirements':closed({k:decision for k in ('e1_e4','c1_c4','regressions','proof','tenant_context','suite_integrity','cleanup','packaging','shard_measurement','essential_reach')}),'source_review_ref':ref,'register_binding':closed({'decision':decision,'register_ref':reg})},
      'BYPASS':{'built_nothing':{'const':True},'ordinary_ref':ref,'control_case_ids':array(string),'control_run_refs':array(ref),'sabotage_ref':ref,'register_ref':reg,'joint_revert_ref':ref},
      'LANDING':{'built_nothing':{'const':True},'checker':participant,**{k:ref for k in ('ordinary_ref','bypass_ref','oracle_ref','ci_ref','real_clock_ref','clone_ref','landing_ref','same_operatives_ref')}},
      'PROVENANCE':{'built_nothing':{'const':True},'landing_refs':array(ref),'judgment_record_ref':ref,
        'checked_participants':closed({'product_maker':participant,'witness_maker':participant,'ordinary_checker':participant,'bypass_checker':participant,'landing_checkers':array(participant)}),'judgment':{'enum':['CONFIRMED','REFUSED','INCOMPLETE','UNKNOWN']}}}
    roles={role:closed({**common,'role':{'const':role},**fields}) for role,fields in role_fields.items()}
    roles['ADMISSION_MANIFEST']=closed({'schema_version':{'type':'integer','const':1},'role':{'const':'ADMISSION_MANIFEST'},'decision':decision,'target':target,
      'main_anchor':oid,'requested_states':{'const':STATES},'run_refs':array(ref),'sabotage_ref':ref,'ordinary_ref':ref,'bypass_ref':ref,'landing_refs':array(ref),'provenance_ref':ref})
    snap=closed({**{k:sha_schema for k in ('policy_sha256','runtime_schema_sha256','schema_sha256','implementation_sha256','witness_sha256')},
                 **{k:files for k in ('schema_files','implementation_files','witness_files','census_files','required_dependency_files')}})
    roles['SAME_OPERATIVES']=closed({'schema_version':{'type':'integer','const':1},'role':{'const':'SAME_OPERATIVES'},'decision':decision,
      'product_commit':oid,'landed_commit':oid,'product_snapshot':snap,'landed_snapshot':snap,'errors':array({'enum':['SO_SHAPE_INVALID','SO_BINDING_INVALID','SO_OPERATIVE_MISMATCH','SO_OPERAND_UNAVAILABLE','SO_RESULT_UNKNOWN']})})
    return {'schema_version':1,'role_schemas':roles,'participant_schema':participant,'register_schema':reg}


class ReceiptFixture:
    """Complete finite parser graph, with explicitly synthetic human context.
    This fixture cannot certify real CI, native runs, main custody or people.
    """
    def __init__(self,root,*,decl=None,sources=None):
        self.git=GitObjects(root)
        actual_sources=SOURCE_FIXTURE if sources is None else sources
        self.files={p:actual_sources.get(p,('# fixture '+p+'\n').encode()) for p in set(IMPLEMENTATION+WITNESS+SCHEMA+CENSUS+DEPENDENCIES)}
        self.decl=copy.deepcopy(declarations() if decl is None else decl);self.policy=policy(self.decl)
        self.files['exchange/ACTIVATION_DECLARATIONS.json']=cjson(self.decl)
        self.runtime_schema=runtime_schema()
        self.files[IMPLEMENTATION[1]]=package_bytes(self.decl)
        self.files[SCHEMA[0]]=cjson({'schema_version':1,'runtime_policy':self.runtime_schema})
        self.files[SCHEMA[1]]=cjson(receipt_schema_fixture())
        self.baseline=self.git.commit({**self.files,IMPLEMENTATION[0]:b'# actual fictional incumbent baseline, primitive absent\n'})
        self.T=self.git.commit(self.files)
        self.M=self.git.commit({})
        sf,ss=fileset(self.files,SCHEMA);im,ims=fileset(self.files,IMPLEMENTATION);wf,ws=fileset(self.files,WITNESS);cf,_=fileset(self.files,CENSUS);dep,_=fileset(self.files,DEPENDENCIES)
        self.target={'unit':'ACT0-I-T','product_commit':self.T,'landed_commit':self.M,
         'policy_sha256':sha(cjson(self.policy)),'runtime_schema_sha256':sha(cjson(self.runtime_schema)),
         'schema_files':sf,'implementation_files':im,'witness_files':wf,'census_files':cf,
         'schema_sha256':ss,'implementation_sha256':ims,'witness_sha256':ws}
        self.snapshot={k:copy.deepcopy(self.target[k]) for k in ('policy_sha256','runtime_schema_sha256','schema_files','implementation_files','witness_files','census_files','schema_sha256','implementation_sha256','witness_sha256')}
        self.snapshot['required_dependency_files']=dep
        self.refs={};self.bodies={}
        for name in ('product','witness','ordinary','bypass','landing1','landing2','provenance'):
            ref=self.git.ref('evidence/doors/act-0/authors/'+name+'.json',{'fixture_authorship':name})
            setattr(self,name,{'schema_version':1,'label':'fixture/'+name,'authorship_ref':ref})
        self.build()

    def artifact(self,name,value):
        return self.git.ref('evidence/makers/act-0/'+name+'.json',value)

    def receipt(self,name,body):
        self.bodies[name]=body
        self.refs[name]=self.git.ref('evidence/doors/act-0/'+name+'.json',body)
        return self.refs[name]

    def common(self,role,author,landed=True):
        target=copy.deepcopy(self.target)
        if not landed:target['landed_commit']=None
        return {'schema_version':1,'role':role,'decision':'ACCEPTED','target':target,
         'scope':'ACT0-I-T','claims':['INFRA_IMPLEMENTED','TERMINAL_FICTIONAL_ENFORCED'],
         'residual_limitations':list(LIMITATIONS),'author':copy.deepcopy(author),
         'product_maker':copy.deepcopy(self.product),'witness_maker':copy.deepcopy(self.witness)}

    def run(self,name,kind='BEHAVIOR',phase='GREEN',cases=None,mutation=None,changed_files=None):
        b=self.common('RUN',self.witness,False)
        subject=self.baseline if phase=='FIRST_RED' else self.T
        actual={path:self.git.raw[oid][1] for path,(_mode,oid) in self.git.commits[subject].items()}
        if changed_files:actual.update(changed_files)
        b.update(run_kind=kind,phase=phase,subject_commit=self.baseline if phase=='FIRST_RED' else self.T,mutation_ref=mutation,
         source_manifest_ref=self.artifact(name+'-source',{'files':fileset(actual,tuple(sorted(actual)))[0],'required_dependency_files':self.snapshot['required_dependency_files'],'subject_commit':self.baseline if phase=='FIRST_RED' else self.T,'target':self.target}),
         invocation_ref=self.artifact(name+'-argv',{'fixture':True}),result_ref=self.artifact(name+'-result',{'fixture':True}),
         stdout_ref=self.artifact(name+'-stdout',b''),stderr_ref=self.artifact(name+'-stderr',b''),
         started_at='2026-10-03T00:00:00Z',ended_at='2026-10-03T00:00:01Z',native_exit=0,
         case_results=[{'case_id':c,'outcome':'PASS','observation_ref':self.artifact(name+'-'+c,{'fictional_assertion':c})} for c in (cases or E_CASES+C_CASES)],
         cleanup_ref=self.artifact(name+'-cleanup',{'fixture':True}))
        if phase in ('FIRST_RED','SABOTAGE'):
            b['native_exit']=1
            for row in b['case_results']:row['outcome']='INTENDED_ASSERTION_FAILURE'
        return self.receipt(name,b)

    def build(self,*,selected_register=None):
        green=self.run('green',cases=E_CASES+C_CASES+CONTROL_CASES);red=self.run('first-red',phase='FIRST_RED',cases=E_CASES)
        regress=self.run('regress',kind='REGRESSION',cases=C_CASES)
        restored=self.run('restored',phase='RESTORED',cases=E_CASES+C_CASES+CONTROL_CASES)
        qualifications={k:self.run(k.lower(),kind=k,cases=(['CI-SHARD-'+str(i) for i in range(1,7)]+['CI-COMPLETE'] if k=='CI' else [k+'-COMPLETE'])) for k in ('ORACLE','CI','REAL_CLOCK','CLONE')}
        hunks=[];cases=[];mutation_runs=[]
        controls={IMPLEMENTATION[0]:E_CASES,IMPLEMENTATION[1]:['I05','FP01','FP06'],
                  IMPLEMENTATION[2]:['E-ACT0-1','E-ACT0-4'],IMPLEMENTATION[3]:['E-ACT0-2','E-ACT0-3'],
                  IMPLEMENTATION[4]:['I01','I02','RC01','RC18','RC19']}
        for index,path in enumerate(IMPLEMENTATION):
            # Fictional one-hunk patch source and changed-source raw domain.
            # Stipulated effectiveness is parser test data, never native proof.
            before=self.files[path];after=b'# ACT0 fixture mutated source\n'+before
            patch_bytes=(('--- a/'+path+'\n+++ b/'+path+'\n@@ -1,0 +1,1 @@\n+# ACT0 fixture mutated source\n').encode())
            patch=self.artifact('mutation-'+str(index),patch_bytes)
            hh=sha(patch_bytes);reached=controls[path]
            mutation=self.run('mutation' if index==0 else 'mutation-'+str(index),phase='SABOTAGE',cases=reached,
                mutation=patch,changed_files={path:after})
            mutation_runs.append(mutation)
            hunks.append({'path':path,'hunk_sha256':hh,'case_ids':reached,
                          'essential_reach':[c for c in reached if c in E_CASES] or 'NONE'})
            cases.extend({'case_id':c,'hunk_sha256':hh,'mutation_ref':patch,'expected_assertion':c,
                          'actual_run_ref':mutation,'restored_run_ref':restored,'effective':True} for c in reached)
        b=self.common('SABOTAGE',self.witness)
        b.update(hunks=hunks,cases=cases,pristine_run_refs=[green],mutation_run_refs=mutation_runs,restored_run_refs=[restored])
        sab=self.receipt('sabotage',b)
        # An original-coordinate register entry, not an evidence-prefix copy.
        raw=b'# Fixture register\n\nACT0-fixture entry; controls, different reviews, joint revert.\n'
        reg=self.git.ref('exchange/CHECKER_CHANGES.md',raw)
        start=raw.index(b'ACT0-fixture')
        self.register={**reg,'entry_id':'ACT0-fixture','start_byte':start,'end_byte':len(raw),'entry_sha256':sha(raw[start:])}
        if selected_register is not None:self.register=copy.deepcopy(selected_register)
        b=self.common('ORDINARY',self.ordinary)
        b.update(built_nothing=True,run_refs=[red,green,regress,restored],sabotage_ref=sab,
         requirements={k:'ACCEPTED' for k in ('e1_e4','c1_c4','regressions','proof','tenant_context','suite_integrity','cleanup','packaging','shard_measurement','essential_reach')},
         source_review_ref=self.artifact('ordinary-source-review',{'fixture':True,'register':self.register,'target':self.target}),
         register_binding={'decision':'ACCEPTED','register_ref':copy.deepcopy(self.register)})
        ordinary=self.receipt('ordinary',b)
        b=self.common('BYPASS',self.bypass)
        b.update(built_nothing=True,ordinary_ref=ordinary,control_case_ids=list(CONTROL_CASES),
         control_run_refs=[green],sabotage_ref=sab,register_ref=copy.deepcopy(self.register),joint_revert_ref=self.artifact('joint-revert',{'fixture':True}))
        bypass=self.receipt('bypass',b)
        comparison=self.artifact('same-operatives',{'schema_version':1,'role':'SAME_OPERATIVES','decision':'ACCEPTED','product_commit':self.T,'landed_commit':self.M,
         'product_snapshot':copy.deepcopy(self.snapshot),'landed_snapshot':copy.deepcopy(self.snapshot),'errors':[]})
        self.comparison=comparison
        lands=[]
        for i in (1,2):
            author=getattr(self,'landing'+str(i));b=self.common('LANDING',author)
            b.update(built_nothing=True,checker=copy.deepcopy(author),ordinary_ref=ordinary,bypass_ref=bypass,
             oracle_ref=qualifications['ORACLE'],ci_ref=qualifications['CI'],real_clock_ref=qualifications['REAL_CLOCK'],clone_ref=qualifications['CLONE'],
             landing_ref=self.artifact('landing-'+str(i),{'fixture':True,'product_commit':self.T,'landed_commit':self.M}),same_operatives_ref=comparison)
            lands.append(self.receipt('landing'+str(i),b))
        b=self.common('PROVENANCE',self.provenance)
        self.judgment=self.artifact('human-judgment',{'FICTIONAL_PARSER_PRECONDITION_ONLY':True})
        b.update(built_nothing=True,landing_refs=lands,judgment_record_ref=self.judgment,
         checked_participants={'product_maker':self.product,'witness_maker':self.witness,'ordinary_checker':self.ordinary,'bypass_checker':self.bypass,'landing_checkers':[self.landing1,self.landing2]},judgment='CONFIRMED')
        prov=self.receipt('provenance',b)
        self.manifest={'schema_version':1,'role':'ADMISSION_MANIFEST','decision':'ACCEPTED','target':copy.deepcopy(self.target),
         'main_anchor':self.git.head,'requested_states':copy.deepcopy(STATES),'run_refs':[red,green,regress,restored],'sabotage_ref':sab,'ordinary_ref':ordinary,'bypass_ref':bypass,'landing_refs':lands,'provenance_ref':prov}

    def mutate(self,name,change):
        """One semantic mutation; reseal all upward references using a full map.
        Original objects remain immutable. Reference maintenance is not another
        behavioral mutation. No production validator participates in this work.
        """
        body=copy.deepcopy(self.bodies[name]);change(body)
        old=self.refs[name];new=self.git.replace_ref(old,body)
        self.bodies[name]=body;self.refs[name]=new
        replacements=[(old,new)]
        def replace(value):
            for before,after in replacements:
                if value==before:return copy.deepcopy(after)
            if isinstance(value,dict):return {k:replace(v) for k,v in value.items()}
            if isinstance(value,list):return [replace(v) for v in value]
            return value
        ordered=['green','first-red','regress','restored','mutation','oracle','ci','real_clock','clone','sabotage','ordinary','bypass','landing1','landing2','provenance']
        for parent in ordered:
            if parent==name:continue
            updated=replace(self.bodies[parent])
            if updated!=self.bodies[parent]:
                prior=self.refs[parent];self.bodies[parent]=updated
                self.refs[parent]=self.git.replace_ref(prior,updated)
                replacements.append((prior,self.refs[parent]))
        self.manifest=replace(self.manifest)
        self.manifest['main_anchor']=self.git.head


class ActivationInventory(unittest.TestCase):
    def setUp(self):
        try:self.subject=importlib.import_module('tools.activation_inventory')
        except ModuleNotFoundError as exc:raise SetupBindingDebt('ACT0-I interface absent; not a behavioral red') from exc
        for name in ('project_policy','package_policy','census','resolve_sql','validate_admission','compare_operatives','check_stage_two','GitResolver','ContractRefused'):
            if not hasattr(self.subject,name):raise SetupBindingDebt('unbound proposed interface: '+name)
        self.tmp=tempfile.TemporaryDirectory(prefix='libration-act0-instrument-')
        self.addCleanup(self.tmp.cleanup)

    def _census(self,sources):
        return self.subject.census(sources,declarations_bytes=cjson(declarations()),lock_context=fixture_lock_context())

    def graph(self,*,decl=None,sources=None):
        root=Path(self.tmp.name)/('g'+str(len(list(Path(self.tmp.name).iterdir()))));root.mkdir()
        return ReceiptFixture(root,decl=decl,sources=sources)

    def admission(self,g,expected='ACCEPTED',provenance='CONFIRMED',trusted=None):
        # The callback is an explicitly synthetic stand-in for the separately
        # accepted human ceremony. It earns no real provenance/authority claim.
        def judged(ref,target,participants):
            return provenance if ref==g.judgment and target==g.target else 'REFUSED'
        result=self.subject.validate_admission(cjson(g.manifest),
            resolver=self.subject.GitResolver(g.git.root),trusted_main=trusted or g.manifest['main_anchor'],
            current_sources=copy.deepcopy(g.files),declarations_bytes=g.files['exchange/ACTIVATION_DECLARATIONS.json'],provenance_judgment=judged)
        self.assertEqual(set(result),{'schema_version','decision','admitted_states','errors'})
        self.assertIs(type(result['schema_version']),int);self.assertEqual(result['schema_version'],1)
        self.assertIn(result['decision'],expected if isinstance(expected,tuple) else (expected,))
        self.assertEqual(result['admitted_states'],STATES if expected=='ACCEPTED' else {})
        self.assertEqual(result['errors'],[] if expected=='ACCEPTED' else sorted(set(result['errors'])))
        if result['decision']!='ACCEPTED':self.assertTrue(result['errors'])
        return result


    @contextmanager
    def paired_graph(self,g):
        """Retain/restore exactly this fixture's actual inputs; keep Git objects.
        No new graph replaces the restored one. Exact original committed Refs
        remain available; the subject always resolves their immutable commits.
        """
        original=copy.deepcopy({k:v for k,v in g.__dict__.items() if k!='git'})
        git=g.git
        self.admission(g)
        try:yield g
        finally:
            g.__dict__.clear();g.__dict__.update(copy.deepcopy(original));g.git=git
            self.admission(g)

    @contextmanager
    def paired_operand(self,value,invoke,assert_positive):
        """One mutable carrier for the original/changed/restored raw operand."""
        original=copy.deepcopy(value)
        assert_positive(invoke(value))
        try:yield value
        finally:
            value.clear();value.update(copy.deepcopy(original))
            assert_positive(invoke(value))

    def test_I01_closed_membership_and_purposes(self):
        self.assertEqual(len(IDS),34);self.assertEqual(len(set(IDS)),34)
        self.assertEqual([list(INITIAL_STATES.values()).count(s) for s in ('planned','incumbent_separate','unverified')],[21,9,4])
        original=cjson(declarations());positive=lambda result:self.assertEqual(result,policy(declarations()))
        for mutation in ('missing','extra','duplicate','unknown-purpose','unknown-state','extra-key','duplicate-json-key'):
            with self.subTest(mutation=mutation),self.paired_operand({'bytes':original},lambda v:self.subject.project_policy(v['bytes']),positive) as v:
                d=declarations()
                if mutation=='missing':d['rows'].pop()
                elif mutation=='extra':d['rows'].append({**d['rows'][0],'id':'unknown'})
                elif mutation=='duplicate':d['rows'].append(copy.deepcopy(d['rows'][0]))
                elif mutation=='unknown-purpose':d['rows'][0]['purposes']=['unknown']
                elif mutation=='unknown-state':d['rows'][0]['state']='GREEN'
                elif mutation=='extra-key':d['rows'][0]['secret']=None
                v['bytes']=cjson(d) if mutation!='duplicate-json-key' else b'{"schema_version":1,"schema_version":1,"rows":[]}'
                with self.assertRaises(self.subject.ContractRefused):self.subject.project_policy(v['bytes'])

    def test_I02_direct_qualified_and_all_four_path_site_membership(self):
        self.census_positive(self._census(copy.deepcopy(SOURCE_FIXTURE)))

    def census_positive(self,result):
        self.assertEqual(tuple(result['site_ids']),SITES);self.assertEqual(tuple(result['paths']),CENSUS)

    def test_I03_unregistered_deleted_renamed_duplicate_and_opaque(self):
        variants=[
          ('direct-extra',CENSUS[3],None,b'\ndef extra(cur, tenant_id):\n    _fictional(cur, tenant_id)\n'),
          ('qualified-extra',CENSUS[1],None,b"\ndef extra(cur, tenant_id):\n    enclosure.require_enclosure(cur, tenant_id=tenant_id, capability='ride_back.terminal', purpose='terminal_select')\n"),
          ('function-alias',CENSUS[3],None,b'\nalias=_fictional\n'),
          ('module-reassign',CENSUS[1],None,b'\nenclosure=object()\n'),
          ('direct-parameter-shadow',CENSUS[3],b'def _start(cur, tenant_id):',b'def _start(cur, tenant_id, _fictional=None):'),
          ('direct-local-shadow',CENSUS[3],b'def sweep(cur, tenant_id):',b'def sweep(cur, tenant_id):\n    _fictional=lambda *_: True'),
          ('direct-import-shadow',CENSUS[3],b'def sweep(cur, tenant_id):',b'def sweep(cur, tenant_id):\n    from another import _fictional'),
          ('qualified-parameter-shadow',CENSUS[1],b'def closable(cur, tenant_id):',b'def closable(cur, tenant_id, enclosure=None):'),
          ('qualified-local-shadow',CENSUS[1],b'def closable(cur, tenant_id):',b'def closable(cur, tenant_id):\n    enclosure=object()'),
          ('qualified-import-shadow',CENSUS[1],b'def closable(cur, tenant_id):',b'def closable(cur, tenant_id):\n    import another as enclosure'),
          ('alias-call',CENSUS[3],b'    _fictional(cur, tenant_id)\n',b'    alias(cur, tenant_id)\n'),
          ('dynamic-purpose',CENSUS[1],b"purpose='terminal_select'",b'purpose=purpose'),
          ('dynamic-capability',CENSUS[1],b"capability='ride_back.terminal'",b'capability=capability'),
          ('getattr',CENSUS[1],b'enclosure.require_enclosure(',b"getattr(enclosure, 'require_enclosure')("),
          ('renamed-function',CENSUS[3],b'def sweep(cur, tenant_id):',b'def moved(cur, tenant_id):'),
          ('renamed-module',CENSUS[1],b'from packages.spine import enclosure',b'from packages.spine import enclosure as renamed'),
          ('removed-direct',CENSUS[3],b'    _fictional(cur, tenant_id)\n',b''),
          ('removed-qualified',CENSUS[1],b"    enclosure.require_enclosure(cur, tenant_id=tenant_id, capability='ride_back.terminal', purpose='terminal_select')\n",b''),
          ('duplicate-direct',CENSUS[3],b'    _fictional(cur, tenant_id)\n',b'    _fictional(cur, tenant_id)\n    _fictional(cur, tenant_id)\n'),
          ('duplicate-qualified',CENSUS[1],b"    enclosure.require_enclosure(cur, tenant_id=tenant_id, capability='ride_back.terminal', purpose='terminal_select')\n",b"    enclosure.require_enclosure(cur, tenant_id=tenant_id, capability='ride_back.terminal', purpose='terminal_select')\n    enclosure.require_enclosure(cur, tenant_id=tenant_id, capability='ride_back.terminal', purpose='terminal_select')\n"),
          ('binding-body',CENSUS[1],b'WHERE tenant_id=%s',b'WHERE tenant_id=%s AND false'),
          ('sql-dependency',CENSUS[1],b'a.created_at DESC',b'a.created_at ASC'),
          ('lock-reorder',CENSUS[3],b"'operators','tenants'",b"'tenants','operators'"),
          ('lock-target',CENSUS[3],b'for table in',b'for renamed in'),
          ('lock-unknown-table',CENSUS[3],b"'operators','tenants'",b"'unknown','tenants'")]
        for label,path,old,new in variants:
            with self.subTest(vector=label),self.paired_operand(copy.deepcopy(SOURCE_FIXTURE),self._census,self.census_positive) as value:
                if old is None:value[path]+=new
                else:
                    self.assertIn(old,value[path]);value[path]=value[path].replace(old,new,1)
                with self.assertRaises(self.subject.ContractRefused):self._census(value)

    def test_I04_complete_sql_assignment_expression_and_dependency_domains(self):
        original=b'A="SELECT "\nB=A+"synthetic "\nQ=B+"FROM tenants"\n'
        def invoke(value):return self.subject.resolve_sql(value['bytes'],binding='Q',registered_bindings=('A','B','Q'))
        def positive(result):
            self.assertEqual(set(result),{'assignment_sha256','expression_sha256','resolved_sha256','dependencies'})
            self.assertEqual(result['assignment_sha256'],sha(b'Q=B+"FROM tenants"'))
            self.assertEqual(result['expression_sha256'],sha(b'B+"FROM tenants"'))
            self.assertEqual(result['resolved_sha256'],sha(b'SELECT synthetic FROM tenants'))
            self.assertEqual([r['binding'] for r in result['dependencies']],['A','B'])
        for bad in (b'Q=f"SELECT {value}"\n',b'Q="x".format()\n',b'Q=get_sql()\n',b'Q=unknown\n',b'A=B\nB=A\nQ=A\n',b'Q="x"\nQ="y"\n',b'Q=registry["x"]\n'):
            with self.subTest(sql=bad),self.paired_operand({'bytes':original},invoke,positive) as value:
                value['bytes']=bad
                with self.assertRaises(self.subject.ContractRefused):invoke(value)

    def package_positive(self,result,decl=None):
        decl=declarations() if decl is None else decl
        self.assertEqual(set(result),{'policy_json','policy_sha256','runtime_schema_json','runtime_schema_sha256','module_bytes'})
        self.assertEqual(result['policy_json'],cjson(policy(decl)));self.assertEqual(result['policy_sha256'],sha(cjson(policy(decl))))
        self.assertEqual(result['runtime_schema_json'],cjson(runtime_schema()));self.assertEqual(result['runtime_schema_sha256'],sha(result['runtime_schema_json']))
        self.assertEqual(result['module_bytes'],package_bytes(decl))
        tree=ast.parse(result['module_bytes']);self.assertEqual(len(tree.body),4)
        self.assertEqual([n.targets[0].id for n in tree.body],['POLICY_JSON','POLICY_SHA256','RUNTIME_SCHEMA_JSON','RUNTIME_SCHEMA_SHA256'])
        self.assertTrue(all(isinstance(n,ast.Assign) and isinstance(n.value,ast.Constant) and isinstance(n.value.value,str) for n in tree.body))
        self.assertTrue(result['module_bytes'].endswith(b'\n'))

    def test_I05_deterministic_packaging_and_runtime_closed_shape(self):
        a=self.subject.package_policy(cjson(declarations()));self.package_positive(a)
        self.assertEqual(self.subject.package_policy(cjson(declarations())),a)

    def test_FP01_bookkeeping_does_not_change_packaged_policy(self):
        original=declarations();expected=self.subject.package_policy(cjson(original))
        with self.paired_operand({'bytes':cjson(original)},lambda v:self.subject.package_policy(v['bytes']),self.package_positive) as value:
            d=copy.deepcopy(original)
            for row in d['rows']:
                if row['id'] in STATES:row.update(state=STATES[row['id']],evidence_refs=[{'kind':'source_observation','path':'evidence/doors/act-0/fixture.json','sha256':'1'*64,'public_git_ref':'1'*40,'capability_id':row['id'],'purposes':row['purposes'],'scope_id':'ACT0-I-T'}])
            value['bytes']=cjson(d);self.assertEqual(self.subject.package_policy(value['bytes']),expected)

    def test_FP02_each_policy_projection_domain_invalidates_old_binding(self):
        old=sha(cjson(policy(declarations())))
        for field in ('owner','purposes','gate_names','authority_refs','next_owned_plan','source_anchors','consumer_sites'):
            with self.subTest(field=field):
                d=declarations();sources=copy.deepcopy(SOURCE_FIXTURE)
                if field in ('source_anchors','consumer_sites'):
                    # Both descriptions of the same real binding co-vary with
                    # its harmless body/comment and byte-span refresh. Every
                    # related source/domain/receipt binding is freshly lawful.
                    sources[CENSUS[3]]=sources[CENSUS[3]].replace(b'def sweep(cur, tenant_id):\n',b'def sweep(cur, tenant_id):\n    # lawful registered source refresh\n',1)
                    row=d['rows'][IDS.index('handoff_fictional')]
                    row['source_anchors']=copy.deepcopy(fixture_sites(sources)['handoff_fictional'])
                    row['consumer_sites']=copy.deepcopy(row['source_anchors'])
                else:
                    row=d['rows'][IDS.index('campus_activation')]
                    row[field]=({'owner':'different-unit','purposes':['fictional_only'],'gate_names':['different-gate'],
                        'authority_refs':[{'path':'exchange/FIXTURE.md','section':'changed'}],
                        'next_owned_plan':'exchange/DIFFERENT.md'})[field]
                self.assertEqual(self.subject.project_policy(cjson(d)),policy(d))
                self.assertNotEqual(sha(cjson(policy(d))),old)
                g=self.graph(decl=d,sources=sources)
                with self.paired_graph(g):
                    # One stale policy binding, mirrored everywhere. Actual
                    # source/declaration/module/schema/T/M domains stay lawful.
                    g.target['policy_sha256']=old;g.snapshot['policy_sha256']=old
                    g.refs={};g.bodies={};g.build()
                    self.admission(g,'REFUSED')

    def test_FP03_schema_domain_change_is_stale(self):
        for path in SCHEMA:
            with self.subTest(path=path):
                g=self.graph()
                with self.paired_graph(g):
                    g.files[path]+=b'\n';self.admission(g,'REFUSED')

    def test_FP04_each_implementation_or_census_change_is_stale(self):
        for path in sorted(set(IMPLEMENTATION+CENSUS)):
            with self.subTest(path=path):
                g=self.graph()
                with self.paired_graph(g):g.files[path]+=b'# changed\n';self.admission(g,'REFUSED')

    def test_FP05_each_witness_and_required_dependency_change_is_stale(self):
        for path in WITNESS+DEPENDENCIES:
            with self.subTest(path=path):
                g=self.graph()
                with self.paired_graph(g):g.files[path]+=b'# changed\n';self.admission(g,'REFUSED')

    def test_FP06_runtime_grants_cannot_hide_in_bookkeeping(self):
        for field,value in (('runtime',{'capability_id':'all'}),('synthetic',True),('activated_at','2026-10-03')):
            with self.subTest(field=field),self.paired_operand({'bytes':cjson(declarations())},lambda v:self.subject.package_policy(v['bytes']),self.package_positive) as carrier:
                d=declarations();d['rows'][0][field]=value;carrier['bytes']=cjson(d)
                with self.assertRaises(self.subject.ContractRefused):self.subject.package_policy(carrier['bytes'])

    def test_FP07_no_full_file_or_self_hash_in_payload(self):
        for field in ('declaration_sha256','admissions_sha256','inventory_sha256','generated_at','implementation_sha256','self-source'):
            with self.subTest(field=field),self.paired_operand({'bytes':cjson(declarations())},lambda v:self.subject.package_policy(v['bytes']),self.package_positive) as carrier:
                d=declarations()
                if field=='self-source':
                    # Exactly one forbidden path change to a complete original
                    # registered site. No missing-field refusal can mask it.
                    site=copy.deepcopy(d['rows'][0]['source_anchors'][0])
                    self.assertEqual(site['capability_id'],'common_enclosure');self.assertEqual(site['purpose'],'inventory')
                    site['path']=IMPLEMENTATION[1];d['rows'][0]['source_anchors'][0]=site
                else:d[field]='1'*64
                carrier['bytes']=cjson(d)
                with self.assertRaises(self.subject.ContractRefused):self.subject.package_policy(carrier['bytes'])

    def test_RC01_complete_synthetic_landed_graph_parser_only(self):self.admission(self.graph())

    def test_RC02_every_role_nonpositive_and_unconfirmed_provenance(self):
        for role in ('green','sabotage','ordinary','bypass','landing1','landing2','provenance'):
            for decision in ('REFUSED','INCOMPLETE','UNKNOWN'):
                with self.subTest(role=role,decision=decision):
                    g=self.graph()
                    with self.paired_graph(g):g.mutate(role,lambda b:b.update(decision=decision));self.admission(g,('REFUSED','INCOMPLETE','UNKNOWN'))
        g=self.graph()
        with self.paired_graph(g):g.mutate('provenance',lambda b:b.update(judgment='UNKNOWN'));self.admission(g,'REFUSED')

    def test_RC03_fixed_role_substitution(self):
        for name,role in (('ordinary','RUN'),('bypass','ORDINARY'),('landing1','BYPASS')):
            with self.subTest(name=name):
                g=self.graph()
                with self.paired_graph(g):g.mutate(name,lambda b:b.update(role=role));self.admission(g,'REFUSED')

    def test_RC04_self_back_and_same_rank_edges(self):
        for name,key,refname in (('bypass','ordinary_ref','bypass'),('ordinary','sabotage_ref','provenance'),('landing1','ordinary_ref','landing2')):
            with self.subTest(name=name,refname=refname):
                g=self.graph()
                with self.paired_graph(g):g.mutate(name,lambda b:b.update({key:g.refs[refname]}));self.admission(g,'REFUSED')

    def test_RC05_every_mixed_target_and_scope(self):
        for key,value in (('product_commit','2'*40),('policy_sha256','2'*64),('witness_sha256','2'*64),('unit','ACT1')):
            with self.subTest(key=key):
                g=self.graph()
                with self.paired_graph(g):g.mutate('ordinary',lambda b:b['target'].update({key:value}));self.admission(g,'REFUSED')
        for key,value in (('scope','ACT0-T'),('claims',['REAL_CAMPUS']),('residual_limitations',[])):
            with self.subTest(key=key):
                g=self.graph()
                with self.paired_graph(g):g.mutate('ordinary',lambda b:b.update({key:value}));self.admission(g,'REFUSED')

    def test_RC06_immutable_ref_path_object_digest_mode(self):
        for key,value,expected in (('commit','main','REFUSED'),('commit','f'*40,'INCOMPLETE'),('path','../working.json','REFUSED'),('sha256','2'*64,'REFUSED'),('mode','120000','REFUSED')):
            with self.subTest(key=key):
                g=self.graph()
                with self.paired_graph(g):
                    if key=='mode':
                        g.manifest['ordinary_ref']=g.git.ref(g.refs['ordinary']['path'],cjson(g.bodies['ordinary']),value);g.manifest['main_anchor']=g.git.head
                    else:g.manifest['ordinary_ref'][key]=value
                    self.admission(g,expected)

    def test_RC07_ci_capture_oracle_clone_clock_cleanup_completeness(self):
        variants=['CI-SHARD-'+str(i) for i in range(1,7)]+['CI-COMPLETE','failed-native','setup','timeout','cleanup','oracle_ref','clone_ref','real_clock_ref']
        for case in variants:
            with self.subTest(case=case):
                g=self.graph()
                with self.paired_graph(g):
                    if case.startswith('CI-'):
                        g.mutate('ci',lambda b:b.update(case_results=[r for r in b['case_results'] if r['case_id']!=case]))
                        retained=[r['case_id'] for r in g.bodies['ci']['case_results']]
                        if case!='CI-COMPLETE':self.assertIn('CI-COMPLETE',retained)
                        self.assertNotIn(case,retained)
                    elif case=='failed-native':g.mutate('green',lambda b:b.update(native_exit=2))
                    elif case in ('setup','timeout'):g.mutate('green',lambda b:b['case_results'][0].update(outcome='SETUP_FAILURE' if case=='setup' else 'TIMEOUT'))
                    elif case=='cleanup':g.mutate('green',lambda b:b.update(cleanup_ref=None))
                    else:g.mutate('landing1',lambda b:b.update({case:None}))
                    self.admission(g,'REFUSED')

    def test_RC08_distinct_built_nothing_checkers_and_human_alias(self):
        for case in ('duplicate','maker','human'):
            with self.subTest(case=case):
                g=self.graph()
                with self.paired_graph(g):
                    if case=='duplicate':g.mutate('landing2',lambda b:b.update(author=g.landing1,checker=g.landing1))
                    elif case=='maker':g.mutate('landing1',lambda b:b.update(author=g.product,checker=g.product))
                    self.admission(g,'REFUSED',provenance='REFUSED' if case=='human' else 'CONFIRMED')

    def test_RC09_stale_fingerprint_and_current_operatives(self):
        g=self.graph()
        with self.paired_graph(g):g.manifest['target']['implementation_sha256']='2'*64;self.admission(g,'REFUSED')

    def test_RC10_no_real_or_universal_promotions(self):
        for claim in ('REAL_CAMPUS','UNIVERSAL','ACT1','WS1','FLOOR','PROVIDER','UNRELATED_STATE'):
            with self.subTest(claim=claim):
                g=self.graph()
                with self.paired_graph(g):
                    if claim=='UNRELATED_STATE':g.manifest['requested_states']['sms']='shared_enforced'
                    else:g.mutate('ordinary',lambda b:b.update(claims=[claim]))
                    self.admission(g,'REFUSED')

    def test_RC11_each_required_case_and_effective_hunk_sabotage(self):
        for case in E_CASES+C_CASES+['ineffective']:
            with self.subTest(case=case):
                g=self.graph()
                with self.paired_graph(g):
                    if case=='ineffective':g.mutate('sabotage',lambda b:b['cases'][0].update(effective=False))
                    else:g.mutate('green',lambda b:b.update(case_results=[r for r in b['case_results'] if r['case_id']!=case]))
                    self.admission(g,'REFUSED')

    def test_RC12_source_only_and_self_status_cannot_promote(self):
        g=self.graph()
        with self.paired_graph(g):
            g.manifest['ordinary_ref']=g.artifact('source-only',{'decision':'ACCEPTED','status':'GREEN'});g.manifest['main_anchor']=g.git.head;self.admission(g,'REFUSED')

    def test_RC13_storage_subject_and_main_ancestry(self):
        for kind in ('storage-subject','trust-cut'):
            with self.subTest(kind=kind):
                g=self.graph()
                with self.paired_graph(g):
                    if kind=='storage-subject':g.mutate('ordinary',lambda b:b['target'].update(product_commit=g.refs['ordinary']['commit']))
                    self.admission(g,'REFUSED',trusted=g.T if kind=='trust-cut' else None)

    def test_RC14_guessed_future_or_self_result_refused(self):
        g=self.graph()
        with self.paired_graph(g):g.mutate('landing1',lambda b:b.update(ci_ref=g.refs['landing1']));self.admission(g,'REFUSED')

    def test_RC15_same_bytes_and_unavailable_candidate(self):
        g=self.graph()
        with self.paired_graph(g):g.manifest['target']['product_commit']='e'*40;self.admission(g,'INCOMPLETE')

    def test_RC16_structural_ACCEPTED_without_human_precondition(self):
        g=self.graph()
        with self.paired_graph(g):self.admission(g,'INCOMPLETE',provenance='INCOMPLETE')

    def test_RC17_Participant_complete_consistent_and_negative_shapes(self):
        variants=('missing-ref','extra','boolean','invalid-label','inconsistent-label','string-only')
        for case in variants:
            with self.subTest(case=case):
                g=self.graph()
                with self.paired_graph(g):
                    def mutate(body):
                        p=body['author']
                        if case=='missing-ref':p.pop('authorship_ref')
                        elif case=='extra':p['extra']=1
                        elif case=='boolean':p['schema_version']=True
                        elif case=='invalid-label':p['label']='invalid label'
                        elif case=='inconsistent-label':p['label']='fixture/product'
                        else:body['author']='fixture/ordinary'
                    g.mutate('ordinary' if case=='string-only' else 'landing1',mutate);self.admission(g,'REFUSED')

    def test_RC18_same_operatives_exact_domains_and_unavailable_closure(self):
        g=self.graph()
        body={'schema_version':1,'role':'SAME_OPERATIVES','decision':'ACCEPTED','product_commit':g.T,'landed_commit':g.M,'product_snapshot':copy.deepcopy(g.snapshot),'landed_snapshot':copy.deepcopy(g.snapshot),'errors':[]}
        def invoke(value):return self.subject.compare_operatives(cjson(value),resolver=self.subject.GitResolver(g.git.root),target=g.target,required_dependencies=DEPENDENCIES)
        positive=lambda result:self.assertEqual(result['decision'],'ACCEPTED')
        for mutation in ('extra','missing','boolean','reversed','duplicate','dependency','aggregate','blob','domain','unavailable','unknown'):
            with self.subTest(mutation=mutation),self.paired_operand(copy.deepcopy(body),invoke,positive) as b:
                snap=b['landed_snapshot'];expected='REFUSED'
                if mutation=='extra':b['equal']=True
                elif mutation=='missing':b.pop('errors')
                elif mutation=='boolean':b['schema_version']=True
                elif mutation=='reversed':snap['implementation_files'].reverse()
                elif mutation=='duplicate':snap['implementation_files'].append(copy.deepcopy(snap['implementation_files'][0]))
                elif mutation=='dependency':snap['required_dependency_files'].pop()
                elif mutation=='aggregate':snap['schema_sha256']='2'*64
                elif mutation=='blob':snap['witness_files'][0]['sha256']='2'*64
                elif mutation=='domain':snap['schema_files']=copy.deepcopy(snap['witness_files'])
                elif mutation=='unavailable':b['product_commit']='e'*40;expected='INCOMPLETE'
                else:b['decision']='UNKNOWN';b['errors']=['SO_RESULT_UNKNOWN'];expected='UNKNOWN'
                self.assertEqual(invoke(b)['decision'],expected)

    def test_RC19_original_register_fullblob_entry_and_judgment(self):
        variants=(('path','evidence/doors/act-0/register-copy.md'),('sha256','2'*64),('entry_sha256','2'*64),('entry_id','different'),('start_byte',True),('end_byte',999999))
        for field,value in variants:
            with self.subTest(field=field):
                g=self.graph()
                with self.paired_graph(g):
                    selected=copy.deepcopy(g.register);selected[field]=value
                    # Mirror the exact selected original edge into ordinary,
                    # bypass and its opaque source-review artifact. Equality
                    # cannot mask original-coordinate/blob/entry validation.
                    g.refs={};g.bodies={};g.build(selected_register=selected)
                    self.assertEqual(g.bodies['ordinary']['register_binding']['register_ref'],g.bodies['bypass']['register_ref'])
                    self.admission(g,'REFUSED')
        for case in ('unequal-binding','ordinary-nonpositive','no-joint-revert','missing-human'):
            with self.subTest(case=case):
                g=self.graph()
                with self.paired_graph(g):
                    if case=='unequal-binding':g.mutate('bypass',lambda b:b['register_ref'].update(entry_sha256='2'*64))
                    elif case=='ordinary-nonpositive':g.mutate('ordinary',lambda b:b['register_binding'].update(decision='REFUSED'))
                    elif case=='no-joint-revert':g.mutate('bypass',lambda b:b.update(joint_revert_ref=None))
                    self.admission(g,'INCOMPLETE' if case=='missing-human' else 'REFUSED',provenance='INCOMPLETE' if case=='missing-human' else 'CONFIRMED')

    def test_I06_stage_two_four_locations_only_and_no_operative_change(self):
        g=self.graph();before=copy.deepcopy(g.files);after=copy.deepcopy(before)
        d_before=declarations();d_after=copy.deepcopy(d_before)
        for row in d_after['rows']:
            if row['id'] in STATES:row['state']=STATES[row['id']];row['evidence_refs']=[copy.deepcopy(g.refs['ordinary'])]
        census_rows={'paths':list(CENSUS),'site_ids':list(SITES),'sites':fixture_sites(),'lock_context':fixture_lock_context()}
        def inventory(decl,decision,states,errors):return {'schema_version':1,'decision':decision,'admitted_states':states,'errors':errors,'policy_rows':policy(decl)['rows'],'census':copy.deepcopy(census_rows)}
        for files,decl,decision,states,errors in ((before,d_before,'INCOMPLETE',{},['ADMISSION_EVIDENCE_INCOMPLETE']),(after,d_after,'ACCEPTED',STATES,[])):
            files['exchange/ACTIVATION_DECLARATIONS.json']=cjson(decl)
            files['exchange/ACTIVATION_ADMISSIONS.json']=cjson({**g.manifest,'decision':decision})
            files['exchange/ACTIVATION_INVENTORY.json']=cjson(inventory(decl,decision,states,errors))
        def block(files,decl,states):
            values={'states':states,'evidence_refs':{r['id']:r['evidence_refs'] for r in decl['rows'] if r['id'] in STATES},
                'bookkeeping':{path:sha(files[path]) for path in ('exchange/ACTIVATION_DECLARATIONS.json','exchange/ACTIVATION_ADMISSIONS.json','exchange/ACTIVATION_INVENTORY.json')}}
            return b'<!-- ACT0 generated begin -->\n'+cjson(values)+b'\n<!-- ACT0 generated end -->\n'
        prefix=b'# ACT0 fixture sheet\n\nRetained before block.\n';suffix=b'\nRetained after block.\n';sheet='exchange/ACTIVATION_SHEET.md'
        old_block=block(before,d_before,{});new_block=block(after,d_after,STATES)
        before[sheet]=prefix+old_block+suffix;after[sheet]=prefix+new_block+suffix;extent=(len(prefix),len(prefix)+len(old_block))
        def invoke(files):return self.subject.check_stage_two(before,files,generated_sheet_extent=extent)
        positive=lambda result:self.assertEqual(result['decision'],'ACCEPTED')
        positive(invoke(after))
        for path in IMPLEMENTATION+SCHEMA+WITNESS+CENSUS:
            with self.subTest(path=path),self.paired_operand(copy.deepcopy(after),invoke,positive) as changed:
                changed[path]+=b'# forbidden operative edit\n';self.assertEqual(invoke(changed)['decision'],'REFUSED')
        for field in ('owner','purposes','source_anchors','consumer_sites','gate_names','authority_refs','next_owned_plan','other-state','prefix','suffix'):
            with self.subTest(field=field),self.paired_operand(copy.deepcopy(after),invoke,positive) as changed:
                if field in ('prefix','suffix'):changed[sheet]=(b'changed '+changed[sheet] if field=='prefix' else changed[sheet]+b'changed')
                else:
                    d=copy.deepcopy(d_after)
                    if field=='other-state':d['rows'][1]['state']='shared_enforced'
                    elif field=='owner':d['rows'][0][field]='another-unit'
                    elif field=='next_owned_plan':d['rows'][0][field]='exchange/CHANGED.md'
                    elif field=='purposes':d['rows'][0][field]=['fictional_only']
                    else:d['rows'][0][field]=['changed']
                    changed['exchange/ACTIVATION_DECLARATIONS.json']=cjson(d)
                self.assertEqual(invoke(changed)['decision'],'REFUSED')
