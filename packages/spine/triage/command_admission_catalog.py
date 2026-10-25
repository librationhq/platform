"""Fixed combined-schema structural guard. Private 5897 source, ALL UNRUN.

This checks proposed PostgreSQL structure, never runtime admission or source
adoption. The owning P entry first runs the unchanged original owner guard.
There is no expected-catalog argument, registry, provider flag or digest grant.
A successful check returns None; the independent READY guard still refuses.
"""
import hashlib
from packages.spine.triage import commands as tc
from packages.spine.triage.command_installation_fixture import TABLES as LEGACY_TABLES

NEW_TABLES = (
    'holds_admission_transition_clocks_private', 'holds_admission_phases_private',
    'holds_admission_profiles_private', 'holds_issuance_generations_private',
    'holds_reservations_private',
)
OLD_EXTENSIONS = ('triage_command_retention_control','triage_command_keys_private',
    'triage_commands_private','triage_command_binding_private','triage_command_clock_basis_private')


class CombinedCatalogUnavailable(tc.ServiceUnavailable):
    """Internal category supports causal tests; no public diagnostics change."""
    def __init__(self, section):
        super().__init__()
        self.section = section


def _require(condition, section):
    if not condition:
        raise CombinedCatalogUnavailable(section)


def _compact(value):
    # Ignore formatting outside single-quoted SQL literals only. Do not erase
    # parentheses, casts, operators, identifiers or literal whitespace.
    out=[]; quoted=False; pos=0
    while pos<len(value):
        char=value[pos]
        if char=="'":
            out.append(char)
            if quoted and pos+1<len(value) and value[pos+1]=="'":
                out.append("'");pos+=2;continue
            quoted=not quoted
        elif quoted or not char.isspace():out.append(char)
        pos+=1
    return ''.join(out).replace('\"left\"(', 'left(')


def combined_catalog_present(cur):
    """Fixed structural discriminator; incomplete extensions cannot fall back."""
    cur.execute("SELECT count(*) FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='spine' AND c.relname=ANY(%s)",([n for n in NEW_TABLES if n!='holds_admission_phases_private'],))
    present=cur.fetchone()[0]
    if present:
        _require(present==4,'table-set')
        return True
    # No marker tables may not hide a partly installed class/schema extension.
    cur.execute("SELECT count(*) FROM pg_catalog.pg_attribute a WHERE NOT a.attisdropped AND ((a.attrelid IN ('spine.triage_commands_private'::regclass,'spine.triage_command_binding_private'::regclass) AND a.attname=ANY(%s)) OR (a.attrelid='spine.triage_command_retention_control'::regclass AND a.attname IN ('active_profile_generation','issuance_generation_id')))",(['admission_class','reservation_protocol','issuance_generation','reservation_state'],))
    _require(cur.fetchone()==(0,),'partial-extension')
    # Clock semantics are part of the discriminator, even when no new table
    # or class/protocol column exists. Prove the exact original clock shape
    # before choosing the compatibility branch; never infer it from absence.
    cur.execute("SELECT conname,pg_catalog.pg_get_constraintdef(oid),convalidated,condeferrable,condeferred,conislocal,coninhcount FROM pg_catalog.pg_constraint WHERE conrelid='spine.triage_command_clock_basis_private'::regclass")
    clocks=cur.fetchall()
    expected=LEGACY_CONSTRAINTS['triage_command_clock_basis_private']+list(LEGACY_CLOCK_DISPATCH.values())
    _require(sorted((_compact(d),v,f,i,l,n) for _,d,v,f,i,l,n in clocks)==sorted((_compact(d),True,False,False,True,0) for d in expected),'legacy-clock-shape')
    _require({n:_compact(d) for n,d,*_ in clocks if n in LEGACY_CLOCK_DISPATCH}=={n:_compact(d) for n,d in LEGACY_CLOCK_DISPATCH.items()},'legacy-clock-shape')
    return False


def require_combined_catalog(cur):
    """Exact owned extension after the unchanged base-owner check. No writes."""
    cur.execute("SELECT set_config('search_path','pg_catalog',true)")
    cur.execute("SET LOCAL IntervalStyle='postgres'")
    tables=list(LEGACY_TABLES)+list(NEW_TABLES)
    cur.execute("SELECT c.relname,c.relkind,c.relpersistence,c.relrowsecurity,c.relforcerowsecurity,c.relowner=x.relowner,(current_user::regrole=c.relowner OR current_user='spine_app'),c.relispartition FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace CROSS JOIN pg_class x WHERE n.nspname='spine' AND c.relname=ANY(%s) AND x.oid='spine.triage_command_retention_control'::regclass ORDER BY c.relname",(tables,))
    _require(cur.fetchall()==[(n,'r','p',True,True,True,True,False) for n in sorted(tables)],'tables-owner-rls')
    cur.execute("SELECT c.relname,a.attname,format_type(a.atttypid,a.atttypmod),a.attnotnull,pg_get_expr(d.adbin,d.adrelid),a.attgenerated,a.attidentity FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace JOIN pg_attribute a ON a.attrelid=c.oid LEFT JOIN pg_attrdef d ON d.adrelid=c.oid AND d.adnum=a.attnum WHERE n.nspname='spine' AND c.relname=ANY(%s) AND a.attnum>0 AND NOT a.attisdropped ORDER BY c.relname,a.attnum",(list(COLUMNS),))
    _require(cur.fetchall()==[(t,*c,'','') for t in sorted(COLUMNS) for c in COLUMNS[t]],'columns')
    cur.execute("SELECT tablename,policyname,qual,with_check,roles,cmd,permissive FROM pg_policies WHERE schemaname='spine' AND tablename=ANY(%s) ORDER BY tablename,policyname",(tables,))
    _require(cur.fetchall()==[(n,'tenant_isolation','(tenant_id = spine.current_tenant())','(tenant_id = spine.current_tenant())',['public'],'ALL','PERMISSIVE') for n in sorted(tables)],'policies')
    # Check effective inherited role grants, PUBLIC ACL and column grants.
    cur.execute("SELECT EXISTS(SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace CROSS JOIN (VALUES('spine_console_reader'),('spine_console_owner')) r(role) CROSS JOIN (VALUES('SELECT'),('INSERT'),('UPDATE'),('DELETE'),('TRUNCATE'),('REFERENCES'),('TRIGGER')) p(privilege) WHERE n.nspname='spine' AND c.relname=ANY(%s) AND has_table_privilege(r.role,c.oid,p.privilege)),EXISTS(SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace CROSS JOIN LATERAL aclexplode(coalesce(c.relacl,acldefault('r',c.relowner))) a WHERE n.nspname='spine' AND c.relname=ANY(%s) AND a.grantee<>c.relowner AND (a.grantee<>'spine_app'::regrole OR a.privilege_type NOT IN ('SELECT','INSERT','UPDATE') OR a.is_grantable)),EXISTS(SELECT 1 FROM pg_attribute a JOIN pg_class c ON c.oid=a.attrelid JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='spine' AND c.relname=ANY(%s) AND a.attacl IS NOT NULL)",(tables,tables,tables))
    _require(cur.fetchone()==(False,False,False),'grants')
    cur.execute("SELECT rolname,rolsuper,rolbypassrls,rolcreatedb,rolcreaterole,rolreplication FROM pg_roles WHERE rolname='spine_app'")
    _require(cur.fetchone()==('spine_app',False,False,False,False,False),'app-role')
    cur.execute("SELECT c.relname,p.privilege,has_table_privilege('spine_app',c.oid,p.privilege) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace CROSS JOIN (VALUES('SELECT'),('INSERT'),('UPDATE'),('DELETE'),('TRUNCATE'),('REFERENCES'),('TRIGGER')) p(privilege) WHERE n.nspname='spine' AND c.relname=ANY(%s) ORDER BY c.relname,p.privilege",(tables,))
    _require(cur.fetchall()==[(n,k,k in ('SELECT','INSERT','UPDATE')) for n in sorted(tables) for k in sorted(('SELECT','INSERT','UPDATE','DELETE','TRUNCATE','REFERENCES','TRIGGER'))],'app-grants')

    cur.execute("SELECT count(*) FROM pg_rewrite r JOIN pg_class c ON c.oid=r.ev_class WHERE c.relnamespace='spine'::regnamespace AND c.relname=ANY(%s)",(tables,))
    _require(cur.fetchone()==(0,),'rewrite-rules')
    cur.execute("SELECT c.relname,t.tgname,n.nspname,p.proname,t.tgtype,t.tgenabled,t.tgdeferrable,t.tginitdeferred,t.tgqual IS NULL,t.tgnargs,t.tgargs,t.tgattr::text,t.tgoldtable,t.tgnewtable FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid JOIN pg_proc p ON p.oid=t.tgfoid JOIN pg_namespace n ON n.oid=p.pronamespace WHERE c.relnamespace='spine'::regnamespace AND c.relname=ANY(%s) AND NOT t.tgisinternal ORDER BY c.relname,t.tgname",(tables,))
    _require(cur.fetchall()==[(*r,True,0,b'','',None,None) for r in TRIGGERS],'triggers')
    cur.execute("SELECT p.proname,p.prosrc,l.lanname,p.prosecdef,p.provolatile,p.pronargs,p.prorettype::regtype::text,oidvectortypes(p.proargtypes),p.proisstrict,p.proconfig,p.pronargdefaults,p.provariadic,p.proretset,p.prokind,p.proargnames,p.proparallel,p.proleakproof,p.prosupport::oid,p.proowner=(SELECT relowner FROM pg_class WHERE oid='spine.triage_command_retention_control'::regclass),EXISTS(SELECT 1 FROM aclexplode(coalesce(p.proacl,acldefault('f',p.proowner))) a WHERE a.grantee<>p.proowner AND a.grantee NOT IN (0,'spine_app'::regrole)) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace JOIN pg_language l ON l.oid=p.prolang WHERE n.nspname='spine' AND p.proname=ANY(%s) ORDER BY p.proname",(list(FUNCTIONS),))
    actual=[]
    for name,body,*metadata in cur.fetchall():
        actual.append((name,hashlib.sha256(body.encode('utf-8')).hexdigest(),*metadata))
    _require(actual==[(n,*FUNCTIONS[n]) for n in sorted(FUNCTIONS)],'functions')
    cur.execute("SELECT p.proname,CASE WHEN a.grantee=0 THEN 'PUBLIC' ELSE a.grantee::regrole::text END,a.privilege_type,a.is_grantable,a.grantor=p.proowner FROM pg_proc p CROSS JOIN LATERAL aclexplode(coalesce(p.proacl,acldefault('f',p.proowner))) a WHERE p.pronamespace='spine'::regnamespace AND p.proname=ANY(%s) AND a.grantee<>p.proowner ORDER BY p.proname,2",(list(FUNCTIONS),))
    expected=[]
    for name in sorted(FUNCTIONS):
        if name in ('tc_no_update','tc_slot_consistent','hc_typed_consistent'):expected.append((name,'PUBLIC','EXECUTE',False,True))
        expected.append((name,'spine_app','EXECUTE',False,True))
    _require(cur.fetchall()==expected,'function-grants')

    cur.execute("SELECT c.conrelid::regclass::text,c.conname,pg_get_constraintdef(c.oid),c.convalidated,c.condeferrable,c.condeferred,c.conislocal,c.coninhcount FROM pg_constraint c WHERE c.connamespace='spine'::regnamespace AND (c.conrelid=ANY(%s::regclass[]) OR c.conname=ANY(%s)) ORDER BY c.conrelid::regclass::text,c.conname",(['spine.'+n for n in NEW_TABLES],list(CONSTRAINTS)))
    actual={}
    for table,name,definition,valid,defer,deferred,local,inherited in cur.fetchall():
        _require(name not in actual and valid is True and local is True and inherited==0,'constraints')
        actual[name]=(table.removeprefix('spine.'),_compact(definition),defer,deferred)
    _require(actual=={n:(t,_compact(d),defer,defer) for n,(t,d,defer) in CONSTRAINTS.items()},'constraints')
    cur.execute("SELECT c.conrelid::regclass::text,pg_get_constraintdef(c.oid),c.convalidated,c.condeferrable,c.condeferred,c.conislocal,c.coninhcount FROM pg_constraint c WHERE c.conrelid=ANY(%s::regclass[]) ORDER BY 1,2",(['spine.'+n for n in OLD_EXTENSIONS],))
    actual=[]
    for table,definition,valid,defer,deferred,local,inherited in cur.fetchall():
        _require(valid is True and local is True and inherited==0,'legacy-constraints')
        actual.append((table.removeprefix('spine.'),_compact(definition),defer,deferred))
    wanted=[(t,_compact(d),False,False) for t,defs in LEGACY_CONSTRAINTS.items() for d in defs]
    wanted += [(t,_compact(d),defer,defer) for t,d,defer in CONSTRAINTS.values() if t in OLD_EXTENSIONS]
    _require(sorted(actual)==sorted(wanted),'legacy-constraints')

    cur.execute("SELECT c.relname,x.relname,i.indisunique,i.indisvalid,i.indisready,i.indislive,i.indisreplident,pg_get_indexdef(i.indexrelid) FROM pg_index i JOIN pg_class c ON c.oid=i.indrelid JOIN pg_class x ON x.oid=i.indexrelid WHERE c.relnamespace='spine'::regnamespace AND (c.relname=ANY(%s) OR x.relname=ANY(%s)) ORDER BY x.relname",(list(COLUMNS),list(INDEXES)))
    _require(cur.fetchall()==[(t,n,unique,True,True,True,False,definition) for n,(t,unique,definition) in sorted(INDEXES.items())],'indexes')
    return None


def require_combined_rows(cur,tenant):
    """Recheck mutable clock dependencies under the caller's owned fence.

    The original basis/retention tables have legacy triggers; their later
    mutation must not evade the new tables' insertion-time deferred checks.
    This read is necessary at every future consumer entry, not an admission.
    """
    cur.execute("""SELECT EXISTS(
      SELECT 1 FROM spine.holds_reservations_private r
      LEFT JOIN spine.holds_issuance_generations_private g ON (g.tenant_id,g.generation_id)=(r.tenant_id,r.issuance_generation)
      LEFT JOIN spine.triage_commands_private m ON (m.tenant_id,m.command_id)=(r.tenant_id,r.actual_command_id)
      LEFT JOIN spine.triage_command_clock_basis_private b ON (b.tenant_id,b.clock_id)=(r.tenant_id,r.control_clock_id)
      LEFT JOIN spine.retention_clocks c ON (c.tenant_id,c.clock_id)=(b.tenant_id,b.clock_id)
      WHERE r.tenant_id=%s AND (g.generation_id IS NULL OR b.clock_id IS NULL OR c.clock_id IS NULL
       OR r.issued_at<g.activated_at OR r.issued_at>=g.hard_not_after
       OR r.expires_at<>least(r.issued_at+interval '604800 seconds',g.hard_not_after)
       OR (r.creation_state='consumed' AND (m.command_id IS NULL OR m.prepare_at<r.issued_at OR m.prepare_at>=r.expires_at))
       OR b.subject_id<>r.command_id OR b.anchor_at<>r.issued_at
       OR b.data_class<>'holds_reservation_control_private' OR b.lifetime_seconds<>604800
       OR b.shortened_at IS NOT NULL OR b.policy_revision<>1 OR b.policy_ref<>'TC-2026-10-16-v1'
       OR c.subject_ref<>r.command_id::text OR c.data_class<>b.data_class OR c.policy_ref<>b.policy_ref)),
      EXISTS(SELECT 1 FROM spine.holds_admission_transition_clocks_private a
      LEFT JOIN spine.triage_command_clock_basis_private b ON (b.tenant_id,b.clock_id)=(a.tenant_id,a.accounting_clock_id)
      LEFT JOIN spine.retention_clocks c ON (c.tenant_id,c.clock_id)=(b.tenant_id,b.clock_id)
      WHERE a.tenant_id=%s AND (b.clock_id IS NULL OR c.clock_id IS NULL
       OR b.subject_id<>a.transition_id OR b.anchor_at<>a.observed_at
       OR b.data_class<>'holds_admission_accounting_private' OR b.lifetime_seconds<>2592000
       OR b.shortened_at IS NOT NULL OR b.policy_revision<>1 OR b.policy_ref<>'TC-2026-10-16-v1'
       OR c.subject_ref<>a.transition_id::text OR c.data_class<>b.data_class OR c.policy_ref<>b.policy_ref))""",(tenant,tenant))
    _require(cur.fetchone()==(False,False),'row-clocks')


COLUMNS = {'holds_admission_phases_private': [('tenant_id', 'uuid', True, None),
                                    ('transition_id', 'uuid', True, None),
                                    ('phase', 'text', True, None),
                                    ('intention_digest', 'text', True, None),
                                    ('intention', 'text', True, None),
                                    ('payload', 'text', True, None),
                                    ('payload_sha256', 'text', True, None),
                                    ('write_transaction', 'bigint', True, None),
                                    ('retained_prepare', 'text', False, None),
                                    ('control_before', 'text', True, None)],
 'holds_admission_profiles_private': [('tenant_id', 'uuid', True, None),
                                      ('profile_generation', 'bigint', True, None),
                                      ('profile_digest', 'text', True, None),
                                      ('profile', 'text', True, None),
                                      ('anchor_basis_digest', 'text', True, None),
                                      ('admission_policy_digest', 'text', True, None),
                                      ('provider_identity_digest', 'text', True, None),
                                      ('transition_id', 'uuid', True, None)],
 'holds_admission_transition_clocks_private': [('tenant_id', 'uuid', True, None),
                                               ('transition_id', 'uuid', True, None),
                                               ('observed_at', 'timestamp with time zone', True, None),
                                               ('accounting_clock_id', 'uuid', True, None)],
 'holds_issuance_generations_private': [('tenant_id', 'uuid', True, None),
                                        ('generation_id', 'uuid', True, None),
                                        ('installation_identity_digest', 'text', True, None),
                                        ('store_identity_digest', 'text', True, None),
                                        ('profile_generation', 'bigint', True, None),
                                        ('profile_policy_digest', 'text', True, None),
                                        ('profile_anchor_digest', 'text', True, None),
                                        ('token_key_id', 'text', True, None),
                                        ('activated_at', 'timestamp with time zone', True, None),
                                        ('hard_not_after', 'timestamp with time zone', True, None),
                                        ('predecessor_digest', 'text', True, None),
                                        ('transition_id', 'uuid', True, None),
                                        ('purpose', 'text', True, "'holds-reservation-token/v1'::text")],
 'holds_reservations_private': [('tenant_id', 'uuid', True, None),
                                ('command_id', 'uuid', True, None),
                                ('owner_operator_id', 'uuid', True, None),
                                ('card_id', 'uuid', True, None),
                                ('operation', 'text', True, None),
                                ('admission_class', 'text', True, None),
                                ('issuance_generation', 'uuid', True, None),
                                ('issuing_profile_policy_digest', 'text', True, None),
                                ('issued_at', 'timestamp with time zone', True, None),
                                ('expires_at', 'timestamp with time zone', True, None),
                                ('token_key_id', 'text', True, None),
                                ('control_clock_id', 'uuid', True, None),
                                ('creation_state', 'text', True, "'active'::text"),
                                ('actual_command_id', 'uuid', False, None),
                                ('binding_schema', 'integer', True, '3'),
                                ('protocol', 'text', True, "'holds-reservation/v1'::text")],
 'triage_command_binding_private': [('tenant_id', 'uuid', True, None),
                                    ('command_id', 'uuid', True, None),
                                    ('binding_schema', 'integer', True, None),
                                    ('purpose', 'text', True, None),
                                    ('key_id', 'text', True, None),
                                    ('digest', 'bytea', True, None),
                                    ('binding_clock_id', 'uuid', True, None),
                                    ('admission_class', 'text', True, "'fictional-j6/v1'::text"),
                                    ('reservation_protocol', 'text', False, None),
                                    ('issuance_generation', 'uuid', False, None)],
 'triage_command_clock_basis_private': [('tenant_id', 'uuid', True, None),
                                        ('clock_id', 'uuid', True, None),
                                        ('subject_id', 'uuid', True, None),
                                        ('data_class', 'text', True, None),
                                        ('anchor_at', 'timestamp with time zone', True, None),
                                        ('lifetime_seconds', 'bigint', True, None),
                                        ('shortened_at', 'timestamp with time zone', False, None),
                                        ('policy_ref', 'text', True, None),
                                        ('policy_revision', 'bigint', True, '1'),
                                        ('safety_revision', 'bigint', True, '1')],
 'triage_command_keys_private': [('tenant_id', 'uuid', True, None),
                                 ('purpose', 'text', True, None),
                                 ('key_id', 'text', True, None),
                                 ('created_at', 'timestamp with time zone', True, 'clock_timestamp()'),
                                 ('state', 'text', True, None),
                                 ('inventory_revision', 'bigint', True, None),
                                 ('material_sha256', 'text', False, None)],
 'triage_command_retention_control': [('tenant_id', 'uuid', True, None),
                                      ('restore_epoch', 'uuid', True, None),
                                      ('mode', 'text', True, None),
                                      ('inventory_revision', 'bigint', True, None),
                                      ('safety_revision', 'bigint', True, '1'),
                                      ('ready_session_id', 'uuid', False, None),
                                      ('ready_baseline_id', 'uuid', False, None),
                                      ('ready_baseline_version', 'integer', False, None),
                                      ('ready_baseline_sha256', 'text', False, None),
                                      ('ready_at', 'timestamp with time zone', False, None),
                                      ('ready_safety_revision', 'bigint', False, None),
                                      ('reconciled_at', 'timestamp with time zone', False, None),
                                      ('settings_sha256',
                                       'text',
                                       True,
                                       "'94e05926cfffa74a93ec131d0d2b30b079ae65f3930d1e9b722a2c206287d85f'::text"),
                                      ('effective_profile_digest', 'text', False, None),
                                      ('profile_generation', 'bigint', True, '0'),
                                      ('profile_transition_id', 'uuid', False, None),
                                      ('profile_ready_digest', 'text', False, None),
                                      ('profile_anchor_basis_digest', 'text', False, None),
                                      ('issuance_generation', 'text', False, None),
                                      ('key_head_digest', 'text', False, None),
                                      ('active_profile_generation', 'bigint', False, None),
                                      ('issuance_generation_id', 'uuid', False, None)],
 'triage_commands_private': [('tenant_id', 'uuid', True, None),
                             ('command_id', 'uuid', True, None),
                             ('owner_operator_id', 'uuid', True, None),
                             ('card_id', 'uuid', True, None),
                             ('operation', 'text', True, None),
                             ('version', 'integer', True, None),
                             ('prepare_at', 'timestamp with time zone', True, None),
                             ('execute_until', 'timestamp with time zone', True, None),
                             ('recover_clock_id', 'uuid', True, None),
                             ('restore_epoch', 'uuid', True, None),
                             ('family', 'text', True, "'triage'::text"),
                             ('captured_source_count', 'integer', True, '0'),
                             ('admission_class', 'text', True, "'fictional-j6/v1'::text"),
                             ('reservation_protocol', 'text', False, None),
                             ('issuance_generation', 'uuid', False, None),
                             ('reservation_state', 'text', False, None)]}


FUNCTIONS = {'ha_control_v3': ('163af92737048839558d6fd64b5ec1615de65a9b6d50c8bff7838d81b52fb9c8',
                   'sql',
                   False,
                   'i',
                   7,
                   'boolean',
                   'bigint, bigint, uuid, text, text, text, text',
                   False,
                   ['search_path=pg_catalog'],
                   0,
                   0,
                   False,
                   'f',
                   ['g', 'a', 'i', 'generation', 'profile', 'anchor', 'head'],
                   'u',
                   False,
                   0,
                   True,
                   False),
 'ha_reservation_update_v3': ('ce289487c1be735543adf6b114bc04ba14fcec3ae4f75270b7c00d5b3a36d6d6',
                              'plpgsql',
                              False,
                              'v',
                              0,
                              'trigger',
                              '',
                              False,
                              ['search_path=pg_catalog'],
                              0,
                              0,
                              False,
                              'f',
                              None,
                              'u',
                              False,
                              0,
                              True,
                              False),
 'ha_storage_consistent_v3': ('33d0852cc85082e9053237802ae54fe1523127f498ea8cb9b40b3c5f50226bb9',
                              'plpgsql',
                              False,
                              'v',
                              0,
                              'trigger',
                              '',
                              False,
                              ['search_path=pg_catalog'],
                              0,
                              0,
                              False,
                              'f',
                              None,
                              'u',
                              False,
                              0,
                              True,
                              False),
 'ha_token_key_v1': ('3987bc3eb69b7ee0d9c9cf1b92d16d32e779f2ee3b1e6d71c3384ff262f002cb',
                     'sql',
                     False,
                     'i',
                     3,
                     'boolean',
                     'text, text, text',
                     False,
                     ['search_path=pg_catalog'],
                     0,
                     0,
                     False,
                     'f',
                     ['purpose', 'key_id', 'material_sha256'],
                     'u',
                     False,
                     0,
                     True,
                     False),
 'hc_typed_consistent': ('e05d2e6cef69e33b19ba656a1033eb612a44cee2be6cbe28534b0ee968149550',
                         'plpgsql',
                         False,
                         'v',
                         0,
                         'trigger',
                         '',
                         False,
                         None,
                         0,
                         0,
                         False,
                         'f',
                         None,
                         'u',
                         False,
                         0,
                         True,
                         False),
 'tc_no_update': ('1e63639c20c2a7ffa5b1546414804206f87c99565c2d93ce2be748cfcc52faf7',
                  'plpgsql',
                  False,
                  'v',
                  0,
                  'trigger',
                  '',
                  False,
                  None,
                  0,
                  0,
                  False,
                  'f',
                  None,
                  'u',
                  False,
                  0,
                  True,
                  False),
 'tc_slot_consistent': ('f831b421ef24aeb80986596410f924efb5865620de4caa4455ca8076231849a3',
                        'plpgsql',
                        False,
                        'v',
                        0,
                        'trigger',
                        '',
                        False,
                        None,
                        0,
                        0,
                        False,
                        'f',
                        None,
                        'u',
                        False,
                        0,
                        True,
                        False)}


TRIGGERS = [('holds_admission_phases_private',
  'ha_phase_immutable',
  'spine',
  'tc_no_update',
  19,
  'O',
  False,
  False),
 ('holds_admission_profiles_private',
  'ha_profile_immutable',
  'spine',
  'tc_no_update',
  19,
  'O',
  False,
  False),
 ('holds_admission_transition_clocks_private',
  'ha_transition_immutable',
  'spine',
  'tc_no_update',
  19,
  'O',
  False,
  False),
 ('holds_admission_transition_clocks_private',
  'ha_transition_storage',
  'spine',
  'ha_storage_consistent_v3',
  13,
  'O',
  True,
  True),
 ('holds_command_task_effects_private',
  'hc_task_effect_family',
  'spine',
  'hc_typed_consistent',
  13,
  'O',
  True,
  True),
 ('holds_command_task_effects_private',
  'hc_task_effect_immutable',
  'spine',
  'tc_no_update',
  19,
  'O',
  False,
  False),
 ('holds_issuance_generations_private',
  'ha_generation_immutable',
  'spine',
  'tc_no_update',
  19,
  'O',
  False,
  False),
 ('holds_issuance_generations_private',
  'ha_generation_storage',
  'spine',
  'ha_storage_consistent_v3',
  13,
  'O',
  True,
  True),
 ('holds_reservations_private',
  'ha_reservation_storage',
  'spine',
  'ha_storage_consistent_v3',
  29,
  'O',
  True,
  True),
 ('holds_reservations_private',
  'ha_reservation_update',
  'spine',
  'ha_reservation_update_v3',
  19,
  'O',
  False,
  False),
 ('triage_command_binding_private',
  'hc_binding_family',
  'spine',
  'hc_typed_consistent',
  13,
  'O',
  True,
  True),
 ('triage_command_binding_private',
  'tc_binding_immutable',
  'spine',
  'tc_no_update',
  19,
  'O',
  False,
  False),
 ('triage_command_events_private',
  'hc_event_family',
  'spine',
  'hc_typed_consistent',
  13,
  'O',
  True,
  True),
 ('triage_command_events_private', 'tc_event_immutable', 'spine', 'tc_no_update', 19, 'O', False, False),
 ('triage_command_events_private',
  'tc_event_slot_check',
  'spine',
  'tc_slot_consistent',
  13,
  'O',
  True,
  True),
 ('triage_command_slots_private', 'tc_slot_check', 'spine', 'tc_slot_consistent', 29, 'O', True, True),
 ('triage_command_sources_private',
  'tc_source_immutable',
  'spine',
  'tc_no_update',
  19,
  'O',
  False,
  False),
 ('triage_commands_private', 'tc_map_immutable', 'spine', 'tc_no_update', 19, 'O', False, False)]


CONSTRAINTS = {'ha_binding_class_schema_fk': ('triage_command_binding_private',
                                'FOREIGN KEY (tenant_id, command_id, admission_class, binding_schema) '
                                'REFERENCES spine.triage_commands_private(tenant_id, command_id, '
                                'admission_class, version) DEFERRABLE INITIALLY DEFERRED',
                                True),
 'ha_binding_dispatch': ('triage_command_binding_private',
                         'CHECK (COALESCE((((binding_schema = 1) AND (admission_class = '
                         "'fictional-j6/v1'::text) AND (reservation_protocol IS NULL) AND "
                         '(issuance_generation IS NULL)) OR ((binding_schema = 3) AND (purpose = '
                         "'holds-command-binding/v1'::text) AND (admission_class = ANY "
                         "(ARRAY['fictional-j6/v1'::text, 'holds-operator/v1'::text])) AND "
                         "(reservation_protocol = 'holds-reservation/v1'::text) AND "
                         '(issuance_generation IS NOT NULL))), false))',
                         False),
 'ha_binding_identity': ('triage_command_binding_private',
                         'UNIQUE(tenant_id,command_id,admission_class,binding_schema,reservation_protocol,issuance_generation)',
                         False),
 'ha_binding_map_fk': ('triage_command_binding_private',
                       'FOREIGN '
                       'KEY(tenant_id,command_id,admission_class,binding_schema,reservation_protocol,issuance_generation) '
                       'REFERENCES '
                       'spine.triage_commands_private(tenant_id,command_id,admission_class,version,reservation_protocol,issuance_generation) '
                       'DEFERRABLE INITIALLY DEFERRED',
                       True),
 'ha_clock_class_v3': ('triage_command_clock_basis_private',
                       "CHECK ((data_class = ANY (ARRAY['triage_command_binding_private'::text, "
                       "'triage_command_recovery_private'::text, 'triage_command_access_private'::text, "
                       "'triage_command_purge_private'::text, "
                       "'holds_reservation_control_private'::text, "
                       "'holds_admission_accounting_private'::text])))",
                       False),
 'ha_clock_lifetime_v3': ('triage_command_clock_basis_private',
                          "CHECK ((((data_class = 'triage_command_binding_private'::text) AND "
                          '(lifetime_seconds = 86400)) OR ((data_class = ANY '
                          "(ARRAY['triage_command_recovery_private'::text, "
                          "'holds_reservation_control_private'::text])) AND (lifetime_seconds = "
                          "604800)) OR ((data_class = ANY (ARRAY['triage_command_access_private'::text, "
                          "'triage_command_purge_private'::text, "
                          "'holds_admission_accounting_private'::text])) AND (lifetime_seconds = "
                          '2592000))))',
                          False),
 'ha_control_generation_fk': ('triage_command_retention_control',
                              'FOREIGN KEY(tenant_id,issuance_generation_id) REFERENCES '
                              'spine.holds_issuance_generations_private(tenant_id,generation_id) '
                              'DEFERRABLE INITIALLY DEFERRED',
                              True),
 'ha_control_profile_fk': ('triage_command_retention_control',
                           'FOREIGN KEY(tenant_id,active_profile_generation,effective_profile_digest) '
                           'REFERENCES '
                           'spine.holds_admission_profiles_private(tenant_id,profile_generation,profile_digest) '
                           'DEFERRABLE INITIALLY DEFERRED',
                           True),
 'ha_control_shape': ('triage_command_retention_control',
                      'CHECK (spine.ha_control_v3(profile_generation, active_profile_generation, '
                      'issuance_generation_id, issuance_generation, effective_profile_digest, '
                      'profile_anchor_basis_digest, key_head_digest))',
                      False),
 'ha_generation_digests': ('holds_issuance_generations_private',
                           "CHECK (((installation_identity_digest ~ '^[0-9a-f]{64}$'::text) AND "
                           "(store_identity_digest ~ '^[0-9a-f]{64}$'::text) AND (profile_policy_digest "
                           "~ '^[0-9a-f]{64}$'::text) AND (profile_anchor_digest ~ "
                           "'^[0-9a-f]{64}$'::text) AND (predecessor_digest ~ '^[0-9a-f]{64}$'::text)))",
                           False),
 'ha_generation_horizon': ('holds_issuance_generations_private',
                           'CHECK ((isfinite(activated_at) AND isfinite(hard_not_after) AND '
                           "(hard_not_after = (activated_at + '168:00:00'::interval))))",
                           False),
 'ha_generation_identity': ('holds_issuance_generations_private',
                            'UNIQUE(tenant_id,generation_id,profile_policy_digest,token_key_id)',
                            False),
 'ha_generation_key_fk': ('holds_issuance_generations_private',
                          'FOREIGN KEY(tenant_id,purpose,token_key_id) REFERENCES '
                          'spine.triage_command_keys_private(tenant_id,purpose,key_id) DEFERRABLE '
                          'INITIALLY DEFERRED',
                          True),
 'ha_generation_pk': ('holds_issuance_generations_private',
                      'PRIMARY KEY(tenant_id,generation_id)',
                      False),
 'ha_generation_profile_fk': ('holds_issuance_generations_private',
                              'FOREIGN KEY (tenant_id, profile_generation, profile_policy_digest, '
                              'profile_anchor_digest) REFERENCES '
                              'spine.holds_admission_profiles_private(tenant_id, profile_generation, '
                              'admission_policy_digest, anchor_basis_digest) DEFERRABLE INITIALLY '
                              'DEFERRED',
                              True),
 'ha_generation_purpose': ('holds_issuance_generations_private',
                           "CHECK ((purpose = 'holds-reservation-token/v1'::text))",
                           False),
 'ha_generation_transition_fk': ('holds_issuance_generations_private',
                                 'FOREIGN KEY(tenant_id,transition_id) REFERENCES '
                                 'spine.holds_admission_transition_clocks_private(tenant_id,transition_id) '
                                 'DEFERRABLE INITIALLY DEFERRED',
                                 True),
 'ha_keys_purpose_v1': ('triage_command_keys_private',
                        "CHECK ((purpose = ANY (ARRAY['triage-command-binding/v1'::text, "
                        "'holds-command-binding/v1'::text, 'holds-reservation-token/v1'::text])))",
                        False),
 'ha_map_binding_identity': ('triage_commands_private',
                             'UNIQUE(tenant_id,command_id,admission_class,version,reservation_protocol,issuance_generation)',
                             False),
 'ha_map_class_schema_identity': ('triage_commands_private',
                                  'UNIQUE (tenant_id, command_id, admission_class, version)',
                                  False),
 'ha_map_dispatch': ('triage_commands_private',
                     "CHECK (COALESCE((((version = 1) AND (admission_class = 'fictional-j6/v1'::text) "
                     'AND (reservation_protocol IS NULL) AND (issuance_generation IS NULL) AND '
                     "(reservation_state IS NULL)) OR ((version = 3) AND (family = 'holds'::text) AND "
                     "(admission_class = ANY (ARRAY['fictional-j6/v1'::text, "
                     "'holds-operator/v1'::text])) AND (reservation_protocol = "
                     "'holds-reservation/v1'::text) AND (issuance_generation IS NOT NULL) AND "
                     "(reservation_state = 'consumed'::text))), false))",
                     False),
 'ha_map_reservation_fk': ('triage_commands_private',
                           'FOREIGN '
                           'KEY(tenant_id,command_id,owner_operator_id,card_id,operation,admission_class,reservation_protocol,issuance_generation,reservation_state) '
                           'REFERENCES '
                           'spine.holds_reservations_private(tenant_id,command_id,owner_operator_id,card_id,operation,admission_class,protocol,issuance_generation,creation_state) '
                           'DEFERRABLE INITIALLY DEFERRED',
                           True),
 'ha_mode_v1': ('triage_command_retention_control',
                "CHECK ((mode = ANY (ARRAY['ready'::text, 'reconciling'::text, 'exit_stayed'::text, "
                "'profile_reconciling'::text])))",
                False),
 'ha_phase_clock_fk': ('holds_admission_phases_private',
                       'FOREIGN KEY(tenant_id,transition_id) REFERENCES '
                       'spine.holds_admission_transition_clocks_private(tenant_id,transition_id) '
                       'DEFERRABLE INITIALLY DEFERRED',
                       True),
 'ha_phase_closed': ('holds_admission_phases_private',
                     "CHECK ((phase = ANY (ARRAY['FENCED'::text, 'APPLIED'::text, 'READY'::text])))",
                     False),
 'ha_phase_digests': ('holds_admission_phases_private',
                      "CHECK (((intention_digest ~ '^[0-9a-f]{64}$'::text) AND (payload_sha256 ~ "
                      "'^[0-9a-f]{64}$'::text)))",
                      False),
 'ha_phase_pk': ('holds_admission_phases_private', 'PRIMARY KEY(tenant_id,transition_id,phase)', False),
 'ha_phase_tenant_fk': ('holds_admission_phases_private',
                        'FOREIGN KEY(tenant_id) REFERENCES '
                        'spine.triage_command_retention_control(tenant_id)',
                        False),
 'ha_phase_tx': ('holds_admission_phases_private', 'CHECK ((write_transaction > 0))', False),
 'ha_profile_digests': ('holds_admission_profiles_private',
                        "CHECK (((profile_digest ~ '^[0-9a-f]{64}$'::text) AND (anchor_basis_digest ~ "
                        "'^[0-9a-f]{64}$'::text)))",
                        False),
 'ha_profile_generation': ('holds_admission_profiles_private',
                           'CHECK ((profile_generation > 0))',
                           False),
 'ha_profile_identity': ('holds_admission_profiles_private',
                         'UNIQUE(tenant_id,profile_generation,profile_digest)',
                         False),
 'ha_profile_pk': ('holds_admission_profiles_private',
                   'PRIMARY KEY(tenant_id,profile_generation)',
                   False),
 'ha_profile_policy_identity': ('holds_admission_profiles_private',
                                'UNIQUE (tenant_id, profile_generation, admission_policy_digest, '
                                'anchor_basis_digest)',
                                False),
 'ha_profile_source': ('holds_admission_profiles_private',
                       'CHECK (((admission_policy_digest = '
                       "'5a84fbee3e4f259da535f23f7dcbfa5cb6751343aad6fd00ac69eb69e3fa3e7d'::text) AND "
                       '(provider_identity_digest = '
                       "'b370775707aa981280c8486702ee4dd51d96a905e8b7f44cf560372e7907bf0c'::text)))",
                       False),
 'ha_profile_transition_fk': ('holds_admission_profiles_private',
                              'FOREIGN KEY(tenant_id,transition_id) REFERENCES '
                              'spine.holds_admission_transition_clocks_private(tenant_id,transition_id) '
                              'DEFERRABLE INITIALLY DEFERRED',
                              True),
 'ha_reservation_actual': ('holds_reservations_private',
                           "CHECK ((((creation_state = 'consumed'::text) AND (actual_command_id IS NOT "
                           'NULL) AND (actual_command_id = command_id)) OR ((creation_state <> '
                           "'consumed'::text) AND (actual_command_id IS NULL))))",
                           False),
 'ha_reservation_actual_fk': ('holds_reservations_private',
                              'FOREIGN '
                              'KEY(tenant_id,actual_command_id,admission_class,binding_schema,protocol,issuance_generation) '
                              'REFERENCES '
                              'spine.triage_commands_private(tenant_id,command_id,admission_class,version,reservation_protocol,issuance_generation) '
                              'DEFERRABLE INITIALLY DEFERRED',
                              True),
 'ha_reservation_card_fk': ('holds_reservations_private',
                            'FOREIGN KEY(tenant_id,card_id) REFERENCES spine.cards(tenant_id,card_id)',
                            False),
 'ha_reservation_class': ('holds_reservations_private',
                          "CHECK ((admission_class = ANY (ARRAY['fictional-j6/v1'::text, "
                          "'holds-operator/v1'::text])))",
                          False),
 'ha_reservation_clock_fk': ('holds_reservations_private',
                             'FOREIGN KEY(tenant_id,control_clock_id) REFERENCES '
                             'spine.triage_command_clock_basis_private(tenant_id,clock_id) DEFERRABLE '
                             'INITIALLY DEFERRED',
                             True),
 'ha_reservation_expiry': ('holds_reservations_private',
                           'CHECK ((isfinite(issued_at) AND isfinite(expires_at) AND (expires_at > '
                           "issued_at) AND (expires_at <= (issued_at + '168:00:00'::interval))))",
                           False),
 'ha_reservation_generation_fk': ('holds_reservations_private',
                                  'FOREIGN '
                                  'KEY(tenant_id,issuance_generation,issuing_profile_policy_digest,token_key_id) '
                                  'REFERENCES '
                                  'spine.holds_issuance_generations_private(tenant_id,generation_id,profile_policy_digest,token_key_id) '
                                  'DEFERRABLE INITIALLY DEFERRED',
                                  True),
 'ha_reservation_map_identity': ('holds_reservations_private',
                                 'UNIQUE(tenant_id,command_id,owner_operator_id,card_id,operation,admission_class,protocol,issuance_generation,creation_state)',
                                 False),
 'ha_reservation_operation': ('holds_reservations_private',
                              "CHECK ((operation = ANY (ARRAY['contact-attempt'::text, "
                              "'handoff-confirm'::text, 'audience-discharge'::text, "
                              "'notice-resolve'::text, 'stale-resolve'::text])))",
                              False),
 'ha_reservation_owner_fk': ('holds_reservations_private',
                             'FOREIGN KEY(tenant_id,owner_operator_id) REFERENCES '
                             'spine.operators(tenant_id,operator_id)',
                             False),
 'ha_reservation_pk': ('holds_reservations_private', 'PRIMARY KEY(tenant_id,command_id)', False),
 'ha_reservation_protocol': ('holds_reservations_private',
                             "CHECK (((protocol = 'holds-reservation/v1'::text) AND (binding_schema = "
                             '3)))',
                             False),
 'ha_reservation_state': ('holds_reservations_private',
                          "CHECK ((creation_state = ANY (ARRAY['active'::text, 'consumed'::text, "
                          "'retired'::text])))",
                          False),
 'ha_token_material_v1': ('triage_command_keys_private',
                          'CHECK (spine.ha_token_key_v1(purpose, key_id, material_sha256))',
                          False),
 'ha_transition_clock_fk': ('holds_admission_transition_clocks_private',
                            'FOREIGN KEY(tenant_id,accounting_clock_id) REFERENCES '
                            'spine.triage_command_clock_basis_private(tenant_id,clock_id) DEFERRABLE '
                            'INITIALLY DEFERRED',
                            True),
 'ha_transition_clock_pk': ('holds_admission_transition_clocks_private',
                            'PRIMARY KEY(tenant_id,transition_id)',
                            False),
 'ha_transition_finite': ('holds_admission_transition_clocks_private',
                          'CHECK (isfinite(observed_at))',
                          False),
 'ha_transition_tenant_fk': ('holds_admission_transition_clocks_private',
                             'FOREIGN KEY(tenant_id) REFERENCES '
                             'spine.triage_command_retention_control(tenant_id)',
                             False),
 'hc_key_material': ('triage_command_keys_private',
                     "CHECK (((purpose <> 'holds-command-binding/v1'::text) OR ((left(key_id, "
                     "length('TEST_ONLY_HOLDS_BINDING_'::text)) = 'TEST_ONLY_HOLDS_BINDING_'::text) AND "
                     "(material_sha256 IS NOT NULL) AND (material_sha256 ~ '^[0-9a-f]{64}$'::text))))",
                     False)}


INDEXES = {'ha_binding_identity': ('triage_command_binding_private',
                         True,
                         'CREATE UNIQUE INDEX ha_binding_identity ON '
                         'spine.triage_command_binding_private USING btree (tenant_id, command_id, '
                         'admission_class, binding_schema, reservation_protocol, issuance_generation)'),
 'ha_generation_identity': ('holds_issuance_generations_private',
                            True,
                            'CREATE UNIQUE INDEX ha_generation_identity ON '
                            'spine.holds_issuance_generations_private USING btree (tenant_id, '
                            'generation_id, profile_policy_digest, token_key_id)'),
 'ha_generation_pk': ('holds_issuance_generations_private',
                      True,
                      'CREATE UNIQUE INDEX ha_generation_pk ON spine.holds_issuance_generations_private '
                      'USING btree (tenant_id, generation_id)'),
 'ha_map_binding_identity': ('triage_commands_private',
                             True,
                             'CREATE UNIQUE INDEX ha_map_binding_identity ON '
                             'spine.triage_commands_private USING btree (tenant_id, command_id, '
                             'admission_class, version, reservation_protocol, issuance_generation)'),
 'ha_map_class_schema_identity': ('triage_commands_private',
                                  True,
                                  'CREATE UNIQUE INDEX ha_map_class_schema_identity ON '
                                  'spine.triage_commands_private USING btree (tenant_id, command_id, '
                                  'admission_class, version)'),
 'ha_phase_pk': ('holds_admission_phases_private',
                 True,
                 'CREATE UNIQUE INDEX ha_phase_pk ON spine.holds_admission_phases_private USING btree '
                 '(tenant_id, transition_id, phase)'),
 'ha_profile_identity': ('holds_admission_profiles_private',
                         True,
                         'CREATE UNIQUE INDEX ha_profile_identity ON '
                         'spine.holds_admission_profiles_private USING btree (tenant_id, '
                         'profile_generation, profile_digest)'),
 'ha_profile_pk': ('holds_admission_profiles_private',
                   True,
                   'CREATE UNIQUE INDEX ha_profile_pk ON spine.holds_admission_profiles_private USING '
                   'btree (tenant_id, profile_generation)'),
 'ha_profile_policy_identity': ('holds_admission_profiles_private',
                                True,
                                'CREATE UNIQUE INDEX ha_profile_policy_identity ON '
                                'spine.holds_admission_profiles_private USING btree (tenant_id, '
                                'profile_generation, admission_policy_digest, anchor_basis_digest)'),
 'ha_reservation_key': ('holds_reservations_private',
                        False,
                        'CREATE INDEX ha_reservation_key ON spine.holds_reservations_private USING '
                        'btree (tenant_id, token_key_id)'),
 'ha_reservation_map_identity': ('holds_reservations_private',
                                 True,
                                 'CREATE UNIQUE INDEX ha_reservation_map_identity ON '
                                 'spine.holds_reservations_private USING btree (tenant_id, command_id, '
                                 'owner_operator_id, card_id, operation, admission_class, protocol, '
                                 'issuance_generation, creation_state)'),
 'ha_reservation_owner': ('holds_reservations_private',
                          False,
                          'CREATE INDEX ha_reservation_owner ON spine.holds_reservations_private USING '
                          'btree (tenant_id, owner_operator_id, card_id)'),
 'ha_reservation_pk': ('holds_reservations_private',
                       True,
                       'CREATE UNIQUE INDEX ha_reservation_pk ON spine.holds_reservations_private USING '
                       'btree (tenant_id, command_id)'),
 'ha_transition_clock_pk': ('holds_admission_transition_clocks_private',
                            True,
                            'CREATE UNIQUE INDEX ha_transition_clock_pk ON '
                            'spine.holds_admission_transition_clocks_private USING btree (tenant_id, '
                            'transition_id)'),
 'hc_command_family_unique': ('triage_commands_private',
                              True,
                              'CREATE UNIQUE INDEX hc_command_family_unique ON '
                              'spine.triage_commands_private USING btree (tenant_id, command_id, '
                              'family)'),
 'tc_one_current_key': ('triage_command_keys_private',
                        True,
                        'CREATE UNIQUE INDEX tc_one_current_key ON spine.triage_command_keys_private '
                        "USING btree (tenant_id, purpose) WHERE (state = 'current'::text)"),
 'tc_one_final': ('triage_command_events_private',
                  True,
                  'CREATE UNIQUE INDEX tc_one_final ON spine.triage_command_events_private USING btree '
                  "(tenant_id, command_id) WHERE (event_kind = ANY (ARRAY['committed'::text, "
                  "'refused'::text, 'cancelled'::text, 'expired'::text]))"),
 'triage_command_binding_private_pkey': ('triage_command_binding_private',
                                         True,
                                         'CREATE UNIQUE INDEX triage_command_binding_private_pkey ON '
                                         'spine.triage_command_binding_private USING btree (tenant_id, '
                                         'command_id)'),
 'triage_command_clock_basis_private_pkey': ('triage_command_clock_basis_private',
                                             True,
                                             'CREATE UNIQUE INDEX '
                                             'triage_command_clock_basis_private_pkey ON '
                                             'spine.triage_command_clock_basis_private USING btree '
                                             '(tenant_id, clock_id)'),
 'triage_command_keys_private_pkey': ('triage_command_keys_private',
                                      True,
                                      'CREATE UNIQUE INDEX triage_command_keys_private_pkey ON '
                                      'spine.triage_command_keys_private USING btree (tenant_id, '
                                      'purpose, key_id)'),
 'triage_command_retention_control_pkey': ('triage_command_retention_control',
                                           True,
                                           'CREATE UNIQUE INDEX triage_command_retention_control_pkey '
                                           'ON spine.triage_command_retention_control USING btree '
                                           '(tenant_id)'),
 'triage_commands_private_pkey': ('triage_commands_private',
                                  True,
                                  'CREATE UNIQUE INDEX triage_commands_private_pkey ON '
                                  'spine.triage_commands_private USING btree (tenant_id, command_id)')}


LEGACY_CONSTRAINTS = {'triage_command_binding_private': ['PRIMARY KEY (tenant_id, command_id)',
                                    'FOREIGN KEY (tenant_id, command_id) REFERENCES '
                                    'spine.triage_commands_private(tenant_id, command_id)',
                                    'FOREIGN KEY (tenant_id, purpose, key_id) REFERENCES '
                                    'spine.triage_command_keys_private(tenant_id, purpose, key_id)',
                                    'FOREIGN KEY (tenant_id, binding_clock_id) REFERENCES '
                                    'spine.retention_clocks(tenant_id, clock_id)',
                                    "CHECK ((purpose = ANY (ARRAY['triage-command-binding/v1'::text, "
                                    "'holds-command-binding/v1'::text])))",
                                    'CHECK ((octet_length(digest) = 32))'],
 'triage_command_clock_basis_private': ['PRIMARY KEY (tenant_id, clock_id)',
                                        'FOREIGN KEY (tenant_id, clock_id) REFERENCES '
                                        'spine.retention_clocks(tenant_id, clock_id)',
                                        'CHECK (((shortened_at IS NULL) OR ((data_class = '
                                        "'triage_command_recovery_private'::text) AND (shortened_at >= "
                                        'anchor_at))))',
                                        "CHECK ((policy_ref = 'TC-2026-10-16-v1'::text))",
                                        'CHECK ((policy_revision > 0))',
                                        'CHECK ((safety_revision > 0))'],
 'triage_command_keys_private': ['PRIMARY KEY (tenant_id, purpose, key_id)',
                                 'FOREIGN KEY (tenant_id) REFERENCES spine.tenants(tenant_id)',
                                 "CHECK ((state = ANY (ARRAY['current'::text, 'lookup'::text])))",
                                 'CHECK ((inventory_revision > 0))'],
 'triage_command_retention_control': ['PRIMARY KEY (tenant_id)',
                                      'FOREIGN KEY (tenant_id) REFERENCES spine.tenants(tenant_id)',
                                      'CHECK ((inventory_revision > 0))',
                                      'CHECK ((safety_revision > 0))',
                                      'CHECK ((settings_sha256 = '
                                      "'94e05926cfffa74a93ec131d0d2b30b079ae65f3930d1e9b722a2c206287d85f'::text))"],
 'triage_commands_private': ['PRIMARY KEY (tenant_id, command_id)',
                             'FOREIGN KEY (tenant_id) REFERENCES spine.tenants(tenant_id)',
                             'FOREIGN KEY (tenant_id, owner_operator_id) REFERENCES '
                             'spine.operators(tenant_id, operator_id)',
                             'FOREIGN KEY (tenant_id, card_id) REFERENCES spine.cards(tenant_id, '
                             'card_id)',
                             'FOREIGN KEY (tenant_id, recover_clock_id) REFERENCES '
                             'spine.retention_clocks(tenant_id, clock_id)',
                             "CHECK ((execute_until = (prepare_at + '00:10:00'::interval)))",
                             "CHECK ((family = ANY (ARRAY['triage'::text, 'holds'::text])))",
                             'CHECK (((captured_source_count >= 0) AND (captured_source_count <= 256)))',
                             "CHECK ((((family = 'triage'::text) AND (operation = ANY "
                             "(ARRAY['ratify'::text, 'not-campus'::text]))) OR ((family = "
                             "'holds'::text) AND (operation = ANY (ARRAY['contact-attempt'::text, "
                             "'handoff-confirm'::text, 'audience-discharge'::text, "
                             "'notice-resolve'::text, 'stale-resolve'::text])))))",
                             'UNIQUE (tenant_id, command_id, family)']}


LEGACY_CLOCK_DISPATCH = {'triage_command_clock_basis_private_check': 'CHECK ((((data_class = '
                                             "'triage_command_binding_private'::text) AND "
                                             '(lifetime_seconds = 86400)) OR ((data_class = '
                                             "'triage_command_recovery_private'::text) AND "
                                             '(lifetime_seconds = 604800)) OR ((data_class = ANY '
                                             "(ARRAY['triage_command_access_private'::text, "
                                             "'triage_command_purge_private'::text])) AND "
                                             '(lifetime_seconds = 2592000))))',
 'triage_command_clock_basis_private_data_class_check': 'CHECK ((data_class = ANY '
                                                        "(ARRAY['triage_command_binding_private'::text, "
                                                        "'triage_command_recovery_private'::text, "
                                                        "'triage_command_access_private'::text, "
                                                        "'triage_command_purge_private'::text])))"}
