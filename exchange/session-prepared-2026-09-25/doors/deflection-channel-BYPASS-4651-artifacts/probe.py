*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""PR79 independent finite bypass; executed only under worker84 lease."""
import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import sys
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from uuid import uuid4

OUT = Path(__file__).parent / 'runtime-r1'
REPO = Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
assert os.environ['SPINE_TEST_WORKER'] == '84'
sys.path.insert(0, str(REPO))
# Outer controller performs name/image/port preflight before this process starts.
from packages.spine.tests import db_util
from packages.spine.tests import test_deflection_channel as witness
from packages.spine.api import app as api
import psycopg
from fastapi.testclient import TestClient
assert db_util.CONTAINER == 'spine-intake-test-pg-84' and db_util.PORT == 5585

route = next(r for r in api.app.routes if getattr(r, 'path', '') == '/api/reports/{report_id}/deflection-rendered' and 'POST' in r.methods)
assert route.dependant.call is api.deflection_rendered
full_source = (REPO / 'packages/spine/api/app.py').read_text()
node = next(n for n in ast.parse(full_source).body if isinstance(n, ast.FunctionDef) and n.name == 'deflection_rendered')
source = ast.get_source_segment(full_source, node)
GUARD = '''                if source_channel != MEMBER_WEB_CHANNEL:
                    raise HTTPException(
                        409, "This endpoint cannot confirm a web deflection "
                             "for this report.")
'''
assert source.count(GUARD) == 1
hits = {}
results = []

def hit(label):
    hits[label] = hits.get(label, 0) + 1


def run_suite(label, suite, expectation, mutant_source=None):
    folder = OUT / label
    folder.mkdir()
    if mutant_source is not None:
        (folder / 'handler.py.txt').write_text(mutant_source + '\n')
        tree = ast.parse(mutant_source)
        fn_node = tree.body[0]
        assert isinstance(fn_node, ast.FunctionDef) and fn_node.name == 'deflection_rendered'
        fn_node.decorator_list = []
        fn_node.body.insert(0, ast.Expr(value=ast.Call(func=ast.Name(id='_pr79_hit', ctx=ast.Load()), args=[ast.Constant(label)], keywords=[])))
        ast.fix_missing_locations(tree)
        namespace = dict(api.__dict__, _pr79_hit=hit)
        exec(compile(tree, str(folder / 'handler.py.txt'), 'exec'), namespace)
        function = namespace['deflection_rendered']
    else:
        function = api.deflection_rendered
    with patch.object(route.dependant, 'call', function), patch.object(route, 'endpoint', function):
        assert route.dependant.call is function
        with (folder / 'unittest.txt').open('w') as stream:
            result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    row = {'label': label, 'expectation': expectation, 'tests_run': result.testsRun,
           'failures': [{'test': t.id(), 'traceback': text} for t, text in result.failures],
           'errors': [{'test': t.id(), 'traceback': text} for t, text in result.errors],
           'skipped': result.skipped, 'unexpected_successes': [t.id() for t in result.unexpectedSuccesses],
           'expected_failures': [t.id() for t, _ in result.expectedFailures],
           'was_successful': result.wasSuccessful(), 'mutant_http_entries': hits.get(label, 0),
           'dispatched_call_identity_verified': True,
           'handler_sha256': hashlib.sha256((mutant_source or source).encode()).hexdigest()}
    if expectation == 'behavioral_kill':
        row['expected_observation'] = bool(result.failures) and not result.errors and hits.get(label, 0) > 0 and not result.skipped
    else:
        row['expected_observation'] = result.wasSuccessful() and not result.skipped and not result.expectedFailures and not result.unexpectedSuccesses
    (folder / 'result.json').write_text(json.dumps(row, indent=2) + '\n')
    results.append(row)
    print('PR79_BYPASS_RESULT', json.dumps(row), flush=True)
    return row


def select(*names):
    return unittest.TestSuite(witness.DeflectionChannel(n) for n in names)


class IndependentMixedSchedule(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()

    def setUp(self):
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.conn.close)
        self.tenant = str(uuid4())
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
        self.conn.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,'Fictional Bypass Campus',true)", (self.tenant, 'bypass-' + uuid4().hex))
        p = patch.dict(os.environ, SPINE_DATABASE_URL=db_util.DSN, SPINE_TENANT_ID=self.tenant)
        p.start()
        self.addCleanup(p.stop)
        self.card = str(self.conn.execute("INSERT INTO spine.cards(tenant_id,overlay) VALUES(%s,'engaged') RETURNING card_id", (self.tenant,)).fetchone()[0])
        self.ids = {}
        for channel in ['member_sms', 'member_web']:
            self.ids[channel] = str(self.conn.execute("INSERT INTO spine.reports(tenant_id,card_id,source_channel,verification_tier,content_text,provenance,intake_priority) VALUES(%s,%s,%s,'unverified','Fictional mixed schedule','{}','tripwire_lexicon') RETURNING report_id", (self.tenant, self.card, channel)).fetchone()[0])

    def snapshot(self):
        return {'card': self.conn.execute('SELECT to_jsonb(c) FROM spine.cards c WHERE tenant_id=%s AND card_id=%s', (self.tenant, self.card)).fetchone()[0],
                'reports': self.conn.execute('SELECT to_jsonb(r) FROM spine.reports r WHERE tenant_id=%s AND card_id=%s ORDER BY report_id', (self.tenant, self.card)).fetchall(),
                'events': self.conn.execute('SELECT staging_id::text,literal,payload,created_at::text,folded FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s ORDER BY staging_id', (self.tenant, self.card)).fetchall()}

    def exercise(self, old):
        actor = {'type': 'system_job', 'ref': 'member_web_surface'}
        if old:
            self.conn.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) VALUES(%s,%s,'redirect.deflection_sealed',%s)", (self.tenant, self.card, json.dumps({'surface': 'member_web', 'report_ref': self.ids['member_web'], '_actor': actor})))
        before = self.snapshot()
        barrier = threading.Barrier(2)
        def call(channel):
            with TestClient(api.app) as c:
                barrier.wait(timeout=10)
                r = c.post('/api/reports/' + self.ids[channel] + '/deflection-rendered')
                return {'channel': channel, 'status': r.status_code, 'body': r.json()}
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(call, channel) for channel in ['member_sms', 'member_web']]
            responses = [f.result(timeout=30) for f in futures]
        after = self.snapshot()
        print('INDEPENDENT_MIXED_OBSERVATION', json.dumps({'old_seal': old, 'ids': self.ids, 'before': before, 'responses': responses, 'after': after}), flush=True)
        self.assertEqual(responses[0], {'channel': 'member_sms', 'status': 409, 'body': {'detail': 'This endpoint cannot confirm a web deflection for this report.'}})
        self.assertEqual(responses[1], {'channel': 'member_web', 'status': 200, 'body': {'sealed': True, 'already_sealed': old}})
        self.assertEqual(after['reports'], before['reports'])
        self.assertEqual(after['card']['overlay'], 'contact_attempted')
        self.assertEqual(len(after['events']), 2)
        for literal in ['redirect.deflection_sealed', 'redirect.contact_attempted']:
            events = [e for e in after['events'] if e[1] == literal]
            self.assertEqual(len(events), 1)
            self.assertEqual(events[0][2], {'surface': 'member_web', 'report_ref': self.ids['member_web'], '_actor': actor})
        if old:
            self.assertTrue(all(e in after['events'] for e in before['events']))
        with TestClient(api.app) as c:
            retry = c.post('/api/reports/' + self.ids['member_sms'] + '/deflection-rendered')
        self.assertEqual(retry.status_code, 409)
        self.assertEqual(self.snapshot(), after)

    def test_fresh_same_card_mixed_http(self):
        self.exercise(False)

    def test_old_web_seal_same_card_mixed_http(self):
        self.exercise(True)


run_suite('baseline', unittest.defaultTestLoader.loadTestsFromTestCase(witness.DeflectionChannel), 'baseline_green')
run_suite('independent_mixed', unittest.defaultTestLoader.loadTestsFromTestCase(IndependentMixedSchedule), 'positive_controls')
no_guard = source.replace(GUARD, '')
run_suite('M1_omitted_gate', select('test_real_sms_report_refuses_without_changing_state'), 'behavioral_kill', no_guard)
cardwide = '''                cur.execute("SELECT EXISTS(SELECT 1 FROM spine.reports WHERE tenant_id=%s AND card_id=%s AND source_channel=%s)", (tenant_id, card_id, MEMBER_WEB_CHANNEL))
                eligible = cur.fetchone()[0]
'''+GUARD.replace('if source_channel != MEMBER_WEB_CHANNEL:', 'if not eligible:')
run_suite('M2_cardwide_web', select('test_mixed_card_checks_requested_report_before_and_after_web_seal'), 'behavioral_kill', source.replace(GUARD, cardwide))
early = no_guard.replace('                already = cur.fetchone()[0] > 0\n', '                already = cur.fetchone()[0] > 0\n                if already:\n                    return DeflectionSealOut(sealed=True, already_sealed=True)\n'+GUARD)
run_suite('M3_early_already_sealed', select('test_legacy_false_sms_seals_remain_untouched', 'test_old_web_seal_engaged_refuses_sms_sibling_and_web_recovers'), 'behavioral_kill', early)
run_suite('M4_sms_only', select('test_every_other_enumerated_source_refuses_as_a_direct_fixture'), 'behavioral_kill', source.replace('if source_channel != MEMBER_WEB_CHANNEL:', 'if source_channel == SMS_CHANNEL:'))
filtered = source.replace('"WHERE r.tenant_id = %s AND r.report_id = %s "', '"WHERE r.tenant_id = %s AND r.report_id = %s AND r.source_channel = \'member_web\' "')
assert filtered != source
run_suite('M5_SQL_filters_nonweb', select('test_real_sms_report_refuses_without_changing_state'), 'behavioral_kill', filtered)
no_cas = source.replace('"AND overlay = \'engaged\'",', '"AND overlay = \'engaged\' AND FALSE",')
assert no_cas != source
run_suite('M6_no_old_web_CAS', select('test_old_web_seal_engaged_refuses_sms_sibling_and_web_recovers'), 'behavioral_kill', no_cas)
late = no_guard.replace('                if already:\n', GUARD+'                if already:\n')
assert late != source and late.count(GUARD) == 1
run_suite('C1_late_refusal_rollback', unittest.defaultTestLoader.loadTestsFromTestCase(witness.DeflectionChannel), 'expected_equivalent_committed_state', late)
summary = {'results': results, 'all_expected': all(r['expected_observation'] for r in results), 'limits': 'Finite fictional HTTP tests and six fault mutations plus transactional equivalence control; no universal concurrency or human-view/authentication proof.'}
(OUT / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
raise SystemExit(0 if summary['all_expected'] else 1)
