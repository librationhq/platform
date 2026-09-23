"""Build exchange-only candidate from the exact measured current base."""
from pathlib import Path
import ast, hashlib, json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
manifest=ROOT/'exchange/console-server-composition-2026-09-15/v3/source-manifest.json'
assert hashlib.sha256(manifest.read_bytes()).hexdigest()=='de40bef4ba3ff5520ef27b154617ee5acdce98fd48d36dd01508e06b9352a8de'
m=json.loads(manifest.read_text())
inputs={}
def base(target):
 p=ROOT/m['files'][target]['candidate_path'] if target in m['files'] else ROOT/target
 inputs[target]={'path':str(p.relative_to(ROOT)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
 return p.read_text()
def write(target,s):
 ast.parse(s)
 p=HERE/'files'/target;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)

d=base('packages/spine/notify/dispatch.py')
d=d.replace('import uuid\n','import uuid\nfrom contextlib import contextmanager\n',1)
# Preserve each existing public connection door; private bodies are shared by
# that public entry and the one owned preparation transaction.
a=d.index('def current_epoch(');b=d.index('\ndef verify_hold_epoch(',a)
part=d[a:b]
part=part.replace('def current_epoch(conn, *, tenant_id: str, notice_id: str) -> dict:', 'def _current_epoch(conn, *, tenant_id: str, notice_id: str,\n                   allowed_states=("approved",)) -> dict:',1)
part=part.replace('    _assert_connection_contract(conn)\n','',1).replace('expiry <= now()', 'expiry <= clock_timestamp()').replace('if state != "approved" or approval_id is None:', 'if state not in allowed_states or approval_id is None:')
wrapper='''def current_epoch(conn, *, tenant_id: str, notice_id: str) -> dict:
    """Public idle-autocommit READ COMMITTED epoch read."""
    _assert_connection_contract(conn)
    return _current_epoch(conn, tenant_id=tenant_id, notice_id=notice_id)


'''
d=d[:a]+wrapper+part+d[b:]
a=d.index('def proceed_to_wire(');b=d.index('\ndef _release(',a)
part=d[a:b]
part=part.replace('def proceed_to_wire(conn, *, tenant_id: str, outbox_id: str,\n                    claimant: str) -> dict:', 'def _proceed_to_wire(conn, *, tenant_id: str, outbox_id: str,\n                     claimant: str, owned=False) -> dict:',1)
part=part.replace('    _assert_connection_contract(conn)\n','',1)
part=part.replace('now_epoch = current_epoch(conn, tenant_id=tenant_id,', 'reader = _current_epoch if owned else current_epoch\n        now_epoch = reader(conn, tenant_id=tenant_id,',1)
part=part.replace('        _release(conn, tenant_id, outbox_id, claimant)\n','').replace('            _release(conn, tenant_id, outbox_id, claimant)\n','')
# Previous replace may remove only eight of twelve spaces; normalize specific clause.
part=part.replace('        if cur.rowcount != 1:\n                raise EpochStale(', '        if cur.rowcount != 1:\n            raise EpochStale(')
part=part.replace('o.lease_expires_at > now()', 'o.lease_expires_at > clock_timestamp()')
wrapper='''def proceed_to_wire(conn, *, tenant_id: str, outbox_id: str,
                    claimant: str) -> dict:
    """Public fence: its fail-closed release survives caller error handling.

    This low-level legacy entry does not materialize delivery work. run_send
    uses dispatch_preparation instead; neither entry makes a provider call.
    """
    _assert_connection_contract(conn)
    try:
        return _proceed_to_wire(conn, tenant_id=tenant_id, outbox_id=outbox_id,
                                claimant=claimant)
    except EpochStale:
        _release(conn, tenant_id, outbox_id, claimant)
        raise


'''
d=d[:a]+wrapper+part+d[b:]
# A successful claim starts on the database wall clock even after a row wait.
d=d.replace('claimed_at = now(), lease_expires_at = now() + ', 'claimed_at = clock_timestamp(), lease_expires_at = clock_timestamp() + ')
d+='''

@contextmanager
def dispatch_preparation(conn, *, tenant_id: str, outbox_id: str,
                         claimant: str):
    """Own consumption + recipient work, with no provider work inside.

    The old header's inference that preparation must follow the wire is
    superseded here: provider acceptance and its result remain separate,
    while authorization and durable fan-out commit together. Failure first
    rolls the whole preparation back, then releases only this live claim in
    an independent transaction. The public connection contract is unchanged.
    """
    from packages.spine.approval_lock import locked_notice
    from packages.spine.terminal_holds import lock_hold_cards
    from packages.spine.notify.freeze import lock_correction_freeze
    _assert_connection_contract(conn)
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute('SELECT payload_ref FROM spine.outbox WHERE tenant_id=%s '
                    'AND outbox_id=%s', (tenant_id, outbox_id))
        row=cur.fetchone()
        if row is None:
            raise EpochStale('No dispatch claim is readable in this tenant.')
        notice_id=_notice_of(row[0], outbox_id)
    try:
        with conn.transaction(), locked_notice(conn, tenant_id=tenant_id,
                                               notice_id=notice_id) as notice:
            with conn.cursor() as cur:
                # Existing lineage -> notice ordering, then the claim and
                # parent commit gate. Never parent -> child lock upgrading.
                cur.execute('SELECT payload_ref, state, claimant FROM spine.outbox '
                            'WHERE tenant_id=%s AND outbox_id=%s FOR UPDATE',
                            (tenant_id, outbox_id))
                current=cur.fetchone()
                if (current is None or current[1:] != ('claimed', claimant)
                        or _notice_of(current[0], outbox_id) != notice_id):
                    raise EpochStale('The dispatch claim changed before preparation.')
                lock_hold_cards(cur, tenant_id=tenant_id, card_ids=[notice['card_id']])
                lock_correction_freeze(cur, tenant_id)
            epoch=_proceed_to_wire(conn, tenant_id=tenant_id, outbox_id=outbox_id,
                                   claimant=claimant, owned=True)
            yield notice_id
            # Work may have taken time after the first fence. This read uses
            # a fresh READ COMMITTED snapshot and database wall clock after
            # all preparation waits, including row/trigger locks.
            fresh=_current_epoch(conn, tenant_id=tenant_id, notice_id=notice_id,
                                 allowed_states=('dispatching',))
            if _canonical(fresh) != _canonical(epoch):
                raise EpochStale('Dispatch authority changed during preparation.')
            with conn.cursor() as cur:
                cur.execute('SELECT lease_expires_at > clock_timestamp() FROM spine.outbox '
                            'WHERE tenant_id=%s AND outbox_id=%s AND state=\'executed\' '
                            'AND claimant=%s', (tenant_id, outbox_id, claimant))
                live=cur.fetchone()
                if live is None or not live[0]:
                    raise EpochStale('The dispatch lease expired during preparation.')
    except Exception:
        # Only after the owned transaction/savepoint has rolled back. An
        # executed row is never reset, and an old claimant cannot free a new
        # run_send attempt (each attempt has its own claimant identifier).
        _release(conn, tenant_id, outbox_id, claimant)
        raise


def recover_expired_claims(conn, *, tenant_id: str, limit: int = 100) -> int:
    """Bounded single-winner recovery of unconsumed notice claims only.

    A live preparation holds the row, so SKIP LOCKED never steals it. An
    expired dead process leaves a claimed row which returns to ordinary
    authorization validation. Existing executed history is never rewritten.
    """
    _assert_connection_contract(conn)
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError('Recovery batch size must be a positive integer.')
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT outbox_id FROM spine.outbox WHERE tenant_id=%s "
                    "AND side_effect_type='notice.dispatch' AND state='claimed' "
                    "AND lease_expires_at <= clock_timestamp() "
                    "ORDER BY lease_expires_at,outbox_id FOR UPDATE SKIP LOCKED LIMIT %s",
                    (tenant_id,limit))
        ids=[r[0] for r in cur.fetchall()]
        if not ids:
            return 0
        cur.execute("UPDATE spine.outbox SET state='pending',claimant=NULL,claimed_at=NULL,"
                    "lease_expires_at=NULL,claimed_epoch=NULL,attempt_count=attempt_count+1 "
                    "WHERE tenant_id=%s AND outbox_id=ANY(%s) AND state='claimed' "
                    "AND lease_expires_at <= clock_timestamp()", (tenant_id,ids))
        return cur.rowcount
'''
write('packages/spine/notify/dispatch.py',d)
s=base('packages/spine/notify/send.py')
s=s.replace('import os\n','import os\nimport uuid\n',1)
s=s.replace('    EpochStale, claim_for_send, proceed_to_wire, verify_hold_epoch)', '    EpochStale, claim_for_send, proceed_to_wire, verify_hold_epoch,\n    dispatch_preparation, _assert_connection_contract)')
a=s.index('    claim_for_send(conn',s.index('def run_send('));b=s.index('    # ④b the wire',a)
part=s[a:b]
old='''    proceed_to_wire(conn, tenant_id=tenant_id, outbox_id=outbox_id,
                    claimant=claimant)

'''
assert old in part
before,after=part.split(old,1)
part='''    # A reused worker label must not let an expired attempt release or
    # consume a later attempt that happens to run in the same process.
    claimant = f"{claimant}/{uuid.uuid4()}"
'''+before+'''    with dispatch_preparation(conn, tenant_id=tenant_id, outbox_id=outbox_id,
                              claimant=claimant):
'''+''.join('    '+line if line.strip() else line for line in after.splitlines(keepends=True))
s=s[:a]+part+s[b:]
# The provider boundary stays outside preparation. The existing drive's live
# consent/artifact checks remain and recovery uses the same drive.
s+='''

def continue_dispatching(conn, *, tenant_id: str, adapter,
                         email_adapter=None, limit: int = 100) -> list[dict]:
    """Regular-worker continuation of recorded initial fan-out.

    Completion here is the initial dispatch lifecycle only. Queued quiet-hour
    work, unavailable adapters, suppression and ambiguity retain their own
    responsibilities; notice_active never claims receipt or comprehension.
    """
    _assert_connection_contract(conn)
    if isinstance(limit, bool) or not isinstance(limit,int) or limit < 1:
        raise ValueError('Recovery batch size must be a positive integer.')
    with conn.cursor() as cur:
        assert_session_tenant(cur,tenant_id)
        cur.execute("SELECT notice_id FROM spine.notices WHERE tenant_id=%s "
                    "AND state='dispatching' ORDER BY created_at,notice_id LIMIT %s",
                    (tenant_id,limit))
        notices=[str(r[0]) for r in cur.fetchall()]
    results=[]
    for notice_id in notices:
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT count(*) FILTER (WHERE state='sending'), "
                            "count(*) FILTER (WHERE state='queued' AND "
                            "(deferred_until IS NULL OR deferred_until <= clock_timestamp())) "
                            "FROM spine.delivery_projections WHERE tenant_id=%s AND notice_id=%s",
                            (tenant_id,notice_id))
                sending,due=cur.fetchone()
            if not sending and not due:
                # This path makes no provider call. A newly thrown freeze
                # cannot prevent recording completion of already finished
                # attempts. The compare-and-set retains every delivery row.
                _activate(conn,tenant_id=tenant_id,notice_id=notice_id)
                results.append({'notice_id':notice_id,'continued':'notice_active'})
            else:
                out=resume_send(conn,tenant_id=tenant_id,notice_id=notice_id,
                                adapter=adapter,email_adapter=email_adapter)
                if sending:
                    out['unresolved_sending']=sending
                results.append(out)
        except (EpochStale,ValueError) as exc:
            results.append({'notice_id':notice_id,'refused':str(exc)})
    return results
'''
write('packages/spine/notify/send.py',s)
w=base('packages/spine/worker.py')
pos=w.index('def _dispatch(');tail=w[pos:]
tail=tail.replace('    armed = _arm_approved(conn, tenant_id=tenant_id)', '''    from packages.spine.notify.dispatch import recover_expired_claims
    from packages.spine.notify.send import continue_dispatching
    reclaimed = recover_expired_claims(conn, tenant_id=tenant_id)
    armed = _arm_approved(conn, tenant_id=tenant_id)''',1)
tail=tail.replace('    released = release_deferred(conn, tenant_id=tenant_id, adapter=adapter)', '''    continued = continue_dispatching(conn, tenant_id=tenant_id, adapter=adapter)
    released = release_deferred(conn, tenant_id=tenant_id, adapter=adapter)''',1)
tail=tail.replace('            "released": released}', '            "released": released, "reclaimed": reclaimed, "continued": continued}',1)
w=w[:pos]+tail
write('packages/spine/worker.py',w)
(HERE/'candidate-inputs.json').write_text(json.dumps(inputs,indent=2)+'\n')
print('Three-source owned-transaction/reaper/continuation first candidate prepared; not frozen.')
