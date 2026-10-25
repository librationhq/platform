"""Closed fictional Holds specialization of the existing command lifecycle.

Private5758 candidate, UNRUN. No default installation, key or real custody.
Physical purge/hold/exit accounting shares the registered TC storage envelope;
Holds adds its separate purpose and nonpausable operator disclosure ceiling.
"""
from __future__ import annotations
import hashlib,hmac,json,re
from datetime import timedelta
from packages.spine.triage import commands as tc
from packages.spine.triage import holds_admission as admission_policy
from packages.spine.triage.holds_refusal import HoldsDomainRefused
from packages.spine.reasons import has_visible_character
from packages.spine.api.session import storable_text

PURPOSE='holds-command-binding/v1'
POLICY_REF='HC-2026-10-21-v1-LOCAL-PROVISIONAL'
OPERATIONS=('contact-attempt','handoff-confirm','audience-discharge','notice-resolve','stale-resolve')
LITERALS={'contact-attempt':'redirect.contact_attempted','handoff-confirm':'redirect.handoff_confirmed',
          'audience-discharge':'protect.obligation_discharged','notice-resolve':'notice.resolved'}
TEST_KEY_ID='TEST_ONLY_HOLDS_BINDING_V1'
POLICY_SHA256='25a6a5e365ff4f91f7578b11edfd25958149fada191588b74c5535be3ffc040d'

def validate_request(route,body):
    if route not in tc.ROUTES or type(body) is not dict:raise tc.InvalidInput()
    if route not in ('prepare','execute'):return tc.validate_request(route,body)
    keys={'card_id','operation','claims'}|({'command_id'} if route=='execute' else set())
    optional={'new_after_recovery_limit'} if route=='prepare' else set()
    if not keys<=body.keys() or body.keys()-(keys|optional):raise tc.InvalidInput()
    if 'new_after_recovery_limit' in body and body['new_after_recovery_limit'] is not True:raise tc.InvalidInput()
    op=body['operation'];claims=body['claims']
    if type(op) is not str or op not in OPERATIONS or type(claims) is not dict:raise tc.InvalidInput()
    child={'audience-discharge':'audience_idx','notice-resolve':'notice_id','stale-resolve':'task_id'}.get(op)
    if claims.keys()!=({'reason'}|({child} if child else set())):raise tc.InvalidInput()
    reason=claims['reason'];cap=2000 if op in ('audience-discharge','notice-resolve') else 512
    if type(reason) is not str or not 1<=len(reason)<=cap or not has_visible_character(reason):raise tc.InvalidInput()
    try:storable_text(reason)
    except ValueError:raise tc.InvalidInput() from None
    if op in ('audience-discharge','notice-resolve'):
        from packages.spine.api.console_api import _a_reason_is_one_plain_line
        try:_a_reason_is_one_plain_line(reason)
        except ValueError:raise tc.InvalidInput() from None
    if op=='contact-attempt':
        # Existing contact HTTP PII belt remains a request guard, never a receipt refusal.
        from packages.spine.pii import non_fictional_pii
        if non_fictional_pii(reason):raise tc.InvalidInput()
    result={**body,'card_id':tc.canonical_uuid(body['card_id']),'claims':dict(claims)}
    if 'command_id' in body:result['command_id']=tc.canonical_uuid(body['command_id'])
    if child=='audience_idx':
        if type(claims[child]) is not int or claims[child]<0 or claims[child]>2147483647:raise tc.InvalidInput()
    elif child:result['claims'][child]=tc.canonical_uuid(claims[child])
    return result

def parse_request(route,raw):
    if type(raw) is not bytes or len(raw)>16384:raise tc.InvalidInput()
    try:value=json.loads(raw.decode('utf-8'),object_pairs_hook=tc._pairs,parse_constant=tc._invalid_constant)
    except (ValueError,UnicodeError,RecursionError):raise tc.InvalidInput() from None
    return validate_request(route,value)

def binding_bytes(tenant,owner,card,command,operation,sources,claims):
    validated=validate_request('prepare',{'card_id':card,'operation':operation,'claims':claims})
    identities=[tc.canonical_uuid(x) for x in (tenant,owner,card,command)]
    sources=sorted(tc.canonical_uuid(x) for x in sources)
    if len(sources)>256 or len(set(sources))!=len(sources):raise tc.InvalidInput()
    return json.dumps(['holds-command-binding-v1',*identities,operation,sources,validated['claims']],sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf-8')

# Remove only triage's mandatory source existence; preserve all current/captured
# ancestor/shield/DEK and existing independently validated physical clock rules.
DISCLOSURE=tc._DISCLOSURE.replace("c.family='triage'", "c.family='holds'")
DISCLOSURE=DISCLOSURE.replace('AND EXISTS(SELECT 1 FROM spine.reports r WHERE r.tenant_id=c.tenant_id AND r.card_id=c.card_id)\n','')
DISCLOSURE=DISCLOSURE.replace('AND EXISTS(SELECT 1 FROM spine.triage_command_sources_private p WHERE p.tenant_id=c.tenant_id AND p.command_id=c.command_id)\n','')
DISCLOSURE+='''
AND c.captured_source_count=(SELECT count(*) FROM spine.triage_command_sources_private p WHERE p.tenant_id=c.tenant_id AND p.command_id=c.command_id)
AND statement_timestamp()>=c.prepare_at AND statement_timestamp()<c.prepare_at+interval '604800 seconds'
AND NOT EXISTS(SELECT 1 FROM spine.triage_command_events_private a WHERE a.tenant_id=c.tenant_id AND a.command_id=c.command_id AND a.event_kind='acknowledged' AND statement_timestamp()>=a.observed_at+interval '86400 seconds')
'''
CAPTURE=tc._CAPTURE.replace('AND EXISTS(SELECT 1 FROM spine.reports r WHERE r.tenant_id=k.tenant_id AND r.card_id=k.card_id)\n','')

class HoldsCommandService(tc.CommandService):
    minimum_sources=0
    domain_refusals=(HoldsDomainRefused,)
    validate_request=staticmethod(validate_request)
    binding_bytes=staticmethod(binding_bytes)
    digest_binding=staticmethod(lambda lease,payload:hmac.new(lease.bytes,b"libration/holds-command-binding/v1\0"+payload,hashlib.sha256).digest())
    def __init__(self,keyring=None,*,retained=None):
        super().__init__(keyring,retained=retained)
        self.family='holds';self.purpose=PURPOSE;self.disclosure=DISCLOSURE;self.capture=CAPTURE

    def handle(self,conn,*,tenant_id,operator_id,route,body,scope_context=None):
        # No caller-supplied verified projection or proof-shaped object is trusted.
        # The exact closed union is checked again inside the owner transaction.
        if scope_context is None:raise tc.ServiceUnavailable()
        return super().handle(conn,tenant_id=tenant_id,operator_id=operator_id,route=route,body=body,scope_context=scope_context)

    def verify_context(self,cur,tenant,owner,scope_context):
        try:
            return admission_policy.verify_holds_context(cur,tenant_id=tenant,
                operator_id=owner,context=scope_context)
        except admission_policy.AdmissionUnavailable:
            raise tc.ServiceUnavailable() from None

    def admit_preparation(self,cur,tenant,owner,body,admission):
        # This cut still creates ONLY exact incumbent schema1 fictional commands.
        # Operator preparation MUST use the not-yet-joined reservation protocol;
        # never synthesize class3 metadata or silently issue schema1 under it.
        try:
            admission_policy._verified(admission)
            if (admission.tenant_id!=tenant or admission.operator_id!=owner
                    or admission.admission_ceiling!=admission_policy.FICTIONAL_CLASS):
                raise admission_policy.AdmissionUnavailable()
        except admission_policy.AdmissionUnavailable:
            raise tc.ServiceUnavailable() from None

    def perform_admitted(self,cur,command,body,kwargs,receipt,admission):
        # Immutable schema1 implies fictional class. Schema3 is deliberately
        # unavailable until atomic live-R consumption/binding/K/P/R is joined.
        # This seam is AFTER final-replay dispatch, card lock and expiry check.
        if (command['version']!=1 or command.get('admission_class',
                admission_policy.FICTIONAL_CLASS)!=admission_policy.FICTIONAL_CLASS
                or command.get('reservation_protocol') is not None
                or command.get('issuance_generation') is not None
                or command.get('reservation_state') is not None):
            raise tc.ServiceUnavailable()
        try:
            if (admission.tenant_id!=str(command['tenant_id'])
                    or admission.operator_id!=str(command['owner_operator_id'])):
                raise admission_policy.AdmissionUnavailable()
            selected=admission_policy.select_first_performer_context(admission,
                stored_class=admission_policy.FICTIONAL_CLASS,operation=command['operation'])
        except (admission_policy.AdmissionUnavailable,AttributeError):
            raise tc.ServiceUnavailable() from None
        return self.perform(cur,command,body,
            dict(kwargs,scope_context=selected.scope_context),receipt)

    def admit_family(self,cur,tenant,control,budget):
        cur.execute('SELECT policy_ref,record_sha256 FROM spine.holds_command_policy_private WHERE tenant_id=%s FOR SHARE',(tenant,))
        row=cur.fetchone()
        if row is None or tuple(row)!=(POLICY_REF,POLICY_SHA256):raise tc.ServiceUnavailable()

    def replace_expired_slot_for_new(self,cur,tenant,owner,command,body):
        if body.get('new_after_recovery_limit') is not True:return command
        # The shared executor already owns the exact old clocks, slot and map.
        # No old receipt or expiry cause is returned to the new-intent caller.
        observed=tc._now(cur)
        # V3: explicit NEW success must never return a matched old identity.
        # Inside the cap, preserve the old group and give only the flat miss.
        if observed<command['prepare_at']+timedelta(seconds=604800):raise tc.CommandUnavailable()
        cur.execute(self.capture,(tenant,body['card_id'],owner));capture=cur.fetchone()
        if capture is None or len(capture[0])>256:raise tc.CommandUnavailable()
        cur.execute("DELETE FROM spine.triage_command_slots_private WHERE tenant_id=%s AND owner_operator_id=%s AND card_id=%s AND family='holds' AND command_id=%s",(tenant,owner,body['card_id'],command['command_id']))
        if cur.rowcount!=1:raise tc.ServiceUnavailable()
        # Detaching an expired-cap projection is not ACK or history deletion.
        # It never modifies the old map/events/effect or its physical clocks.
        cur.execute("INSERT INTO spine.triage_command_slots_private(tenant_id,owner_operator_id,card_id,family) VALUES(%s,%s,%s,'holds')",(tenant,owner,body['card_id']))
        return None

    def _prepare(self,cur,tenant,owner,body,control,leases):
        op=body['operation'];claims=body['claims'];card=body['card_id']
        valid=True
        if op in ('notice-resolve','stale-resolve'):
            table,key=('notices','notice_id') if op=='notice-resolve' else ('escalation_tasks','task_id')
            cur.execute('SELECT card_id FROM spine.'+table+' WHERE tenant_id=%s AND '+key+'=%s',(tenant,claims[key]))
            row=cur.fetchone();valid=row is not None and row[0] is not None and str(row[0])==card
        elif op=='audience-discharge':
            cur.execute('SELECT 1 FROM spine.audiences WHERE tenant_id=%s AND card_id=%s AND audience_idx=%s',(tenant,card,claims['audience_idx']))
            valid=cur.fetchone() is not None
        if not valid:
            cur.execute("DELETE FROM spine.triage_command_slots_private WHERE tenant_id=%s AND owner_operator_id=%s AND card_id=%s AND family='holds' AND command_id IS NULL",(tenant,owner,card))
            raise tc.CommandUnavailable()
        return super()._prepare(cur,tenant,owner,body,control,leases)

    def _discover(self,cur,tenant,owner,body,control):
        # Slot membership already means unacknowledged; explicit event predicate
        # also protects against stale/inconsistent slot reconstruction.
        # No per-request mutable service state: use final filtering in SQL helper.
        after=body.get('after_command_id')
        predicate=self.disclosure+" AND NOT EXISTS(SELECT 1 FROM spine.triage_command_events_private a WHERE a.tenant_id=c.tenant_id AND a.command_id=c.command_id AND a.event_kind='acknowledged')"
        if after:
            cur.execute('SELECT c.command_id FROM spine.triage_commands_private c JOIN spine.triage_command_slots_private s USING(tenant_id,command_id) WHERE '+predicate+' AND c.command_id=%s',(tenant,owner,after))
            if cur.fetchone() is None:raise tc.CommandUnavailable()
        cur.execute('SELECT c.* FROM spine.triage_commands_private c JOIN spine.triage_command_slots_private s USING(tenant_id,command_id) WHERE '+predicate+' AND (%s::uuid IS NULL OR c.command_id>%s::uuid) ORDER BY c.command_id LIMIT 21',(tenant,owner,after,after))
        rows=[dict(zip([d.name for d in cur.description],r)) for r in cur.fetchall()]
        more=len(rows)>20;rows=rows[:20]
        result=[tc._result(r,self._outcome(cur,tenant,r,control)) for r in rows]
        return {'commands':result,'next_command_id':result[-1]['command_id'] if more else None}

    def perform(self,cur,command,body,kwargs,receipt):
        from packages.spine.triage.release import record_contact_attempt,confirm_handoff
        from packages.spine.protect import discharge_audience
        from packages.spine.notify.lifecycle import resolve_notice
        from packages.spine.escalation import resolve_stale_task
        tenant=str(command['tenant_id']);card=str(command['card_id']);op=command['operation'];claims=body['claims']
        shared=dict(tenant_id=tenant,actor_ref=kwargs['actor_ref'],reason=claims['reason'])
        # Parent card is already locked by the shared executor. Revalidate child
        # membership under its row lock; no caller card can redirect a child.
        if op in ('notice-resolve','stale-resolve'):
            table,key=('notices','notice_id') if op=='notice-resolve' else ('escalation_tasks','task_id')
            cur.execute('SELECT card_id FROM spine.'+table+' WHERE tenant_id=%s AND '+key+'=%s FOR UPDATE',(tenant,claims[key]))
            row=cur.fetchone()
            if row is None or row[0] is None or str(row[0])!=card:raise tc.CommandUnavailable()
        if op=='stale-resolve':
            tasks=[];resolve_stale_task(cur.connection,**shared,task_id=claims['task_id'],scope_context=kwargs.get('scope_context'),task_receipt=tasks)
            if len(tasks)!=1 or tasks[0]['card_id']!=card:raise tc.ServiceUnavailable()
            effect=tasks[0]
            cur.execute('INSERT INTO spine.holds_command_task_effects_private(tenant_id,command_id,card_id,task_id,resolved_at) VALUES(%s,%s,%s,%s,%s)',(tenant,command['command_id'],card,effect['task_id'],effect['resolved_at']))
            receipt.append({'task_id':effect['task_id'],'resolved_at':effect['resolved_at']})
        else:
            shared.update(staged_receipt=receipt,operator_command_id=str(command['command_id']))
            if op=='contact-attempt':record_contact_attempt(cur.connection,**shared,card_id=card,scope_context=kwargs.get('scope_context'))
            elif op=='handoff-confirm':confirm_handoff(cur.connection,**shared,card_id=card,scope_context=kwargs.get('scope_context'))
            elif op=='audience-discharge':discharge_audience(cur.connection,**shared,card_id=card,audience_idx=claims['audience_idx'])
            elif op=='notice-resolve':resolve_notice(cur.connection,**shared,notice_id=claims['notice_id'])
            else:raise tc.ServiceUnavailable()
            if len(receipt)!=1 or receipt[0]['literal']!=LITERALS[op]:raise tc.ServiceUnavailable()

    def committed_evidence(self,cur,tenant,command):
        if command['operation']=='stale-resolve':
            cur.execute('SELECT 1 FROM spine.holds_command_task_effects_private e JOIN spine.escalation_tasks t USING(tenant_id,task_id) WHERE e.tenant_id=%s AND e.command_id=%s AND e.card_id=%s AND t.card_id=e.card_id AND t.resolved_at=e.resolved_at AND t.resolved_by IS NOT NULL AND t.resolution_note IS NOT NULL',(tenant,command['command_id'],command['card_id']))
        else:
            cur.execute("SELECT 1 FROM spine.triage_command_events_private e JOIN spine.event_staging s USING(tenant_id,staging_id) WHERE e.tenant_id=%s AND e.command_id=%s AND e.event_kind='committed' AND s.card_id=%s AND s.literal=%s AND s.payload->>'operator_command_id'=%s",(tenant,command['command_id'],command['card_id'],LITERALS[command['operation']],str(command['command_id'])))
        return cur.fetchone() is not None

    def _final(self,cur,tenant,command,outcome,witness):
        if outcome=='committed' and command['operation']=='stale-resolve':
            if not self.committed_evidence(cur,tenant,command):raise tc.ServiceUnavailable()
            cur.execute("INSERT INTO spine.triage_command_events_private(tenant_id,command_id,event_kind,observed_at,effect_kind) VALUES(%s,%s,'committed',clock_timestamp(),'task')",(tenant,command['command_id']))
        elif outcome=='committed':
            staging=witness['staging_id']
            cur.execute("SELECT 1 FROM spine.event_staging WHERE tenant_id=%s AND staging_id=%s AND card_id=%s AND literal=%s AND payload->>'operator_command_id'=%s",(tenant,staging,command['card_id'],LITERALS[command['operation']],str(command['command_id'])))
            if cur.fetchone() is None:raise tc.ServiceUnavailable()
            cur.execute("INSERT INTO spine.triage_command_events_private(tenant_id,command_id,event_kind,observed_at,staging_id,effect_kind) VALUES(%s,%s,'committed',clock_timestamp(),%s,'staging')",(tenant,command['command_id'],staging))
        else:
            cur.execute('INSERT INTO spine.triage_command_events_private(tenant_id,command_id,event_kind,observed_at) VALUES(%s,%s,%s,clock_timestamp())',(tenant,command['command_id'],outcome))
        cur.execute('UPDATE spine.triage_command_slots_private SET status=%s WHERE tenant_id=%s AND command_id=%s AND family=\'holds\'',(outcome,tenant,command['command_id']))

class OwnedHoldsService(HoldsCommandService):
    def __init__(self,runtime):
        if runtime.installation.declaration.holds_initial_key_id is None:raise tc.ServiceUnavailable()
        self.runtime=runtime
        super().__init__(runtime.installation,retained=runtime.installation.retained)
    def handle(self,conn,**kwargs):
        with self.runtime.operation():return super().handle(conn,**kwargs)


# Prospective6285 owned component only. No HTTP/runtime constructor selects it.
# The legacy HoldsCommandService and OwnedHoldsService above remain exact.
from dataclasses import dataclass
import uuid
from contextlib import ExitStack
from packages.spine.triage import holds_reservations as reservation_policy


@dataclass(frozen=True,repr=False)
class _OwnedHoldsAdmission:
    verified: admission_policy.VerifiedHoldsContext
    transaction: object


class OwnedReservationHoldsService(HoldsCommandService):
    """Actual R/C SQL under the real owner; readiness remains deliberately closed.

    Direct internal interface only: caller still supplies actual authenticated
    tenant/operator and selected raw context. No provider callback/ready flag,
    detached keyring, legacy transaction entry or schema1 preparation fallback.
    """
    def __init__(self,installation):
        from packages.spine.triage.command_admission_installation import OwnedAdmissionInstallation
        if type(installation) is not OwnedAdmissionInstallation:raise tc.ServiceUnavailable()
        self.installation=installation
        super().__init__(installation,retained=installation._joint.retained._live())
        self.capture=self.capture.replace(' AND t.synthetic\n','\n')

    def handle(self,conn,*,tenant_id,operator_id,route,body,scope_context=None):
        from packages.spine.triage.command_admission_installation import _HOLDS_REQUEST_OPERATIONS
        if type(route) is not str or route not in _HOLDS_REQUEST_OPERATIONS:raise tc.InvalidInput()
        body=(reservation_policy.validate_reserved_request(route,body)
              if route in reservation_policy.RESERVED_ROUTES else validate_request(route,body))
        tenant=tc.canonical_uuid(tenant_id);owner=tc.canonical_uuid(operator_id)
        budget=tc.Budget.start()
        while True:
            try:
                with self.installation.holds_transaction(conn,tenant_id=tenant,operation=route,budget=budget) as context:
                    try:
                        cur=context._cur;control=context._control
                        verified=admission_policy.verify_holds_context(cur,tenant_id=tenant,operator_id=owner,context=scope_context)
                        admission=_OwnedHoldsAdmission(verified,context)
                        cur.execute('SELECT handle FROM spine.operators WHERE tenant_id=%s AND operator_id=%s AND active FOR SHARE',(tenant,owner))
                        row=cur.fetchone()
                        if row is None:raise tc.CommandUnavailable()
                        handle=row[0]
                        if route=='reserve':answer=self._reserve(cur,tenant,owner,body,admission)
                        elif route=='prepare-reserved':answer=self._prepare_reserved(cur,tenant,owner,body,admission)
                        elif route=='close-reserved':answer=self._close_reserved(cur,tenant,owner,handle,body,admission)
                        else:
                            with ExitStack() as unused_legacy_leases:
                                if route=='discover':answer=self._discover(cur,tenant,owner,body,control)
                                else:
                                    answer,error=self._point(cur,tenant,owner,handle,control,route,body,unused_legacy_leases,budget,admission)
                                    if error is not None:raise error
                            targets=[v['command_id'] for v in answer['commands']] if route=='discover' else [answer['command_id']]
                            tc._audit(cur,tenant,owner,tc.PURPOSES[route],targets,retained=self.retained,family='holds')
                            for value in (answer['commands'] if route=='discover' else [answer]):
                                self._require_disclosed(cur,tenant,owner,value['command_id'])
                        if route in reservation_policy.RESERVED_ROUTES:
                            reservation_policy.response_kind(answer)
                        budget.remaining_ms()
                    except (admission_policy.AdmissionUnavailable,reservation_policy.ReservationUnavailable):
                        # Known denial flattened BEFORE owner unwinding: its whitelist keeps it flat only after clean release/close; rollback is not certified.
                        # ponytail: class-based, so same-class integrity raises (e.g. the _owned re-verify, R/binding constructions, response_kind) also read flat after clean release/close; split by site if those must stay unknown.
                        raise tc.CommandUnavailable() from None
                # Token/receipt is exposed ONLY after outer COMMIT and owner exit.
                return answer
            except tc._AssociationChanged:
                budget.remaining_ms()  # existing pre-performer rollback/restart only
            except (admission_policy.AdmissionUnavailable,reservation_policy.ReservationUnavailable):
                raise tc.CommandUnavailable() from None

    def _owned(self,cur,tenant,owner,admission):
        from packages.spine.triage.command_admission_installation import _AdmittedTransaction
        if (type(admission) is not _OwnedHoldsAdmission
                or type(admission.transaction) is not _AdmittedTransaction
                or admission.transaction._owner is not self.installation
                or admission.transaction._cur is not cur):raise tc.ServiceUnavailable()
        admission.transaction._check_holds(tenant=tenant,budget=cur.budget,conn=cur.connection.raw)
        admission_policy._verified(admission.verified)
        if (admission.verified.tenant_id,admission.verified.operator_id)!=(tenant,owner):raise tc.ServiceUnavailable()
        return admission.transaction

    def _require_disclosed(self,cur,tenant,owner,command):
        cur.execute('SELECT c.command_id FROM spine.triage_commands_private c WHERE '+self.disclosure+' AND c.command_id=%s',(tenant,owner,command))
        if cur.fetchone() is None:raise tc.CommandUnavailable()

    def _capture_owned(self,cur,tenant,owner,card):
        # Retain exact current source/shield/DEK/active-owner predicates. Only
        # the old synthetic predicate is replaced by the REAL owned entry above.
        capture=self.capture
        cur.execute(capture,(tenant,card,owner));row=cur.fetchone()
        if row is None or not 0<=len(row[0])<=tc.SETTINGS['TC-SOURCES'][1]:raise tc.CommandUnavailable()
        return [str(v) for v in row[0]]

    def _reserve(self,cur,tenant,owner,body,admission):
        context=self._owned(cur,tenant,owner,admission)
        stored_class=admission_policy.reservation_class(admission.verified)
        if stored_class not in self.installation.profile['classes']:raise tc.CommandUnavailable()
        self._capture_owned(cur,tenant,owner,body['card_id'])  # entitlement, no C/source capture stored
        generation,lease=context.holds_token()
        command=str(uuid.uuid4());now=tc._now(cur)
        identity=reservation_policy.ReservationIdentity(tenant,owner,body['card_id'],command,body['operation'],generation.generation_id)
        token=reservation_policy.issue_token(generation=generation,identity=identity,key=lease.bytes,now=now)
        clock=tc._clock(cur,tenant,command,'holds_reservation_control_private',now,604800,retained=self.retained)
        expires=now+min(timedelta(seconds=604800),generation.hard_not_after-now)
        cur.execute('INSERT INTO spine.holds_reservations_private(tenant_id,command_id,owner_operator_id,card_id,operation,admission_class,issuance_generation,issuing_profile_policy_digest,issued_at,expires_at,token_key_id,control_clock_id) VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)',
            (tenant,command,owner,body['card_id'],body['operation'],stored_class,generation.generation_id,generation.profile_policy_digest,now,expires,lease.key_id,clock))
        tc._audit(cur,tenant,owner,'new_intent',[],retained=self.retained,family='holds')
        return {'command_id':command,'card_id':body['card_id'],'operation':body['operation'],'reservation_token':token}

    def _authenticate(self,cur,tenant,owner,body,admission):
        context=self._owned(cur,tenant,owner,admission)
        try:
            generation,lease=context.holds_token(body['reservation_token'])
            identity=reservation_policy.authenticate_token(token=body['reservation_token'],generation=generation,
                tenant_id=tenant,owner_operator_id=owner,card_id=body['card_id'],command_id=body['command_id'],
                key=lease.bytes,now=tc._now(cur),expected_operation=body.get('operation'))
        except (tc.ServiceUnavailable,reservation_policy.ReservationUnavailable):
            raise tc.CommandUnavailable() from None
        return identity,generation

    def _reservation_row(self,cur,tenant,owner,body,identity):
        cur.execute('SELECT * FROM spine.holds_reservations_private WHERE tenant_id=%s AND command_id=%s FOR UPDATE',(tenant,body['command_id']))
        row=tc._row(cur)
        if row is None:return None
        if (str(row['owner_operator_id']),str(row['card_id']),row['operation'],str(row['issuance_generation']))!=(owner,body['card_id'],identity.operation,identity.issuance_generation):raise tc.CommandUnavailable()
        return row

    def _prepare_reserved(self,cur,tenant,owner,body,admission):
        context=self._owned(cur,tenant,owner,admission)
        identity,generation=self._authenticate(cur,tenant,owner,body,admission)
        row=self._reservation_row(cur,tenant,owner,body,identity)
        if row is None:raise tc.CommandUnavailable()  # absent never regenerated
        # This token-bearing prepare replay stays a finite control request.
        # Ordinary known-C recover/execute below requires NO reservation token.
        if row['creation_state']=='consumed':
            if body.get('new_after_recovery_limit') is True:raise tc.CommandUnavailable()
            command=self._lock_group(cur,tenant,owner,body,False)
            if command is None:raise tc.CommandUnavailable()
            self._require_disclosed(cur,tenant,owner,body['command_id'])
            self.match_admitted(cur,tenant,owner,command,body,context._control,None,admission)
            answer=tc._result(command,self._outcome(cur,tenant,command,context._control))
            tc._audit(cur,tenant,owner,'result_recovery',[body['command_id']],retained=self.retained,family='holds')
            self._require_disclosed(cur,tenant,owner,body['command_id']);return answer
        current=context._proof['generation']
        if generation.generation_id!=current['generation_id']:raise tc.CommandUnavailable()
        if row['admission_class'] not in self.installation.profile['classes']:raise tc.CommandUnavailable()
        projection=reservation_policy.ReservationRow(identity,row['admission_class'],row['issuing_profile_policy_digest'],
            row['issued_at'],row['expires_at'],row['token_key_id'],str(row['control_clock_id']),row['creation_state'])
        reservation_policy.require_creation_candidate(authenticated=identity,row=projection,current_generation=generation,
            now=tc._now(cur),expected_admission_class=row['admission_class'])
        # A fresh credential cannot widen immutable R's class. A fictional R
        # still needs genuine fictional context; an operator R stays operator.
        if row['admission_class']==admission_policy.FICTIONAL_CLASS and admission.verified.admission_ceiling!=admission_policy.FICTIONAL_CLASS:raise tc.CommandUnavailable()
        slot=self._lock_group(cur,tenant,owner,{'card_id':body['card_id']},True)
        if slot is not None:
            slot=self.replace_expired_slot_for_new(cur,tenant,owner,slot,body)
            if slot is not None:raise tc.CommandUnavailable()
        cur.execute('SELECT card_id FROM spine.cards WHERE tenant_id=%s AND card_id=%s FOR UPDATE',(tenant,body['card_id']))
        if cur.fetchone() is None:raise tc.CommandUnavailable()
        sources=self._capture_owned(cur,tenant,owner,body['card_id'])
        self._require_child(cur,tenant,body)
        lease=context.holds_binding_current();now=tc._now(cur)
        reservation_policy.require_creation_candidate(authenticated=identity,row=projection,current_generation=generation,
            now=now,expected_admission_class=row['admission_class'])
        command=body['command_id'];protocol=admission_policy.RESERVATION_PROTOCOL
        payload=admission_policy.binding_bytes_for_schema(schema=3,admission_class=row['admission_class'],tenant=tenant,
            owner=owner,card=body['card_id'],command=command,operation=body['operation'],sources=sources,claims=body['claims'],
            protocol_identity=admission_policy.ReservationBinding(command,generation.generation_id))
        digest=admission_policy.digest_binding_for_schema(lease,schema=3,payload=payload)
        recovery=tc._clock(cur,tenant,command,'triage_command_recovery_private',now,tc.SETTINGS['TC-RECOVER'][1],retained=self.retained)
        binding_clock=tc._clock(cur,tenant,command,'triage_command_binding_private',now,tc.SETTINGS['TC-BIND'][1],retained=self.retained)
        cur.execute("UPDATE spine.holds_reservations_private SET creation_state='consumed',actual_command_id=command_id WHERE tenant_id=%s AND command_id=%s AND creation_state='active' AND expires_at>%s",(tenant,command,now))
        if cur.rowcount!=1:raise tc.CommandUnavailable()
        cur.execute("INSERT INTO spine.triage_commands_private(tenant_id,command_id,owner_operator_id,card_id,operation,version,prepare_at,execute_until,recover_clock_id,restore_epoch,family,captured_source_count,admission_class,reservation_protocol,issuance_generation,reservation_state) VALUES(%s,%s,%s,%s,%s,3,%s,%s,%s,%s,'holds',%s,%s,%s,%s,'consumed')",
            (tenant,command,owner,body['card_id'],body['operation'],now,now+timedelta(seconds=tc.SETTINGS['TC-EXEC'][1]),recovery,context._control['restore_epoch'],len(sources),row['admission_class'],protocol,generation.generation_id))
        for source in sources:cur.execute('INSERT INTO spine.triage_command_sources_private VALUES(%s,%s,%s)',(tenant,command,source))
        cur.execute('INSERT INTO spine.triage_command_binding_private(tenant_id,command_id,binding_schema,purpose,key_id,digest,binding_clock_id,admission_class,reservation_protocol,issuance_generation) VALUES(%s,%s,3,%s,%s,%s,%s,%s,%s,%s)',
            (tenant,command,PURPOSE,lease.key_id,digest,binding_clock,row['admission_class'],protocol,generation.generation_id))
        cur.execute("INSERT INTO spine.triage_command_events_private(tenant_id,command_id,event_kind,observed_at) VALUES(%s,%s,'prepared',%s)",(tenant,command,now))
        cur.execute("UPDATE spine.triage_command_slots_private SET command_id=%s,status='prepared' WHERE tenant_id=%s AND owner_operator_id=%s AND card_id=%s AND family='holds' AND command_id IS NULL",(command,tenant,owner,body['card_id']))
        if cur.rowcount!=1:raise tc.ServiceUnavailable()
        self._require_disclosed(cur,tenant,owner,command)
        tc._audit(cur,tenant,owner,'new_intent',[command],retained=self.retained,family='holds')
        self._require_disclosed(cur,tenant,owner,command)
        return tc._result({'command_id':command,'card_id':body['card_id'],'operation':body['operation']},'prepared')

    def _require_child(self,cur,tenant,body):
        operation=body['operation'];claims=body['claims'];card=body['card_id']
        if operation in ('notice-resolve','stale-resolve'):
            table,key=('notices','notice_id') if operation=='notice-resolve' else ('escalation_tasks','task_id')
            cur.execute('SELECT card_id FROM spine.'+table+' WHERE tenant_id=%s AND '+key+'=%s FOR UPDATE',(tenant,claims[key]))
            row=cur.fetchone()
            if row is None or row[0] is None or str(row[0])!=card:raise tc.CommandUnavailable()
        elif operation=='audience-discharge':
            cur.execute('SELECT audience_idx FROM spine.audiences WHERE tenant_id=%s AND card_id=%s AND audience_idx=%s FOR UPDATE',(tenant,card,claims['audience_idx']))
            if cur.fetchone() is None:raise tc.CommandUnavailable()

    def _close_reserved(self,cur,tenant,owner,handle,body,admission):
        context=self._owned(cur,tenant,owner,admission)
        identity,_=self._authenticate(cur,tenant,owner,body,admission)
        row=self._reservation_row(cur,tenant,owner,body,identity)
        # Actual cancellation and BOTH final authorization checks are inside a
        # savepoint. Lost disclosure rolls the mutation/audit back BEFORE the
        # indistinguishable control-only branch; no hidden actual receipt escapes.
        try:
            with cur.connection.transaction():
                with ExitStack() as unused_legacy_leases:
                    answer,error=self._point(cur,tenant,owner,handle,context._control,'cancel',
                        {'card_id':body['card_id'],'command_id':body['command_id']},unused_legacy_leases,cur.budget,admission)
                    if error is not None:raise error
                if answer['operation']!=identity.operation:raise tc.CommandUnavailable()
                self._require_disclosed(cur,tenant,owner,body['command_id'])
                tc._audit(cur,tenant,owner,'cancel_intent',[body['command_id']],retained=self.retained,family='holds')
                self._require_disclosed(cur,tenant,owner,body['command_id'])
            return answer
        except tc.CommandUnavailable:
            pass
        if row is not None and row['creation_state']=='active':
            cur.execute("UPDATE spine.holds_reservations_private SET creation_state='retired' WHERE tenant_id=%s AND command_id=%s AND creation_state='active'",(tenant,body['command_id']))
            if cur.rowcount!=1:raise tc.ServiceUnavailable()
        tc._audit(cur,tenant,owner,'cancel_intent',[],retained=self.retained,family='holds')
        return {'command_id':body['command_id'],'card_id':body['card_id'],'operation':identity.operation,'creation_fenced':True}

    def match_admitted(self,cur,tenant,owner,command,body,control,leases,admission):
        context=self._owned(cur,tenant,owner,admission)
        if command['operation']!=body['operation']:raise tc.BindingMismatch()
        if tc._now(cur)>=command['prepare_at']+timedelta(seconds=tc.SETTINGS['TC-BIND'][1]):raise tc.CommandUnavailable()
        cur.execute('SELECT * FROM spine.triage_command_binding_private WHERE tenant_id=%s AND command_id=%s',(tenant,command['command_id']))
        binding=tc._row(cur)
        if not binding or binding['purpose']!=PURPOSE:raise tc.CommandUnavailable()
        schema=command['version'];stored_class=command.get('admission_class',admission_policy.FICTIONAL_CLASS)
        if (binding['binding_schema'],binding.get('admission_class',admission_policy.FICTIONAL_CLASS))!=(schema,stored_class):raise tc.CommandUnavailable()
        protocol=None
        if schema==3:
            if (command.get('reservation_state')!='consumed' or command.get('reservation_protocol')!=admission_policy.RESERVATION_PROTOCOL
                    or binding.get('reservation_protocol')!=command['reservation_protocol']
                    or binding.get('issuance_generation')!=command['issuance_generation']):raise tc.CommandUnavailable()
            protocol=admission_policy.ReservationBinding(str(command['command_id']),str(command['issuance_generation']))
        elif schema!=1:raise tc.CommandUnavailable()
        lease=context.holds_binding_lookup(str(command['command_id']))
        cur.execute('SELECT report_id FROM spine.triage_command_sources_private WHERE tenant_id=%s AND command_id=%s ORDER BY report_id',(tenant,command['command_id']))
        sources=[str(row[0]) for row in cur.fetchall()]
        payload=admission_policy.binding_bytes_for_schema(schema=schema,admission_class=stored_class,tenant=tenant,owner=owner,
            card=str(command['card_id']),command=str(command['command_id']),operation=body['operation'],sources=sources,claims=body['claims'],protocol_identity=protocol)
        if not hmac.compare_digest(bytes(binding['digest']),admission_policy.digest_binding_for_schema(lease,schema=schema,payload=payload)):raise tc.BindingMismatch()

    def perform_admitted(self,cur,command,body,kwargs,receipt,admission):
        tenant=str(command['tenant_id']);owner=str(command['owner_operator_id'])
        self._owned(cur,tenant,owner,admission)
        if command.get('admission_class',admission_policy.FICTIONAL_CLASS) not in self.installation.profile['classes']:
            raise tc.CommandUnavailable()
        if command['version']==1:
            # Known schema1 denial (operator ceiling on a stored-fictional C) stays a raw policy raise for handle's
            # translation; rows the legacy guard refuses still reach it first, and AttributeError stays unknown.
            # ponytail: mirrors the legacy schema1 guard; share one predicate if the legacy class may be edited.
            if (command.get('admission_class',admission_policy.FICTIONAL_CLASS)==admission_policy.FICTIONAL_CLASS
                    and command.get('reservation_protocol') is None and command.get('issuance_generation') is None
                    and command.get('reservation_state') is None):
                admission_policy.select_first_performer_context(admission.verified,
                    stored_class=admission_policy.FICTIONAL_CLASS,operation=command['operation'])
            return super().perform_admitted(cur,command,body,kwargs,receipt,admission.verified)
        if (command['version']!=3 or command.get('reservation_protocol')!=admission_policy.RESERVATION_PROTOCOL
                or command.get('reservation_state')!='consumed' or command.get('issuance_generation') is None):raise tc.ServiceUnavailable()
        channels=();kind=None
        if command['operation']=='contact-attempt':
            cur.execute('SELECT report_id FROM spine.triage_command_sources_private WHERE tenant_id=%s AND command_id=%s ORDER BY report_id',(tenant,command['command_id']))
            captured={str(row[0]) for row in cur.fetchall()}
            cur.execute('SELECT report_id,card_id,source_channel FROM spine.reports WHERE tenant_id=%s AND (card_id=%s OR report_id=ANY(%s::uuid[])) ORDER BY report_id FOR SHARE',
                (tenant,command['card_id'],sorted(captured)))
            rows=cur.fetchall()
            if not captured<={str(row[0]) for row in rows}:raise tc.CommandUnavailable()
            channels=tuple(row[2] for row in rows)
        if command['operation']=='stale-resolve':
            cur.execute('SELECT card_id,kind FROM spine.escalation_tasks WHERE tenant_id=%s AND task_id=%s FOR UPDATE',(tenant,body['claims']['task_id']))
            task=cur.fetchone()
            if task is None or task[0] is None or str(task[0])!=str(command['card_id']):raise tc.CommandUnavailable()
            kind=task[1]
        selected=admission_policy.select_first_performer_context(admission.verified,stored_class=command['admission_class'],
            operation=command['operation'],source_channels=channels,task_kind=kind)
        self._require_disclosed(cur,tenant,owner,command['command_id'])
        return self.perform(cur,command,body,dict(kwargs,scope_context=selected.scope_context),receipt)
