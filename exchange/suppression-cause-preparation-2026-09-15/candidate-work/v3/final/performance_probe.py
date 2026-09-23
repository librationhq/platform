"""Isolated fictional profiles; rotated baseline/v1/v2/v3 plans and checks.

Performance regression assertions concern unnecessary scans/groups, not a
timing SLO. This exchange harness does not add or amend a product gate.
"""
import ast
import hashlib
import json
import os
from pathlib import Path
import socket
import statistics
import subprocess
import sys

HERE = Path(__file__).resolve().parent
V1 = HERE.parents[1]
V2 = V1 / 'v2'
ROOT = HERE.parents[4]
NAME = 'spine-intake-test-pg-4296'
PORT = 9797
LABEL = 'suppression-v3-final-performance-20260915'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert not (HERE / 'performance-results.json').exists(), 'Never overwrite evidence'
assert sha(V2 / 'source-manifest.json') == '00e91882db78962e1ad21f17b83dbfd5a58dd2282eeb928e5afba3bdeb03bfcf'
bindings = json.loads((HERE / 'preparation-inputs.json').read_text())
readers = {
    'baseline': HERE / 'baseline/packages/spine/console/notice_read.py',
    'v1': V1 / 'files/packages/spine/console/notice_read.py',
    'v2': V2 / 'files/packages/spine/console/notice_read.py',
    'v3': HERE / 'files/packages/spine/console/notice_read.py',
}
expected = {'baseline': '59284c802db19957308a3c55dcd318fbb5605a23b3b2614b7ce46324f7b01825',
    'v1': 'b06a4fdd9542db3dca1ddf16383b596c4746d0a93f100e6ab1d3bc8d03dbb6ed',
    'v2': 'cd4fba2528e5e45333a8719de70d2ce273738b76f3e370d6066fa765fd7dde73',
    'v3': bindings['reader']}
queries = {}
for mode, path in readers.items():
    assert sha(path) == expected[mode]
    found = [n.value for n in ast.parse(path.read_text()).body if isinstance(n, ast.Assign)
             and any(isinstance(t, ast.Name) and t.id == '_DELIVERIES' for t in n.targets)]
    assert len(found) == 1
    queries[mode] = ast.literal_eval(found[0])
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
os.environ.update(PYTHONDONTWRITEBYTECODE='1', SPINE_TEST_WORKER='4296',
    SPINE_DATABASE_URL='postgresql://postgres:test@127.0.0.1:9797/postgres',
    SPINE_SESSION_SECRET='fictional-v3-performance-secret',
    SPINE_PAGE_BASE_URL='https://notice.example.edu')
def names():
    return subprocess.check_output(['docker', 'ps', '-a', '--format', '{{.Names}}'], text=True).splitlines()
assert NAME not in names(), 'Assigned worker occupied; no action taken'
with socket.socket() as sock:
    sock.bind(('127.0.0.1', PORT))
image = subprocess.check_output(['docker', 'image', 'inspect', 'pgvector/pgvector:pg18', '--format', '{{.Id}}'], text=True).strip()
assert image == 'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
from packages.spine.tests import db_util
assert (db_util.CONTAINER, db_util.PORT) == (NAME, PORT)
assert len(db_util.MIGRATIONS) == 124
original_run = db_util._run
def remove():
    out = subprocess.run(['docker', 'inspect', '--format', '{{index .Config.Labels "libration.candidate"}}', NAME], text=True, capture_output=True)
    if out.returncode:
        return
    assert out.stdout.strip() == LABEL, 'Cleanup refused: owner differs'
    subprocess.run(['docker', 'rm', '-f', '-v', NAME], check=True, capture_output=True)
def bounded(*cmd, **kwargs):
    if cmd[:4] == ('docker', 'rm', '-f', '-v'):
        assert cmd[4] == NAME
        remove()
        return subprocess.CompletedProcess(cmd, 0, b'', b'')
    if cmd[:3] == ('docker', 'run', '-d'):
        cmd = list(cmd)
        cmd[3:3] = ['--pull=never', '--memory=1g', '--cpus=2', '--pids-limit=256', '--label', f'libration.candidate={LABEL}']
        cmd[cmd.index('-p') + 1] = f'127.0.0.1:{PORT}:5432'
    return original_run(*cmd, **kwargs)
db_util._run = bounded
from packages.spine.tests.test_console_notices import ConsoleNoticesTest, TENANT
results = {'status': 'maker bounded regression evidence; no independent verdict',
    'python': sys.version, 'image': image, 'worker': 4296, 'port': PORT,
    'limits': '1GiB,2CPU,256pids,loopback,no pull', 'migrations': 124,
    'settings': {'jit': 'off', 'work_mem': '4MB', 'statement_timeout': '8s'},
    'measurement': 'Four samples per profile in rotated baseline/v1/v2/v3 order, every mode once in each order position. Each profile has its own rollback-only transaction; no profile history survives into the next. Statistics refreshed on all four tables. Local medians, not production percentiles/SLO.',
    'query_hashes': {mode: hashlib.sha256(sql.encode()).hexdigest() for mode, sql in queries.items()},
    'reader_hashes': expected, 'profiles': [], 'functional': []}
started = False
def nodes(node):
    yield node
    for child in node.get('Plans', []):
        yield from nodes(child)
def describe(plan, suppressed):
    all_nodes = list(nodes(plan['Plan']))
    history = [{k: node.get(k) for k in ('Node Type', 'Relation Name', 'Actual Rows', 'Actual Loops', 'Rows Removed by Filter')}
               for node in all_nodes if node.get('Relation Name') in ('events', 'event_staging')]
    evidence = [{k: node.get(k) for k in ('Node Type', 'CTE Name', 'Subplan Name', 'Actual Rows', 'Actual Loops', 'Rows Removed by Filter', 'HashAgg Batches', 'Disk Usage')}
                for node in all_nodes if node.get('CTE Name') in ('records', 'evidence', 'needed') or node.get('Subplan Name') in ('CTE evidence', 'CTE records')]
    groups = [n for n in all_nodes if n.get('Subplan Name') == 'CTE evidence']
    failures = []
    if suppressed == 0 and any((n['Actual Loops'] or 0) > 0 for n in history):
        failures.append('zero-needed history relation executed')
    if any(n.get('Actual Rows', 0) > suppressed for n in groups):
        failures.append('aggregated unrelated evidence grains')
    if suppressed > 1:
        if any(n.get('CTE Name') == 'needed' and n.get('Actual Loops', 0) > 1 for n in all_nodes):
            failures.append('repeated needed-grain scan on multi-grain profile')
        for n in all_nodes:
            if n.get('Node Type') == 'Materialize' and n.get('Actual Loops', 0) > 1:
                if any(c.get('CTE Name') == 'needed' and c.get('Actual Rows', 0) > 1 for c in nodes(n)):
                    failures.append('repeated materialized multi-grain needed set')
    return {'history': history, 'evidence': evidence, 'regression_failures': failures,
            'temp_read_blocks': plan['Plan'].get('Temp Read Blocks', 0),
            'temp_written_blocks': plan['Plan'].get('Temp Written Blocks', 0)}
print('Isolated rotated suppression v3 profile run; worker4296 existing capped PG18.', flush=True)
try:
    ConsoleNoticesTest.setUpClass()
    started = True
    fixture = ConsoleNoticesTest()
    conn = fixture.conn
    conn.execute("SET statement_timeout='8s'")
    conn.execute('SET jit=off')
    conn.execute("SET work_mem='4MB'")
    def seed(deliveries, suppressed, records):
        assert 0 <= suppressed <= deliveries and records >= suppressed
        card, notice = fixture._approved()
        if deliveries:
            conn.execute("INSERT INTO spine.delivery_projections(tenant_id,notice_id,recipient_ref,channel,state,endpoint) SELECT %s,%s,'fictional-person-'||g,'sms',CASE WHEN g<=%s THEN 'endpoint_suppressed' ELSE 'queued' END,'555-0101' FROM generate_series(1,%s) g", (TENANT, notice, suppressed, deliveries))
        if records:
            conn.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) SELECT %s,%s,'delivery.endpoint_suppressed',jsonb_build_object('notice_id',%s::text,'member_ref',CASE WHEN g<=%s THEN 'fictional-person-'||g ELSE 'unrelated-history-'||g END,'channel','sms','why','opted_out','_actor',jsonb_build_object('type','system_job','ref','fictional-probe')) FROM generate_series(1,%s) g", (TENANT, card, notice, suppressed, records))
        return card, notice
    def get(mode, card):
        return conn.execute(queries[mode], {'t': TENANT, 'c': card}).fetchall()
    profiles = [('dense1024', 1024, 1024, 1024), ('dense4096', 4096, 4096, 4096),
        ('queued0', 2048, 0, 0), ('queued8192', 2048, 0, 8192),
        ('queued32768', 2048, 0, 32768), ('sparse32768', 64, 1, 32768),
        ('unrelated2304', 384, 384, 2304), ('empty32768', 0, 0, 32768)]
    baseline_counts = conn.execute('SELECT (SELECT count(*) FROM spine.delivery_projections),(SELECT count(*) FROM spine.event_staging)').fetchone()
    for name, deliveries, suppressed, records in profiles:
        with conn.transaction(force_rollback=True):
            card, notice = seed(deliveries, suppressed, records)
            for table in ('delivery_projections', 'notices', 'event_staging', 'events'):
                conn.execute('ANALYZE spine.' + table)
            entry = {'name': name, 'deliveries': deliveries, 'suppressed': suppressed, 'history_records': records,
                     'samples': {mode: [] for mode in queries}, 'plan_summaries': []}
            for rep in range(4):
                order = list(queries)
                order = order[rep:] + order[:rep]
                for mode in order:
                    plan = conn.execute('EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON, TIMING FALSE) ' + queries[mode], {'t': TENANT, 'c': card}).fetchone()[0][0]
                    filename = f'plan-{name}-{mode}-{rep}.json'
                    assert not (HERE / filename).exists()
                    (HERE / filename).write_text(json.dumps(plan, indent=2) + '\n')
                    entry['samples'][mode].append(plan['Execution Time'])
                    summary = describe(plan, suppressed)
                    entry['plan_summaries'].append({'mode': mode, 'round': rep, 'file': filename, **summary})
                    if mode == 'v3':
                        assert not summary['regression_failures'], (name, summary)
                        assert all((n['Actual Loops'] or 0) <= 1 for n in summary['history']), (name, summary)
            old, middle, current = (get(mode, card) for mode in ('v1', 'v2', 'v3'))
            assert old == middle == current
            assert [row[:4] for row in current] == get('baseline', card)
            assert sum(row[3] for row in current) == deliveries
            assert sum(cause['count'] for row in current for cause in row[4]) == suppressed
            entry['medians'] = {mode: statistics.median(times) for mode, times in entry['samples'].items()}
            entry['v1_v2_v3_equal_baseline_counts_conserved'] = True
            results['profiles'].append(entry)
            print(json.dumps({k: entry[k] for k in ('name', 'deliveries', 'suppressed', 'history_records', 'medians', 'v1_v2_v3_equal_baseline_counts_conserved')}), flush=True)
        assert conn.execute('SELECT (SELECT count(*) FROM spine.delivery_projections),(SELECT count(*) FROM spine.event_staging)').fetchone() == baseline_counts
    # Separate rollback-only semantic control; never feed this backlog to fold.
    with conn.transaction(force_rollback=True):
        card, notice = seed(3, 3, 3)
        def add(payload, folded=False):
            conn.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload,folded) VALUES(%s,%s,'delivery.endpoint_suppressed',%s,%s)", (TENANT, card, json.dumps(payload), folded))
        def equal(label):
            values = [get(mode, card) for mode in ('v1', 'v2', 'v3')]
            assert values[0] == values[1] == values[2]
            assert sum(row[3] for row in values[2]) == 3
            assert sum(c['count'] for row in values[2] for c in row[4]) == 3
            results['functional'].append({'case': label, 'equal_three_versions': True, 'causes': values[2][0][4]})
            return values[2][0][4]
        add({'notice_id': notice.upper(), 'member_ref': 'fictional-person-1', 'channel': 'sms', 'why': ['opted_out']})
        assert equal('uppercase canonical malformed-why duplicate is retained') == [{'cause': 'opted_out', 'count': 2}, {'cause': 'unavailable', 'count': 1}]
        for raw in (notice.replace('-', ''), '{' + notice + '}'):
            add({'notice_id': raw, 'member_ref': 'fictional-person-2', 'channel': 'sms', 'why': 'notice_resolved'})
        for field, value in (('notice_id', [notice]), ('member_ref', ['fictional-person-2']), ('channel', ['sms']), ('member_ref', 'FICTIONAL-PERSON-2')):
            payload = {'notice_id': notice, 'member_ref': 'fictional-person-2', 'channel': 'sms', 'why': 'notice_expired'}
            payload[field] = value
            add(payload)
        assert equal('strict identity types/case and canonical UUID near-misses remain unrelated') == [{'cause': 'opted_out', 'count': 2}, {'cause': 'unavailable', 'count': 1}]
        for _ in range(1200):
            add({'notice_id': notice, 'member_ref': 'fictional-person-2', 'channel': 'sms', 'why': None})
        assert equal('all1200 matching malformed why records remain duplicate evidence') == [{'cause': 'opted_out', 'count': 1}, {'cause': 'unavailable', 'count': 2}]
        add({'notice_id': notice, 'member_ref': 'fictional-person-3', 'channel': 'sms', 'why': 'notice_expired'}, folded=True)
        assert equal('folded-without-sealed contradictory stage excluded') == [{'cause': 'opted_out', 'count': 1}, {'cause': 'unavailable', 'count': 2}]
        add({'notice_id': notice, 'member_ref': 'fictional-person-3', 'channel': 'sms', 'why': 'opted_out'})
        assert equal('identical recognized duplicate remains unavailable') == [{'cause': 'unavailable', 'count': 3}]
    results['completed'] = True
    print('All isolated profiles and five three-version semantic controls passed.', flush=True)
finally:
    if started:
        ConsoleNoticesTest.conn.close()
    remove()
    assert NAME not in names()
    results['cleanup'] = 'assigned worker absent after label-checked container/volume cleanup'
    inputs = [Path(__file__), HERE / 'preparation-inputs.json', *readers.values(),
              ROOT / 'packages/spine/tests/db_util.py', ROOT / 'packages/spine/tests/test_console_notices.py', *db_util.MIGRATIONS]
    results['input_hashes'] = {str(path): sha(path) for path in inputs}
    (HERE / 'performance-results.json').write_text(json.dumps(results, indent=2) + '\n')
    print(results['cleanup'], flush=True)
