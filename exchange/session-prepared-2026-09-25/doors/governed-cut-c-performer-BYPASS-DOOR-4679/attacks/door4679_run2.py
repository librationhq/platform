"""DOOR 4679 — run 2: the non-synthetic enclosure, pursued (scratch apparatus, never product)."""
import importlib, json, os, sys, unittest

WT = os.environ['DOOR4679_WT']
sys.path.insert(0, WT)

import psycopg

from packages.spine.tests import db_util
from packages.spine.tests import test_governed_handoff as gh

assert db_util.WORKER == 4679 and db_util.PORT == 10180, (db_util.WORKER, db_util.PORT)


def say(tag, value):
    print('DOOR4679 ' + tag + ' ' + json.dumps(value, default=str, sort_keys=True), flush=True)


class Door4679Run2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)
        self.side = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.side.close)

    _second_tenant = gh.GovernedHandoffCutBRemaining._second_tenant

    def _census(self, tenant):
        q = lambda sql: self.side.execute(sql, (tenant,)).fetchone()[0]
        return {'pages': q("SELECT count(*) FROM spine.pages WHERE tenant_id=%s AND subject_kind='emergency_handoff'"),
                'staging_page_sent': q("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND literal='page.sent' AND payload->>'subject_kind'='emergency_handoff'"),
                'page_status': q("SELECT array_agg(page_status ORDER BY episode_id) FROM spine.emergency_handoffs WHERE tenant_id=%s")}

    def test_R1_the_app_role_can_set_its_own_campus_non_synthetic(self):
        """Privilege reading only: can spine_app, on its own campus, UPDATE the flag? Rolled back."""
        got = {}
        try:
            with self.conn.transaction():
                self.conn.execute('SET LOCAL ROLE spine_app')
                got['rowcount'] = self.conn.execute('UPDATE spine.tenants SET synthetic=false WHERE tenant_id=%s', (db_util.TENANT,)).rowcount
                got['now'] = self.conn.execute('SELECT synthetic FROM spine.tenants WHERE tenant_id=%s', (db_util.TENANT,)).fetchone()[0]
                raise RuntimeError('roll back the probe')
        except RuntimeError:
            pass
        except psycopg.Error as exc:
            got['refused'] = f'{type(exc).__name__} {exc.sqlstate}'
        got['after_rollback'] = self.side.execute('SELECT synthetic FROM spine.tenants WHERE tenant_id=%s', (db_util.TENANT,)).fetchone()[0]
        say('R1.app_role_flag_update', got)

    def test_R2_an_in_flight_episode_on_a_campus_flagged_false(self):
        """An ORDINARY in-flight episode (contact 0 accepted on time, awaiting_human, no manual reason):
        the campus is then flagged non-synthetic; once first_due passes and before next_due, pass 5 alone owes it."""
        campuses = {}
        for label, oncall in (('with_oncall', 'fictional-door-oncall-r2'), ('without_oncall', None)):
            t = db_util.TENANT if label == 'with_oncall' else self._second_tenant()
            with gh.cutc_on(self, t):
                if oncall:
                    self.conn.execute('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) VALUES(%s,%s)', (t, oncall))
                gh.cutc_ratify(self)
                _, card = gh.cutc_card(self)
                path, fake = gh.cutc_fake(self)
                campuses[label] = dict(t=t, card=card, path=path, fake=fake)
        # delay the first contact ~25 s past origin so next_due (entry + 60 s) lands well after first_due (origin + 60 s)
        gh.cutc_until(self, "SELECT clock_timestamp()>max(created_at)+interval '25 seconds' FROM spine.event_staging "
                      "WHERE literal='redirect.contact_attempted' AND tenant_id=ANY(%s::uuid[])",
                      ([c['t'] for c in campuses.values()],), 40, 'origin + 25 s')
        for label, c in campuses.items():
            with gh.cutc_on(self, c['t']):
                out = gh.cutc_beat(self, c['fake'], 'fictional-door-r2')
                ep = gh.cutc_episode(self, c['card'])
                c['after_contact'] = {'episode': (ep['phase'], ep['manual_reason'], ep['page_status'], ep['first_due_at'], ep['next_due_at']),
                                      'accepted': out.get('emergency_handoff', {}).get('accepted'), 'store': gh.cutc_store(c['path'], c['t'])[1]}
                self.side.execute('UPDATE spine.tenants SET synthetic=false WHERE tenant_id=%s', (c['t'],))
                c['census_at_flip'] = self._census(c['t'])
        gh.cutc_until(self, 'SELECT bool_and(first_due_at<clock_timestamp()) FROM spine.emergency_handoffs WHERE tenant_id=ANY(%s::uuid[])',
                      ([c['t'] for c in campuses.values()],), 60, 'first_due passed on both')
        for label, c in campuses.items():
            with gh.cutc_on(self, c['t']):
                window = self.conn.execute('SELECT clock_timestamp()<next_due_at FROM spine.emergency_handoffs WHERE tenant_id=%s', (c['t'],)).fetchone()[0]
                out = gh.cutc_beat(self, c['fake'], 'fictional-door-r2')
                c['flagged_beat'] = {'still_before_next_due': window, 'organ': out.get('emergency_handoff'),
                                     'err': out['errors'].get('emergency_handoff'), 'census_after': self._census(c['t']),
                                     'synthetic': self.side.execute('SELECT synthetic FROM spine.tenants WHERE tenant_id=%s', (c['t'],)).fetchone()[0]}
                say('R2.' + label, {k: v for k, v in c.items() if k not in ('fake', 'path')})


if __name__ == '__main__':
    unittest.main(verbosity=2)
