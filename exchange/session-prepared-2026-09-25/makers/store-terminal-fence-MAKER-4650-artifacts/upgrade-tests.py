"""Upgrade real pre-0126 data, refusing invalid history without changing it."""
import json
import unittest
from unittest.mock import patch

import psycopg

from packages.spine.tests import db_util, test_store_terminal_holds as rows

MIGRATION = db_util.REPO / 'db/migrations/0126_stored_terminal_holds.sql'


class StoreHoldUpgrade(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        # A declared historical fixture, not a change to the migration runner.
        # The exact old files still run; only the candidate is applied later.
        with patch.object(db_util, 'MIGRATIONS', [p for p in db_util.MIGRATIONS
                                               if p.name < MIGRATION.name]):
            db_util.start_db()
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        cls.admin.execute("SELECT set_config('app.tenant_id',%s,false)", (rows.T1,))
        cls.admin.execute("INSERT INTO spine.tenants (tenant_id,slug,display_name,synthetic) "
                          "VALUES (%s,'old-hold-fixture','Old Hold College',true)", (rows.T2,))

    _axes = staticmethod(rows.StoredTerminalHolds._axes)
    _card = rows.StoredTerminalHolds._card
    _aud = staticmethod(rows.StoredTerminalHolds._aud)
    _notice = staticmethod(rows.StoredTerminalHolds._notice)
    _readback = rows.StoredTerminalHolds._readback

    def test_all_tenant_upgrade_refuses_invalid_history_atomically_then_preserves_valid_rows(self):
        cases = [(base, leg) for base in (*rows.TERMINALS, 'resolved_pending_proof')
                 for leg in ('owed', 'flight')]
        cases.append(('active', 'owed'))  # I1 independently of a terminal.
        for base, leg in cases:
            with self.subTest(base=base, leg=leg):
                card = self._card(self.admin, base=base, protect='protect_complete')
                self._aud(self.admin, card, 'unserved' if leg == 'owed' else 'served')
                if leg == 'flight':
                    self._notice(self.admin, card)
                before = self._readback([card])
                # Audit must cover all rows, not only the selected campus.
                self.admin.execute("SELECT set_config('app.tenant_id',%s,false)", (rows.T2,))
                with self.assertRaises(psycopg.errors.CheckViolation) as caught:
                    self.admin.execute(MIGRATION.read_text(), prepare=False)
                self.admin.execute('ROLLBACK')
                error = caught.exception
                self.assertEqual(error.diag.constraint_name, rows.HOLD)
                self.assertEqual(error.diag.message_primary, 'stored card holds are inconsistent')
                self.assertEqual(self._readback([card]), before)
                self.assertIsNone(self.admin.execute(
                    "SELECT to_regprocedure('spine.validate_card_holds(uuid,uuid)')").fetchone()[0])
                self.assertEqual(self.admin.execute(
                    "SELECT count(*) FROM spine.schema_migrations WHERE version='0126'"
                ).fetchone()[0], 0)
                print('STORE_UPGRADE', json.dumps({'base': base, 'leg': leg,
                      'sqlstate': error.sqlstate, 'constraint': error.diag.constraint_name,
                      'unchanged': True, 'installed': False}), flush=True)
                # Explicit fixture cleanup on the old schema, after readback;
                # never a migration repair and never a permission for the app.
                self.admin.execute('DELETE FROM spine.notices WHERE card_id=%s', (card,))
                self.admin.execute('DELETE FROM spine.approvals WHERE card_id=%s', (card,))
                self.admin.execute('DELETE FROM spine.audiences WHERE card_id=%s', (card,))
                self.admin.execute('DELETE FROM spine.cards WHERE card_id=%s', (card,))
                self.admin.execute("SELECT set_config('app.tenant_id',%s,false)", (rows.T1,))

        active = self._card(self.admin)
        self._aud(self.admin, active)
        self._notice(self.admin, active)
        terminal = self._card(self.admin, base='resolved')
        self._aud(self.admin, terminal, 'served')
        other = self._card(self.admin, base='closed_not_campus', tenant=rows.T2)
        before = self._readback([active, terminal, other])
        self.admin.execute(MIGRATION.read_text(), prepare=False)
        self.assertEqual(self._readback([active, terminal, other]), before)
        self.assertEqual(self.admin.execute(
            "SELECT count(*) FROM spine.schema_migrations WHERE version='0126'"
        ).fetchone()[0], 1)
        print('STORE_UPGRADE', json.dumps({'valid_multi_tenant': True, 'unchanged': True,
                                         'installed': True}), flush=True)

        triggers = self.admin.execute("SELECT c.relname,t.tgname,t.tgenabled,"
            "t.tgdeferrable,t.tginitdeferred,pg_get_triggerdef(t.oid) FROM pg_trigger t "
            "JOIN pg_class c ON c.oid=t.tgrelid JOIN pg_namespace n ON n.oid=c.relnamespace "
            "WHERE n.nspname='spine' AND c.relname IN ('cards','audiences','notices') "
            "AND NOT t.tgisinternal ORDER BY c.relname,t.tgname").fetchall()
        functions = self.admin.execute("SELECT proname,provolatile,prosecdef,proconfig "
            "FROM pg_proc JOIN pg_namespace ON pg_namespace.oid=pronamespace "
            "WHERE nspname='spine' AND proname IN ('assert_card_hold_context',"
            "'validate_card_holds','card_holds_at_constraint','child_card_holds') "
            "ORDER BY proname").fetchall()
        keys = self.admin.execute("SELECT conname,convalidated,condeferrable,"
            "pg_get_constraintdef(oid) FROM pg_constraint WHERE conname IN "
            "('audiences_tenant_card_fkey','notices_tenant_card_fkey',"
            "'notices_tenant_id_card_id_audience_idx_fkey') ORDER BY conname").fetchall()
        privileges = self.admin.execute("SELECT rolsuper,rolbypassrls,"
            "has_table_privilege('spine_app','spine.cards','DELETE'),"
            "has_table_privilege('spine_app','spine.audiences','DELETE'),"
            "has_table_privilege('spine_app','spine.notices','DELETE') "
            "FROM pg_roles WHERE rolname='spine_app'").fetchone()
        print('STORE_CATALOGUE', json.dumps({'triggers': triggers, 'functions': functions,
                                           'existing_keys': keys, 'app_privileges': privileges}), flush=True)
        self.assertEqual(len(functions), 4)
        self.assertTrue(all(f[1:3] == ('v', False) for f in functions))
        self.assertEqual(privileges, (False, False, False, False, False))
        holds = [t for t in triggers if t[1] == 'card_hold_consistency']
        touches = [t for t in triggers if t[1] == 'zz_card_hold_serialize']
        self.assertEqual(len(holds), 3)
        self.assertTrue(all(t[2:5] == ('A', True, True) for t in holds))
        self.assertEqual(len(touches), 2)
        self.assertTrue(all(t[2:5] == ('A', False, False) for t in touches))
        self.assertTrue(all(k[1:3] == (True, False) for k in keys))
        # Measured actual interactions: the only user card trigger is our
        # deferred check; the notice's prior immutable-content trigger remains.
        self.assertEqual([t[1] for t in triggers if t[0] == 'cards'], ['card_hold_consistency'])
        self.assertTrue(any('sealed' in t[1] for t in triggers if t[0] == 'notices'))
