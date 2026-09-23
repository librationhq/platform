from pathlib import Path
root=Path('exchange/r3-intake-engagement-2026-09-15')
p=root/'files/packages/spine/intake/damper.py';s=p.read_text()
s=s.replace('def _queued_report_fields(payload) -> dict:', 'def _queued_report_fields(payload, *, _allow_empty=False) -> dict:')
s=s.replace('    _validate(**fields)\n', '    _validate(**fields,_allow_empty=_allow_empty)\n')
s=s.replace('"SELECT overflow_id, payload, priority, enqueued_at "','"SELECT overflow_id, payload, priority, enqueued_at, intake_receipt_id "')
start=s.index('_CLAIM_SQL =');end=s.index('\n\n',start)
part=s[start:end].replace('"WHERE tenant_id = %s AND source_channel = %s "','"WHERE tenant_id = %s AND source_channel = %s AND NOT admission_pending "')
s=s[:start]+part+s[end:]
s=s.replace('"SELECT 1 FROM spine.intake_overflow WHERE tenant_id = %s LIMIT %s) q")', '"SELECT 1 FROM spine.intake_overflow WHERE tenant_id = %s AND NOT admission_pending LIMIT %s) q")')
pos=s.index('def drain_overflow(');s=s[:pos]+(root/'damper-additions.txt').read_text()+s[pos:]
start=s.index('def _drain_locked(');end=s.index('\n\ndef sweep_expired_keys',start)
s=s[:start]+'''def _drain_locked(conn, *, tenant_id: str, source_channel: str,
                  limit: int) -> list[dict]:
    drained = []
    for _ in range(limit):
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(_CLAIM_SQL,(tenant_id,source_channel))
                row = cur.fetchone()
            if row is None:
                break
            try:
                with conn.transaction():
                    out = _land_queue_source(conn,tenant_id=tenant_id,row=row)
                drained.append(out)
            except InvalidIntakePayload:
                # Validation alone establishes poison. Its savepoint rolls
                # back while the outer claimed row lock remains owned.
                with conn.cursor() as cur:
                    _quarantine_queue_source(cur,tenant_id=tenant_id,overflow_id=row[0],
                                             payload=row[1],intake_receipt_id=row[4])
    return drained
'''+s[end:]
s=s.replace('"SELECT overflow_id, payload FROM spine.intake_overflow "','"SELECT overflow_id, payload, intake_receipt_id FROM spine.intake_overflow "')
start=s.index('                overflow_id, payload = row',s.index('def sweep_unchanneled'))
end=s.index('        swept += 1',start)
s=s[:start]+'''                overflow_id, payload, receipt_id = row
                _quarantine_queue_source(cur,tenant_id=tenant_id,overflow_id=overflow_id,
                                         payload=payload,intake_receipt_id=receipt_id)
'''+s[end:]
s=s.replace('"RETURNING staging_row, created_at, reconciled_at, reason",','"RETURNING staging_row, created_at, reconciled_at, reason, intake_receipt_id",')
s=s.replace('             destroyed_reason) = row','             destroyed_reason, receipt_id) = row')
start=s.index('        out = submit_report(',s.index('def readmit_quarantined'))
end=s.index('        # ── C5-7',start)
old=s[start:end]
s=s[:start]+'''        if receipt_id is not None:
            out = _requeue_receipt(conn,tenant_id=tenant_id,quarantine_id=quarantine_id,
                                  receipt_id=receipt_id,payload=payload)
            if 'report_id' not in out and 'overflow_id' not in out:
                raise InvalidIntakePayload('The receipt source cannot yet be admitted.')
        else:
'''+''.join('    '+x+'\n' for x in old.rstrip().splitlines())+s[end:]
p.write_text(s)
p=root/'files/packages/spine/intake/intake.py';s=p.read_text()
s=s.replace('occurred_at=None, arrived_at=None) -> dict[str, str]:','occurred_at=None, arrived_at=None, _source_overflow_id=None,\n                  _receipt_id=None) -> dict[str, str]:')
s=s.replace('    overlay = "engaged" if hit else "none"','''    observed_version = TRIPWIRE_VERSION
    if _receipt_id is not None:
        # Admission carries the acceptance generation. Late lexical/model
        # reinterpretation is a separate ground producer, not an overlay edit.
        with conn.cursor() as cur:
            cur.execute('SELECT lexical_hit,lexicon_version,attention_priority FROM spine.intake_receipts '
                        "WHERE tenant_id=%s AND receipt_id=%s AND source_kind='overflow' AND source_id=%s",
                        (tenant_id,_receipt_id,_source_overflow_id))
            observation = cur.fetchone()
            if observation is None:
                raise ValueError('Receipt source is unavailable.')
            hit,observed_version,intake_priority = observation
    overlay = "engaged" if hit and _receipt_id is None else "none"''')
s=s.replace('"tripwire": {"version": TRIPWIRE_VERSION, "hit": hit}', '"tripwire": {"version": observed_version, "hit": hit}')
s=s.replace('"intake_priority) "\n                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) "', '"intake_priority,source_overflow_id,intake_receipt_id) "\n                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) "')
s=s.replace('json.dumps(provenance), intake_priority))','json.dumps(provenance), intake_priority,_source_overflow_id,_receipt_id))')
p.write_text(s)
source=Path('packages/spine/intake/worker.py');p=root/'files/packages/spine/intake/worker.py'
s=source.read_text().replace('    swept = damper.sweep_unchanneled(conn, tenant_id=tenant_id)', '    recovered = damper.recover_pending_receipts(conn,tenant_id=tenant_id)\n    swept = damper.sweep_unchanneled(conn, tenant_id=tenant_id)')
s=s.replace('return {"drained": len(drained), "swept": swept,','return {"drained": len(drained), "swept": swept,"recovered_receipts":recovered,')
p.write_text(s)
for p in (root/'files').rglob('*.py'):
 compile(p.read_text(),str(p),'exec')
print('Caller syntax only: pass')
