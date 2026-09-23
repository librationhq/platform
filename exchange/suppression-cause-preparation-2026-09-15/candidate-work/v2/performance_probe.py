"""Finite fictional PG18 comparison; same fixture/settings as reviewer-two.

This is maker evidence, not an independent re-review or a production SLO.
No provider is called. The measured statements come from the exact three
reader files; bare-row fixtures do not claim that a real writer sent anything.
"""
import ast
import hashlib
import json
import os
from pathlib import Path
import socket
import subprocess
import sys

HERE = Path(__file__).resolve().parent
V1 = HERE.parent
ROOT = HERE.parents[3]
NAME = 'spine-intake-test-pg-4296'
LABEL = 'suppression-cause-v2-performance-20260915'
PORT = 9797
RESULT = HERE / 'performance-results.json'
if RESULT.exists() or any((HERE / ('plan-' + mode + '-' + str(n) + '.json')).exists()
                         for mode in ('baseline', 'v1', 'v2')
                         for n in (250, 500, 1000, 2000, 4000)):
    raise RuntimeError('Evidence exists; never overwrite a previous capture')
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(V1 / 'source-manifest.json') == 'bf48a0c324f941c625232e9f951e20b1d6e56d77d6e103e31cfc3cee59f8871a'
assert sha(V1 / 'reviewer-two/probe_pg.py') == 'cd30908bf98952fd006c16d4c11713a934a29aef58d919d0c208650ef6d1768c'
readers = {
    'baseline': HERE / 'baseline/packages/spine/console/notice_read.py',
    'v1': V1 / 'files/packages/spine/console/notice_read.py',
    'v2': HERE / 'files/packages/spine/console/notice_read.py',
}
assert sha(readers['baseline']) == '59284c802db19957308a3c55dcd318fbb5605a23b3b2614b7ce46324f7b01825'
assert sha(readers['v1']) == 'b06a4fdd9542db3dca1ddf16383b596c4746d0a93f100e6ab1d3bc8d03dbb6ed'
assert sha(readers['v2']) == 'cd4fba2528e5e45333a8719de70d2ce273738b76f3e370d6066fa765fd7dde73'

def query(path):
    for node in ast.parse(path.read_text()).body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == '_DELIVERIES' for t in node.targets):
            return ast.literal_eval(node.value)
    raise RuntimeError('Missing exact query')

queries = {mode: query(path) for mode, path in readers.items()}
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
os.environ.update(PYTHONDONTWRITEBYTECODE='1', SPINE_TEST_WORKER='4296',
                  SPINE_DATABASE_URL=f'postgresql://postgres:test@127.0.0.1:{PORT}/postgres',
                  SPINE_SESSION_SECRET='fictional-v2-performance-secret',
                  SPINE_PAGE_BASE_URL='https://notice.example.edu')
if NAME in subprocess.check_output(['docker', 'ps', '-a', '--format', '{{.Names}}'], text=True).splitlines():
    raise RuntimeError('Assigned worker occupied; nothing removed')
with socket.socket() as sock:
    sock.bind(('127.0.0.1', PORT))
image = subprocess.check_output(['docker', 'image', 'inspect', 'pgvector/pgvector:pg18', '--format', '{{.Id}}'], text=True).strip()
assert image == 'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
from packages.spine.tests import db_util
original_run = db_util._run

def remove_owned():
    out = subprocess.run(['docker', 'inspect', '--format', '{{index .Config.Labels "libration.candidate"}}', NAME], text=True, capture_output=True)
    if out.returncode:
        return
    if out.stdout.strip() != LABEL:
        raise RuntimeError('Owner differs; cleanup refused')
    subprocess.run(['docker', 'rm', '-f', '-v', NAME], check=True, capture_output=True)

def bounded(*command, **kwargs):
    if command[:4] == ('docker', 'rm', '-f', '-v'):
        assert command[4] == NAME
        remove_owned()
        return subprocess.CompletedProcess(command, 0, b'', b'')
    if command[:3] == ('docker', 'run', '-d'):
        command = list(command)
        command[3:3] = ['--pull=never', '--memory=1g', '--cpus=2', '--pids-limit=256', '--label', f'libration.candidate={LABEL}']
        command[command.index('-p') + 1] = f'127.0.0.1:{PORT}:5432'
    return original_run(*command, **kwargs)

db_util._run = bounded
from packages.spine.tests.test_console_notices import ConsoleNoticesTest, TENANT
results = {
    'status': 'maker finite performance/semantic evidence, not independent acceptance',
    'python': sys.version, 'image': image, 'worker': 4296, 'port': PORT,
    'limits': '1GiB,2CPU,256pids,loopback,no pull',
    'schema_migrations': len(db_util.MIGRATIONS),
    'settings': {'statement_timeout': '8s', 'jit': 'off', 'work_mem': '16MB'},
    'measurement': 'One EXPLAIN ANALYZE TIMING FALSE per query/size; same transactionless fixture accumulation and ANALYZE as reviewer-two; order baseline,v1,v2. Cache/order/noise are not controlled production measurements.',
    'queries': {mode: {'reader_sha256': sha(path), 'query_sha256': hashlib.sha256(queries[mode].encode()).hexdigest()}
                for mode, path in readers.items()},
    'profiles': [], 'functional': [],
}
started = False

def nodes(node):
    yield node
    for child in node.get('Plans', []):
        yield from nodes(child)

print('Starting owned fictional PG18 worker4296, port9797, finite124 schema.', flush=True)
try:
    ConsoleNoticesTest.setUpClass()
    started = True
    fixture = ConsoleNoticesTest()
    conn = fixture.conn
    conn.execute("SET statement_timeout='8s'")
    conn.execute('SET jit=off')
    conn.execute("SET work_mem='16MB'")
    def seed(n):
        card, notice = fixture._approved()
        conn.execute("INSERT INTO spine.delivery_projections (tenant_id,notice_id,recipient_ref,channel,state,endpoint) SELECT %s,%s,'fictional-fanout-'||g,'sms','endpoint_suppressed','+15550149' FROM generate_series(1,%s) g", (TENANT, notice, n))
        conn.execute("INSERT INTO spine.event_staging (tenant_id,card_id,literal,payload) SELECT %s,%s,'delivery.endpoint_suppressed',jsonb_build_object('notice_id',%s::text,'member_ref','fictional-fanout-'||g,'channel','sms','why','opted_out','_actor',jsonb_build_object('type','system_job','ref','fictional-probe')) FROM generate_series(1,%s) g", (TENANT, card, notice, n))
        return card, notice
    for n in (250, 500, 1000, 2000, 4000):
        card, notice = seed(n)
        params = {'t': TENANT, 'c': card}
        for table in ('delivery_projections', 'notices', 'event_staging', 'events'):
            conn.execute('ANALYZE spine.' + table)
        entry = {'rows': n, 'records': n,
                 'fixture': 'one fictional approved notice, suppressed delivery and unfolded record at each unique recipient grain'}
        for mode, sql in queries.items():
            plan = conn.execute('EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON, TIMING FALSE) ' + sql, params).fetchone()[0][0]
            (HERE / f'plan-{mode}-{n}.json').write_text(json.dumps(plan, indent=2) + '\n')
            entry[mode + '_ms'] = plan['Execution Time']
            entry[mode + '_evidence_nodes'] = [{key: node.get(key) for key in (
                'Node Type', 'Parent Relationship', 'Subplan Name', 'CTE Name',
                'Actual Rows', 'Actual Loops', 'Rows Removed by Filter', 'Hash Cond', 'Join Filter')}
                for node in nodes(plan['Plan']) if node.get('CTE Name') in ('records', 'evidence') or node.get('Subplan Name') == 'CTE evidence']
        v1_rows = conn.execute(queries['v1'], params).fetchall()
        v2_rows = conn.execute(queries['v2'], params).fetchall()
        baseline_rows = conn.execute(queries['baseline'], params).fetchall()
        assert v2_rows == v1_rows
        assert [row[:4] for row in v2_rows] == baseline_rows
        assert v2_rows[0][3:] == (n, [{'cause': 'opted_out', 'count': n}])
        entry['identical_v1_v2_results_and_baseline_counts'] = True
        results['profiles'].append(entry)
        print(json.dumps(entry), flush=True)
    # Exact same three semantic challenges as reviewer-two, plus two
    # canonical UUID near-misses. These are maker reruns, not peer verdicts.
    card, notice = seed(2)
    params = {'t': TENANT, 'c': card}
    def compare():
        old = conn.execute(queries['v1'], params).fetchall()
        new = conn.execute(queries['v2'], params).fetchall()
        assert old == new
        return new
    assert compare()[0][-1] == [{'cause': 'opted_out', 'count': 2}]
    def stage(payload):
        conn.execute("INSERT INTO spine.event_staging (tenant_id,card_id,literal,payload) VALUES (%s,%s,'delivery.endpoint_suppressed',%s)", (TENANT, card, json.dumps(payload)))
    stage({'notice_id': notice.upper(), 'member_ref': 'fictional-fanout-1', 'channel': 'sms', 'why': ['opted_out']})
    mixed = compare()
    assert mixed[0][-1] == [{'cause': 'opted_out', 'count': 1}, {'cause': 'unavailable', 'count': 1}]
    results['functional'].append({'case': 'canonical uppercase malformed why duplicate affects one delivery grain only', 'v1_v2_equal': True, 'causes': mixed[0][-1], 'count': mixed[0][-2]})
    for payload in (
        {'notice_id': notice, 'member_ref': ['fictional-fanout-2'], 'channel': 'sms', 'why': 'notice_resolved'},
        {'notice_id': notice, 'member_ref': 'FICTIONAL-FANOUT-2', 'channel': 'sms', 'why': 'notice_resolved'},
        {'notice_id': notice, 'member_ref': 'fictional-fanout-2', 'channel': ['sms'], 'why': 'notice_resolved'},
    ):
        stage(payload)
    assert compare() == mixed
    results['functional'].append({'case': 'member case and non-string member/channel do not cross grain', 'v1_v2_equal': True, 'unchanged': True})
    for wrong in (notice.replace('-', ''), '{' + notice + '}'):
        stage({'notice_id': wrong, 'member_ref': 'fictional-fanout-2', 'channel': 'sms', 'why': 'notice_resolved'})
    assert compare() == mixed
    results['functional'].append({'case': 'permissive PostgreSQL UUID spellings without hyphens or with braces do not count as canonical string identity', 'v1_v2_equal': True, 'unchanged': True})
    card2, notice2 = fixture._approved()
    conn.execute("INSERT INTO spine.delivery_projections (tenant_id,notice_id,recipient_ref,channel,state) VALUES (%s,%s,'fictional-quarantined','sms','endpoint_suppressed')", (TENANT, notice2))
    conn.execute("INSERT INTO spine.event_staging (tenant_id,card_id,literal,payload,folded) VALUES (%s,%s,'delivery.endpoint_suppressed',%s,true)", (TENANT, card2, json.dumps({'notice_id': notice2, 'member_ref': 'fictional-quarantined', 'channel': 'sms', 'why': 'notice_resolved'})))
    params = {'t': TENANT, 'c': card2}
    assert compare()[0][-1] == [{'cause': 'unavailable', 'count': 1}]
    results['functional'].append({'case': 'folded without sealed successor remains unavailable', 'v1_v2_equal': True})
    results['completed'] = True
    print('All five size comparisons and four semantic equivalence checks passed.', flush=True)
finally:
    if started:
        ConsoleNoticesTest.conn.close()
    remove_owned()
    assert NAME not in subprocess.check_output(['docker', 'ps', '-a', '--format', '{{.Names}}'], text=True).splitlines()
    results['cleanup'] = 'assigned worker absent after label-checked container and volume cleanup'
    inputs = [Path(__file__), V1 / 'reviewer-two/probe_pg.py', V1 / 'reviewer-two/pg-results.json',
              *readers.values(), ROOT / 'packages/spine/tests/test_console_notices.py',
              ROOT / 'packages/spine/tests/db_util.py', *db_util.MIGRATIONS]
    results['input_hashes'] = {str(path): sha(path) for path in inputs}
    RESULT.write_text(json.dumps(results, indent=2) + '\n')
    print(results['cleanup'], flush=True)
