"""Narrow per-recipient entry and no-false-activation refinement, exchange only."""
from pathlib import Path
import ast
HERE=Path(__file__).resolve().parent
p=HERE/'files/packages/spine/notify/dispatch.py'
s=p.read_text();a=s.index('def verify_hold_epoch(');b=s.index('\ndef _canonical(',a)
body=s[a:b].replace('def verify_hold_epoch(', 'def _verify_hold_epoch(',1)
body=body.replace('    _assert_connection_contract(conn)\n','',1).replace('expiry <= now()', 'expiry <= clock_timestamp()')
wrapper='''def verify_hold_epoch(conn, *, tenant_id: str, notice_id: str) -> None:
    """Public read: no caller transaction, live READ COMMITTED authority."""
    _assert_connection_contract(conn)
    return _verify_hold_epoch(conn, tenant_id=tenant_id, notice_id=notice_id)


'''
s=s[:a]+wrapper+body+s[b:];ast.parse(s);p.write_text(s)
p=HERE/'files/packages/spine/notify/send.py';s=p.read_text()
s=s.replace('dispatch_preparation, _assert_connection_contract)', 'dispatch_preparation, _assert_connection_contract, _verify_hold_epoch)')
a=s.index('    with conn.transaction():',s.index('def _move('));b=s.index('\ndef _consent_why',a)
part=s[a:b].replace('THEN now() END)', 'THEN clock_timestamp() END)').replace('updated_at = now()', 'updated_at = clock_timestamp()')
s=s[:a]+part+s[b:]
# Only the DRIVE loses its batch consent cache. Mint semantics are unchanged.
a=s.index('        # arc 5b: the WITHDRAWN set',s.index('def _drive_queued('));b=s.index('    counts = {',a)
part=s[a:b]
cut=part.index('        _, _, withdrawn = _signed_audience')
part=part[:cut]+'        traces = snap[0]\n'
s=s[:a]+part+s[b:]
a=s.index('        _, why = consent[(recipient_ref, channel)]',s.index('def _drive_queued('));b=s.index('        try:\n            if channel == "email":',a)
s=s[:a]+'''        why = _begin_delivery(conn, tenant_id=tenant_id, card_id=card_id,
                              notice_id=notice_id, delivery_id=delivery_id,
                              recipient_ref=recipient_ref, endpoint=endpoint,
                              channel=channel, traces=traces)
        if why is not None:
            counts["withheld"] += 1
            continue
        body = f"{rendered}\\n{base}/n/{page_token}"
'''+s[b:]
a=s.index('def _activate(');b=s.index('\ndef resume_send(',a)
part=s[a:b]
part=part.replace('"AND state = \'dispatching\'",', '''"AND state = 'dispatching' AND NOT EXISTS ("
            "SELECT 1 FROM spine.delivery_projections d WHERE d.tenant_id=%s "
            "AND d.notice_id=%s AND d.state='sending')",''').replace('(tenant_id, notice_id))\n        if cur.rowcount', '(tenant_id, notice_id, tenant_id, notice_id))\n        if cur.rowcount',1)
part=part.replace('            if not got or got[0] != "notice_active":', '''            if got and got[0] == "dispatching":
                # A live or lost external attempt is not a completed dispatch
                # act. Keep it discoverable; no automatic resend is inferred.
                return
            if not got or got[0] != "notice_active":''')
s=s[:a]+part+s[b:]
s+='''

def _begin_delivery(conn, *, tenant_id, card_id, notice_id, delivery_id,
                    recipient_ref, endpoint, channel, traces):
    """One current authorization entry; the external call follows its commit.

    Notice -> delivery order matches notice endings. Supported freeze writers
    coordinate via their existing shared scope locks. The database transaction
    cannot make a later external provider call atomic with revocation: the
    committed entry is this attempt's boundary, never a permanent capability.
    """
    from packages.spine.notify.freeze import lock_correction_freeze
    _assert_connection_contract(conn)
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur,tenant_id)
        cur.execute('SELECT notice_id FROM spine.notices WHERE tenant_id=%s '
                    'AND notice_id=%s FOR SHARE',(tenant_id,notice_id))
        if cur.fetchone() is None:
            raise EpochStale('The notice is unavailable at delivery entry.')
        cur.execute('SELECT state,notice_id,recipient_ref,channel,endpoint FROM '
                    'spine.delivery_projections WHERE tenant_id=%s AND delivery_id=%s '
                    'FOR UPDATE',(tenant_id,delivery_id))
        row=cur.fetchone()
        if (row is None or row[0]!='queued' or str(row[1])!=str(notice_id)
                or row[2:]!=(recipient_ref,channel,endpoint)):
            raise EpochStale('The delivery changed before this attempt entered.')
        lock_correction_freeze(cur,tenant_id)
        # Fresh statements AFTER every blocking lock above. Reuse the live
        # hold reading rather than invent another token/expiry/cap policy.
        _verify_hold_epoch(conn,tenant_id=tenant_id,notice_id=notice_id)
        cur.execute('SELECT urgency,safety_adjacent,harm_correction FROM spine.notices '
                    'WHERE tenant_id=%s AND notice_id=%s',(tenant_id,notice_id))
        urgency,safety_adjacent,harm_correction=cur.fetchone()
        _,_,withdrawn=_signed_audience(cur,tenant_id=tenant_id,traces=traces)
        consent=_consent_why(cur,tenant_id=tenant_id,
                            legs=[(recipient_ref,channel,endpoint)],
                            urgency=urgency,safety_adjacent=safety_adjacent,
                            harm_correction=harm_correction,withdrawn=set(withdrawn))
        _,why=consent[(recipient_ref,channel)]
        if why is not None:
            cur.execute("UPDATE spine.delivery_projections SET state='endpoint_suppressed',"
                        "detail=%s,updated_at=clock_timestamp() WHERE tenant_id=%s "
                        "AND delivery_id=%s AND state='queued'",(why,tenant_id,delivery_id))
            if cur.rowcount!=1:
                raise EpochStale('The delivery changed before its withholding was recorded.')
            _seal(cur,tenant_id,card_id,'delivery.endpoint_suppressed',
                  {'notice_id':str(notice_id),'member_ref':recipient_ref,
                   'channel':channel,'why':why})
            return why
        _move(conn,tenant_id=tenant_id,card_id=card_id,delivery_id=delivery_id,
              expect='queued',to='sending')
        return None
'''
ast.parse(s);p.write_text(s)
print('Refined current authority after entry waits and truthful activation while sending remains.')
