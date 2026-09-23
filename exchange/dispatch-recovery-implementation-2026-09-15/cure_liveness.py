"""Narrow unfrozen candidate cure after the preserved >100-item red witness."""
import ast
from pathlib import Path
b=Path(__file__).resolve().parent/'files/packages/spine'
p=b/'notify/send.py';s=p.read_text()
a=s.index('def continue_dispatching(');z=s.index('\ndef _begin_delivery(',a)
s=s[:a]+'''def continue_dispatching(conn, *, tenant_id: str, limit: int = 100) -> list[dict]:
    """Finish only activation-ready initial dispatches.

    release_deferred remains the regular worker's one queued-delivery driver.
    A completed release becomes eligible on the next beat. Sending-only and
    due-queued notices cannot consume this completion budget or starve a
    later ready notice. Their rows and responsibility remain unchanged.
    """
    _assert_connection_contract(conn)
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError('Recovery batch size must be a positive integer.')
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT n.notice_id FROM spine.notices n WHERE n.tenant_id=%s "
            "AND n.state='dispatching' AND NOT EXISTS ("
            "SELECT 1 FROM spine.delivery_projections d WHERE d.tenant_id=n.tenant_id "
            "AND d.notice_id=n.notice_id AND (d.state='sending' OR "
            "(d.state='queued' AND (d.deferred_until IS NULL OR "
            "d.deferred_until<=clock_timestamp())))) "
            "ORDER BY n.created_at,n.notice_id LIMIT %s", (tenant_id, limit))
        notices=[str(row[0]) for row in cur.fetchall()]
    results=[]
    for notice_id in notices:
        try:
            activated=_activate(conn, tenant_id=tenant_id, notice_id=notice_id)
            results.append({'notice_id':notice_id, 'continued':
                            'notice_active' if activated else 'dispatching'})
        except (EpochStale, ValueError) as exc:
            results.append({'notice_id':notice_id, 'refused':str(exc)})
    return results

''' +s[z:]
a=s.index('def reconcile_dispatch_receipts(');z=s.index('\ndef dispatch_recovery_debt(',a)
old=ast.parse(s[a:z]).body[0]
loop=next(node for node in old.body if isinstance(node,ast.For))
class ToReturn(ast.NodeTransformer):
    def visit_Expr(self,node):
        if isinstance(node.value,ast.Call) and ast.unparse(node.value.func)=='results.append':
            return ast.Return(value=node.value.args[0])
        return node
    def visit_Continue(self,node):return ast.Return(value=None)
# A results.append always preceded the old continue. Remove only that now
# unreachable second return; the body predicates and SQL are retained.
body=[ToReturn().visit(node) for node in loop.body]
def clean(nodes):
    out=[]
    for node in nodes:
        if isinstance(node,ast.Return) and node.value is None and out and isinstance(out[-1],ast.Return):continue
        for field in ('body','orelse'):
            if hasattr(node,field):setattr(node,field,clean(getattr(node,field)))
        out.append(node)
    return out
body=clean(body)
helper=ast.FunctionDef(name='_reconcile_dispatch_receipt',
    args=ast.parse('def f(conn, *, tenant_id: str, outbox_id: str): pass').body[0].args,
    body=[ast.Expr(value=ast.Constant(value='Consume one exact producer-bound fold outcome; preserve blocked work.')),
          ast.ImportFrom(module='packages.spine.store.fold_receipts',names=[ast.alias(name='FoldBinding'),ast.alias(name='resolve_fold_receipt')],level=0),
          ast.Expr(value=ast.Call(func=ast.Name(id='_assert_connection_contract',ctx=ast.Load()),args=[ast.Name(id='conn',ctx=ast.Load())],keywords=[]))]+body,
    decorator_list=[],returns=None,type_params=[])
withnode=next(n for n in helper.body if isinstance(n,ast.With))
withnode.body.insert(0,ast.parse('assert_session_tenant(cur,tenant_id)').body[0])
helper=ast.fix_missing_locations(helper)
helper_text=ast.unparse(helper)+'\n\n'
new='''def reconcile_dispatch_receipts(conn, *, tenant_id: str, limit: int = 100) -> dict:
    """Progress past blocked history, without calling it acknowledged.

    Keyset pages use an entry ordering watermark. No cursor is persisted and
    no blocked operation is changed. limit bounds successful acknowledgments,
    not scanned work or runtime; late concurrent entries can wait for another
    sweep. Every selected row contributes exactly one observed category.
    Memory holds at most one 100-row page and limit acknowledged identities.
    These are initial-work facts, never delivery/read/protective completion.
    """
    _assert_connection_contract(conn)
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError('Recovery batch size must be a positive integer.')
    result={'scanned':0, 'not_acquired':0, 'pending':0, 'quarantined':0,
            'unavailable':0, 'incomplete':0, 'acknowledged':0,
            'acknowledged_outbox_ids':[]}
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT created_at,outbox_id FROM spine.outbox WHERE tenant_id=%s "
                    "AND side_effect_type='notice.dispatch' AND state='executed' "
                    "ORDER BY created_at DESC,outbox_id DESC LIMIT 1", (tenant_id,))
        watermark=cur.fetchone()
    if watermark is None:
        return result
    cursor=None
    while result['acknowledged'] < limit:
        query=("SELECT created_at,outbox_id FROM spine.outbox WHERE tenant_id=%s "
               "AND side_effect_type='notice.dispatch' AND state='executed' "
               "AND (created_at,outbox_id)<=(%s,%s)")
        params=[tenant_id,*watermark]
        if cursor is not None:
            query += " AND (created_at,outbox_id)>(%s,%s)"
            params.extend(cursor)
        query += " ORDER BY created_at,outbox_id LIMIT 100"
        with conn.cursor() as cur:
            cur.execute(query,params)
            page=cur.fetchall()
        if not page:
            break
        for created_at,outbox_id in page:
            cursor=(created_at,outbox_id)
            result['scanned'] += 1
            outcome=_reconcile_dispatch_receipt(conn, tenant_id=tenant_id,
                                                outbox_id=str(outbox_id))
            if outcome is None:
                category='not_acquired'
            elif outcome['proof']=='sealed':
                category=('acknowledged' if outcome['handoff']=='acknowledged'
                          else 'incomplete')
            else:
                category=outcome['proof']
            result[category] += 1
            if category=='acknowledged':
                result['acknowledged_outbox_ids'].append(str(outbox_id))
                if result['acknowledged']==limit:
                    break
    return result

'''
s=s[:a]+helper_text+new+s[z:]
ast.parse(s);p.write_text(s)
p=b/'worker.py';s=p.read_text().replace('continue_dispatching(conn, tenant_id=tenant_id, adapter=adapter)','continue_dispatching(conn, tenant_id=tenant_id)');p.write_text(s)
p=b/'tests/test_dispatch_recovery.py';s=p.read_text()
s=s.replace('send.continue_dispatching(self.conn,tenant_id=T,adapter=fresh)','send.continue_dispatching(self.conn,tenant_id=T)')
s=s.replace('outputs=send.continue_dispatching(self.conn,tenant_id=T,adapter=adapter)\n        output=next(x for x in outputs if x[\'notice_id\']==item[1])\n        self.assertEqual(output[\'unresolved_sending\'],1)',"outputs=send.continue_dispatching(self.conn,tenant_id=T)\n        self.assertNotIn(item[1],[x['notice_id'] for x in outputs])\n        self.assertGreaterEqual(send.dispatch_recovery_debt(self.conn,tenant_id=T)['sending'],1)")
s=s.replace("        rows=send.reconcile_dispatch_receipts(self.conn,tenant_id=T)\n        return next((row for row in rows if row['outbox_id']==item[2]),None)","        return send._reconcile_dispatch_receipt(self.conn,tenant_id=T,outbox_id=item[2])")
ast.parse(s);p.write_text(s)
print('Activation-ready filtering and watermark-paged receipt accounting prepared.')
