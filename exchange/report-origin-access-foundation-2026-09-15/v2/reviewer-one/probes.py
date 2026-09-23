"""Independent ancestry v2 witnesses; fictional component data only."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout
import hashlib
import json
from pathlib import Path
import socket
import sys
import time
import unittest
from uuid import uuid4

import psycopg
import run_env as env
from packages.spine.tests import test_report_origin as origin_fixture
from packages.spine.tests import test_report_visits as visit_fixture
from packages.spine.store.envelope import shred_envelope

observations={}

class IndependentAncestry(unittest.TestCase):
    setUpClass=classmethod(origin_fixture.ReportOrigin.setUpClass.__func__)
    tearDownClass=classmethod(origin_fixture.ReportOrigin.tearDownClass.__func__)
    setUp=origin_fixture.ReportOrigin.setUp
    tearDown=origin_fixture.ReportOrigin.tearDown
    report=origin_fixture.ReportOrigin.report
    run_copy=origin_fixture.ReportOrigin.run_copy
    evidence=origin_fixture.ReportOrigin.evidence
    app=origin_fixture.ReportOrigin.app

    def card(self):
        return str(self.conn.execute('INSERT INTO spine.cards(tenant_id) VALUES(%s) RETURNING card_id',
                                     (self.tenant,)).fetchone()[0])

    def move(self, report, card, conn=None):
        (conn or self.conn).execute('UPDATE spine.reports SET card_id=%s WHERE tenant_id=%s AND report_id=%s',
                                    (card,self.tenant,report))

    def edges(self, report):
        return {str(r[0]) for r in self.conn.execute('SELECT card_id FROM spine.report_card_ancestry '
                    'WHERE tenant_id=%s AND report_id=%s',(self.tenant,report))}

    def shred(self, card):
        dek=str(self.conn.execute('INSERT INTO spine.dek_registry(tenant_id,card_id,person_ref,data_class,'
            "wrapped_dek,salt_commitment) VALUES(%s,%s,'anonymous','report_content','\\x01','\\x02') RETURNING dek_id",
            (self.tenant,card)).fetchone()[0])
        shred_envelope(self.conn,tenant_id=self.tenant,dek_id=dek)

    def blocked(self, owner, waiter):
        deadline=time.monotonic()+3
        while time.monotonic()<deadline:
            if self.conn.execute('SELECT %s=ANY(pg_blocking_pids(%s))',
                (owner.info.backend_pid,waiter.info.backend_pid)).fetchone()[0]:return
            time.sleep(.01)
        self.fail('The actual expected blocking backend was not observed')

    def test_default_module_discovery_does_not_duplicate_imported_fixture_cases(self):
        loaded=unittest.defaultTestLoader.loadTestsFromModule(visit_fixture)
        own=unittest.defaultTestLoader.loadTestsFromTestCase(visit_fixture.ReportVisits)
        observations['discovery']={'default_module':loaded.countTestCases(),'own_class':own.countTestCases()}
        self.assertEqual(loaded.countTestCases(),own.countTestCases(),
                         'Import the fixture module, not its TestCase class into the discoverable module')

    def test_missing_intermediate_card_withholds_before_refused_commit_then_rollback_restores(self):
        rid,birth=self.report(); middle=self.card(); last=self.card(); target=self.card()
        self.move(rid,middle);self.move(rid,last);self.run_copy(target,['report:'+rid])
        self.assertFalse(self.evidence(target)[0][0])
        self.conn.execute('BEGIN')
        self.conn.execute('DELETE FROM spine.cards WHERE card_id=%s',(middle,))
        self.assertEqual(self.evidence(target),[(True,None,None)])
        with self.assertRaises(psycopg.errors.ForeignKeyViolation) as error:self.conn.execute('COMMIT')
        self.conn.execute('ROLLBACK')
        observations['missing_card']={'pending_delete_withheld':True,'commit_sqlstate':error.exception.sqlstate}
        self.assertFalse(self.evidence(target)[0][0])
        self.assertEqual(self.edges(rid),{birth,middle,last})

    def test_repeatable_read_move_wait_refuses_newer_row_and_records_no_phantom_visit(self):
        rid,birth=self.report(); middle=self.card(); last=self.card()
        with self.app() as winner,self.app() as stale:
            stale.execute('BEGIN ISOLATION LEVEL REPEATABLE READ')
            stale.execute('SELECT card_id FROM spine.reports WHERE report_id=%s',(rid,)).fetchone()
            winner.execute('BEGIN');self.move(rid,middle,winner)
            def losing_move():
                try:self.move(rid,last,stale);return 'committed'
                except psycopg.Error as exc:return exc.sqlstate
            with ThreadPoolExecutor(1) as pool:
                f=pool.submit(losing_move)
                try:self.blocked(winner,stale)
                finally:winner.execute('COMMIT')
                self.assertEqual(f.result(timeout=7),'40001')
            stale.execute('ROLLBACK')
        self.assertEqual(self.edges(rid),{birth,middle})
        observations['stale_move']={'sqlstate':'40001','phantom_last_edge':False}

    def test_outer_rollback_removes_copy_and_every_transient_move(self):
        rid,birth=self.report(); middle=self.card(); last=self.card(); target=self.card()
        self.run_copy(target,['report:'+rid])
        with self.app() as app:
            app.execute('BEGIN')
            self.move(rid,middle,app); self.run_copy(target,['report:'+rid],conn=app)
            self.move(rid,last,app);app.execute('ROLLBACK')
        self.assertEqual(self.edges(rid),{birth})
        self.report(card=middle)  # The real shred must erase actual fictional content.
        self.shred(middle)
        self.assertEqual(len(self.evidence(target)),1)
        self.assertFalse(self.evidence(target)[0][0])

    def test_two_report_swap_retains_both_histories_and_withholds_mixed_copy(self):
        left,a=self.report();right,b=self.report();target=self.card()
        self.run_copy(target,['report:'+left.upper(),'report:'+right,'report:'+left])
        with self.app() as app:
            app.execute('UPDATE spine.reports SET card_id=CASE WHEN report_id=%s THEN %s::uuid ELSE %s::uuid END '
                        'WHERE tenant_id=%s AND report_id=ANY(%s::uuid[])',(left,b,a,self.tenant,[left,right]))
        self.assertEqual(self.edges(left),{a,b});self.assertEqual(self.edges(right),{a,b})
        self.shred(a)
        self.assertEqual(self.evidence(target),[(True,None,None)])

    def test_failed_savepoint_leaves_current_report_and_ancestry_insert_only(self):
        rid,birth=self.report();middle=self.card();target=self.card()
        with self.app() as app,app.transaction():
            try:
                with app.transaction():
                    self.move(rid,middle,app)
                    app.execute('UPDATE spine.reports SET origin_card_id=%s WHERE report_id=%s',(middle,rid))
            except psycopg.errors.CheckViolation:pass
            self.run_copy(target,['report:'+rid],conn=app)
            with self.assertRaises(psycopg.errors.InsufficientPrivilege),app.transaction():
                app.execute('DELETE FROM spine.report_card_ancestry WHERE report_id=%s',(rid,))
        self.assertEqual(self.edges(rid),{birth})
        self.report(card=middle)  # The real shred must erase actual fictional content.
        self.shred(middle)
        self.assertFalse(self.evidence(target)[0][0])

    def test_legacy_moves_and_direct_observation_never_supply_unknown_origin(self):
        tenant='00000000-0000-4000-8000-00000000a131'
        rid='00000000-0000-4000-8000-00000000c131'
        target='00000000-0000-4000-8000-00000000b131'
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)",(tenant,))
        last=str(self.conn.execute('INSERT INTO spine.cards(tenant_id) VALUES(%s) RETURNING card_id',(tenant,)).fetchone()[0])
        with self.app() as app:
            app.execute("SELECT set_config('app.tenant_id',%s,false)",(tenant,))
            app.execute('UPDATE spine.reports SET card_id=%s WHERE report_id=%s',(last,rid))
            app.execute('INSERT INTO spine.report_card_ancestry(tenant_id,report_id,card_id) VALUES(%s,%s,%s) '
                        'ON CONFLICT DO NOTHING',(tenant,rid,last))
        self.assertEqual(self.conn.execute('SELECT origin_card_id FROM spine.reports WHERE report_id=%s',(rid,)).fetchone(),(None,))
        self.assertEqual(self.evidence(target),[(True,None,None)]*3)

selected=unittest.defaultTestLoader.loadTestsFromTestCase(IndependentAncestry)
hashes=dict(env.hashes)
for module in tuple(sys.modules.values()):
    filename=getattr(module,'__file__',None)
    if filename:
        p=Path(filename).resolve()
        if p.is_relative_to(env.ROOT) and p.suffix=='.py':hashes[str(p.relative_to(env.ROOT))]=env.sha(p)
(env.record/'inputs.json').write_text(json.dumps({'hashes':hashes,'migrations':[str(p.relative_to(env.ROOT)) for p in env.db_util.MIGRATIONS]},indent=2)+'\n')
(env.record/'runtime-sources.json').write_text(json.dumps({n:{'path':str(p.relative_to(env.ROOT)),'sha256':env.sha(p)} for n,p in env.sources.items()},indent=2)+'\n')
start=time.monotonic();result=None;preflight=False
try:
    assert not env.present(),'Assigned worker occupied'
    with socket.socket() as sock:sock.bind(('127.0.0.1',env.PORT))
    assert env.docker('image','inspect',env.IMAGE,'--format','{{.Id}}').stdout.strip()==env.IMAGE
    preflight=True;env.events.append('Absence, port and exact local image verified')
    with (env.record/'pg.txt').open('w') as stream,redirect_stdout(stream):
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(selected)
finally:
    env.remove();absent=not env.present() if preflight else None
    unchanged=all(env.sha(env.ROOT/n)==h for n,h in hashes.items())
    summary={'tests':result.testsRun if result else None,'failures':len(result.failures) if result else None,
        'errors':len(result.errors) if result else None,'observations':observations,'seconds':time.monotonic()-start,
        'python':sys.version,'owned_worker':env.NAME,'label':env.LABEL,'container_absent':absent,
        'all_inputs_unchanged':unchanged,'events':env.events,'scope':'Own historical component probes, not current deployment or HTTP authority.'}
    (env.record/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2));assert unchanged
sys.exit(0 if result and result.wasSuccessful() else 1)
