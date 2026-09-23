"""Hold one fictional notice, then change it only on the explicit release word.

This is a database interleaving fixture, never HTTP interception or product code.
EOF/interruption/error rolls back and closes the connection.
"""
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
os.environ['SPINE_TEST_WORKER'] = '4283'
from packages.spine.tests import db_util
import psycopg

SUBJECT = json.loads((HERE / 'initial-database.json').read_text())['subjects']['changed_approval']
owned = subprocess.run(['docker', 'inspect', '--format',
    '{{index .Config.Labels "libration.candidate"}}', 'spine-intake-test-pg-4283'],
    check=True, capture_output=True, text=True)
assert owned.stdout.strip() == 'r6-notice-live-transport'
events = []


def record(value):
    events.append(value)
    (HERE / 'held-notice-events.json').write_text(json.dumps(events, indent=2, default=str) + '\n')
    print(json.dumps(value, default=str), flush=True)


with psycopg.connect(db_util.DSN) as conn:
    conn.execute("SELECT set_config('app.tenant_id',%s,true)", (db_util.TENANT,))
    row = conn.execute('SELECT notice_id,state,owner_ref FROM spine.notices '
        'WHERE tenant_id=%s AND notice_id=%s FOR UPDATE',
        (db_util.TENANT, SUBJECT['notice_id'])).fetchone()
    assert row is not None and row[1] == 'draft' and row[2] == 'ops-lead', row
    record({'stage':'notice lock held', 'row':row})
    if input() != 'release':
        raise RuntimeError('No release word; fixture change rolled back')
    conn.execute("UPDATE spine.notices SET owner_ref='grounds-night' "
        'WHERE tenant_id=%s AND notice_id=%s', (db_util.TENANT, SUBJECT['notice_id']))
    conn.commit()
    record({'stage':'owner changed and lock released', 'notice_id':SUBJECT['notice_id']})
