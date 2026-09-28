from pathlib import Path
p=Path('packages/spine/tests/test_store_hold_upgrade.py');s=p.read_text()
s=s.replace('import json\n','import json\nimport threading\nimport time\n')
needle='    def test_all_tenant_upgrade_refuses_invalid_history_atomically_then_preserves_valid_rows(self):\n'
helper='''    def _history(self, cards):
        # Full stored business rows, including the immutable approval bytes.
        return {table: self.admin.execute(
            f'SELECT to_jsonb(r) FROM spine.{table} r WHERE card_id=ANY(%s::uuid[]) '
            'ORDER BY to_jsonb(r)::text', (cards,)).fetchall()
            for table in ('cards', 'audiences', 'notices', 'approvals')}

    def _install_behind_old_writer(self, card):
        installer = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(installer.close)
        installer.execute("SET lock_timeout='8s'")
        pid = installer.info.backend_pid
        result = {}
        def install():
            try:
                installer.execute(MIGRATION.read_text(), prepare=False)
            except Exception as exc:
                result['error'] = repr(exc)
            finally:
                result['done'] = True
        thread = threading.Thread(target=install)
        with self.admin.transaction():
            self.admin.execute('UPDATE spine.cards SET protect=protect WHERE card_id=%s', (card,))
            thread.start()
            self.addCleanup(thread.join, 12)
            deadline = time.monotonic() + 5
            blocked = False
            pace = threading.Event()
            while time.monotonic() < deadline and not result.get('done'):
                blockers = self.admin.execute('SELECT pg_blocking_pids(%s)', (pid,)).fetchone()[0]
                if self.admin.info.backend_pid in blockers:
                    blocked = True
                    break
                pace.wait(.01)
            self.assertTrue(blocked, result)
            self.assertIsNone(self.admin.execute(
                "SELECT to_regprocedure('spine.validate_card_holds(uuid,uuid)')").fetchone()[0])
        thread.join(12)
        self.assertFalse(thread.is_alive())
        self.assertEqual(result, {'done': True})
        print('STORE_UPGRADE_LOCK', json.dumps({'old_writer_blocked_install': blocked,
              'partial_install_visible': False, 'installed_after_writer_commit': True}), flush=True)

'''
assert s.count(needle)==1;s=s.replace(needle,helper+needle)
s=s.replace('self._readback([card])','self._history([card])').replace('self._readback([*historical_cards, active, terminal, other])','self._history([*historical_cards, active, terminal, other])')
s=s.replace('        self.admin.execute(MIGRATION.read_text(), prepare=False)\n        self.assertEqual(self._history', '        self._install_behind_old_writer(active)\n        self.assertEqual(self._history')
s=s.replace('        self.assertTrue(all(k[1:3]', '        self.assertEqual(len(keys), 3)\n        self.assertTrue(all(k[1:3]')
p.write_text(s)
