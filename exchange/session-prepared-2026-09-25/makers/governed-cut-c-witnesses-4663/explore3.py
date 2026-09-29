# Scratch self-check on MY container only (SPINE_TEST_WORKER=4663). Never committed.
# Runs C-W16's barrier acts directly on B (no beat) and reads what B's SQL and load_authority make of them.
import importlib, json, unittest
import psycopg
from uuid import uuid4
from packages.spine.tests import db_util
from packages.spine.tests import test_governed_handoff as gh
from packages.spine.tests import test_governed_handoff_races as r

db_util.start_db()


class Probe(unittest.TestCase):
    api = importlib.import_module('packages.spine.api.app')
    _ac = vars(r)['GovernedHandoffCutCAuthorityChange'].__dict__
    setUp = _ac['setUp']
    _second_tenant = _ac['_second_tenant']
    _ready, _freeze, _campus_frozen, _lift_campus, _lift_global = _ac['_ready'], _ac['_freeze'], _ac['_campus_frozen'], _ac['_lift_campus'], _ac['_lift_global']

    def _typed(self, x):
        with gh.cutc_on(self, x.tenant):
            with self.conn.transaction():
                self.conn.execute('SET LOCAL ROLE spine_app')
                ep = self.conn.execute('INSERT INTO spine.emergency_handoffs(tenant_id,card_id) VALUES(%s,%s) RETURNING episode_id', (x.tenant, x.card)).fetchone()[0]
        return str(ep)

    def _read(self, x, ep):
        from packages.spine.triage.handoff import load_authority, HandoffRefused
        with gh.cutc_on(self, x.tenant):
            reason = self.conn.execute('SELECT spine.eh_invalid_reason(h) FROM spine.emergency_handoffs h WHERE tenant_id=%s AND episode_id=%s', (x.tenant, ep)).fetchone()[0]
            try:
                load_authority(self.conn, tenant_id=x.tenant, artifact_id=x.artifact['artifact_id']); code = 'loaded'
            except HandoffRefused as exc:
                code = exc.code
            try:
                with self.conn.transaction():
                    self.conn.execute('SELECT spine.eh_current_epoch(%s,%s)', (x.tenant, ep)); epoch = 'admitted'
            except psycopg.Error as exc:
                epoch = exc.diag.constraint_name
        return reason, code, epoch

    def test_acts(self):
        side = self.side
        def release(x):
            ref = 'fictional-graph-' + uuid4().hex[:12]
            side.execute("INSERT INTO spine.releases(release_id,kind,ratified_by,ratified_at,note) SELECT %s,'graph','fictional-graph-fixture',max(ratified_at)+1,%s FROM spine.releases WHERE kind='graph'", (ref, 'probe'))
            side.execute('INSERT INTO spine.graph_releases(tenant_id,release_id,ontology_release,compiled_from) SELECT tenant_id,%s,ontology_release,compiled_from FROM spine.graph_releases WHERE tenant_id=%s ORDER BY release_id LIMIT 1', (ref, x.tenant))
        acts = {
            'revoke': lambda x: gh.cutc_revoke(self, x.artifact['artifact_id']),
            'replace': lambda x: gh.cutc_ratify(self, fold=False),
            'release': release,
            'owner': lambda x: side.execute("UPDATE spine.operators SET active=false WHERE tenant_id=%s AND handle='dean-rivera'", (x.tenant,)),
            'campus_freeze': lambda x: self._freeze(x.tenant, 'probe campus freeze'),
        }
        self.addCleanup(self._lift_global)
        for name, act in acts.items():
            x = self._ready(self._second_tenant()); ep = self._typed(x)
            before = self._read(x, ep)
            with gh.cutc_on(self, x.tenant):
                act(x)
            print('ACT', name, 'before', before, 'after', self._read(x, ep), flush=True)
        x = self._ready(self._second_tenant()); ep = self._typed(x)
        with gh.cutc_on(self, x.tenant):
            e1 = self.conn.execute('SELECT spine.eh_current_epoch(%s,%s)', (x.tenant, ep)).fetchone()[0]
        value = side.execute("SELECT value FROM spine.send_policy WHERE policy_key='blast_radius_cap'").fetchone()[0]
        side.execute("UPDATE spine.send_policy SET value=%s WHERE policy_key='blast_radius_cap'", (json.dumps({**value, 'cap': value['cap'] + 1}),))
        with gh.cutc_on(self, x.tenant):
            e2 = self.conn.execute('SELECT spine.eh_current_epoch(%s,%s)', (x.tenant, ep)).fetchone()[0]
        side.execute("UPDATE spine.send_policy SET value=%s WHERE policy_key='blast_radius_cap'", (json.dumps(value),))
        print('ACT cap epoch versions', e1['cap_version'], e2['cap_version'], 'values', e1['cap_value'], e2['cap_value'], 'reason', self._read(x, ep)[0], flush=True)
        self._freeze(None, 'probe global freeze')
        print('ACT global_freeze', self._read(x, ep), flush=True)
        self._lift_global()
        print('ACT global lifted', self._read(x, ep), side.execute("SELECT value FROM spine.send_policy WHERE policy_key='global_send_freeze'").fetchone()[0], flush=True)


if __name__ == '__main__':
    unittest.main(argv=['x'], exit=False)
    db_util.stop_db()
