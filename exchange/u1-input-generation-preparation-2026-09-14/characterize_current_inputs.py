"""Current input-reference/render/record seams with scripted SQL.

Actual AST-selected _pending_cards, prompts_for, _reports and render functions;
actual Prompt/hash, claim parsing and record_step. Database/session/transaction
behavior is scripted. No pipeline, provider, live mutation or authorization is
executed. The two-report interleave is synthetic: the current pending-reader
comment says no current live writer produces a multi-report card. This probes
the contract needed for the committed future multi-report/input-context work,
not a claim that this schedule is reachable in production today.
"""
from __future__ import annotations

import ast
from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from packages.spine.understand.runs import (
    Prompt, _withhold_prose, parse_response, prompt_hash, record_step,
)

SOURCES = (
    'packages/spine/understand/prompts.py',
    'packages/spine/understand/contracts.py',
    'packages/spine/understand/runs.py',
    'packages/spine/worker.py',
    'packages/spine/understand/pipeline.py',
)
TENANT = '00000000-0000-4000-8000-0000000000e8'
CARD = '00000000-0000-4000-8000-0000000000e7'
REPORT_A = '00000000-0000-4000-8000-0000000000e6'
REPORT_B = '00000000-0000-4000-8000-0000000000e5'
RUN = '00000000-0000-4000-8000-0000000000e4'


def definitions(path, names):
    tree = ast.parse((ROOT / path).read_text())
    selected = []
    for n in tree.body:
        target = (n.targets[0] if isinstance(n, ast.Assign) and len(n.targets) == 1
                  else n.target if isinstance(n, ast.AnnAssign) else None)
        if isinstance(n, ast.FunctionDef) and n.name in names:
            c = deepcopy(n)
            c.decorator_list = []
            selected.append(c)
        elif isinstance(target, ast.Name) and target.id in names:
            selected.append(deepcopy(n))
    return compile(ast.Module(body=selected, type_ignores=[]), path, 'exec')


class Scope:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class Cursor(Scope):
    def __init__(self, conn):
        self.conn = conn
        self.rows = []

    def execute(self, sql, params):
        self.conn.sql.append(sql)
        if sql.startswith('SELECT c.card_id, array_agg'):
            self.rows = [(CARD, [r['id'] for r in self.conn.reports])]
        elif sql.startswith('SELECT received_at, source_channel'):
            self.rows = [(r['received'], r['channel'], r['tier'], r['words'])
                         for r in self.conn.reports]
        elif sql.startswith('INSERT INTO spine.ai_runs'):
            self.conn.runs.append({
                'step': params[2], 'prompt_hash': params[5].hex(),
                'input_refs': json.loads(params[6]),
                'source_refs': json.loads(params[13]),
                'output': json.loads(params[7]),
            })
            self.rows = [(RUN,)]
        elif sql.startswith('INSERT INTO spine.event_staging'):
            self.conn.events.append({'literal': params[2],
                                     'payload': json.loads(params[3])})
            self.rows = []
        else:
            raise AssertionError(f'Unscripted SQL: {sql}')

    def fetchall(self):
        return self.rows

    def fetchone(self):
        return self.rows[0]


class Connection:
    def __init__(self):
        self.reports = [dict(id=REPORT_A,
            received=datetime(2026, 1, 1, 0, 0, tzinfo=timezone.utc),
            channel='member_web', tier='unverified',
            words='The east door is stuck.')]
        self.runs, self.events, self.sql = [], [], []

    def cursor(self):
        return Cursor(self)

    def transaction(self):
        return Scope()


def main():
    before = {n: sha256((ROOT / n).read_bytes()).hexdigest() for n in SOURCES}
    env = {'Prompt': Prompt, '_withhold_prose': _withhold_prose, 'json': json,
           'session_tenant': lambda cur: TENANT}
    names = {'STANDING_INSTRUCTION', 'STEP_TURNS', 'render_report',
             'render_card_so_far', 'prompts_for', '_reports'}
    exec(definitions(SOURCES[0], names), env)
    pending = {'assert_session_tenant': lambda *a, **kw: None}
    exec(definitions(SOURCES[3], {'_pending_cards'}), pending)
    u1 = parse_response('u1', dict(rationale='Fictional fixture claim.',
        confidence=0.75, campus_relevant=True, emergency_like=False,
        category_hint=None, person_implicating=False))
    cases = []
    for mode in ('stable', 'changed_report_metadata', 'synthetic_added_report'):
        conn = Connection()
        _, refs = pending['_pending_cards'](conn, tenant_id=TENANT, limit=1)[0]
        first = env['prompts_for'](conn, CARD, 'u1', {},
            taxonomy_release='fictional-taxonomy', graph_release=None)
        before_ids = [r['id'] for r in conn.reports]
        if mode == 'changed_report_metadata':
            conn.reports[0]['tier'] = 'authenticated_member'
        elif mode == 'synthetic_added_report':
            conn.reports.append(dict(id=REPORT_B,
                received=datetime(2026, 1, 1, 0, 1, tzinfo=timezone.utc),
                channel='member_sms', tier='unverified',
                words='The west path has no lighting.'))
        repeated_u1 = env['prompts_for'](conn, CARD, 'u1', {},
            taxonomy_release='fictional-taxonomy', graph_release=None)
        later = env['prompts_for'](conn, CARD, 'u4', {'u1': u1},
            taxonomy_release='fictional-taxonomy', graph_release=None)
        record_step(conn, tenant_id=TENANT, card_id=CARD, step='u4',
            model_id='fictional-requested-model', model_version='fixture',
            prompt=later, input_refs=refs,
            response=dict(rationale='Fictional fixture claim.', confidence=0.75,
                          urgency='routine', safety_adjacent=False,
                          person_implicating=False))
        cases.append({
            'scenario': mode, 'pending_input_refs': refs,
            'initial_report_ids': before_ids,
            'scripted_current_report_ids': [r['id'] for r in conn.reports],
            'initial_u1_hash': prompt_hash(first).hex(),
            'repeated_u1_hash': prompt_hash(repeated_u1).hex(),
            'same_u1_bytes': first == repeated_u1,
            'later_u4_hash': prompt_hash(later).hex(),
            'later_has_added_report_words': 'The west path has no lighting.' in later.user,
            'later_has_current_verification': 'reporter verification: authenticated_member' in later.user,
            'later_prior_u1_claim_still_present': '"campus_relevant": true' in later.user,
            'initial_u1_has_reported_context_header': 'REPORTED CONTEXT FOR U1' in first.user,
            'later_report_block_count': later.user.count('REPORT\n  received:'),
            'staged_run': conn.runs[0], 'staged_events': conn.events,
        })
    after = {n: sha256((ROOT / n).read_bytes()).hexdigest() for n in SOURCES}
    assert before == after
    print(json.dumps({'scope': __doc__, 'cases': cases,
                      'source_sha256': before, 'sources_unchanged': True,
                      'limits': 'Three scripted schedules. SQL/order/session/transactions '
                      'are substituted. No actual writer creates the changed metadata '
                      'or added-report schedule here; production reachability is not '
                      'established. No full pipeline, actual model call, authorization, '
                      'privacy effect, database commit or proof fold is exercised. '
                      'The source hash covers current inputs, not a qualified generation.'},
                     indent=2))


if __name__ == '__main__':
    main()
