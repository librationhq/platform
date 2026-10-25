"""5881 actual borrowed PostgreSQL phase owner. STATIC, ALL UNRUN.

Continues interrupted5840 source; inherited preimage is preserved under before/.

Symbolic schema is unseated. The closed installation now owns W7; runtime
traffic/selected-restore integration remains incomplete. Wire DATA is never a
commit certificate: all K/R observations and PG write/read transactions here
are acquired from the exact owned objects. Full trusted resolver remains owed.
"""
from contextlib import contextmanager
import json
from packages.spine.triage import commands as tc
from packages.spine.triage.command_installation_fixture import _parse, _stamp
from packages.spine.triage.command_admission_journal import (
    AdmissionKeyJournal, CanonicalIntention, canonical_bytes, canonical_digest,
    selection_for, validate_pending_observation, validate_current_applied_observation,
    validate_fenced_readback, _applied, _applied_record,
)
from packages.spine.triage.command_admission_retained import RetainedAdmissionJournal
from packages.spine.triage.command_admission_catalog import (
    combined_catalog_present, require_combined_catalog, require_combined_rows)

_TABLE='holds_admission_phases_private'
_PHASE_COLUMNS='tenant_id,transition_id,phase,intention_digest,intention,payload,payload_sha256,write_transaction,retained_prepare,control_before'
_CONTROL=('effective_profile_digest','profile_generation','profile_transition_id','profile_ready_digest','profile_anchor_basis_digest','issuance_generation','key_head_digest')
_TOKEN_BODY="\nSELECT CASE WHEN purpose='holds-reservation-token/v1' THEN coalesce(left(key_id,length('TEST_ONLY_HOLDS_RESERVATION_'))='TEST_ONLY_HOLDS_RESERVATION_' AND material_sha256 ~ '^[0-9a-f]{64}$',false) ELSE true END\n"


def _refuse(): raise tc.ServiceUnavailable()

def _json(value): return canonical_bytes(value).decode('utf-8')

def _same(left,right):
    try: return canonical_bytes(left)==canonical_bytes(right)
    except (TypeError,ValueError,OverflowError): _refuse()

def _decode(value):
    try: result=json.loads(value)
    except (TypeError,ValueError): _refuse()
    if _json(result)!=value: _refuse()
    return result

def _positive(value):
    if type(value) is not int or value<=0: _refuse()
    return value

def _compact(value): return ''.join(value.split()).replace('"left"(', 'left(')


def _restore_ready(control):
    fields=('ready_session_id','ready_baseline_id','ready_baseline_version','ready_baseline_sha256','ready_at','ready_safety_revision')
    if control['ready_session_id'] is None:
        if any(control[field] is not None for field in fields): _refuse()
        return None
    if any(control[field] is None for field in fields): _refuse()
    _positive(control['ready_baseline_version']);_positive(control['ready_safety_revision'])
    return tc._control_ready_receipt(control)


class UnsupportedReadyCatalog(tc.ServiceUnavailable):
    """Current selected successor is phase-only, never combined readiness."""
    pass


class PhaseUnavailable(tc.ServiceUnavailable):
    """Commit-attempt accounting, not a write/no-write or rollback certificate.

    Body statements may have run even when COMMIT was not attempted. The
    transaction context can fail during rollback/cleanup; callers must perform
    a later exact read rather than infer absence or successful rollback here.
    """
    def __init__(self,phase,outcome,cause):
        super().__init__();self.phase=phase;self.commit_outcome=outcome
        self.write_outcome=outcome  # compatibility name; describes COMMIT only
        self.rollback_outcome="unconfirmed";self.original=cause
    def __repr__(self): return '<AdmissionPhaseUnavailable outcome='+self.write_outcome+'>'


class PostgresAdmissionPhases:
    @classmethod
    def borrow(cls,conn,*,keys,retained):
        if type(conn) is not tc.psycopg.Connection or type(keys) is not AdmissionKeyJournal or type(retained) is not RetainedAdmissionJournal: _refuse()
        tc._outer_idle(conn)
        obj=cls();obj._conn=conn;obj._keys=keys;obj._retained=retained
        obj._owners()
        return obj
    def close(self): self._conn=None
    def _owners(self):
        # This cut borrows R from the actual K-owned retained resource. A new
        # independent acquired factory/open join is deliberately not invented.
        owner=self._keys._owner; original=owner.retained; retained=self._retained._live()
        if owner._db is None or original is None or original._db is None: _refuse()
        if retained.store_id!=owner.declaration.retained_store_id: _refuse()
        for field in ('_db','_lock'):
            if getattr(retained,field,None) is not getattr(original,field,None): _refuse()
        for field in ('_bound_path','_bound_identity'):
            if getattr(retained,field,None) is None or getattr(retained,field)!=getattr(original,field,None): _refuse()
    def _checkpoint(self,label): pass  # controlled prospective lost-ACK seam only
    def _live(self,intention):
        if self._conn is None or type(intention) is not CanonicalIntention: _refuse()
        tc._outer_idle(self._conn);self._owners();i=intention.value();o=self._keys._owner
        if (i['tenant_id'],i['installation_id'],i['retained_store_id'],i['installation_identity_digest'])!=(o.declaration.tenant_id,o.declaration.installation_id,o.declaration.retained_store_id,canonical_digest(o._identity)): _refuse()
        if self._retained._live().store_id!=i['retained_store_id']: _refuse()
        return i
    @contextmanager
    def _entry(self,i,budget):
        # Caller is already inside its own outer transaction. Match the actual
        # incumbent isolation-before-first-statement pattern, then budget SQL.
        budget.remaining_ms();raw=self._conn.cursor()
        try:
            raw.execute('SET LOCAL TRANSACTION ISOLATION LEVEL READ COMMITTED')
            cur=tc._BudgetCursor(raw,budget,tc._BudgetConnection(self._conn,budget))
            cur.execute("SELECT set_config('app.tenant_id',%s,true)",(i['tenant_id'],))
            cur.execute('SELECT x.*,t.synthetic FROM spine.triage_command_retention_control x JOIN spine.tenants t USING(tenant_id) WHERE x.tenant_id=%s FOR UPDATE OF x',(i['tenant_id'],));control=tc._row(cur)
            if not control or control['settings_sha256']!=tc.SETTINGS_RECORD_SHA256: _refuse()
            if control['synthetic'] is not True:
                self._owned_entry(i)  # Exact separate owned factory; old borrow still refuses.
            self._keys._owner._schema_owner(cur)  # old operator/catalog/family guards unchanged
            self._catalog(cur)
            cur.execute("SELECT 1 FROM spine.triage_command_restore_sessions_private WHERE tenant_id=%s AND state<>'ready' LIMIT 1",(i['tenant_id'],))
            if cur.fetchone() is not None: _refuse()
            _restore_ready(control)
            tc._lock_command_clocks(cur,i['tenant_id'])
            if combined_catalog_present(cur):
                require_combined_rows(cur,i['tenant_id'])
                self._combined_current_metadata(cur,i,control)
            yield cur,control
        finally: raw.close()
    def _catalog(self,cur):
        if combined_catalog_present(cur):
            require_combined_catalog(cur)
            return
        expected=[('tenant_id','uuid',True,None),('transition_id','uuid',True,None),('phase','text',True,None),('intention_digest','text',True,None),('intention','text',True,None),('payload','text',True,None),('payload_sha256','text',True,None),('write_transaction','bigint',True,None),('retained_prepare','text',False,None),('control_before','text',True,None)]
        cur.execute("SELECT a.attname,format_type(a.atttypid,a.atttypmod),a.attnotnull,pg_get_expr(d.adbin,d.adrelid) FROM pg_attribute a LEFT JOIN pg_attrdef d ON d.adrelid=a.attrelid AND d.adnum=a.attnum WHERE a.attrelid='spine.holds_admission_phases_private'::regclass AND a.attnum>0 AND NOT a.attisdropped ORDER BY a.attnum")
        if cur.fetchall()!=expected: _refuse()
        cur.execute("SELECT a.attname,format_type(a.atttypid,a.atttypmod),a.attnotnull,pg_get_expr(d.adbin,d.adrelid) FROM pg_attribute a LEFT JOIN pg_attrdef d ON d.adrelid=a.attrelid AND d.adnum=a.attnum WHERE a.attrelid='spine.triage_command_retention_control'::regclass AND a.attname=ANY(%s) ORDER BY a.attname",(list(_CONTROL),))
        control=[(n,'bigint' if n=='profile_generation' else 'uuid' if n=='profile_transition_id' else 'text',n=='profile_generation','0' if n=='profile_generation' else None) for n in sorted(_CONTROL)]
        if cur.fetchall()!=control: _refuse()
        cur.execute("SELECT c.relkind,c.relrowsecurity,c.relforcerowsecurity,c.relowner=x.relowner FROM pg_class c CROSS JOIN pg_class x WHERE c.oid='spine.holds_admission_phases_private'::regclass AND x.oid='spine.triage_command_retention_control'::regclass")
        if cur.fetchone()!=('r',True,True,True): _refuse()
        cur.execute("SELECT policyname,qual,with_check,roles,cmd,permissive FROM pg_policies WHERE schemaname='spine' AND tablename=%s",(_TABLE,))
        if cur.fetchall()!=[('tenant_isolation','(tenant_id = spine.current_tenant())','(tenant_id = spine.current_tenant())',['public'],'ALL','PERMISSIVE')]: _refuse()
        cur.execute("SELECT EXISTS(SELECT 1 FROM (VALUES('spine_console_reader'),('spine_console_owner')) r(role) CROSS JOIN (VALUES('SELECT'),('INSERT'),('UPDATE'),('DELETE'),('TRUNCATE'),('REFERENCES'),('TRIGGER')) p(privilege) WHERE has_table_privilege(r.role,'spine.holds_admission_phases_private',p.privilege)),EXISTS(SELECT 1 FROM pg_class c CROSS JOIN LATERAL aclexplode(coalesce(c.relacl,acldefault('r',c.relowner))) a WHERE c.oid='spine.holds_admission_phases_private'::regclass AND a.grantee=0)")
        if cur.fetchone()!=(False,False): _refuse()
        cur.execute("SELECT t.tgname,n.nspname,p.proname,t.tgtype,t.tgenabled,t.tgdeferrable,t.tginitdeferred,t.tgqual IS NULL,t.tgnargs,t.tgargs,t.tgattr::text,t.tgoldtable,t.tgnewtable FROM pg_trigger t JOIN pg_proc p ON p.oid=t.tgfoid JOIN pg_namespace n ON n.oid=p.pronamespace WHERE t.tgrelid='spine.holds_admission_phases_private'::regclass AND NOT t.tgisinternal")
        if cur.fetchall()!=[('ha_phase_immutable','spine','tc_no_update',27,'O',False,False,True,0,b'','',None,None)]: _refuse()
        cur.execute("SELECT p.prosrc,l.lanname,p.prosecdef,p.provolatile,p.pronargs,p.prorettype::regtype::text,oidvectortypes(p.proargtypes),p.proisstrict,p.proconfig,p.pronargdefaults,p.provariadic,p.proretset,p.prokind,p.proowner=(SELECT relowner FROM pg_class WHERE oid='spine.triage_command_retention_control'::regclass) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace JOIN pg_language l ON l.oid=p.prolang WHERE n.nspname='spine' AND p.proname='ha_token_key_v1'")
        if cur.fetchall()!=[(_TOKEN_BODY,'sql',False,'i',3,'boolean','text, text, text',False,None,0,0,False,'f',True)]: _refuse()
        expected_checks={
            ('holds_admission_phases_private','ha_phase_pk'):'PRIMARY KEY (tenant_id, transition_id, phase)',
            ('holds_admission_phases_private','ha_phase_tenant_fk'):'FOREIGN KEY (tenant_id) REFERENCES spine.triage_command_retention_control(tenant_id)',
            ('holds_admission_phases_private','ha_phase_closed'):"CHECK ((phase = ANY (ARRAY['FENCED'::text, 'APPLIED'::text, 'READY'::text])))",
            ('holds_admission_phases_private','ha_phase_tx'):'CHECK ((write_transaction > 0))',
            ('triage_command_retention_control','ha_mode_v1'):"CHECK ((mode = ANY (ARRAY['ready'::text, 'reconciling'::text, 'exit_stayed'::text, 'profile_reconciling'::text])))",
            ('triage_command_keys_private','ha_keys_purpose_v1'):"CHECK ((purpose = ANY (ARRAY['triage-command-binding/v1'::text, 'holds-command-binding/v1'::text, 'holds-reservation-token/v1'::text])))",
            ('triage_command_keys_private','ha_token_material_v1'):'CHECK (spine.ha_token_key_v1(purpose, key_id, material_sha256))',
            ('triage_command_keys_private','hc_key_material'):"CHECK (((purpose <> 'holds-command-binding/v1'::text) OR ((left(key_id, length('TEST_ONLY_HOLDS_BINDING_'::text)) = 'TEST_ONLY_HOLDS_BINDING_'::text) AND (material_sha256 IS NOT NULL) AND (material_sha256 ~ '^[0-9a-f]{64}$'::text))))"}
        cur.execute("SELECT c.conrelid::regclass::text,c.conname,pg_get_constraintdef(c.oid),c.convalidated,c.condeferrable,c.condeferred FROM pg_constraint c WHERE c.conrelid='spine.holds_admission_phases_private'::regclass OR c.conname=ANY(%s)",([n for t,n in expected_checks if t!=_TABLE],))
        actual={}
        for table,name,definition,validated,defer,deferred in cur.fetchall():
            if validated is not True or defer or deferred: _refuse()
            actual[(table.removeprefix('spine.'),name)]=_compact(definition)
        if actual!={k:_compact(v) for k,v in expected_checks.items()}: _refuse()
        cur.execute("SELECT i.indisunique,i.indisvalid,pg_get_indexdef(i.indexrelid) FROM pg_index i WHERE i.indrelid='spine.holds_admission_phases_private'::regclass")
        expected_index='CREATE UNIQUE INDEX ha_phase_pk ON spine.holds_admission_phases_private USING btree (tenant_id, transition_id, phase)'
        if cur.fetchall()!=[(True,True,expected_index)]: _refuse()
    def _key(self,intention,budget,*,pending):
        observed=self._keys.observe(selection_for(intention),transition_id=intention.value()['transition_id'],budget=budget)
        # A historical/current observation alone must not hide a later pending I.
        with self._keys._owner._transaction(budget,read_only=True):
            current,unresolved=self._keys._state(budget)
            if unresolved is not None and unresolved[0]!=intention: _refuse()
            if pending and (unresolved is None or unresolved[0]!=intention): _refuse()
        if pending: validate_pending_observation(observed,intention=intention)
        elif observed['disposition']=='applied-current': validate_current_applied_observation(observed,intention=intention)
        elif observed['disposition']=='pending': validate_pending_observation(observed,intention=intention)
        else: _refuse()
        return observed
    def _retained_source(self,i,control,budget):
        # Exact private existing R transaction, not a public traffic bypass.
        store=self._retained._live();receipt=_restore_ready(control)
        with store._transaction(budget.remaining_ms()):
            scan=store._scan(i['tenant_id'])
            coverage=store._coverage(tenant=i['tenant_id'],source_epoch=i['lineage']['restore_epoch'],source_checkpoint=i['lineage']['retained_checkpoint'],target_session=i['transition_id'],upper_checkpoint=scan['upper'],source_ready_receipt=receipt)
            source=coverage['baseline'] if receipt is None else receipt
            if canonical_digest(source)!=i['lineage']['source_ready_digest']: _refuse()
        return source
    def _inventory(self,cur,control,expected,*,legacy):
        if (str(control['restore_epoch']),control['settings_sha256'],control['inventory_revision'])!=(expected['epoch'],expected['settings'],expected['revision']): _refuse()
        cur.execute('SELECT purpose,key_id,state,inventory_revision,created_at,material_sha256 FROM spine.triage_command_keys_private WHERE tenant_id=%s ORDER BY key_id',(str(control['tenant_id']),))
        rows=cur.fetchall()
        wanted=[]
        for k in expected['keys']:
            material=None if legacy and k['purpose']==tc.PURPOSE else k['material_sha256']
            wanted.append((k['purpose'],k['key_id'],k['state'],k['revision'],_parse(k['created_at']),material))
        if rows!=wanted: _refuse()
    def _snapshot(self,c):
        return {'restore_epoch':str(c['restore_epoch']),'settings_sha256':c['settings_sha256'],'inventory_revision':c['inventory_revision'],'safety_revision':c['safety_revision'],'restore_ready_receipt':_restore_ready(c),**{k:(_decode(c[k]) if k=='issuance_generation' and c[k] is not None else str(c[k]) if k=='profile_transition_id' and c[k] is not None else c[k]) for k in _CONTROL}}
    def _before(self,i,value):
        fields={'restore_epoch','settings_sha256','inventory_revision','safety_revision','restore_ready_receipt'}|set(_CONTROL)
        if type(value) is not dict or set(value)!=fields: _refuse()
        if (value['restore_epoch'],value['settings_sha256'],value['inventory_revision'],value['profile_generation'],value['profile_transition_id'])!=(i['lineage']['restore_epoch'],i['lineage']['settings_sha256'],i['old_inventory']['revision'],i['old_profile']['generation'],None): _refuse()
        _positive(value['safety_revision']);_positive(value['inventory_revision'])
        if type(value['profile_generation']) is not int or value['profile_generation']<0: _refuse()
        if value['safety_revision']<i['lineage']['safety_revision']: _refuse()
        if i['old_profile']['generation']==0:
            if any(value[k] is not None for k in _CONTROL if k!='profile_generation'): _refuse()
        elif not _same((value['effective_profile_digest'],value['profile_anchor_basis_digest'],value['issuance_generation'],value['key_head_digest']),(i['old_profile_digest'],canonical_digest(i['old_anchor_basis']),i['old_generation'],i['old_head_digest'])) or type(value['profile_ready_digest']) is not str or len(value['profile_ready_digest'])!=64: _refuse()
    def _base(self,i,control,before):
        if (str(control['restore_epoch']),control['settings_sha256'],_restore_ready(control))!=(i['lineage']['restore_epoch'],i['lineage']['settings_sha256'],before['restore_ready_receipt']): _refuse()
        if type(control['safety_revision']) is not int or control['safety_revision']<max(i['lineage']['safety_revision'],before['safety_revision']): _refuse()
    def _row(self,i,phase,write):
        _positive(write);target=phase=='APPLIED';inventory=i['new_inventory'] if target else i['old_inventory'];profile=i['new_profile'] if target else i['old_profile'];basis=i['new_anchor_basis'] if target else i['old_anchor_basis']
        if phase not in ('FENCED','APPLIED'): _refuse()
        return {'phase':phase,'mode':'profile_reconciling','transition_id':i['transition_id'],'intention_digest':canonical_digest(i),'tenant_id':i['tenant_id'],'installation_identity_digest':i['installation_identity_digest'],'profile_digest':canonical_digest(profile),'profile_generation':profile['generation'],'inventory_digest':canonical_digest(inventory),'anchor_basis_digest':canonical_digest(basis) if basis else None,'generation':i['target_generation_plan'] if target else i['old_generation'],'write_transaction':write,'pending_transition_id':i['transition_id'],'ready_digest':None,'restore_epoch':i['lineage']['restore_epoch'],'settings_sha256':i['lineage']['settings_sha256']}
    def _phases(self,cur,intention):
        i=intention.value();cur.execute('SELECT '+_PHASE_COLUMNS+' FROM spine.'+_TABLE+' WHERE tenant_id=%s AND transition_id=%s ORDER BY phase',(i['tenant_id'],i['transition_id']))
        result={}
        for tenant,identity,phase,digest,encoded,payload,sha,write,prepare,before in cur.fetchall():
            if phase not in ('FENCED','APPLIED','READY') or phase in result or str(tenant)!=i['tenant_id'] or str(identity)!=i['transition_id'] or digest!=intention.digest or encoded!=intention.encoded: _refuse()
            body=_decode(payload);p=None if prepare is None else _decode(prepare);old=_decode(before)
            self._before(i,old)
            if sha!=canonical_digest(body) or (phase=='FENCED')!=(p is None): _refuse()
            if phase=='READY':
                if ('APPLIED' not in result or not _same(p,result['APPLIED']['prepare'])
                        or not _same(old,result['APPLIED']['before'])): _refuse()
                applied=_applied_record(i,result['APPLIED']['row'],p)
                expected=self._ready_row(i,applied,body.get('retained_ready_digest'),write)
                if not _same(body,expected): _refuse()
            else:
                if not _same(body,self._row(i,phase,write)): _refuse()
                if p is not None: _applied_record(i,body,p)
            result[phase]={'row':body,'prepare':p,'before':old}
        if 'APPLIED' in result and ('FENCED' not in result or not _same(result['APPLIED']['before'],result['FENCED']['before'])): _refuse()
        return result
    def _current(self,cur,i,c,record,phase):
        self._base(i,c,record['before']);row=record['row']
        expected_head=canonical_digest(_applied_record(i,row,record['prepare'])['head']) if phase=='APPLIED' else i['old_head_digest'] if i['old_generation'] else None
        # APPLIED key_head_digest is an EXPECTATION for W5, never observed K
        # application. Only a future W7 can release after actual K/R equality.
        actual=(c['mode'],None if c['profile_transition_id'] is None else str(c['profile_transition_id']),c['effective_profile_digest'],c['profile_generation'],c['profile_anchor_basis_digest'],None if c['issuance_generation'] is None else _decode(c['issuance_generation']),c['profile_ready_digest'],c['key_head_digest'])
        wanted=('profile_reconciling',i['transition_id'],row['profile_digest'],row['profile_generation'],row['anchor_basis_digest'],row['generation'],None,expected_head)
        if not _same(actual,wanted): _refuse()
        self._inventory(cur,c,i['new_inventory'] if phase=='APPLIED' else i['old_inventory'],legacy=phase=='FENCED' and i['old_profile']['generation']==0)
        if phase=='APPLIED' and c['safety_revision']!=record['prepare']['safety_revision']: _refuse()
    def _insert(self,cur,i,phase,row,prepare,before):
        if combined_catalog_present(cur): self._combined_transition_clock(cur,i)
        cur.execute('INSERT INTO spine.'+_TABLE+'('+_PHASE_COLUMNS+') VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)',(i['tenant_id'],i['transition_id'],phase,canonical_digest(i),_json(i),_json(row),canonical_digest(row),row['write_transaction'],None if prepare is None else _json(prepare),_json(before)))
    def _head(self,i,budget): return self._retained.current_head(i['tenant_id'],remaining_ms=budget.remaining_ms())
    def _prior_head(self,i,head):
        if head is None or head['ready'] is None or i['old_generation'] is None: _refuse()
        old=head['intention'];ready=head['ready']
        if not _same((old['new_profile'],old['new_inventory'],old['new_anchor_basis'],old['target_generation_plan'],canonical_digest(old),ready['key_head_digest']),(i['old_profile'],i['old_inventory'],i['old_anchor_basis'],i['old_generation'],i['lineage']['predecessor_transition_digest'],i['old_head_digest'])): _refuse()
        return ready
    def _fenced_retained(self,i,head):
        if head is None:
            if i['old_generation'] is not None: _refuse()
        elif _same(head['intention'],i):
            if head['ready'] is not None: _refuse()
        else:self._prior_head(i,head)
    def _old(self,intention,i,cur,c,budget):
        if c['mode']!='ready' or c['profile_transition_id'] is not None: _refuse()
        self._inventory(cur,c,i['old_inventory'],legacy=i['old_profile']['generation']==0)
        self._retained_source(i,c,budget)
        head=self._head(i,budget)
        if i['old_profile']['generation']==0:
            if c['profile_generation']!=0 or any(c[k] is not None for k in _CONTROL if k!='profile_generation') or head is not None: _refuse()
            cur.execute('SELECT 1 FROM spine.'+_TABLE+' WHERE tenant_id=%s LIMIT 1',(i['tenant_id'],))
            if cur.fetchone() is not None: _refuse()
        else:
            ready=self._prior_head(i,head);old=head['intention']
            if not _same((c['effective_profile_digest'],c['profile_generation'],c['profile_anchor_basis_digest'],_decode(c['issuance_generation']),c['key_head_digest'],c['profile_ready_digest']),(i['old_profile_digest'],i['old_profile']['generation'],canonical_digest(i['old_anchor_basis']),i['old_generation'],i['old_head_digest'],ready['record_digest'])): _refuse()
            previous=self._phases(cur,CanonicalIntention.from_mapping(old))
            if 'APPLIED' not in previous or canonical_digest(previous['APPLIED']['row'])!=ready['p_applied_digest']: _refuse()
            if getattr(self,'_installation',None) is not None:
                if 'READY' not in previous: _refuse()
                self._current_context_locked(CanonicalIntention.from_mapping(old),old,cur,c,budget,
                    phase='READY',require_live_generation=False)
        return self._snapshot(c)
    def _prepare(self,intention,i,budget,*,allow_ready):
        head=self._head(i,budget)
        if head is None or not _same(head['intention'],i) or (head['ready'] is not None and not allow_ready): _refuse()
        return head['prepare'],head
    def fence(self,intention,*,budget):
        i=self._live(intention);budget.remaining_ms();state='commit-not-attempted'
        try:
            with self._conn.transaction():
                with self._entry(i,budget) as (cur,c):
                    self._key(intention,budget,pending=True);phases=self._phases(cur,intention)
                    if 'APPLIED' in phases: _refuse()
                    if 'FENCED' in phases:
                        self._current(cur,i,c,phases['FENCED'],'FENCED')
                        head=self._head(i,budget)
                        self._fenced_retained(i,head)
                    else:
                        before=self._old(intention,i,cur,c,budget)
                        cur.execute('SELECT txid_current()');row=self._row(i,'FENCED',cur.fetchone()[0])
                        self._insert(cur,i,'FENCED',row,None,before)
                        self._checkpoint('fenced_row_staged')
                        cur.execute("UPDATE spine.triage_command_retention_control SET mode='profile_reconciling',profile_transition_id=%s,effective_profile_digest=%s,profile_ready_digest=NULL WHERE tenant_id=%s",(i['transition_id'],i['old_profile_digest'],i['tenant_id']))
                        if cur.rowcount!=1: _refuse()
                budget.remaining_ms();state='commit-uncertain'
            state='commit-observed';self._checkpoint('fenced_committed')
            return self.read_fenced(intention,budget=budget)
        except BaseException as failure: raise PhaseUnavailable('FENCED',state,failure) from failure
    def apply(self,intention,*,budget):
        i=self._live(intention);budget.remaining_ms();state='commit-not-attempted'
        try:
            with self._conn.transaction():
                with self._entry(i,budget) as (cur,c):
                    phases=self._phases(cur,intention)
                    if 'FENCED' not in phases: _refuse()
                    self._key(intention,budget,pending='APPLIED' not in phases)
                    prepare,head=self._prepare(intention,i,budget,allow_ready=False)
                    if 'APPLIED' in phases:
                        if not _same(phases['APPLIED']['prepare'],prepare): _refuse()
                        if getattr(self,'_installation',None) is None:
                            self._current(cur,i,c,phases['APPLIED'],'APPLIED')
                        else:
                            self._context_applied_tuple(cur,i,c,phases['APPLIED'])
                            self._context_projection_locked(i,c,cur,budget,prepare)
                    else:
                        self._current(cur,i,c,phases['FENCED'],'FENCED');self._retained_source(i,c,budget)
                        if prepare['safety_revision']!=c['safety_revision']:
                            if getattr(self,'_installation',None) is None: _refuse()
                            self._owned_entry(i)
                            self._context_projection_locked(i,c,cur,budget,prepare)
                        if getattr(self,'_installation',None) is not None:
                            self._owned_entry(i)
                            from packages.spine.triage.holds_commands import POLICY_REF,POLICY_SHA256
                            cur.execute('INSERT INTO spine.holds_command_policy_private(tenant_id,policy_ref,record_sha256) VALUES(%s,%s,%s) ON CONFLICT DO NOTHING',(i['tenant_id'],POLICY_REF,POLICY_SHA256))
                            cur.execute('SELECT policy_ref,record_sha256 FROM spine.holds_command_policy_private WHERE tenant_id=%s',(i['tenant_id'],))
                            if cur.fetchall()!=[(POLICY_REF,POLICY_SHA256)]: _refuse()
                        oldkeys={k['key_id']:k for k in i['old_inventory']['keys']}
                        # All existing current-key demotions precede additions,
                        # independently of lexical key_id order. The incumbent
                        # tc_one_current_key unique index remains effective.
                        for key in i['new_inventory']['keys']:
                            if key['key_id'] not in oldkeys: continue
                            cur.execute('UPDATE spine.triage_command_keys_private SET state=%s,inventory_revision=%s,material_sha256=%s WHERE tenant_id=%s AND purpose=%s AND key_id=%s',(key['state'],key['revision'],key['material_sha256'],i['tenant_id'],key['purpose'],key['key_id']))
                            if cur.rowcount!=1: _refuse()
                        for key in i['new_inventory']['keys']:
                            if key['key_id'] in oldkeys: continue
                            cur.execute('INSERT INTO spine.triage_command_keys_private(tenant_id,purpose,key_id,state,inventory_revision,created_at,material_sha256) VALUES(%s,%s,%s,%s,%s,%s,%s)',(i['tenant_id'],key['purpose'],key['key_id'],key['state'],key['revision'],_parse(key['created_at']),key['material_sha256']))
                            if cur.rowcount!=1: _refuse()
                        if combined_catalog_present(cur): self._combined_profile_generation(cur,i)
                        cur.execute('SELECT txid_current()');row=self._row(i,'APPLIED',cur.fetchone()[0]);applied=_applied_record(i,row,prepare)
                        self._insert(cur,i,'APPLIED',row,prepare,phases['FENCED']['before'])
                        self._checkpoint('applied_rows_staged')
                        combined=combined_catalog_present(cur)
                        suffix=',active_profile_generation=%s,issuance_generation_id=%s' if combined else ''
                        args=(i['new_inventory']['revision'],i['new_profile_digest'],i['new_profile']['generation'],canonical_digest(i['new_anchor_basis']),_json(i['target_generation_plan']),canonical_digest(applied['head']))
                        if combined: args+=(i['new_profile']['generation'],i['target_generation_plan']['generation_id'])
                        cur.execute("UPDATE spine.triage_command_retention_control SET inventory_revision=%s,effective_profile_digest=%s,profile_generation=%s,profile_anchor_basis_digest=%s,issuance_generation=%s,key_head_digest=%s"+suffix+" WHERE tenant_id=%s AND mode='profile_reconciling' AND profile_transition_id=%s AND profile_ready_digest IS NULL",args+(i['tenant_id'],i['transition_id']))
                        if cur.rowcount!=1: _refuse()
                budget.remaining_ms();state='commit-uncertain'
            state='commit-observed';self._checkpoint('applied_committed')
            return (self.read_resume_applied(intention,budget=budget) if getattr(self,'_installation',None) is not None
                else self.read_applied(intention,budget=budget))
        except BaseException as failure: raise PhaseUnavailable('APPLIED',state,failure) from failure
    def _read(self,intention,budget,phase):
        i=self._live(intention);budget.remaining_ms()
        with self._conn.transaction():
            with self._entry(i,budget) as (cur,c):
                records=self._phases(cur,intention)
                if phase not in records or (phase=='FENCED' and 'APPLIED' in records): _refuse()
                record=records[phase];self._current(cur,i,c,record,phase)
                self._retained_source(i,c,budget)
                observed=self._key(intention,budget,pending=phase=='FENCED')
                head=self._head(i,budget)
                if phase=='APPLIED':
                    prepare,head=self._prepare(intention,i,budget,allow_ready=True)
                    if not _same(prepare,record['prepare']): _refuse()
                    if head['ready'] is not None:
                        if observed['disposition']!='applied-current': _refuse()
                        ready=head['ready'];actual=observed['applied']
                        if not _same((ready['key_applied_digest'],ready['key_head_digest'],ready['p_applied_digest']),(canonical_digest(actual),canonical_digest(actual['head']),canonical_digest(record['row']))): _refuse()
                    if observed['applied'] is not None and not _same(observed['applied'],_applied_record(i,record['row'],prepare)): _refuse()
                else:self._fenced_retained(i,head)
                cur.execute('SELECT txid_current()');read=cur.fetchone()[0]
                if phase=='FENCED':
                    result={'format':'holds-admission-p-fenced-readback/v1','fenced_row':record['row'],'read_transaction':read};validate_fenced_readback(result,intention=intention)
                else:
                    result={'format':'holds-admission-p-applied-readback/v1','applied_row':record['row'],'read_transaction':read,'retained_prepare':record['prepare']};_applied(i,result)
        budget.remaining_ms();return result
    def read_fenced(self,intention,*,budget): return self._read(intention,budget,'FENCED')
    def read_applied(self,intention,*,budget): return self._read(intention,budget,'APPLIED')

    def read_old(self,intention,*,budget):
        """Observe the actual W1-only OLD prefix; never admission or W7 proof.

        Reuse the existing closed OLD snapshot. No new wire receipt or phase
        is emitted. A later continuation must reacquire its own fence/state.
        The K operation protects the whole call for the actual joint owner,
        including the P wait/transaction exit, without retaining a K/R mutex.
        """
        with self._keys._operation():
            i=self._live(intention);budget.remaining_ms()
            with self._conn.transaction():
                with self._entry(i,budget) as (cur,c):
                    self._key(intention,budget,pending=True)
                    if self._phases(cur,intention): _refuse()
                    result=self._old(intention,i,cur,c,budget)
                    self._before(i,result)
                    budget.remaining_ms()
            budget.remaining_ms();self._checkpoint('old_observed')
            budget.remaining_ms();return result

    def _context_owned_declaration(self):
        # Reacquire the real configured installation identity; never return key
        # material or promote the requested profile's provider hash to approval.
        from packages.spine.triage.command_admission_journal import _JointTransitionOwner
        owner=self._keys._owner
        if type(owner) is not _JointTransitionOwner: _refuse()
        encoded=owner.declaration.encoded(owner._key_path,owner._retained_path)
        if not _same(encoded,owner._identity): _refuse()
        return {'installation_identity_digest':canonical_digest(encoded),
            'tenant_id':owner.declaration.tenant_id,'installation_id':owner.declaration.installation_id,
            'retained_store_id':owner.declaration.retained_store_id,
            'owner_operator_id':owner.declaration.owner_operator_id,
            'owned_implementation':type(owner).__module__+'.'+type(owner).__name__}

    def _context_profile_source(self,i):
        # Frozen5873 proposed source binding only; this helper grants no active
        # provider, catalog, lease or approval and has no fallback on refusal.
        from packages.spine.triage.command_admission_policy import (
            validate_proposed_profile_pins,PolicySourceUnavailable,
            PROVIDER_IDENTITY_DIGEST,ADMISSION_POLICY_DIGEST,
            PROVIDER_POLICY,ADMISSION_POLICY)
        try: validate_proposed_profile_pins(i['new_profile'])
        except PolicySourceUnavailable: _refuse()
        return {'scope':'proposed-source-pins-only',
            'provider_identity_digest':PROVIDER_IDENTITY_DIGEST,
            'admission_policy_digest':ADMISSION_POLICY_DIGEST,
            'provider_policy':PROVIDER_POLICY,'admission_policy':ADMISSION_POLICY}

    def _context_applied_tuple(self,cur,i,c,record,*,phase='APPLIED'):
        # The immutable APPLIED record/prepare is never changed. Current safety
        # is checked against real P/R protection below, rather than pretending
        # its original revision describes every later protective suffix.
        self._base(i,c,record['before'])
        actual=(c['mode'],None if c['profile_transition_id'] is None else str(c['profile_transition_id']),c['effective_profile_digest'],
            c['profile_generation'],c['profile_anchor_basis_digest'],
            None if c['issuance_generation'] is None else _decode(c['issuance_generation']),
            c['profile_ready_digest'],c['key_head_digest'])
        applied=_applied_record(i,record['row'],record['prepare'])
        if phase not in ('APPLIED','READY'): _refuse()
        wanted=('ready' if phase=='READY' else 'profile_reconciling',
            None if phase=='READY' else i['transition_id'],i['new_profile_digest'],
            i['new_profile']['generation'],canonical_digest(i['new_anchor_basis']),
            i['target_generation_plan'],c['profile_ready_digest'] if phase=='READY' else None,canonical_digest(applied['head']))
        if not _same(actual,wanted) or c['safety_revision']<record['prepare']['safety_revision']: _refuse()
        self._inventory(cur,c,i['new_inventory'],legacy=False)
        return applied

    def _context_protection(self,i,c,local,clocks,pauses,scan,budget):
        # Read-only equality of CURRENT protection. Missing retained close stays
        # protective. No sync, pause closure, revision refresh or repair occurs.
        intervals={v['open']['safety_id']:v for v in scan['intervals']}
        rows={str(v[0]):v for v in local}
        if len(rows)!=len(local): _refuse()
        import uuid
        clock_rows={str(v[0]):v for v in clocks}
        pause_rows={str(v[0]):v for v in pauses}
        if len(clock_rows)!=len(clocks) or len(pause_rows)!=len(pauses): _refuse()
        if any(type(v[6]) is not int or v[6]!=c['safety_revision'] or str(v[1])!=v[9]
                or v[2]!=v[10] or v[5]!=v[11] or v[5]!=tc.POLICY_REF for v in clocks): _refuse()
        active={v['safety_id'] for v in scan['active_safety']}
        if {identity for identity,row in rows.items() if row[5] is None}!=active: _refuse()
        for identity,interval in intervals.items():
            budget.remaining_ms()
            opened=interval['open'];closed=interval['close'];row=rows.get(identity)
            if row is None:
                if closed is None: _refuse()
                continue  # An already closed local accounting row may be purged.
            expected=(opened['epoch'],opened['clock_id'],opened['cause'],_parse(opened['observed_at']),
                None if closed is None else _parse(closed['observed_at']))
            actual=(str(row[1]),None if row[2] is None else str(row[2]),row[3],row[4],row[5])
            frontier=interval['close_sequence'] or interval['open_sequence']
            if actual!=expected or type(row[6]) is not int or row[6]!=frontier: _refuse()
            if closed is None:
                accounting=str(uuid.uuid5(uuid.UUID(identity),'command-safety-accounting'))
                account=clock_rows.get(accounting)
                if (str(row[7])!=accounting or account is None or str(account[1])!=identity
                        or account[2]!='triage_command_purge_private' or account[3]!=expected[3]
                        or account[4]!=tc.SETTINGS['TC-PURGE-ACCOUNT'][1] or account[5]!=tc.POLICY_REF): _refuse()
                for clock,value in clock_rows.items():
                    budget.remaining_ms()
                    if opened['clock_id'] is not None and clock not in (opened['clock_id'],accounting): continue
                    pause=pause_rows.get(str(uuid.uuid5(uuid.UUID(identity),clock)))
                    # The physical NOT NULL expiry remains stored while paused;
                    # it is not an active deadline. The real writer preserves it.
                    if (value[7]!='paused' or value[8] is None
                            or pause is None or str(pause[1])!=clock or pause[2]!=opened['cause']
                            or pause[3]!=max(expected[3],value[3]) or pause[4] is not None): _refuse()
        return {'safety_revision':c['safety_revision'],'retained_safety_checkpoint':scan['safety_checkpoint'],
            'active_safety':sorted(scan['active_safety'],key=lambda v:v['safety_id']),
            'current_command_clock_count':len(clocks),'current_pause_count':len(pauses)}

    def _context_restore(self,i,c,session,store,scan):
        tenant=i['tenant_id'];epoch=str(c['restore_epoch']);receipt=_restore_ready(c)
        if store._db.execute("SELECT 1 FROM retained_restore_sessions WHERE tenant=? AND state='pending' LIMIT 1",(tenant,)).fetchone(): _refuse()
        latest=max(scan['baselines'],key=lambda v:v[2])
        if latest[0]!=epoch: _refuse()
        if receipt is None:
            if session is not None: _refuse()
        else:
            if (session is None or str(session['store_id'])!=store.store_id
                    or str(session['target_epoch'])!=epoch or session['completion_retained'] is not True
                    or not _same(tc._restore_ready_receipt(session),receipt)): _refuse()
            ready=store._ready_match(tenant,receipt,require_established=True)
            if json.loads(ready[1])['target_epoch']!=epoch: _refuse()
        coverage=store._coverage(tenant=tenant,source_epoch=i['lineage']['restore_epoch'],
            source_checkpoint=i['lineage']['retained_checkpoint'],target_session=i['transition_id'],
            upper_checkpoint=scan['upper'],source_ready_receipt=receipt)
        source=coverage['baseline'] if receipt is None else receipt
        if canonical_digest(source)!=i['lineage']['source_ready_digest']: _refuse()
        return {'restore_epoch':epoch,'source_ready_receipt':receipt,
            'source_ready_digest':canonical_digest(source),'retained_floor':coverage['floor'],
            'retained_upper':coverage['upper_checkpoint'],'lineage':coverage['lineage']}

    def read_current_context(self,intention,*,budget):
        """Current W6 SOURCE FACTS only; no provider approval, W7 or admission.

        The closed expected target declaration is acquired from the actual K I,
        not accepted as an extra body/boolean. A separate actual active provider
        owner must join that declaration/policy/catalog before any W7 release.
        Returned DATA loses this fence: consumers must reacquire, never reuse it.
        """
        with self._keys._operation():
            i=self._live(intention);budget.remaining_ms()
            with self._conn.transaction():
                with self._entry(i,budget) as (cur,c):
                    result=self._current_context_locked(intention,i,cur,c,budget)
            budget.remaining_ms();self._checkpoint('current_context_observed')
            budget.remaining_ms();return result

    def _current_context_locked(self,intention,i,cur,c,budget,*,phase='APPLIED',preparing=False,require_live_generation=True):
        owned=self._context_owned_declaration()
        records=self._phases(cur,intention)
        if 'APPLIED' not in records: _refuse()
        record=records['APPLIED'];expected=self._context_applied_tuple(cur,i,c,record,phase=phase)
        observed=self._key(intention,budget,pending=False)
        if observed['disposition']=='pending':
            if phase=='READY' or not preparing: _refuse()
            applied=expected
        else:
            applied=validate_current_applied_observation(observed,intention=intention)
            if not _same(applied,expected): _refuse()
        source_pins=self._context_profile_source(i)
        # Existing installed family policy is an actual source fact,
        # NOT an approval of the requested holds-operator profile.
        from packages.spine.triage.holds_commands import POLICY_REF,POLICY_SHA256
        cur.execute('SELECT policy_ref,record_sha256 FROM spine.holds_command_policy_private WHERE tenant_id=%s',(i['tenant_id'],))
        if cur.fetchall()!=[(POLICY_REF,POLICY_SHA256)]: _refuse()
        head,scan,restore,protection=self._context_projection_locked(i,c,cur,budget,record['prepare'])
        ready=head['ready']
        if ready is None:
            if phase=='READY' or not preparing: _refuse()
        elif (observed['disposition']!='applied-current' or not _same(
                (ready['key_applied_digest'],ready['key_head_digest'],ready['p_applied_digest']),
                (canonical_digest(applied),canonical_digest(applied['head']),canonical_digest(record['row'])))): _refuse()
        anchor=self._anchor_locked(i,cur,budget,scan,phase=phase) if getattr(self,'_installation',None) is not None else None
        # Actual after-fence database observation, after R mutex exit.
        cur.execute('SELECT clock_timestamp()');now=cur.fetchone()[0]
        plan=i['target_generation_plan']
        if now<_parse(plan['activated_at']): _refuse()
        live=now<_parse(plan['hard_not_after'])
        if require_live_generation and not live: _refuse()
        if phase=='READY':
            if 'READY' not in records or ready is None or c['profile_ready_digest']!=ready['record_digest']: _refuse()
            if not _same(records['READY']['row'],self._ready_row(i,applied,ready['record_digest'],records['READY']['row']['write_transaction'])): _refuse()
        result={'format':'holds-admission-current-source-context/v1','intention_digest':intention.digest,
            'owned_installation':owned,'expected_active_declaration':i['new_profile'],
            'expected_active_declaration_digest':i['new_profile_digest'],
            'installed_family_policy':{'policy_ref':POLICY_REF,'record_sha256':POLICY_SHA256},
            'proposed_profile_source':source_pins,
            'p_applied':record['row'],
            'key_applied_digest':None if observed['disposition']=='pending' else canonical_digest(applied),
            'current_head_digest':None if observed['disposition']=='pending' else canonical_digest(applied['head']),
            'key_disposition':observed['disposition'],'retained_ready':ready,
            'protection':protection,'restore':restore,'generation':plan,
            'database_observed_at':now.isoformat(),'creation_generation_state':'live' if live else 'expired',
            'immutable_profile_anchor':anchor,
            'unjoined_contracts':['active-target-declaration-provider-policy-owner',
                'profile-aware-selected-restore-current-lineage','runtime-lease-drain']}
        budget.remaining_ms()
        return result

    def _owned_entry(self,i):
        from packages.spine.triage.command_admission_installation import OwnedAdmissionInstallation
        installation=getattr(self,'_installation',None)
        if type(installation) is not OwnedAdmissionInstallation: _refuse()
        installation._assert_bound(self)
        if not _same(i.get('new_profile'),installation.profile): _refuse()

    def _ready_row(self,i,applied,retained_digest,write):
        if type(retained_digest) is not str or len(retained_digest)!=64 or any(v not in '0123456789abcdef' for v in retained_digest): _refuse()
        _positive(write)
        return {'format':'holds-admission-p-ready/v1','intention_digest':canonical_digest(i),
            'p_applied_digest':canonical_digest(applied['p_applied_row']),
            'key_applied_digest':canonical_digest(applied),'key_head_digest':canonical_digest(applied['head']),
            'retained_ready_digest':retained_digest,'anchor_basis_digest':canonical_digest(i['new_anchor_basis']),
            'generation':i['target_generation_plan'],'write_transaction':write}

    def read_resume_applied(self,intention,*,budget):
        with self._keys._operation():
            i=self._live(intention)
            with self._conn.transaction():
                with self._entry(i,budget) as (cur,c):
                    self._current_context_locked(intention,i,cur,c,budget,preparing=True,require_live_generation=False)
                    record=self._phases(cur,intention)['APPLIED']
                    cur.execute('SELECT txid_current()');read=cur.fetchone()[0]
                    result={'format':'holds-admission-p-applied-readback/v1','applied_row':record['row'],
                        'read_transaction':read,'retained_prepare':record['prepare']}
                    _applied(i,result)
            budget.remaining_ms();return result

    def publish_ready(self,intention,*,budget):
        with self._keys._operation():
            i=self._live(intention);self._owned_entry(i);state='commit-not-attempted'
            try:
                with self._conn.transaction():
                    with self._entry(i,budget) as (cur,c):
                        self._require_complete_ready_catalog(cur)
                        records=self._phases(cur,intention)
                        phase='READY' if 'READY' in records else 'APPLIED'
                        context=self._current_context_locked(intention,i,cur,c,budget,phase=phase,require_live_generation=False)
                        if context['immutable_profile_anchor'] is None: _refuse()
                        if phase=='APPLIED':
                            observed=self._key(intention,budget,pending=False)
                            applied=validate_current_applied_observation(observed,intention=intention)
                            ready=context['retained_ready'];cur.execute('SELECT txid_current()')
                            row=self._ready_row(i,applied,ready['record_digest'],cur.fetchone()[0])
                            self._insert(cur,i,'READY',row,records['APPLIED']['prepare'],records['APPLIED']['before'])
                            self._checkpoint('ready_row_staged')
                            cur.execute("UPDATE spine.triage_command_retention_control SET mode='ready',profile_transition_id=NULL,profile_ready_digest=%s WHERE tenant_id=%s AND mode='profile_reconciling' AND profile_transition_id=%s AND profile_ready_digest IS NULL",(ready['record_digest'],i['tenant_id'],i['transition_id']))
                            if cur.rowcount!=1: _refuse()
                    budget.remaining_ms();state='commit-uncertain'
                state='commit-observed';self._checkpoint('ready_committed')
                return self.read_ready(intention,budget=budget)
            except BaseException as failure: raise PhaseUnavailable('READY',state,failure) from failure

    def read_ready(self,intention,*,budget,require_live_generation=False):
        with self._keys._operation():
            i=self._live(intention);self._owned_entry(i)
            with self._conn.transaction():
                with self._entry(i,budget) as (cur,c):
                    self._require_complete_ready_catalog(cur)
                    result=self._current_context_locked(intention,i,cur,c,budget,phase='READY',require_live_generation=require_live_generation)
                    row=self._phases(cur,intention)['READY']['row'];cur.execute('SELECT txid_current()');read=cur.fetchone()[0]
                    if read==row['write_transaction']: _refuse()
                    result=result|{'format':'holds-admission-ready-observation/v1','p_ready':row,'read_transaction':read}
            budget.remaining_ms();self._checkpoint('ready_observed');budget.remaining_ms();return result

    def _anchor_locked(self,i,cur,budget,scan,*,phase):
        # Current H may be a later issuance-renewal; A still refers to the
        # ORIGINAL profile-change K/P/R proofs. No original record is rewritten.
        basis=i['new_anchor_basis'];keys=self._keys
        with keys._owner._transaction(budget,read_only=True):
            original,old,new,applied=keys._lookup(basis['transition_id'])
            value=original.value()
            if applied is None:
                if i['transition_id']==basis['transition_id'] and phase=='APPLIED': return None
                _refuse()
            if (value['kind']!='profile-change'
                    or not _same(value['new_anchor_basis'],basis)
                    or value['new_profile_digest']!=i['new_profile_digest']): _refuse()
        phases=self._phases(cur,original)
        if 'APPLIED' not in phases or not _same(phases['APPLIED']['row'],applied['p_applied_row']): _refuse()
        rows=[r['record']['ready'] for r in scan['records'] if r['kind']=='profile_ready'
            and r['record']['intention_digest']==original.digest]
        # During W5/W6 continuation the original profile has no R READY yet;
        # this is unavailable as a completed A, and cannot publish READY.
        if not rows:
            if i['transition_id']!=basis['transition_id'] or phase!='APPLIED': _refuse()
            return None
        if len(rows)!=1: _refuse()
        ready=rows[0]
        if not _same((ready['key_applied_digest'],ready['key_head_digest'],ready['p_applied_digest']),
                (canonical_digest(applied),canonical_digest(applied['head']),canonical_digest(applied['p_applied_row']))): _refuse()
        row=phases.get('READY')
        if row is None:
            if i['transition_id']!=basis['transition_id'] or phase!='APPLIED': _refuse()
        elif not _same(row['row'],self._ready_row(value,applied,ready['record_digest'],row['row']['write_transaction'])): _refuse()
        return {'basis':basis,'key_profile_applied':applied,'p_profile_applied':applied['p_applied_row'],
            'r_profile_ready':ready,'p_profile_ready':None if row is None else row['row']}

    def _context_projection_locked(self,i,c,cur,budget,prepare):
        cur.execute('SELECT safety_id,epoch,clock_id,cause,opened_at,closed_at,retained_frontier,accounting_clock_id FROM spine.triage_command_safety_private WHERE tenant_id=%s ORDER BY safety_id',(i['tenant_id'],));local=cur.fetchall()
        cur.execute('SELECT b.clock_id,b.subject_id,b.data_class,b.anchor_at,b.lifetime_seconds,b.policy_ref,b.safety_revision,c.state,c.expires_at,c.subject_ref,c.data_class,c.policy_ref FROM spine.triage_command_clock_basis_private b JOIN spine.retention_clocks c USING(tenant_id,clock_id) WHERE b.tenant_id=%s ORDER BY b.clock_id',(i['tenant_id'],));clocks=cur.fetchall()
        cur.execute('SELECT p.pause_id,p.clock_id,p.cause,p.paused_at,p.resumed_at FROM spine.retention_pauses p JOIN spine.triage_command_clock_basis_private b USING(tenant_id,clock_id) WHERE p.tenant_id=%s ORDER BY p.pause_id',(i['tenant_id'],));pauses=cur.fetchall()
        receipt=_restore_ready(c);session=None
        if receipt is not None:
            cur.execute('SELECT * FROM spine.triage_command_restore_sessions_private WHERE tenant_id=%s AND session_id=%s',(i['tenant_id'],receipt['session_id']));session=tc._row(cur)
        store=self._retained._live()
        with store._transaction(budget.remaining_ms()):
            head,scan=self._retained._state(i['tenant_id'])
            if head is None or not _same(head['intention'],i) or not _same(head['prepare'],prepare): _refuse()
            restore=self._context_restore(i,c,session,store,scan)
            protection=self._context_protection(i,c,local,clocks,pauses,scan,budget)
        return head,scan,restore,protection

    def _combined_transition_clock(self,cur,i):
        # Same P transaction and existing ordered control/clock fence. Reuse
        # the incumbent pause/restore inheritance rather than minting bare clocks.
        cur.execute('SELECT accounting_clock_id FROM spine.holds_admission_transition_clocks_private WHERE tenant_id=%s AND transition_id=%s',(i['tenant_id'],i['transition_id']))
        row=cur.fetchone()
        if row is not None: return
        now=tc._now(cur)
        clock=tc._clock(cur,i['tenant_id'],i['transition_id'],
            'holds_admission_accounting_private',now,2592000,retained=self._retained._live())
        cur.execute('INSERT INTO spine.holds_admission_transition_clocks_private(tenant_id,transition_id,observed_at,accounting_clock_id) VALUES(%s,%s,%s,%s)',(i['tenant_id'],i['transition_id'],now,clock))

    def _combined_profile_generation(self,cur,i):
        self._context_profile_source(i)
        self._combined_transition_clock(cur,i)
        profile=i['new_profile'];plan=i['target_generation_plan'];basis=i['new_anchor_basis']
        values=(i['tenant_id'],profile['generation'],i['new_profile_digest'],_json(profile),
            canonical_digest(basis),profile['admission_policy_digest'],
            profile['provider_identity_digest'],basis['transition_id'])
        cur.execute('INSERT INTO spine.holds_admission_profiles_private(tenant_id,profile_generation,profile_digest,profile,anchor_basis_digest,admission_policy_digest,provider_identity_digest,transition_id) VALUES(%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING',values)
        cur.execute('SELECT tenant_id::text,profile_generation,profile_digest,profile,anchor_basis_digest,admission_policy_digest,provider_identity_digest,transition_id::text FROM spine.holds_admission_profiles_private WHERE tenant_id=%s AND profile_generation=%s',values[:2])
        if cur.fetchall()!=[values]: _refuse()
        fields=('generation_id','installation_identity_digest','store_identity_digest','profile_generation',
            'profile_policy_digest','profile_anchor_digest','token_key_id','activated_at',
            'hard_not_after','predecessor_digest','transition_id','purpose')
        values=(i['tenant_id'],)+tuple(_parse(plan[k]) if k in ('activated_at','hard_not_after') else plan[k] for k in fields)
        cur.execute('INSERT INTO spine.holds_issuance_generations_private(tenant_id,'+','.join(fields)+') VALUES('+','.join(['%s']*len(values))+') ON CONFLICT DO NOTHING',values)
        cur.execute('SELECT '+','.join(fields)+' FROM spine.holds_issuance_generations_private WHERE tenant_id=%s AND generation_id=%s',(i['tenant_id'],plan['generation_id']))
        stored=cur.fetchone()
        if stored is None: _refuse()
        actual={k:(_stamp(v) if k in ('activated_at','hard_not_after') else str(v) if k in ('generation_id','transition_id') else v) for k,v in zip(fields,stored)}
        if not _same(actual,plan): _refuse()

    def _combined_current_metadata(self,cur,i,control):
        # Structural approval is not current profile/G proof. Match actual
        # immutable rows to the already locked control; no digest-only shortcut.
        generation=control['profile_generation']
        if generation==0:
            if control['active_profile_generation'] is not None or control['issuance_generation_id'] is not None: _refuse()
            return
        if control['active_profile_generation']!=generation: _refuse()
        cur.execute('SELECT profile_digest,profile,anchor_basis_digest,admission_policy_digest,provider_identity_digest FROM spine.holds_admission_profiles_private WHERE tenant_id=%s AND profile_generation=%s',(i['tenant_id'],generation))
        profile=cur.fetchone()
        if profile is None: _refuse()
        body=_decode(profile[1])
        from packages.spine.triage.command_admission_policy import validate_proposed_profile_pins,PolicySourceUnavailable
        try: validate_proposed_profile_pins(body)
        except PolicySourceUnavailable: _refuse()
        if (canonical_digest(body),body['generation'],body['admission_policy_digest'],body['provider_identity_digest'])!=(profile[0],generation,profile[3],profile[4]): _refuse()
        if (profile[0],profile[2])!=(control['effective_profile_digest'],control['profile_anchor_basis_digest']): _refuse()
        plan=_decode(control['issuance_generation'])
        if str(control['issuance_generation_id'])!=plan['generation_id']: _refuse()
        fields=('generation_id','installation_identity_digest','store_identity_digest','profile_generation',
            'profile_policy_digest','profile_anchor_digest','token_key_id','activated_at',
            'hard_not_after','predecessor_digest','transition_id','purpose')
        cur.execute('SELECT '+','.join(fields)+' FROM spine.holds_issuance_generations_private WHERE tenant_id=%s AND generation_id=%s',(i['tenant_id'],plan['generation_id']))
        stored=cur.fetchone()
        if stored is None: _refuse()
        actual={k:(_stamp(v) if k in ('activated_at','hard_not_after') else str(v) if k in ('generation_id','transition_id') else v) for k,v in zip(fields,stored)}
        if not _same(actual,plan): _refuse()
        if (plan['profile_generation'],plan['profile_policy_digest'],plan['profile_anchor_digest'])!=(generation,profile[3],profile[2]): _refuse()

    def _holds_request_locked(self,intention,cur,control,operation,budget):
        """Closed real request proof; no caller liveness/ready override exists."""
        from packages.spine.triage.command_admission_installation import _HOLDS_REQUEST_OPERATIONS
        if type(operation) is not str or operation not in _HOLDS_REQUEST_OPERATIONS:_refuse()
        self._require_complete_ready_catalog(cur)  # Deliberate closure PRESERVED.
        proof=self._current_context_locked(intention,intention.value(),cur,control,budget,
            phase='READY',require_live_generation=operation in ('reserve','prepare-reserved'))
        # Current source explicitly still owes these contracts. Even a later
        # catalog implementation alone must not turn proposed pins into authority.
        if proof['unjoined_contracts']:raise UnsupportedReadyCatalog()
        return proof|{'format':'holds-admission-request-context/v1','operation':operation}

    def _holds_generation_locked(self,cur,original,applied,plan,budget):
        """Compare independently retained original G/READY in actual P and R.

        Called after current control/clock fence and independent complete K-chain
        lookup. This never derives a historical generation from an absent R row.
        """
        i=original.value();tenant=i['tenant_id']
        if applied is None or not _same(i['target_generation_plan'],plan):_refuse()
        fields=('generation_id','installation_identity_digest','store_identity_digest',
            'profile_generation','profile_policy_digest','profile_anchor_digest','token_key_id',
            'activated_at','hard_not_after','predecessor_digest','transition_id','purpose')
        cur.execute('SELECT '+','.join(fields)+' FROM spine.holds_issuance_generations_private WHERE tenant_id=%s AND generation_id=%s',(tenant,plan['generation_id']))
        row=cur.fetchone()
        if row is None:_refuse()
        actual={k:(_stamp(v) if k in ('activated_at','hard_not_after') else str(v) if k in ('generation_id','transition_id') else v) for k,v in zip(fields,row)}
        if not _same(actual,plan):_refuse()
        phases=self._phases(cur,original)
        if ('APPLIED' not in phases or 'READY' not in phases
                or not _same(phases['APPLIED']['row'],applied['p_applied_row'])):_refuse()
        store=self._retained._live()
        with store._transaction(budget.remaining_ms()):
            _,scan=self._retained._state(tenant)
            ready=[r['record']['ready'] for r in scan['records'] if r['kind']=='profile_ready'
                and r['record']['intention_digest']==original.digest]
        if len(ready)!=1:_refuse()
        if not _same((ready[0]['key_applied_digest'],ready[0]['key_head_digest'],ready[0]['p_applied_digest']),
                (canonical_digest(applied),canonical_digest(applied['head']),canonical_digest(applied['p_applied_row']))):_refuse()
        expected=self._ready_row(i,applied,ready[0]['record_digest'],phases['READY']['row']['write_transaction'])
        if not _same(phases['READY']['row'],expected):_refuse()

    def _require_complete_ready_catalog(self,cur):
        # 5889 adds the proposed combined structural catalog and P metadata.
        # The required API/worker/lifecycle consumers, ordinary K/R binding
        # lineage, selected restore and genesis are still not fully joined.
        # Keep this categorical closure even if the exact catalog succeeds.
        self._catalog(cur)
        raise UnsupportedReadyCatalog()


    @contextmanager
    def _storage_entry(self,intention,*,operation,budget):
        """Actual caller fence; protective continuation is not request readiness."""
        from packages.spine.triage.command_admission_installation import OwnedAdmissionInstallation
        self._storage_operation(operation)
        if (type(intention) is not CanonicalIntention or type(budget) is not tc.Budget
                or type(getattr(self,'_installation',None)) is not OwnedAdmissionInstallation): _refuse()
        self._owners();i=intention.value();owner=self._keys._owner
        self._installation._assert_bound(self)
        if (i['tenant_id'],i['installation_id'],i['retained_store_id'],i['installation_identity_digest'])!=(
                owner.declaration.tenant_id,owner.declaration.installation_id,
                owner.declaration.retained_store_id,canonical_digest(owner._identity)): _refuse()
        self._owned_entry(i)
        with self._entry(i,budget) as (cur,control):
            proof=self._storage_proof_locked(intention,i,cur,control,operation,budget)
            yield cur,control,proof

    @staticmethod
    def _storage_operation(operation):
        from packages.spine.triage.command_admission_installation import _STORAGE_OPERATIONS
        if (type(operation) is not str or operation not in _STORAGE_OPERATIONS
                or operation in ('restore-begin','restore-reconcile','restore-finalize','restore-visit')): _refuse()

    def _storage_applied_tuple(self,cur,i,c,record,phase):
        # Actual exit_stayed is checked here, never normalized to ready for an
        # existing request proof. The retained/local exit witness is checked next.
        self._base(i,c,record['before'])
        if phase=='READY':
            if c['mode'] not in ('ready','exit_stayed'): _refuse()
            pending=None;ready=c['profile_ready_digest']
        elif phase=='APPLIED':
            if c['mode']!='profile_reconciling': _refuse()
            pending=i['transition_id'];ready=None
        else: _refuse()
        applied=_applied_record(i,record['row'],record['prepare'])
        actual=(None if c['profile_transition_id'] is None else str(c['profile_transition_id']),
            c['effective_profile_digest'],c['profile_generation'],c['profile_anchor_basis_digest'],
            None if c['issuance_generation'] is None else _decode(c['issuance_generation']),
            c['profile_ready_digest'],c['key_head_digest'])
        wanted=(pending,i['new_profile_digest'],i['new_profile']['generation'],
            canonical_digest(i['new_anchor_basis']),i['target_generation_plan'],ready,canonical_digest(applied['head']))
        if not _same(actual,wanted) or c['safety_revision']<record['prepare']['safety_revision']: _refuse()
        self._inventory(cur,c,i['new_inventory'],legacy=False)
        return applied

    def _storage_fenced_root(self,i,cur,records,head,scan,key_head,prior,current_revision):
        # Historical proof comes from validated actual K/R records. It does not
        # replace the actual retained profile head returned in the storage proof.
        if i['old_profile']['generation']==0 or i['old_generation'] is None or key_head is None: _refuse()
        old,old_inventory,new_inventory,applied=prior;v=old.value()
        if (applied is None or canonical_digest(key_head)!=i['old_head_digest']
                or not _same(applied['head'],key_head)
                or not _same((v['new_profile'],v['new_inventory'],v['new_anchor_basis'],v['target_generation_plan'],old.digest),
                    (i['old_profile'],i['old_inventory'],i['old_anchor_basis'],i['old_generation'],i['lineage']['predecessor_transition_digest']))): _refuse()
        previous=self._phases(cur,old)
        if ('APPLIED' not in previous or 'READY' not in previous
                or not _same(previous['APPLIED']['row'],applied['p_applied_row'])): _refuse()
        prepares=[r['record']['prepare'] for r in scan['records'] if r['kind']=='profile_prepare'
            and canonical_digest(r['record']['intention'])==old.digest]
        ready=[r['record']['ready'] for r in scan['records'] if r['kind']=='profile_ready'
            and r['record']['intention_digest']==old.digest]
        if len(prepares)!=1 or len(ready)!=1: _refuse()
        if (not _same(prepares[0],previous['APPLIED']['prepare'])
                or not _same((ready[0]['key_applied_digest'],ready[0]['key_head_digest'],ready[0]['p_applied_digest']),
                    (canonical_digest(applied),canonical_digest(key_head),canonical_digest(previous['APPLIED']['row'])))
                or not _same(previous['READY']['row'],self._ready_row(v,applied,ready[0]['record_digest'],previous['READY']['row']['write_transaction']))
                or records['FENCED']['before']['profile_ready_digest']!=ready[0]['record_digest']): _refuse()
        self._fenced_retained(i,head)
        if head is None: _refuse()
        if _same(head['intention'],i):
            # R validates receipt DATA; this admission must independently join
            # the unique stored NEW envelope to the actual committed P row.
            pending=[r for r in scan['records'] if r['kind']=='profile_prepare'
                and _same(r['record']['intention'],i)]
            if len(pending)!=1: _refuse()
            envelope=pending[0]['record']
            if (not _same(envelope['prepare'],head['prepare'])
                    or pending[0]['sequence']!=head['prepare']['sequence']
                    or not _same(envelope['fenced_readback']['fenced_row'],records['FENCED']['row'])
                    or head['prepare']['safety_revision']>current_revision): _refuse()
        elif not _same((head['intention'],head['prepare'],head['ready']),(v,prepares[0],ready[0])): _refuse()
        return v

    def _storage_restore_pauses(self,i,cur,store,scan,budget):
        # Full retained membership is required even if a local row AND its pause
        # disappeared together. Pending restore never becomes ordinary storage.
        cur.execute('SELECT session_id,pause_id,clock_id,entered_at,closed_at FROM spine.triage_command_restore_barriers_private WHERE tenant_id=%s ORDER BY session_id,pause_id',(i['tenant_id'],))
        local={str(pause):(str(session),str(clock),entered,closed)
            for session,pause,clock,entered,closed in cur.fetchall()}
        retained_sessions={};memberships={}
        for row in scan['records']:
            body=row['record']
            if row['kind']=='restore_session':
                identity=body['session_id']
                if identity in retained_sessions: _refuse()
                retained_sessions[identity]=body
                for value in body['barriers']:
                    pause=value['pause_id']
                    if pause in memberships: _refuse()
                    memberships[pause]=(identity,value['clock_id'],_parse(body['entry_at']))
            elif row['kind']=='restore_barrier':
                pause=body['pause_id']
                if pause in memberships: _refuse()
                memberships[pause]=(body['session_id'],body['clock_id'],_parse(body['entered_at']))
        cur.execute('SELECT session_id FROM spine.triage_command_restore_sessions_private WHERE tenant_id=%s',(i['tenant_id'],))
        local_sessions={str(row[0]) for row in cur.fetchall()}
        if set(local)!=set(memberships) or local_sessions!=set(retained_sessions): _refuse()
        intervals={v['open']['safety_id']:v for v in scan['intervals']}
        if len(intervals)!=len(scan['intervals']): _refuse()
        known={};completed={}
        for identity,source in retained_sessions.items():
            budget.remaining_ms()
            cur.execute('SELECT * FROM spine.triage_command_restore_sessions_private WHERE tenant_id=%s AND session_id=%s',(i['tenant_id'],identity));session=tc._row(cur)
            if (session is None or session['state']!='ready' or session['completion_retained'] is not True
                    or str(session['store_id'])!=store.store_id
                    or (str(session['source_epoch']),str(session['target_epoch']),session['source_checkpoint'],
                        session['upper_checkpoint'],session['entry_at'],str(session['clock_id']))
                    !=(source['source_epoch'],source['target_epoch'],source['source_checkpoint'],
                        source['upper_checkpoint'],_parse(source['entry_at']),source['accounting_clock_id'])): _refuse()
            receipt=tc._restore_ready_receipt(session)
            retained=store._ready_match(i['tenant_id'],receipt,require_established=True)
            payload=json.loads(retained[1])
            # Compacted baselines need a separately qualified membership
            # projection; a missing closure list or opaque hash is not proof.
            if payload.get('format') is not None or type(payload.get('closures')) is not list: _refuse()
            interval=intervals.get(identity)
            expected_open={'tenant':i['tenant_id'],'epoch':source['source_epoch'],
                'safety_id':identity,'clock_id':None,'cause':'restore','observed_at':source['entry_at']}
            if (interval is None or interval['close'] is None
                    or not _same(interval['open'],expected_open)
                    or not _same(interval['close'],expected_open|{'observed_at':payload['closure_at']})
                    or _parse(payload['closure_at'])!=session['ready_at']
                    or any(payload[k]!=source[k] for k in ('tenant','session_id','source_epoch',
                        'target_epoch','source_checkpoint','upper_checkpoint'))): _refuse()
            closures={v['pause_id']:v for v in payload['closures']}
            required={p:value for p,value in memberships.items() if value[0]==identity}
            if (len(closures)!=len(payload['closures']) or set(closures)!=set(required)
                    or source['accounting_clock_id'] not in {value[1] for value in required.values()}): _refuse()
            for pause,(session_id,clock,entered) in required.items():
                closure=closures[pause];actual=local[pause];closed=actual[3]
                if (actual[:3]!=(identity,clock,entered) or closed is None or closed<entered
                        or (closure['clock_id'],_parse(closure['entered_at']),_parse(closure['resumed_at']))!=(clock,entered,closed)
                        or closed!=session['ready_at']): _refuse()
                known[pause]=(clock,'restore',entered,closed)
            # Only this full actual session/barrier/receipt/interval join earns
            # exemption from an ordinary representation the writer never made.
            completed[identity]=interval
        return known,completed

    def _storage_protection(self,i,c,local,clocks,pauses,scan,restore_pauses,budget):
        import uuid
        restore_pauses,completed_restore=restore_pauses
        rows={str(v[0]):v for v in local};clock_rows={str(v[0]):v for v in clocks};pause_rows={str(v[0]):v for v in pauses}
        intervals={v['open']['safety_id']:v for v in scan['intervals']}
        if (len(rows)!=len(local) or len(clock_rows)!=len(clocks) or len(pause_rows)!=len(pauses)
                or len(intervals)!=len(scan['intervals']) or set(rows)-set(intervals)): _refuse()
        if any(type(v[6]) is not int or v[6]!=c['safety_revision'] or str(v[1])!=v[9]
                or v[2]!=v[10] or v[5]!=v[11] or v[5]!=tc.POLICY_REF or v[8] is None for v in clocks): _refuse()
        known={key:value for key,value in restore_pauses.items() if value[0] in clock_rows};differences=[];open_exits=[]
        def remember(identity,expected,*,required):
            if identity in known: _refuse()
            found=pause_rows.get(identity)
            if found is None:
                if required: _refuse()
                return
            if (str(found[1]),found[2],found[3],found[4])!=expected: _refuse()
            known[identity]=expected
        for identity,interval in intervals.items():
            budget.remaining_ms();opened=interval['open'];closed=interval['close'];row=rows.get(identity)
            start=_parse(opened['observed_at']);end=None if closed is None else _parse(closed['observed_at'])
            accounting=str(uuid.uuid5(uuid.UUID(identity),'command-safety-accounting'))
            if identity in completed_restore:
                if not _same(interval,completed_restore[identity]): _refuse()
                if row is None:
                    if accounting in clock_rows: _refuse()
                    # Actual restore barriers are already in known and checked
                    # below. Any orphan ordinary/pending pause remains unknown.
                    continue
                # A later actual safety sync can materialize this closed
                # interval too; its local row must satisfy every ordinary check.
            if opened['clock_id'] is not None and closed is None and opened['clock_id'] not in clock_rows: _refuse()
            local_end=None if row is None else row[5]
            if row is None:
                if closed is None:
                    differences.append({'safety_id':identity,'kind':'retained-open-local-absent'})
                    if accounting in clock_rows: _refuse()
            else:
                if ((str(row[1]),None if row[2] is None else str(row[2]),row[3],row[4])
                        !=(opened['epoch'],opened['clock_id'],opened['cause'],start)
                        or type(row[6]) is not int or str(row[7])!=accounting
                        or local_end is not None and local_end<start): _refuse()
                account=clock_rows.get(accounting)
                if (account is None or str(account[1])!=identity or account[2]!='triage_command_purge_private'
                        or account[3]!=start or account[4]!=tc.SETTINGS['TC-PURGE-ACCOUNT'][1]): _refuse()
                if closed is None:
                    if row[6]!=interval['open_sequence']: _refuse()
                    if local_end is not None:differences.append({'safety_id':identity,'kind':'local-close-retained-open'})
                    elif opened['cause']=='exit':open_exits.append(identity)
                else:
                    if local_end!=end or row[6] not in (interval['open_sequence'],interval['close_sequence']): _refuse()
                    if row[6]!=interval['close_sequence']:differences.append({'safety_id':identity,'kind':'retained-close-frontier-unacknowledged'})
            for clock,value in clock_rows.items():
                budget.remaining_ms()
                if opened['clock_id'] is not None and clock not in (opened['clock_id'],accounting):continue
                ordinary=str(uuid.uuid5(uuid.UUID(identity),clock));pending=str(uuid.uuid5(uuid.UUID(identity),'pending:'+clock))
                pause_start=max(start,value[3])
                if row is None and closed is None:
                    # New clocks can already carry the exact retained OPEN even
                    # before sync materializes its ordinary local safety row.
                    if pending in pause_rows: _refuse()
                    if ordinary in pause_rows:
                        remember(ordinary,(clock,opened['cause'],pause_start,None),required=True)
                    continue
                late_close=end if end is not None else local_end
                late=late_close is not None and value[3]>late_close
                if late:
                    # An actual clock created AFTER the observed local close can
                    # precede R acknowledgement. _clock inherits local ACTIVE
                    # stays; _sync may later add this retained-open interval.
                    # Its only lawful closure is zero length at this anchor,
                    # produced by close's greatest(paused_at, original_close).
                    # A timestamp alone never makes an open pause complete.
                    for pause_id in (ordinary,pending):
                        found=pause_rows.get(pause_id)
                        if found is None:continue
                        if pause_id==pending:
                            first=pause_rows.get(ordinary)
                            if first is None or first[4] is None: _refuse()
                        if found[4] not in (None,pause_start): _refuse()
                        remember(pause_id,(clock,opened['cause'],pause_start,found[4]),required=True)
                        if closed is not None and found[4] is None:
                            differences.append({'safety_id':identity,'clock_id':clock,
                                'kind':'retained-close-late-clock-pause-pending'})
                    continue
                expected_end=end if closed is not None else local_end
                found=pause_rows.get(ordinary)
                if found is not None and found[4] is None and local_end is not None:
                    # _clock inherited independent OPEN after a local CLOSE.
                    # Keep the real physical OPEN until the close adapter settles
                    # it; a retained ACK alone cannot manufacture that mutation.
                    expected_end=None
                    if closed is not None:
                        differences.append({'safety_id':identity,'clock_id':clock,
                            'kind':'retained-close-clock-pause-pending'})
                remember(ordinary,(clock,opened['cause'],pause_start,expected_end),required=row is not None or closed is not None)
                if pending in pause_rows:
                    # Only the real replay after a LOCAL close creates pending:.
                    first=pause_rows.get(ordinary)
                    if local_end is None or first is None or first[4] is None: _refuse()
                    pending_end=pause_rows[pending][4]
                    if closed is not None:
                        if pending_end not in (None,end): _refuse()
                        if pending_end is None:
                            # A separate protective sync can add pending: after
                            # local CLOSE and before R CLOSE. R acknowledgement
                            # alone never closes this real physical pause.
                            differences.append({'safety_id':identity,'clock_id':clock,
                                'kind':'retained-close-pending-pause'})
                    elif pending_end not in (None,local_end): _refuse()
                    remember(pending,(clock,opened['cause'],pause_start,pending_end),required=True)
        if set(pause_rows)!=set(known): _refuse()
        for identity,expected in restore_pauses.items():
            found=pause_rows.get(identity)
            # Accounting barriers can outlive a deleted clock; the retained
            # membership remains evidence but is not a demand to recreate it.
            if expected[0] not in clock_rows:
                if found is not None: _refuse()
                continue
            if found is None or (str(found[1]),found[2],found[3],found[4])!=expected: _refuse()
        for clock,value in clock_rows.items():
            budget.remaining_ms()
            physical=[(p[3],p[4]) for p in pauses if str(p[1])==clock]
            deadline=tc.effective_deadline(value[3],value[4],physical,shortened_at=value[12])
            if deadline is None:
                if value[7]!='paused': _refuse()
            elif value[7]!='running' or value[8]!=deadline: _refuse()
        return {'safety_revision':c['safety_revision'],'retained_safety_checkpoint':scan['safety_checkpoint'],
            'active_safety':sorted(scan['active_safety'],key=lambda v:v['safety_id']),
            'current_command_clock_count':len(clocks),'current_pause_count':len(pauses),
            'differences':differences,'complete':not differences,'open_exit_ids':sorted(open_exits)}

    def _storage_proof_locked(self,intention,i,cur,control,operation,budget):
        self._storage_operation(operation);self._context_owned_declaration()
        if type(intention) is not CanonicalIntention or not _same(intention.value(),i): _refuse()
        records=self._phases(cur,intention)
        if 'FENCED' not in records: _refuse()
        phase='READY' if 'READY' in records else 'APPLIED' if 'APPLIED' in records else 'FENCED'
        protective=operation in ('debt','safety-open','safety-close')
        if (phase!='READY' or control['mode']=='exit_stayed') and not protective: _refuse()
        if phase=='FENCED':
            if i['old_profile']['generation']==0 or i['old_generation'] is None: _refuse()
            self._current(cur,i,control,records['FENCED'],'FENCED');expected=None
        else:expected=self._storage_applied_tuple(cur,i,control,records['APPLIED'],phase)
        observed=self._key(intention,budget,pending=phase=='FENCED')
        with self._keys._owner._transaction(budget,read_only=True):
            head,pending=self._keys._state(budget)
            if pending is not None and pending[0]!=intention: _refuse()
            if pending is None and (head is None or head['transition_id']!=i['transition_id']): _refuse()
            record=self._keys._lookup(i['transition_id'])
            from packages.spine.triage.command_admission_journal import public_inventory
            if (record[0]!=intention or not _same(public_inventory(record[1]),i['old_inventory'])
                    or not _same(public_inventory(record[2]),i['new_inventory'])): _refuse()
            prior=None if head is None else self._keys._lookup(head['transition_id'])
            key_head=None if head is None else canonical_digest(head)
            pending_id=None if pending is None else pending[0].value()['transition_id']
            if phase=='FENCED':
                if pending is None or record[3] is not None: _refuse()
            elif observed['disposition']=='pending':
                if phase=='READY' or record[3] is not None: _refuse()
            elif not _same(validate_current_applied_observation(observed,intention=intention),expected): _refuse()
        cur.execute('SELECT safety_id,epoch,clock_id,cause,opened_at,closed_at,retained_frontier,accounting_clock_id FROM spine.triage_command_safety_private WHERE tenant_id=%s ORDER BY safety_id',(i['tenant_id'],));local=cur.fetchall()
        cur.execute('SELECT b.clock_id,b.subject_id,b.data_class,b.anchor_at,b.lifetime_seconds,b.policy_ref,b.safety_revision,c.state,c.expires_at,c.subject_ref,c.data_class,c.policy_ref,b.shortened_at FROM spine.triage_command_clock_basis_private b JOIN spine.retention_clocks c USING(tenant_id,clock_id) WHERE b.tenant_id=%s ORDER BY b.clock_id',(i['tenant_id'],));clocks=cur.fetchall()
        cur.execute('SELECT p.pause_id,p.clock_id,p.cause,p.paused_at,p.resumed_at FROM spine.retention_pauses p JOIN spine.triage_command_clock_basis_private b USING(tenant_id,clock_id) WHERE p.tenant_id=%s ORDER BY p.pause_id',(i['tenant_id'],));pauses=cur.fetchall()
        receipt=_restore_ready(control);session=None
        if receipt is not None:
            cur.execute('SELECT * FROM spine.triage_command_restore_sessions_private WHERE tenant_id=%s AND session_id=%s',(i['tenant_id'],receipt['session_id']));session=tc._row(cur)
        store=self._retained._live()
        with store._transaction(budget.remaining_ms()):
            retained,scan=self._retained._state(i['tenant_id'])
            if retained is None: _refuse()
            if phase=='FENCED':
                active=self._storage_fenced_root(i,cur,records,retained,scan,head,prior,control['safety_revision'])
            else:
                active=i
                if not _same(retained['intention'],i) or not _same(retained['prepare'],records['APPLIED']['prepare']): _refuse()
                ready=retained['ready']
                if ready is None:
                    if phase=='READY': _refuse()
                elif (observed['disposition']!='applied-current' or not _same(
                        (ready['key_applied_digest'],ready['key_head_digest'],ready['p_applied_digest']),
                        (canonical_digest(expected),canonical_digest(expected['head']),canonical_digest(records['APPLIED']['row'])))): _refuse()
                if phase=='READY':
                    if ready is None or control['profile_ready_digest']!=ready['record_digest']: _refuse()
                    if not _same(records['READY']['row'],self._ready_row(i,expected,ready['record_digest'],records['READY']['row']['write_transaction'])): _refuse()
            restore=self._context_restore(i,control,session,store,scan)
            restore_pauses=self._storage_restore_pauses(i,cur,store,scan,budget)
            protection=self._storage_protection(i,control,local,clocks,pauses,scan,restore_pauses,budget)
        self._context_profile_source(active)
        from packages.spine.triage.holds_commands import POLICY_REF,POLICY_SHA256
        cur.execute('SELECT policy_ref,record_sha256 FROM spine.holds_command_policy_private WHERE tenant_id=%s',(i['tenant_id'],))
        if cur.fetchall()!=[(POLICY_REF,POLICY_SHA256)]: _refuse()
        self._anchor_locked(active,cur,budget,scan,phase='READY' if phase=='FENCED' else phase)
        if control['mode']=='exit_stayed' and not protection['open_exit_ids']: _refuse()
        if not protection['complete']:
            if not protective: _refuse()
            # The actual debt writer can purge resolved accounting only in this
            # exact state; do not give that path a protective-only proof.
            if operation=='debt' and control['mode']=='ready' and not protection['active_safety']: _refuse()
        profile=active['new_profile'];inventory=active['new_inventory'];plan=active['target_generation_plan']
        purposes=profile['storage_purposes']
        if type(purposes) is not list or not purposes or purposes!=sorted(set(purposes)): _refuse()
        cur.execute('SELECT clock_timestamp()');now=cur.fetchone()[0]
        if now<_parse(plan['activated_at']): _refuse()
        cur.execute('SELECT txid_current()');transaction=cur.fetchone()[0];budget.remaining_ms()
        return {'format':'holds-admission-storage-context/v1','operation':operation,
            'profile_digest':canonical_digest(profile),'storage_purposes':list(purposes),
            'inventory_digest':canonical_digest(inventory),'current_head_digest':key_head,
            'pending_transition_id':pending_id,'retained_profile_head_digest':canonical_digest(retained),
            'intention_digest':intention.digest,'actual_transaction':transaction,
            'protection':protection,'restore':restore,
            'creation_generation_state':'live' if now<_parse(plan['hard_not_after']) else 'expired',
            'supported_projection':'operation-specific-physical-protection/v1'}
