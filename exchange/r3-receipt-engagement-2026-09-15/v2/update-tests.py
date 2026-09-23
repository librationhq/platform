from pathlib import Path
p=Path(__file__).parent/'files/packages/spine/tests/test_fold_receipts.py'
s=p.read_text().replace('from concurrent.futures import ThreadPoolExecutor','from concurrent.futures import ThreadPoolExecutor\nfrom contextlib import contextmanager')
s=s.replace('FoldBinding, FoldOutcomeWriteFailed, record_outcome, resolve_fold_receipt)', 'FoldBinding, FoldOutcomeWriteFailed, FOLD_OUTCOME_SQLSTATE, resolve_fold_receipt)')
def replace_method(name,text):
    global s
    start=s.index('    def '+name+'(')
    end=s.find('\n    def ',start+5)
    if end<0:end=len(s)
    s=s[:start]+text.rstrip()+'\n'+s[end:]
replace_method('test_equal_unrelated_event_cannot_be_attached_and_receipt_fault_rolls_back', '''    def test_equal_unrelated_event_cannot_be_attached_and_receipt_fault_rolls_back(self):
        a=self.stage()
        fold.fold_staging(self.conn,tenant_id=self.tenant)
        first=self.result(a)['event_id']
        b=self.stage()
        with self.assertRaises(psycopg.Error):
            self.conn.execute('INSERT INTO spine.event_staging_outcomes(tenant_id,staging_id,event_id) '
                              'VALUES(%s,%s,%s)',(self.tenant,b.staging_id,first))
        with self.outcome_fault(),self.assertRaises(FoldOutcomeWriteFailed):
            fold.fold_staging(self.conn,tenant_id=self.tenant)
        self.assertEqual(self.count('events'),1)
        self.assertEqual(self.count('event_staging_outcomes'),1)
        self.assertEqual(self.count('staging_quarantine'),0)
        self.assertEqual(self.result(b),{'status':'pending'})
''')
replace_method('test_quarantine_receipt_fault_rolls_back_original_source','''    def test_quarantine_receipt_fault_rolls_back_original_source(self):
        b=self.stage(literal='notice.approved',actor=None)
        with self.outcome_fault(),self.assertRaises(FoldOutcomeWriteFailed):
            fold.fold_staging(self.conn,tenant_id=self.tenant)
        self.assertEqual(self.count('staging_quarantine'),0)
        self.assertEqual(self.count('event_staging_outcomes'),0)
        self.assertEqual(self.result(b),{'status':'pending'})
''')
replace_method('test_fold_first_keeps_observed_actor_when_later_raw_edit_waits','''    def test_fold_first_keeps_observed_actor_when_later_raw_edit_waits(self):
        b=self.stage();entered=threading.Event();release=threading.Event()
        class PausedCursor(psycopg.Cursor):
            def execute(cursor,query,*args,**kwargs):
                result=super().execute(query,*args,**kwargs)
                if isinstance(query,str) and query.startswith('INSERT INTO spine.events '):
                    entered.set()
                    if not release.wait(8):raise AssertionError('Fixture release was not signalled')
                return result
        with self.connection() as worker,self.connection() as writer,ThreadPoolExecutor(max_workers=2) as pool:
            worker.cursor_factory=PausedCursor
            f1=pool.submit(fold.fold_staging,worker,tenant_id=self.tenant)
            self.assertTrue(entered.wait(8))
            f2=pool.submit(writer.execute,'UPDATE spine.event_staging SET payload=%s '
                'WHERE staging_id=%s',(json.dumps({'_actor':{'type':'human','ref':'operator.later'}}),b.staging_id))
            try:self._wait_lock(writer.info.backend_pid)
            finally:release.set()
            self.assertEqual(f1.result(timeout=8),{'sealed':1,'quarantined':0})
            f2.result(timeout=8)
        self.assertEqual(self.result(b)['status'],'sealed')
        self.assertEqual(self.result(replace(b,actor={'type':'human','ref':'operator.later'})),
                         {'status':'unavailable'})
''')
s=s.replace('with self.assertRaises(FoldOutcomeWriteFailed),self.conn.transaction():\n                    eid=', 'with self.assertRaises(psycopg.Error),self.conn.transaction():\n                    eid=')
s=s.replace('                    with self.conn.cursor() as cur:\n                        record_outcome(cur,tenant_id=self.tenant,staging_id=b.staging_id,event_id=eid)', '''                    self.conn.execute('INSERT INTO spine.event_staging_outcomes(tenant_id,staging_id,event_id) '
                        'VALUES(%s,%s,%s)',(self.tenant,b.staging_id,eid))''')
s=s.replace('from unittest.mock import patch\n','')
s+='''
    @contextmanager
    def outcome_fault(self,sqlstate='P0001'):
        assert sqlstate in {'P0001','57014'}
        name='fixture_fold_fault_'+uuid4().hex
        self.owner.execute(f"CREATE FUNCTION spine.{name}() RETURNS trigger LANGUAGE plpgsql AS $$ "
            f"BEGIN RAISE EXCEPTION 'Fictional receipt failure' USING ERRCODE='{sqlstate}'; END $$")
        self.owner.execute(f'CREATE TRIGGER {name} BEFORE INSERT ON spine.event_staging_outcomes '
                           f'FOR EACH ROW EXECUTE FUNCTION spine.{name}()')
        try:yield
        finally:
            self.owner.execute(f'DROP TRIGGER {name} ON spine.event_staging_outcomes')
            self.owner.execute(f'DROP FUNCTION spine.{name}()')
'''
assert 'record_outcome' not in s
p.write_text(s)
