"""Consume the shared exact-fold binding without owning its storage."""
from pathlib import Path
import ast
HERE=Path(__file__).resolve().parent
p=HERE/'files/packages/spine/notify/send.py';s=p.read_text()
s=s.replace('"payload) VALUES (%s,%s,%s,%s)",', '"payload) VALUES (%s,%s,%s,%s) RETURNING staging_id",',1)
s=s.replace('json.dumps({**payload, "_actor": _ACTOR})))\n', 'json.dumps({**payload, "_actor": _ACTOR})))\n    return str(cur.fetchone()[0])\n',1)
a=s.index('def run_send(');b=s.index('\n#: The tail',a);part=s[a:b]
part=part.replace('"       n.safety_adjacent, n.harm_correction "', '"       n.safety_adjacent, n.harm_correction, n.approval_id "',1)
part=part.replace('card_id, traces, urgency, safety_adjacent, harm_correction = row', 'card_id, traces, urgency, safety_adjacent, harm_correction, approval_id = row',1)
part=part.replace('                _seal(cur, tenant_id, card_id, "notice.dispatched",\n                      {"notice_id": str(notice_id),', '''                staging_id = _seal(cur, tenant_id, card_id, "notice.dispatched",
                      {"notice_id": str(uuid.UUID(str(notice_id))),
                       "dispatch_outbox_id": str(uuid.UUID(str(outbox_id))),
                       "approval_id": str(approval_id),''',1)
needle='                # ④a queued/suppressed rows, in the same transaction as the\n'
insert='''                # This association is operational provenance, never an audience
                # or approval. Its exact staging ID came from THIS INSERT.
                reference = {"format": "dispatch-preparation/v1",
                             "staging_id": staging_id, "card_id": card_id,
                             "notice_id": str(uuid.UUID(str(notice_id))),
                             "approval_id": str(approval_id)}
                cur.execute("UPDATE spine.outbox SET payload_ref=jsonb_set(payload_ref,"
                            "'{dispatch_preparation}',%s::jsonb) WHERE tenant_id=%s "
                            "AND outbox_id=%s AND state='executed' AND claimant=%s "
                            "AND NOT payload_ref ? 'dispatch_preparation'",
                            (json.dumps(reference),tenant_id,outbox_id,claimant))
                if cur.rowcount != 1:
                    raise EpochStale('The dispatch preparation reference could not be recorded.')
'''
assert needle in part;part=part.replace(needle,insert+needle,1);s=s[:a]+part+s[b:]
s+='''

def reconcile_dispatch_receipts(conn, *, tenant_id: str, limit: int = 100) -> list[dict]:
    """Acknowledge only the exact sealed initial fan-out handoff.

    This does not acknowledge provider delivery, a person's understanding,
    unresolved ambiguity, quiet-hour release, or a protective obligation.
    Missing/legacy/quarantined provenance does not mean no effects and is
    never permission to mint new work or resend. The shared 0128 association
    is read here; only its own insertion triggers write that association.
    """
    from packages.spine.store.fold_receipts import FoldBinding, resolve_fold_receipt
    _assert_connection_contract(conn)
    if isinstance(limit,bool) or not isinstance(limit,int) or limit < 1:
        raise ValueError('Recovery batch size must be a positive integer.')
    with conn.cursor() as cur:
        assert_session_tenant(cur,tenant_id)
        cur.execute("SELECT outbox_id FROM spine.outbox WHERE tenant_id=%s "
                    "AND side_effect_type='notice.dispatch' AND state='executed' "
                    "ORDER BY created_at,outbox_id LIMIT %s",(tenant_id,limit))
        ids=[str(r[0]) for r in cur.fetchall()]
    results=[]
    for outbox_id in ids:
        # This consumer does not acquire child or parent write locks after
        # the outbox. It only reads immutable proof/current lifecycle and
        # commits its own acknowledgment. A concurrent winner is harmless.
        with conn.transaction(),conn.cursor() as cur:
            cur.execute("SELECT payload_ref,claimed_epoch FROM spine.outbox WHERE tenant_id=%s "
                        "AND outbox_id=%s AND state='executed' FOR UPDATE SKIP LOCKED",
                        (tenant_id,outbox_id))
            row=cur.fetchone()
            if row is None: continue
            payload,epoch=row
            reference=payload.get('dispatch_preparation') if isinstance(payload,dict) else None
            available=isinstance(reference,dict) and set(reference)=={
                'format','staging_id','card_id','notice_id','approval_id'}
            if available:
                try:
                    available=(reference['format']=='dispatch-preparation/v1'
                        and all(isinstance(reference[k],str) and str(uuid.UUID(reference[k]))==reference[k]
                                for k in ('staging_id','card_id','notice_id','approval_id'))
                        and isinstance(payload.get('notice_id'),str)
                        and str(uuid.UUID(payload['notice_id']))==reference['notice_id']
                        and isinstance(epoch,dict) and isinstance(epoch.get('approval'),dict)
                        and epoch['approval'].get('approval_id')==reference['approval_id'])
                except (ValueError,TypeError): available=False
            if not available:
                results.append({'outbox_id':outbox_id,'proof':'unavailable'})
                continue
            binding=FoldBinding(reference['staging_id'],reference['card_id'],
                                'notice.dispatched',dict(_ACTOR))
            outcome=resolve_fold_receipt(conn,tenant_id=tenant_id,binding=binding)
            if outcome['status']!='sealed':
                results.append({'outbox_id':outbox_id,'proof':outcome['status']})
                continue
            # A sibling notice on the same card has the same actor/literal.
            # Match this producer's exact action IDs, not latest/count/slot.
            cur.execute("SELECT e.payload,n.state,n.approval_id,n.card_id FROM spine.events e "
                        "LEFT JOIN spine.notices n ON n.tenant_id=e.tenant_id AND n.notice_id=%s "
                        "WHERE e.tenant_id=%s AND e.event_id=%s",
                        (reference['notice_id'],tenant_id,outcome['event_id']))
            evidence=cur.fetchone()
            if (evidence is None or not isinstance(evidence[0],dict)
                    or evidence[0].get('notice_id')!=reference['notice_id']
                    or evidence[0].get('dispatch_outbox_id')!=outbox_id
                    or evidence[0].get('approval_id')!=reference['approval_id']
                    or str(evidence[2])!=reference['approval_id']
                    or str(evidence[3])!=reference['card_id']):
                results.append({'outbox_id':outbox_id,'proof':'unavailable'})
                continue
            if evidence[1] not in ('notice_active','notice_resolved','expired'):
                results.append({'outbox_id':outbox_id,'proof':'sealed','handoff':'incomplete'})
                continue
            cur.execute("UPDATE spine.outbox SET state='acknowledged' WHERE tenant_id=%s "
                        "AND outbox_id=%s AND state='executed'",(tenant_id,outbox_id))
            results.append({'outbox_id':outbox_id,'proof':'sealed','handoff':'acknowledged'})
    return results


def dispatch_recovery_debt(conn, *, tenant_id: str) -> dict:
    """Aggregate unfinished responsibility, not a claim it is recovered.

    No operator task, page, retry threshold, provider lookup, or legacy send
    evidence is fabricated by this read. A visible count is not that cure.
    """
    _assert_connection_contract(conn)
    with conn.cursor() as cur:
        assert_session_tenant(cur,tenant_id)
        cur.execute("SELECT count(*) FILTER (WHERE state='sending'),"
                    "count(*) FILTER (WHERE state='outcome_ambiguous') "
                    "FROM spine.delivery_projections WHERE tenant_id=%s",(tenant_id,))
        sending,ambiguous=cur.fetchone()
        cur.execute("SELECT count(*) FROM spine.outbox WHERE tenant_id=%s "
                    "AND side_effect_type='notice.dispatch' AND state='executed' "
                    "AND NOT payload_ref ? 'dispatch_preparation'",(tenant_id,))
        unbound=cur.fetchone()[0]
    return {'sending':sending,'outcome_ambiguous':ambiguous,
            'executed_without_preparation_binding':unbound,
            'ambiguity_reconciliation':'unqualified',
            'poison_retry_and_paging':'unimplemented'}
'''
ast.parse(s);p.write_text(s)
p=HERE/'files/packages/spine/worker.py';w=p.read_text()
w=w.replace('from packages.spine.notify.send import continue_dispatching',
            'from packages.spine.notify.send import (continue_dispatching,\n                                            reconcile_dispatch_receipts, dispatch_recovery_debt)',1)
w=w.replace('    return {"armed": armed, "dispatched": dispatched, "refused": refused,\n            "released": released, "reclaimed": reclaimed, "continued": continued}',
'''    receipts = reconcile_dispatch_receipts(conn, tenant_id=tenant_id)
    debt = dispatch_recovery_debt(conn, tenant_id=tenant_id)
    return {"armed": armed, "dispatched": dispatched, "refused": refused,
            "released": released, "reclaimed": reclaimed, "continued": continued,
            "receipts": receipts, "recovery_debt": debt}''',1)
ast.parse(w);p.write_text(w)
print('Added exact staged/actual sealed receipt binding and aggregate remaining debt; no shared source changed.')
