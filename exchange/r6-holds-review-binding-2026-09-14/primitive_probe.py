"""Diagnostic of existing direct primitive ordering, separate from route claims."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from threading import Barrier
import sys

def probe(case):
    card,first,path=case._fixture('stale_resolve')
    second=case._task(card,kind='second-direct-clock')
    before=Barrier(2);after=Barrier(2)
    class Cursor:
        def __init__(self,cur):self.cur=cur
        def __getattr__(self,name):return getattr(self.cur,name)
        def execute(self,sql,params=None):
            special='UPDATE spine.cards c SET stale_pending = false' in sql
            if special:before.wait(timeout=4)
            result=self.cur.execute(sql,params)
            if special:after.wait(timeout=4)
            return result
    class Connection:
        def __init__(self,c):self.c=c
        def transaction(self):return self.c.transaction()
        @contextmanager
        def cursor(self):
            with self.c.cursor() as cur:yield Cursor(cur)
    def resolve(task):
        with case._connection() as c:
            sys.modules['packages.spine.escalation'].resolve_stale_task(Connection(c),
                tenant_id=case.tenant,task_id=task,actor_ref='fictional-seat',reason='Answered this independent task.')
    with ThreadPoolExecutor(max_workers=2) as pool:
        a=pool.submit(resolve,first);b=pool.submit(resolve,second)
        a.result(timeout=8);b.result(timeout=8)
    return case.conn.execute('SELECT stale_pending,(SELECT count(*) FROM spine.escalation_tasks WHERE card_id=%s AND resolved_at IS NULL) FROM spine.cards WHERE card_id=%s',
                             (card,card)).fetchone()
