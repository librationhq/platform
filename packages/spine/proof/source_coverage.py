"""6097 successor private local source observation coverage, not a new proof format.

No public route, independent current-head witness, retention or erase operation.
The reader independently enumerates the actual FOUR root tables, including
closed/legacy/cardless roots. It never trusts an exporter-supplied root manifest.
All queries are inside ONE owned read-only repeatable-read transaction. Source
birth and page birth are separate. A sealed observation is not authentication of
a human act or evidence that an unresolved duty was physically fulfilled.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
from datetime import datetime

from packages.spine.tenancy import assert_session_tenant

KINDS = ('escalation_task', 'fold_quarantine', 'restore_reach_high_need', 'emergency_handoff')
LITERAL = 'page_source.captured'


class SourceCoverageUnavailable(ValueError):
    pass


@dataclass(frozen=True)
class FactState:
    state: str
    seal: tuple | None = None
    reason: str | None = None


def _fact(stage, events, poisoned):
    """Require exact tenant/card/literal/actor/payload and actual row hash.

    event_id is intentionally unused. This maps an existing canonical event; it
    does not replace the original genesis/anchor verifier or assert currentness.
    """
    if stage is None:
        return FactState('incomplete', reason='missing_staging')
    sid, tenant, card, literal, payload, folded = stage
    actor = payload.get('_actor')
    if type(actor) is not dict or set(actor) != {'type', 'ref'}:
        return FactState('incomplete', reason='invalid_original_actor')
    body = {k: v for k, v in payload.items() if k != '_actor'}
    matches = [e for e in events if (
        e[0] == tenant and e[2] == card and e[3] == literal and
        e[4] == actor['type'] and e[5] == actor['ref'] and e[6] == body)]
    if len(matches) > 1:
        return FactState('incomplete', reason='multiple_exact_seals')
    if len(matches) == 1:
        e = matches[0]
        # e = tenant, seq, card, literal, actor_type, actor_ref, payload,
        # canonical_bytes, prev_hash, row_hash. Original whole-chain validation
        # remains separately necessary; this verifies this exact mapped row.
        if not folded or sid in poisoned:
            return FactState('incomplete', reason='seal_staging_quarantine_disagreement')
        envelope = {'tenant_id': tenant, 'seq': e[1], 'card_id': card,
                    'literal': literal, 'actor': actor, 'payload': body}
        canonical = json.dumps(envelope, sort_keys=True, separators=(',', ':'),
                               ensure_ascii=True).encode()
        if canonical != bytes(e[7]):
            return FactState('incomplete', reason='canonical_columns_mismatch')
        if sha256((bytes(e[8]) if e[8] else b'') + canonical).digest() != bytes(e[9]):
            return FactState('incomplete', reason='row_hash_mismatch')
        return FactState('sealed', (str(tenant), e[1], bytes(e[9]).hex()))
    if sid in poisoned:
        return FactState('quarantined', reason='required_fact_has_no_seal')
    if folded:
        return FactState('incomplete', reason='folded_without_seal_or_quarantine')
    return FactState('pending', reason='not_folded')


def _same_time(a, b):
    if not isinstance(a, str) or not isinstance(b, str):
        return a is None and b is None
    try:
        left = datetime.fromisoformat(a.replace('Z', '+00:00'))
        right = datetime.fromisoformat(b.replace('Z', '+00:00'))
        return left.tzinfo is not None and right.tzinfo is not None and left == right
    except ValueError:
        return False


def _original_meaning(table, capture, payload, source_metadata):
    """Typed state plus actual retained row attribution, never current directory.

    Metadata is transient at this read cut; no new actor/prose is persisted or
    returned. Original staging/hash and source row keep their existing custody.
    """
    state = capture['after_state']
    op = capture['operation']
    metadata = (source_metadata or {}).get((table, capture['source_id']), {})
    if table == 'pages':
        if op == 'page_linked':
            return (payload.get('contact') == state.get('contact_ref') and
                    payload.get('channel') == state.get('channel') and
                    _same_time(payload.get('ack_deadline'), state.get('ack_deadline')))
        if op == 'page_acknowledged':
            actor = metadata.get('actor_ref')
            return (state.get('acked_at') is not None and isinstance(actor, str) and
                    payload.get('_actor') == {'type':'human', 'ref':actor})
        if op == 'page_stale':
            return _same_time(payload.get('ack_deadline'), state.get('ack_deadline'))
    if table == 'restore_reach_tasks':
        reason = payload.get('reason') if op == 'source_born' else payload.get('opened_reason')
        typed_reason = reason if reason in ('unreached_timeout','endpoint_suppressed','channel_failed') else 'unclassified'
        if (type(payload.get('high_need')) is not bool or payload.get('high_need') != state.get('high_need') or
                typed_reason != state.get('opened_reason') or
                'original_reason' not in metadata or reason != metadata['original_reason']):
            return False
        if op != 'source_born':
            actor = metadata.get('actor_ref')
            return (state.get('closed_at') is not None and isinstance(actor, str) and
                    payload.get('resolved_by') == actor and
                    payload.get('resolved_reason') == metadata.get('resolution_reason') and
                    payload.get('_actor') == {'type':'human', 'ref':actor})
    return True


def _dependencies_exact(kind, identity, capture, source_metadata):
    table = capture['source_table']; card = capture['card_id']
    state = capture['after_state']; deps = capture['dependencies']
    if type(deps) is not dict or 'source_fact' not in deps:
        return False
    if table == 'escalation_tasks':
        expected = {'card_id':card, 'task_content_ref':identity}
    elif table == 'staging_quarantine':
        metadata = (source_metadata or {}).get((table, capture['source_id']), {})
        expected = {'quarantine_content_ref':identity, 'source_staging_id':metadata.get('source_staging_id')}
    elif table == 'restore_reach_tasks':
        expected = {'notice_id':state.get('notice_id'), 'card_id':card, 'task_content_ref':identity}
    elif table == 'emergency_handoffs':
        expected = {'card_id':card, 'episode_revision':state.get('source_revision'), 'source_capture_ref':identity}
    elif table == 'pages':
        expected = {'root_kind':kind, 'root_id':identity, 'page_content_ref':capture['page_id']}
    else:
        return False
    return deps == dict(expected, source_fact=deps['source_fact'])


def _expected_authority(capture, source_fact, command_associations):
    """Reconstruct closed arms from independent census; no supplied tag proves it.

    Prepared association is available only while the existing private lifecycle
    keeps its rows. Absence is explicit unavailable, never a retention extension.
    This preserves the service attribution ceiling and proves no HTTP act to SQL.
    """
    table = capture['source_table']; op = capture['operation']; state = capture['after_state']
    if table == 'escalation_tasks' and op == 'internal_closed':
        association = (command_associations or {}).get((capture['source_id'], state.get('closed_at')))
        return association
    if source_fact.get('state') == 'staged' and type(source_fact.get('actor')) is dict and source_fact['actor'].get('type') == 'human':
        return {'state':'inherited_source_lineage', 'staging_id':source_fact['staging_id'],
                'actor_type':'human', 'actor_ref':source_fact['actor'].get('ref'),
                'authentication':'original_HTTP_attribution_not_SQL_authentication'}
    if op == 'page_acknowledged' or state.get('closed_at') is not None:
        return {'state':'unavailable','reason':'no_durable_authenticated_witness'}
    return {'state':'source_observation','source_table':table}


def _original_binding(binding, stage, kind, identity, capture, original_bindings, source_metadata=None):
    """Source-time bytes plus typed meaning, independent of current seal bytes."""
    if stage is None or type(binding) is not dict:
        return False
    if set(binding) != {'state','staging_id','literal','sha256','association','actor'}:
        return False
    if original_bindings is not None and original_bindings.get(binding['staging_id']) != binding:
        return False
    sid, tenant, card, literal, payload, folded = stage
    expected = {'tenant_id':tenant,'card_id':card,'literal':literal,'payload':payload}
    digest = sha256(json.dumps(expected,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()).hexdigest()
    association=binding.get('association',{})
    if (binding.get('sha256') != digest or binding.get('actor') != payload.get('_actor') or
        binding.get('staging_id') != sid or binding.get('literal') != literal or
        association.get('subject_kind') != kind or association.get('subject_id') != identity):
        return False
    table=capture['source_table']
    if not _original_meaning(table, capture, payload, source_metadata):
        return False
    if table!='emergency_handoffs' and association.get('operation') != capture['operation']:
        return False
    if table != 'staging_quarantine' and card != capture['card_id']:
        return False
    if table == 'escalation_tasks':
        return (association.get('source_table') == table and association.get('source_id') == identity and
                (payload.get('task_id') == identity or payload.get('escalation_task_id') == identity) and
                (literal == 'verification.negative' or payload.get('kind') == capture['after_state'].get('task_kind')))
    if table == 'restore_reach_tasks':
        return (association.get('source_table') == table and association.get('source_id') == identity and
                payload.get('task_id') == identity and payload.get('notice_id') == capture['after_state'].get('notice_id'))
    if table == 'emergency_handoffs':
        return (association.get('source_table') == table and association.get('source_id') == identity and
                payload.get('episode_id') == identity and
                (literal != 'redirect.handoff_progress' or
                 (association.get('revision') == payload.get('revision') and association.get('operation') == payload.get('operation'))))
    if table == 'pages':
        return (association.get('source_table') == table and association.get('source_id') == capture['source_id'] and
                payload.get('page_id') == capture['page_id'] and payload.get('subject_id') == identity and
                payload.get('subject_kind') == kind and (card is not None or payload.get('scope') == 'system'))
    return table == 'staging_quarantine' and payload.get('quarantine_id') == identity


def _root_result(root, sources, captures, head, stages, events, poisoned, *, emergency_obligations=None, original_bindings=None, emergency_lineages=None, source_metadata=None, command_associations=None):
    """Private classification helper; public callers cannot supply this census."""
    kind, identity = root
    notes = []
    if not any(s[0] != 'pages' for s in sources):
        notes.append('missing_authoritative_root')
    facts = []
    latest = {}
    if head is None or head[1] != 'guarded_birth':
        admission = 'legacy-unqualified'
    else:
        admission = 'guarded_birth'
    expected = list(range(1, len(captures) + 1))
    if [c['revision'] for c in captures] != expected:
        notes.append('noncontiguous_capture_revisions')
    if head is not None and head[0] != len(captures):
        notes.append('source_head_count_mismatch')
    if captures and admission == 'guarded_birth' and captures[0]['operation'] != 'source_born':
        notes.append('guarded_birth_has_no_source_birth')
    auth = []
    prior = {}
    emergency_selected = []
    for capture in captures:
        source_key=(capture['source_table'],capture['source_id'])
        previous=prior.get(source_key)
        if previous is not None and capture.get('before_state') != previous['after_state']:
            notes.append('historical_source_continuity_mismatch')
        if previous is None and capture['operation'] in ('source_born','page_linked') and capture.get('before_state') is not None:
            notes.append('birth_has_invented_before_state')
        prior[source_key]=capture
        latest[source_key] = capture
        stage = stages.get(capture['staging_id'])
        payload = capture['payload']
        keys = {'schema','subject_kind','subject_id','revision','source_table','source_id',
                'operation','page_id','before_state','after_state','authority','dependencies','_actor'}
        if capture['card_id'] is None:
            keys.add('scope')
        exact = (type(payload) is dict and set(payload) == keys and
                 payload.get('schema') == 'page-source-observation/v1' and
                 payload.get('subject_kind') == kind and payload.get('subject_id') == identity and
                 payload.get('revision') == capture['revision'] and
                 payload.get('source_table') == capture['source_table'] and
                 payload.get('source_id') == capture['source_id'] and
                 payload.get('operation') == capture['operation'] and
                 payload.get('before_state') == capture.get('before_state') and
                 payload.get('page_id') == capture.get('page_id') and
                 (capture['card_id'] is not None or payload.get('scope') == 'system') and
                 payload.get('after_state') == capture['after_state'] and
                 payload.get('authority') == capture['authority'] and
                 payload.get('dependencies') == capture['dependencies'] and
                 payload.get('_actor') == {'type':'system_job','ref':'page_source_capture'})
        page_operation=capture['operation'] in ('page_linked','page_acknowledged','page_stale')
        exact = exact and ((capture['source_table']=='pages' and page_operation and
                           capture.get('page_id') == capture['source_id']) or
                          (capture['source_table']!='pages' and not page_operation and
                           capture.get('page_id') is None and capture['source_id']==identity))
        if not exact:
            notes.append('invalid_capture_payload_contract')
        if stage is None or stage[3] != LITERAL or stage[4] != payload:
            facts.append(FactState('incomplete', reason='capture_stage_mismatch'))
        else:
            facts.append(_fact(stage, events, poisoned))
        live_source=next((x for x in sources if x[0]==capture['source_table'] and x[1]==capture['source_id']),None)
        if live_source is None or live_source[2] != capture['card_id']:
            notes.append('historical_source_card_mismatch')
        if not _dependencies_exact(kind, identity, capture, source_metadata):
            notes.append('source_dependency_association_mismatch')
        dependencies = capture['dependencies']
        source_fact = dependencies.get('source_fact', {}) if type(dependencies) is dict else {}
        if type(source_fact) is not dict:
            notes.append('invalid_source_fact_shape')
            source_fact = {}
        authority = capture['authority'] if type(capture['authority']) is dict else {}
        if type(capture['authority']) is not dict:
            notes.append('invalid_source_authority_shape')
        expected_authority = _expected_authority(capture, source_fact, command_associations)
        if capture['source_table']=='escalation_tasks' and capture['operation']=='internal_closed':
            if expected_authority is None:
                notes.append('prepared_command_association_unavailable')
            elif capture['authority'] != expected_authority:
                notes.append('prepared_command_association_mismatch')
        elif capture['authority'] != expected_authority:
            notes.append('source_authority_association_mismatch')
        if capture['source_table']=='emergency_handoffs' and source_fact.get('state')=='staged_set':
            lo=0 if capture.get('before_state') is None else capture['before_state'].get('source_revision')
            hi=capture['after_state'].get('source_revision')
            if (source_fact.get('from_revision')!=lo or source_fact.get('to_revision')!=hi or
                (emergency_lineages is not None and source_fact.get('lineage') != emergency_lineages.get((lo,hi)))):
                notes.append('emergency_child_lineage_mismatch')
        if source_fact.get('state') in ('staged','staged_set'):
            members=source_fact.get('facts',[]) if source_fact['state']=='staged_set' else [source_fact]
            if not members:
                notes.append('original_source_fact_unavailable')
            if capture['source_table']=='emergency_handoffs':
                emergency_selected.extend(members)
            for member in members:
                dependency_stage=stages.get(member.get('staging_id'))
                if not _original_binding(member,dependency_stage,kind,identity,capture,original_bindings,source_metadata):
                    notes.append('original_source_commitment_mismatch')
                facts.append(_fact(dependency_stage,events,poisoned))
        elif source_fact.get('state') == 'unavailable':
            notes.append('original_source_fact_unavailable')
        # Bounded source content/private task row is explicitly narrower than
        # an original sealed source event. Never silently label that facet sealed.
        elif source_fact.get('state') == 'internal_row':
            if source_fact != {'state':'internal_row','task_ref':identity} or authority.get('state') != 'private_command_effect':
                notes.append('internal_close_has_no_exact_prepared_command_effect')
        elif source_fact.get('state') == 'bounded_source_content':
            if kind != 'fold_quarantine' or source_fact != {'state':'bounded_source_content','quarantine_ref':identity}:
                notes.append('unexpected_bounded_source_facet')
        elif source_fact.get('state') not in ('internal_row','bounded_source_content','unavailable'):
            notes.append('unknown_original_source_fact_arm')
        if authority.get('state') != 'source_observation':
            auth.append(authority.get('state', 'unavailable'))
        if authority.get('state') == 'unavailable':
            notes.append('source_authority_unavailable')
    for table, source_id, card, state in sources:
        capture = latest.get((table, source_id))
        if capture is None:
            notes.append('uncaptured_source_or_page')
        elif capture['after_state'] != state or capture['card_id'] != card:
            notes.append('current_source_does_not_match_captured_head')
    if kind == 'emergency_handoff' and admission == 'guarded_birth':
        if emergency_obligations is None or not emergency_obligations or emergency_selected != emergency_obligations:
            notes.append('emergency_required_set_mismatch')
        revisions=[f.get('association',{}).get('revision') for f in (emergency_obligations or [])
                   if f.get('literal')=='redirect.handoff_progress']
        current=next((x[3].get('source_revision') for x in sources if x[0]=='emergency_handoffs'),None)
        if revisions != list(range(1,(current or 0)+1)):
            notes.append('emergency_original_revision_census_mismatch')
    if kind == 'fold_quarantine':
        state=next((x[3] for x in sources if x[0]=='staging_quarantine'),{})
        mark=state.get('paged_at')
        if mark is not None:
            pages=[x for x in sources if x[0]=='pages' and x[2] is None and x[3].get('sent_at')==mark]
            if len(pages)!=1:
                notes.append('quarantine_mark_without_exact_page')
    source_keys = {(s[0], s[1]) for s in sources}
    if any(key not in source_keys for key in latest):
        notes.append('capture_has_no_authoritative_source')
    priority = ('quarantined', 'pending', 'incomplete')
    state = next((s for s in priority if any(f.state == s for f in facts)), None)
    if state is None:
        if notes:
            state = 'incomplete'
        elif admission == 'legacy-unqualified':
            state = 'legacy-unqualified'
        else:
            state = 'sealed'
    if admission == 'legacy-unqualified' and state == 'incomplete' and not captures and 'missing_authoritative_root' not in notes:
        state = 'legacy-unqualified'
    source_state = next((s[3] for s in sources if s[0] != 'pages'), None)
    if source_state is None:
        duty = 'unavailable'
    elif kind == 'emergency_handoff':
        duty = ('recovery_pending' if source_state.get('recovery_pending') else
                'human_confirmed_claim' if source_state.get('phase') == 'human_confirmed' else 'open')
    else:
        duty = 'open' if source_state.get('closed_at') is None else 'source_closed_claim'
    return {
        'duty_state': duty, 'source_transition_coverage_with_inherited_authority_ceiling': state == 'sealed',
        'subject_kind': kind, 'subject_id': identity, 'state': state,
        'admission': admission, 'capture_count': len(captures),
        'sealed_mappings': [f.seal for f in facts if f.seal is not None],
        'fact_states': [{'state': f.state, 'reason': f.reason} for f in facts],
        'limitations': sorted(set(notes)),
        'authority_evidence': sorted(set(auth)),
        'claim': 'minimal_source_transition_observation',
        # Positive sealed observation coverage is useful. It is deliberately not
        # the stronger still-unimplemented all-writer authenticated source claim.
        'authenticated_source_complete': False,
    }


def inspect_source_coverage(conn, *, tenant_id: str) -> dict:
    """Read one explicit committed LOCAL cut; never claims latest externally.

    Must start idle/autocommit. Does not nest the prepared-command service or
    page ACK into another human act. Every source table is enumerated directly.
    The result contains minimal identities/statuses, not raw source payloads.
    """
    if not conn.autocommit or conn.info.transaction_status.name != 'IDLE':
        raise SourceCoverageUnavailable('reader requires its own idle top-level transaction')
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY')
            assert_session_tenant(cur, tenant_id)
            cur.execute('SELECT pg_current_snapshot()::text')
            snapshot = cur.fetchone()[0]
            cur.execute("SELECT seq,row_hash FROM spine.events WHERE tenant_id=%s ORDER BY seq DESC LIMIT 1", (tenant_id,))
            chain = cur.fetchone()
            cur.execute("""
                SELECT 'escalation_task',task_id,'escalation_tasks',task_id,card_id,
                       spine.pc_state('escalation_tasks',to_jsonb(t))
                FROM spine.escalation_tasks t WHERE tenant_id=%s
                UNION ALL
                SELECT 'fold_quarantine',quarantine_id,'staging_quarantine',quarantine_id,NULL,
                       spine.pc_state('staging_quarantine',to_jsonb(q))
                FROM spine.staging_quarantine q WHERE tenant_id=%s
                UNION ALL
                SELECT 'restore_reach_high_need',r.task_id,'restore_reach_tasks',r.task_id,n.card_id,
                       spine.pc_state('restore_reach_tasks',to_jsonb(r))
                FROM spine.restore_reach_tasks r LEFT JOIN spine.notices n
                  ON n.tenant_id=r.tenant_id AND n.notice_id=r.notice_id
                WHERE r.tenant_id=%s AND r.high_need
                UNION ALL
                SELECT 'emergency_handoff',episode_id,'emergency_handoffs',episode_id,card_id,
                       spine.pc_state('emergency_handoffs',to_jsonb(e))
                FROM spine.emergency_handoffs e WHERE tenant_id=%s
                UNION ALL
                SELECT subject_kind,subject_id,'pages',page_id,card_id,
                       spine.pc_state('pages',to_jsonb(p))
                FROM spine.pages p WHERE tenant_id=%s
            """, (tenant_id,) * 5)
            by_root = {}
            for kind, root, table, source_id, card, state in cur.fetchall():
                if kind not in KINDS:
                    raise SourceCoverageUnavailable('unknown authoritative page kind')
                key = (kind, str(root))
                by_root.setdefault(key, []).append((table, str(source_id), str(card) if card else None, state))
            cur.execute("SELECT subject_kind,subject_id,revision,admission FROM spine.page_source_heads WHERE tenant_id=%s", (tenant_id,))
            heads = {(k, str(i)): (r, a) for k, i, r, a in cur.fetchall()}
            cur.execute("""SELECT subject_kind,subject_id,revision,source_table,source_id,operation,
                card_id,page_id,staging_id,before_state,after_state,authority,dependencies,payload
                FROM spine.page_source_captures WHERE tenant_id=%s
                ORDER BY subject_kind,subject_id,revision""", (tenant_id,))
            captures = {}
            required = set()
            for k, i, rev, table, source, op, card, page, stage, before, after, authority, deps, payload in cur.fetchall():
                key = (k, str(i))
                captures.setdefault(key, []).append({
                    'revision': rev, 'source_table': table, 'source_id': str(source),
                    'operation': op, 'card_id': str(card) if card else None,
                    'page_id': str(page) if page else None, 'before_state': before,
                    'staging_id': str(stage), 'after_state': after, 'authority': authority,
                    'dependencies': deps, 'payload': payload})
                required.add(str(stage))
                fact = deps.get('source_fact', {}) if type(deps) is dict else {}
                if type(fact) is not dict:
                    continue
                if fact.get('state') == 'staged':
                    required.add(fact['staging_id'])
                elif fact.get('state') == 'staged_set':
                    required.update(f['staging_id'] for f in fact.get('facts',[]))
            # Independent source-time bridge census, not the capture's own list.
            cur.execute('SELECT episode_id,from_revision,to_revision,facts,source_table,source_id,source_before_sha256,source_after_sha256 FROM spine.page_source_emergency_dependencies WHERE tenant_id=%s ORDER BY episode_id,from_revision,to_revision',(tenant_id,))
            emergency={}
            emergency_spans={}
            emergency_lineages={}
            for ep,lo,hi,vector,tbl,source,before_hash,after_hash in cur.fetchall():
                emergency_lineages.setdefault(str(ep),{})[(lo,hi)]={'source_table':tbl,'source_id':str(source),'source_before_sha256':before_hash,'source_after_sha256':after_hash}
                emergency.setdefault(str(ep),[]).extend(vector)
                emergency_spans.setdefault(str(ep),[]).append((lo,hi))
                required.update(f['staging_id'] for f in vector)
            cur.execute("""SELECT 'emergency_handoffs',episode_id,episode_id FROM spine.emergency_handoffs WHERE tenant_id=%s
                UNION ALL SELECT 'emergency_handoff_attempts',attempt_id,episode_id FROM spine.emergency_handoff_attempts WHERE tenant_id=%s
                UNION ALL SELECT 'emergency_handoff_outbox',o.attempt_id,a.episode_id FROM spine.emergency_handoff_outbox o JOIN spine.emergency_handoff_attempts a USING(tenant_id,attempt_id) WHERE o.tenant_id=%s
                UNION ALL SELECT 'emergency_handoff_permits',p.permit_id,a.episode_id FROM spine.emergency_handoff_permits p JOIN spine.emergency_handoff_attempts a USING(tenant_id,attempt_id) WHERE p.tenant_id=%s""",(tenant_id,)*4)
            actual_emergency_lineage={(tbl,str(source),str(ep)) for tbl,source,ep in cur.fetchall()}
            # Original0127 required progress/contact facts are independently
            # enumerated from actual source-associated staging at the same cut.
            cur.execute("SELECT staging_id,payload->>'episode_id' FROM spine.event_staging WHERE tenant_id=%s AND literal IN ('redirect.handoff_progress','redirect.contact_attempted') AND payload ? 'episode_id'",(tenant_id,))
            original_emergency={}
            for sid,ep in cur.fetchall():
                original_emergency.setdefault(ep,set()).add(str(sid));required.add(str(sid))
            cur.execute('SELECT staging_id,binding FROM spine.page_source_fact_origins WHERE tenant_id=%s AND staging_id=ANY(%s::uuid[])',(tenant_id,sorted(required)))
            origins={str(sid):binding for sid,binding in cur.fetchall()}
            # No activity/person index and no new retrieval route. These exact
            # required IDs come from actual guarded capture, not a caller list.
            cur.execute("SELECT staging_id,tenant_id,card_id,literal,payload,folded FROM spine.event_staging WHERE tenant_id=%s AND staging_id=ANY(%s::uuid[])", (tenant_id, sorted(required)))
            stages = {str(sid): (str(sid), str(t), str(c) if c else None, lit, pay, folded)
                      for sid, t, c, lit, pay, folded in cur.fetchall()}
            cur.execute("SELECT staging_row->>'staging_id' FROM spine.staging_quarantine WHERE tenant_id=%s AND staging_row->>'staging_id'=ANY(%s::text[])", (tenant_id, sorted(required)))
            poisoned = {r[0] for r in cur.fetchall()}
            cur.execute("""SELECT e.tenant_id,e.seq,e.card_id,e.literal,e.actor_type,e.actor_ref,e.payload,
                e.canonical_bytes,e.prev_hash,e.row_hash FROM spine.events e
                WHERE e.tenant_id=%s AND EXISTS(SELECT 1 FROM spine.event_staging s
                  WHERE s.tenant_id=e.tenant_id AND s.staging_id=ANY(%s::uuid[])
                    AND s.card_id IS NOT DISTINCT FROM e.card_id AND s.literal=e.literal
                    AND s.payload-'_actor'=e.payload) ORDER BY e.seq""", (tenant_id, sorted(required)))
            events = [(str(t), seq, str(card) if card else None, lit, at, ar, payload, canonical, prev, rh)
                      for t, seq, card, lit, at, ar, payload, canonical, prev, rh in cur.fetchall()]
            # Actual retained source attribution is read transiently. Do not
            # infer a historic actor from today's mutable operator directory.
            # Reason is transient existing source content, compared exactly to
            # the staged fact and never persisted/returned in new proof. Closed
            # reason classification alone cannot distinguish two free reasons.
            cur.execute("""SELECT 'pages',page_id,acked_by,NULL::text,NULL::text,NULL::text FROM spine.pages WHERE tenant_id=%s
                UNION ALL SELECT 'restore_reach_tasks',task_id,resolved_by,NULL::text,reason,resolved_reason FROM spine.restore_reach_tasks WHERE tenant_id=%s
                UNION ALL SELECT 'staging_quarantine',quarantine_id,NULL::text,
                    CASE WHEN staging_row->>'staging_id' ~ '^[0-9a-f-]{36}$' THEN staging_row->>'staging_id' ELSE NULL END,NULL::text,NULL::text
                FROM spine.staging_quarantine WHERE tenant_id=%s""", (tenant_id,)*3)
            source_metadata = {(table,str(identity)):{'actor_ref':actor,'source_staging_id':sid,'original_reason':reason,'resolution_reason':resolution}
                               for table,identity,actor,sid,reason,resolution in cur.fetchall()}
            # Independent finite association census under this SAME read cut.
            # No call to pc_authority, no capture-supplied command id, no new
            # clock/audience/store. Purged private rows yield unavailable below.
            cur.execute("""SELECT e.task_id,spine.eh_time(e.resolved_at),c.command_id,c.owner_operator_id,c.version,
                    b.binding_schema,b.purpose,b.key_id,encode(b.digest,'hex'),t.resolved_by
                FROM spine.holds_command_task_effects_private e
                JOIN spine.escalation_tasks t ON t.tenant_id=e.tenant_id AND t.task_id=e.task_id
                    AND t.card_id=e.card_id AND t.resolved_at=e.resolved_at
                JOIN spine.triage_commands_private c ON c.tenant_id=e.tenant_id AND c.command_id=e.command_id AND c.card_id=e.card_id
                JOIN spine.triage_command_events_private f ON f.tenant_id=e.tenant_id AND f.command_id=e.command_id
                JOIN spine.triage_command_binding_private b ON b.tenant_id=e.tenant_id AND b.command_id=e.command_id
                WHERE e.tenant_id=%s AND c.family='holds' AND c.operation='stale-resolve'
                    AND f.event_kind='committed' AND f.effect_kind='task' AND f.staging_id IS NULL
                    AND b.purpose='holds-command-binding/v1' AND t.resolved_by IS NOT NULL
                    AND 1=(SELECT count(*) FROM spine.holds_command_task_effects_private other
                        WHERE other.tenant_id=e.tenant_id AND other.task_id=e.task_id AND other.resolved_at=e.resolved_at)""", (tenant_id,))
            command_associations = {}
            for task,closed,command,owner,version,schema,purpose,key,digest,actor in cur.fetchall():
                association = {'state':'private_command_effect','command_id':str(command),'operator_id':str(owner),
                    'command_schema':version,'actor_ref':actor,'binding_schema':schema,'binding_purpose':purpose,
                    'key_ref':key,'binding_digest':digest,'authentication':'service_guard_not_independent_DML_authentication'}
                command_associations[(str(task),closed)] = association
            # Union exposes orphan index/captures instead of hiding them.
            roots = sorted(set(by_root) | set(heads) | set(captures))
            results = [_root_result(root, by_root.get(root, []), captures.get(root, []),
                                    heads.get(root), stages, events, poisoned,
                                    emergency_obligations=emergency.get(root[1],[]),
                                    original_bindings=origins,emergency_lineages=emergency_lineages.get(root[1],{}),
                                    source_metadata=source_metadata,command_associations=command_associations) for root in roots]
            for result in results:
                if result['subject_kind']!='emergency_handoff' or result['admission']!='guarded_birth':
                    continue
                ep=result['subject_id']; spans=emergency_spans.get(ep,[])
                expected_start=0; contiguous=True
                for lo,hi in spans:
                    if lo!=expected_start or hi<=lo:contiguous=False
                    expected_start=hi
                vector=emergency.get(ep,[])
                bound={f['staging_id'] for f in vector}
                if (not contiguous or any((x['source_table'],x['source_id'],ep) not in actual_emergency_lineage for x in emergency_lineages.get(ep,{}).values()) or
                    bound != original_emergency.get(ep,set()) or
                    any(origins.get(f['staging_id'])!=f for f in vector)):
                    result['state']='incomplete'
                    result['source_transition_coverage_with_inherited_authority_ceiling']=False
                    result['limitations'].append('emergency_independent_lineage_census_mismatch')
    return {
        'schema': 'page-source-local-coverage/v1', 'tenant_id': tenant_id,
        'cut': {'database_snapshot': snapshot, 'committed_read_only': True,
                'chain_head': None if chain is None else {'seq': chain[0], 'row_hash': bytes(chain[1]).hex()}},
        'currentness': 'as_of_local_committed_snapshot_only',
        'independently_current': False, 'roots': results,
        'observation_coverage_complete': bool(results) and all(r['state'] == 'sealed' for r in results),
        'authenticated_source_complete': False,
        'qualification': 'INCOMPLETE_IMPLEMENTATION_NOT_NEW_PROOF_EXPORT_OR_CHECKPOINT',
    }
