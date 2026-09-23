"""Fictional real-PG witnesses for insertion identity and read-time ancestry.

The parent harness owns one isolated database; no provider or HTTP is used.
"""
import json
from concurrent.futures import ThreadPoolExecutor
import time
import unittest
import uuid

import psycopg

from packages.spine.tests import db_util
from packages.spine.intake.intake import intake_report
from packages.spine.store.envelope import shred_envelope


class ReportOrigin(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()

    @classmethod
    def tearDownClass(cls):
        db_util.stop_db()

    def setUp(self):
        self.tenant = str(uuid.uuid4())
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.conn.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) "
                          "VALUES(%s,%s,'Origin Campus',true)",
                          (self.tenant, 'origin-'+self.tenant))
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))

    def tearDown(self):
        self.conn.close()

    def report(self, *, conn=None, report_id=None, card=None):
        conn = conn or self.conn
        if card is None:
            card = str(conn.execute("INSERT INTO spine.cards(tenant_id) VALUES(%s) "
                                    "RETURNING card_id", (self.tenant,)).fetchone()[0])
        row = conn.execute(
            "INSERT INTO spine.reports(report_id,tenant_id,card_id,source_channel,"
            "verification_tier,content_text,provenance,intake_priority) VALUES(%s,%s,%s,'member_web',"
            "'unverified','fictional source text','{}','normal') RETURNING report_id",
            (report_id or str(uuid.uuid4()), self.tenant, card)).fetchone()
        return str(row[0]), str(card)

    def run_copy(self, card, refs, *, conn=None):
        return (conn or self.conn).execute(
            "INSERT INTO spine.ai_runs(tenant_id,card_id,step,model_id,model_version,"
            "prompt_hash,input_refs,output,source_refs) VALUES(%s,%s,'u1','fixture',"
            "'fixture','\\x01','[]','{\"paraphrase\":\"fictional derived text\"}',%s) "
            "RETURNING run_id", (self.tenant, card, json.dumps(refs))).fetchone()[0]

    def evidence(self, card):
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_console_reader')
            return self.conn.execute(
                'SELECT evidence_withheld,claim,prompt_hash FROM console.card_evidence '
                'WHERE card_id=%s', (card,)).fetchall()

    def test_repoint_after_actual_shred_remains_withheld(self):
        # Real producer creates envelope and report, then real shred destroys it.
        made = intake_report(self.conn, tenant_id=self.tenant,
                              source_channel='member_web', verification_tier='unverified',
                              content_text='fictional origin words',
                              reporter_ref='origin@example.edu', intake_priority='normal',
                              provenance={'source':'member_web','chain':[]})
        rid, old = made['report_id'], made['card_id']
        _, current = self.report()
        self.run_copy(current, ['report:'+rid])
        self.assertEqual(self.evidence(current)[0][0], False)
        dek = str(self.conn.execute('SELECT dek_id FROM spine.dek_registry WHERE '
                                   'tenant_id=%s AND card_id=%s',
                                   (self.tenant, old)).fetchone()[0])
        shred_envelope(self.conn, tenant_id=self.tenant, dek_id=dek)
        self.assertEqual(self.evidence(current), [(True, None, None)])
        self.conn.execute('UPDATE spine.reports SET card_id=%s WHERE report_id=%s',
                          (current, rid))
        self.assertEqual(self.evidence(current), [(True, None, None)])

    def test_deleted_report_identity_cannot_be_reborn(self):
        rid, card = self.report()
        self.run_copy(card, ['report:'+rid])
        self.conn.execute('DELETE FROM spine.reports WHERE report_id=%s', (rid,))
        self.assertEqual(self.evidence(card), [(True, None, None)])
        with self.assertRaises(psycopg.Error):
            self.report(report_id=rid, card=card)
        self.assertEqual(self.evidence(card), [(True, None, None)])

    def test_missing_source_reference_cannot_acquire_a_later_report(self):
        _, card = self.report()
        missing = str(uuid.uuid4())
        self.run_copy(card, ['report:'+missing])
        self.assertEqual(self.evidence(card), [(True, None, None)])

        with self.assertRaises(psycopg.Error):
            self.report(report_id=missing, card=card)
        self.assertEqual(self.evidence(card), [(True, None, None)])

    def app(self):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        conn.execute('SET ROLE spine_app')
        conn.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
        conn.execute("SET statement_timeout='6s'")
        return conn

    def test_app_birth_copy_and_reserved_ids_are_not_a_read_grant(self):
        with self.app() as app:
            rid, card = self.report(conn=app)
            self.run_copy(card, ['report:'+rid], conn=app)
            self.assertFalse(self.evidence(card)[0][0])
            for sql in ('SELECT * FROM spine.report_identity_reservations',
                        'UPDATE spine.report_identity_reservations SET report_id=report_id',
                        'DELETE FROM spine.report_identity_reservations',
                        'TRUNCATE spine.report_identity_reservations'):
                with self.subTest(sql=sql), self.assertRaises(psycopg.errors.InsufficientPrivilege):
                    app.execute(sql)
            reserved = str(uuid.uuid4())
            app.execute('INSERT INTO spine.report_identity_reservations(tenant_id,report_id) '
                        'VALUES(%s,%s)', (self.tenant, reserved))
            self.run_copy(card, ['report:'+reserved], conn=app)
            self.assertIn((True, None, None), self.evidence(card))
            with self.assertRaises(psycopg.errors.UniqueViolation):
                self.report(conn=app, report_id=reserved, card=card)

    def test_malformed_duplicate_canonical_and_mixed_ancestry(self):
        rid, card = self.report()
        good = 'report:'+rid
        variants = [[good, good], ['report:{'+rid.upper()+'}'], [good, 'bad'],
                    [good, None], [good, {'report':rid}], [], {}, None, 2,
                    ['report: not-a-uuid'], ['taxonomy:'+rid]]
        with self.app() as app:
            for refs in variants:
                with self.subTest(refs=refs):
                    _, target = self.report()
                    self.run_copy(target, refs, conn=app)
                    self.assertEqual(self.evidence(target)[0][0], refs not in variants[:2])
        self.run_copy(card, [good])
        self.conn.execute("UPDATE spine.reports SET shield_level='elevated' WHERE report_id=%s", (rid,))
        self.assertEqual(self.evidence(card), [(True, None, None)])

    def test_foreign_reference_is_withheld_without_reservation_disclosure(self):
        foreign = str(uuid.uuid4())
        self.conn.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) '
                          "VALUES(%s,%s,'Other Origin Campus',true)", (foreign,foreign))
        fc = self.conn.execute('INSERT INTO spine.cards(tenant_id) VALUES(%s) RETURNING card_id',
                               (foreign,)).fetchone()[0]
        fr = str(self.conn.execute("INSERT INTO spine.reports(tenant_id,card_id,source_channel,"
             "verification_tier,content_text,provenance,intake_priority) VALUES(%s,%s,'member_web',"
             "'unverified','foreign fictional text','{}','normal') RETURNING report_id", (foreign,fc)).fetchone()[0])
        _, card = self.report()
        with self.app() as app:
            self.run_copy(card, ['report:'+fr], conn=app)
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                app.execute('INSERT INTO spine.report_identity_reservations(tenant_id,report_id) '
                            'VALUES(%s,%s)', (foreign,str(uuid.uuid4())))
            self.assertEqual(app.execute('SELECT report_id FROM spine.reports WHERE report_id=%s',
                                         (fr,)).fetchall(), [])
        self.assertEqual(self.evidence(card), [(True,None,None)])

    def test_origin_identity_mutations_and_replica_reuse_refuse(self):
        rid, card = self.report()
        _, other = self.report()
        for column,value in [('report_id',str(uuid.uuid4())), ('tenant_id',str(uuid.uuid4())),
                             ('origin_card_id',other), ('origin_card_id',None)]:
            with self.subTest(column=column,value=value), self.assertRaises(psycopg.errors.CheckViolation):
                self.conn.execute(f'UPDATE spine.reports SET {column}=%s WHERE report_id=%s', (value,rid))
        self.conn.execute('UPDATE spine.reports SET card_id=%s WHERE report_id=%s', (other,rid))
        self.assertEqual(str(self.conn.execute('SELECT origin_card_id FROM spine.reports '
                                              'WHERE report_id=%s', (rid,)).fetchone()[0]), card)
        for statement in ('UPDATE spine.report_identity_reservations SET report_id=report_id',
                          'DELETE FROM spine.report_identity_reservations',
                          'TRUNCATE spine.report_identity_reservations'):
            with self.subTest(statement=statement), self.assertRaises(psycopg.Error):
                self.conn.execute(statement)
        self.conn.execute('DELETE FROM spine.reports WHERE report_id=%s', (rid,))
        with self.conn.transaction():
            self.conn.execute('SET LOCAL session_replication_role=replica')
            with self.assertRaises(psycopg.errors.UniqueViolation), self.conn.transaction():
                self.report(report_id=rid,card=card)

    def test_nullable_birth_wrong_origin_and_wrong_parent_roll_back(self):
        rid, card = self.report()
        candidate_id = str(uuid.uuid4())
        for parent,origin in [(None,None), (card,str(uuid.uuid4())), (str(uuid.uuid4()),None)]:
            with self.subTest(parent=parent,origin=origin), self.assertRaises(psycopg.Error):
                self.conn.execute("INSERT INTO spine.reports(report_id,tenant_id,card_id,origin_card_id,"
                    "source_channel,verification_tier,content_text,provenance,intake_priority) "
                    "VALUES(%s,%s,%s,%s,'member_web','unverified','','{}','normal')",
                    (candidate_id,self.tenant,parent,origin))
        self.report(report_id=candidate_id,card=card)

    def test_copy_default_and_after_trigger_assigned_ids(self):
        _, card = self.report()
        with self.app() as app:
            default = app.execute("INSERT INTO spine.reports(tenant_id,card_id,source_channel,"
                "verification_tier,content_text,provenance,intake_priority) "
                "VALUES(%s,%s,'member_web','unverified','','{}','normal') RETURNING report_id,origin_card_id",
                (self.tenant,card)).fetchone()
            self.assertEqual(str(default[1]),card)
            copied = str(uuid.uuid4())
            # COPY FROM under forced RLS is an existing PostgreSQL refusal.
            with self.assertRaises(psycopg.errors.FeatureNotSupported):
                with app.cursor().copy('COPY spine.reports(report_id) FROM STDIN'):
                    pass
        # Maintenance COPY still executes the same insertion guards.
        with self.conn.cursor().copy('COPY spine.reports(report_id,tenant_id,card_id,source_channel,'
                                     'verification_tier,content_text,provenance,intake_priority) FROM STDIN') as copy:
            copy.write_row((copied,self.tenant,card,'member_web','unverified','','{}','normal'))
        self.assertEqual(str(self.conn.execute('SELECT origin_card_id FROM spine.reports WHERE report_id=%s',
                                              (copied,)).fetchone()[0]),card)
        # Fixture DDL is owned by the migration role. It runs AFTER our BEFORE
        # guard, changing the assigned UUID, not the birth card.
        actual = str(uuid.uuid4()); proposed = str(uuid.uuid4())
        self.conn.execute("CREATE FUNCTION spine.origin_fixture_assign_id() RETURNS trigger LANGUAGE plpgsql AS $$ "
                          f"BEGIN NEW.report_id='{actual}'; RETURN NEW; END $$")
        self.conn.execute('CREATE TRIGGER zz_origin_fixture BEFORE INSERT ON spine.reports '
                          'FOR EACH ROW EXECUTE FUNCTION spine.origin_fixture_assign_id()')
        try:
            assigned, _ = self.report(report_id=proposed,card=card)
            self.assertEqual(assigned,actual)
        finally:
            self.conn.execute('DROP TRIGGER zz_origin_fixture ON spine.reports')
            self.conn.execute('DROP FUNCTION spine.origin_fixture_assign_id()')
        self.report(report_id=proposed,card=card)  # unused proposed UUID was never reserved
        self.conn.execute('DELETE FROM spine.reports WHERE report_id=%s', (actual,))
        with self.assertRaises(psycopg.errors.UniqueViolation):
            self.report(report_id=actual,card=card)

    def test_late_before_trigger_card_change_refuses_atomically(self):
        _, card = self.report(); _, other = self.report(); rid=str(uuid.uuid4())
        self.conn.execute("CREATE FUNCTION spine.origin_fixture_change_card() RETURNS trigger LANGUAGE plpgsql AS $$ "
                          f"BEGIN NEW.card_id='{other}'; RETURN NEW; END $$")
        self.conn.execute('CREATE TRIGGER zz_origin_fixture BEFORE INSERT ON spine.reports '
                          'FOR EACH ROW EXECUTE FUNCTION spine.origin_fixture_change_card()')
        try:
            with self.assertRaises(psycopg.errors.CheckViolation): self.report(report_id=rid,card=card)
        finally:
            self.conn.execute('DROP TRIGGER zz_origin_fixture ON spine.reports')
            self.conn.execute('DROP FUNCTION spine.origin_fixture_change_card()')
        self.report(report_id=rid,card=card)

    def test_on_conflict_skip_does_not_reserve_a_non_inserted_id(self):
        rid,card=self.report()
        # Same actual row remains itself; the skipped INSERT must not fail in a
        # BEFORE reservation or rewrite its origin.
        row=self.conn.execute("INSERT INTO spine.reports(report_id,tenant_id,card_id,source_channel,"
            "verification_tier,content_text,provenance,intake_priority) "
            "VALUES(%s,%s,%s,'member_web','unverified','','{}','normal') "
            "ON CONFLICT(report_id) DO NOTHING RETURNING report_id", (rid,self.tenant,card)).fetchone()
        self.assertIsNone(row)
        self.assertEqual(str(self.conn.execute('SELECT origin_card_id FROM spine.reports '
                                              'WHERE report_id=%s',(rid,)).fetchone()[0]),card)

    def wait_locked(self, connection):
        pid=connection.info.backend_pid; until=time.monotonic()+4
        while time.monotonic()<until:
            row=self.conn.execute('SELECT wait_event_type FROM pg_stat_activity WHERE pid=%s',(pid,)).fetchone()
            if row and row[0]=='Lock': return
            time.sleep(.01)
        self.fail('Contender did not reach a real database lock wait')

    def test_copy_and_birth_concurrency_both_orders_and_rollbacks(self):
        _,card=self.report()
        for first in ('birth','copy'):
            for commit in (True,False):
                with self.subTest(first=first,commit=commit), self.app() as a, self.app() as b:
                    rid=str(uuid.uuid4()); a.execute('BEGIN')
                    if first=='birth': self.report(conn=a,report_id=rid,card=card)
                    else: self.run_copy(card,['report:'+rid],conn=a)
                    def contender():
                        try:
                            if first=='birth': self.run_copy(card,['report:'+rid],conn=b)
                            else: self.report(conn=b,report_id=rid,card=card)
                            return 'committed'
                        except psycopg.Error as exc: return exc.sqlstate
                    with ThreadPoolExecutor(1) as pool:
                        future=pool.submit(contender)
                        try: self.wait_locked(b)
                        finally: a.execute('COMMIT' if commit else 'ROLLBACK')
                        result=future.result(timeout=7)
                    self.assertEqual(result, '23505' if first=='copy' and commit else 'committed')
                    if first=='birth' and not commit:
                        with self.assertRaises(psycopg.errors.UniqueViolation):
                            self.report(report_id=rid,card=card)

    def test_repeatable_read_cannot_ignore_a_new_reservation(self):
        _,card=self.report(); rid=str(uuid.uuid4())
        with self.app() as stale:
            stale.execute('BEGIN ISOLATION LEVEL REPEATABLE READ')
            stale.execute('SELECT count(*) FROM spine.reports').fetchone()
            self.run_copy(card,['report:'+rid])
            try:
                with self.assertRaises(psycopg.errors.UniqueViolation):
                    self.report(conn=stale,report_id=rid,card=card)
            finally: stale.execute('ROLLBACK')

    def test_deleted_identity_and_new_id_update_cannot_cross(self):
        old,card=self.report(); pending,_=self.report(card=card)
        self.conn.execute('DELETE FROM spine.reports WHERE report_id=%s',(old,))
        with self.app() as app, self.assertRaises(psycopg.errors.CheckViolation):
            app.execute('UPDATE spine.reports SET report_id=%s WHERE report_id=%s',(old,pending))

    def test_outer_rollback_releases_uncommitted_reservation(self):
        rid=str(uuid.uuid4()); _,card=self.report()
        self.conn.execute('BEGIN')
        self.report(report_id=rid,card=card)

        self.run_copy(card,['report:'+rid])
        self.conn.execute('ROLLBACK')
        self.report(report_id=rid,card=card)

    def test_legacy_origins_stay_unknown_and_observed_ids_stay_reserved(self):
        tenant='00000000-0000-4000-8000-00000000a131'
        card='00000000-0000-4000-8000-00000000b131'
        rid='00000000-0000-4000-8000-00000000c131'
        missing='00000000-0000-4000-8000-00000000d131'
        self.assertIsNone(self.conn.execute('SELECT origin_card_id FROM spine.reports '
                                           'WHERE report_id=%s',(rid,)).fetchone()[0])
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)",(tenant,))
        self.assertEqual(self.evidence(card),[(True,None,None)]*3)
        with self.assertRaises(psycopg.errors.CheckViolation):
            self.conn.execute('UPDATE spine.reports SET origin_card_id=card_id WHERE report_id=%s',(rid,))
        self.conn.execute('DELETE FROM spine.reports WHERE report_id=%s',(rid,))
        for identity in (rid,missing):
            with self.subTest(identity=identity), self.assertRaises(psycopg.errors.UniqueViolation):
                self.conn.execute("INSERT INTO spine.reports(report_id,tenant_id,card_id,source_channel,"
                    "verification_tier,content_text,provenance,intake_priority) "
                    "VALUES(%s,%s,%s,'member_web','unverified','','{}','normal')",(identity,tenant,card))

    def test_raw_delete_and_reinsert_race_keeps_the_old_identity_reserved(self):
        for commit in (True,False):
            with self.subTest(commit=commit):
                rid,card=self.report()
                with psycopg.connect(db_util.DSN,autocommit=True) as maintenance, self.app() as birth:
                    maintenance.execute('BEGIN')
                    maintenance.execute('DELETE FROM spine.reports WHERE report_id=%s',(rid,))
                    def contender():
                        try: self.report(conn=birth,report_id=rid,card=card); return 'committed'
                        except psycopg.Error as exc: return exc.sqlstate
                    with ThreadPoolExecutor(1) as pool:
                        future=pool.submit(contender)
                        try: self.wait_locked(birth)
                        finally: maintenance.execute('COMMIT' if commit else 'ROLLBACK')
                        self.assertEqual(future.result(timeout=7),'23505')
                self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.reports WHERE report_id=%s',
                                                  (rid,)).fetchone()[0],0 if commit else 1)

    def test_stale_copy_snapshot_cannot_turn_missing_into_replacement(self):
        _,card=self.report(); rid=str(uuid.uuid4())
        with self.app() as stale:
            stale.execute('BEGIN ISOLATION LEVEL REPEATABLE READ')
            stale.execute('SELECT count(*) FROM spine.reports').fetchone()
            self.report(report_id=rid,card=card)
            try:
                with self.assertRaises(psycopg.errors.SerializationFailure):
                    self.run_copy(card,['report:'+rid],conn=stale)
            finally: stale.execute('ROLLBACK')
        self.assertEqual(self.evidence(card),[])

    def test_two_real_ancestors_keep_current_shield_and_original_shred(self):
        one,first=self.report(); two,second=self.report(); _,target=self.report()
        self.run_copy(target,['report:'+one,'report:'+two])
        self.assertFalse(self.evidence(target)[0][0])
        self.conn.execute("UPDATE spine.reports SET shield_level='elevated' WHERE report_id=%s",(two,))
        self.assertEqual(self.evidence(target),[(True,None,None)])
        self.conn.execute("UPDATE spine.reports SET shield_level='default' WHERE report_id=%s",(two,))
        self.assertFalse(self.evidence(target)[0][0])
        dek=str(self.conn.execute("INSERT INTO spine.dek_registry(tenant_id,card_id,person_ref,"
                    "data_class,wrapped_dek,salt_commitment) VALUES(%s,%s,'anonymous',"
                    "'report_content','\\x01','\\x02') RETURNING dek_id",(self.tenant,first)).fetchone()[0])
        shred_envelope(self.conn,tenant_id=self.tenant,dek_id=dek)
        self.conn.execute('UPDATE spine.reports SET card_id=%s WHERE report_id=%s',(second,one))
        self.assertEqual(self.evidence(target),[(True,None,None)])

    def test_replica_mode_cannot_change_origin_or_bypass_reservation(self):
        _,card=self.report(); rid=str(uuid.uuid4())
        with self.conn.transaction():
            self.conn.execute('SET LOCAL session_replication_role=replica')
            self.report(report_id=rid,card=card)
            with self.assertRaises(psycopg.errors.CheckViolation), self.conn.transaction():
                self.conn.execute('UPDATE spine.reports SET origin_card_id=NULL WHERE report_id=%s',(rid,))
            with self.assertRaises(psycopg.Error), self.conn.transaction():
                self.conn.execute('DELETE FROM spine.report_identity_reservations WHERE report_id=%s',(rid,))
        self.assertEqual(str(self.conn.execute('SELECT origin_card_id FROM spine.reports WHERE report_id=%s',
                                              (rid,)).fetchone()[0]),card)

    def test_uncommitted_birth_then_delete_cannot_lose_its_reservation(self):
        # The winner's reservation is invisible to the contender's initial
        # statement snapshot. Only unique insertion, not a prior SELECT, fences it.
        _,card=self.report()
        for commit in (True,False):
            with self.subTest(commit=commit):
                rid=str(uuid.uuid4())
                with psycopg.connect(db_util.DSN,autocommit=True) as owner, self.app() as contender:
                    owner.execute('BEGIN')
                    self.report(conn=owner,report_id=rid,card=card)
                    owner.execute('DELETE FROM spine.reports WHERE report_id=%s',(rid,))
                    def birth():
                        try: self.report(conn=contender,report_id=rid,card=card); return 'committed'
                        except psycopg.Error as exc: return exc.sqlstate
                    with ThreadPoolExecutor(1) as pool:
                        future=pool.submit(birth)
                        try: self.wait_locked(contender)
                        finally: owner.execute('COMMIT' if commit else 'ROLLBACK')
                        self.assertEqual(future.result(timeout=7),'23505' if commit else 'committed')
                self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.reports WHERE report_id=%s',
                                                  (rid,)).fetchone()[0],0 if commit else 1)

    def test_deleted_uuid_is_not_reusable_in_another_tenant(self):
        rid,card=self.report()
        self.conn.execute('DELETE FROM spine.reports WHERE report_id=%s',(rid,))
        foreign=str(uuid.uuid4())
        self.conn.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) '
                          "VALUES(%s,%s,'Another Fictional Campus',true)",(foreign,foreign))
        fc=self.conn.execute('INSERT INTO spine.cards(tenant_id) VALUES(%s) RETURNING card_id',
                             (foreign,)).fetchone()[0]
        with self.app() as app:
            app.execute("SELECT set_config('app.tenant_id',%s,false)",(foreign,))
            with self.assertRaises(psycopg.errors.UniqueViolation) as error:
                app.execute("INSERT INTO spine.reports(report_id,tenant_id,card_id,source_channel,"
                    "verification_tier,content_text,provenance,intake_priority) "
                    "VALUES(%s,%s,%s,'member_web','unverified','','{}','normal')",(rid,foreign,fc))
            self.assertEqual(error.exception.diag.message_primary,'Report identity is unavailable')
            self.assertIsNone(error.exception.diag.message_detail)
