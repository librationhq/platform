*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""PROPOSAL ONLY: existing PR79 C1 control; fresh explicit runtime lease required.

No prior baseline, six fault experiments, or mixed schedules are run here.
"""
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

OUT = Path(__file__).parent / 'runtime-c1-r2'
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
        namespace = dict(api.__dict__, _pr79_hit=hit, _conn=lambda: api._conn())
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


# Identical late-refusal handler change from r1; only its connection lookup is repaired.
no_guard = source.replace(GUARD, '')
late = no_guard.replace('                if already:\n', GUARD+'                if already:\n')
assert late != source and late.count(GUARD) == 1
suite = unittest.defaultTestLoader.loadTestsFromTestCase(witness.DeflectionChannel)
assert suite.countTestCases() == 12, "Frozen whole-module witness census changed"
run_suite('C1_late_refusal_rollback', suite, 'expected_equivalent_committed_state', late)
summary = {'results': results, 'all_expected': all(r['expected_observation'] for r in results),
           'limits': 'Only the existing C1 whole-module rollback control; no six-fault rerun, new faults, human-view/authentication or universal transaction claim.'}
(OUT / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
raise SystemExit(0 if summary['all_expected'] else 1)
