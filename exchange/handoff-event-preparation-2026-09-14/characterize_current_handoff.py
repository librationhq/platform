"""Characterize current M5a render/confirmation functions with scripted SQL.

AST-extracted actual function bodies, no decorators or HTTP registration.
The in-memory cursor supplies row locks, CAS results and event staging; these
are scripted behaviors, not database, concurrency, auth or proof-fold tests.
No browser, real person, provider, handoff, template or standing approval is
used. Returned flags and staged payloads are not proof of rendered guidance
or delivered/accepted help. The historical-reengagement row is synthetic.
"""
from __future__ import annotations

import ast
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from types import SimpleNamespace
import uuid

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from packages.spine.reasons import has_visible_character

SOURCES = (
    "packages/spine/api/app.py",
    "packages/spine/triage/release.py",
    "packages/spine/reasons.py",
    "packages/spine/api/console_api.py",
    "packages/spine/statespec/model.py",
    "ARCHITECTURE.md",
)
T = "00000000-0000-4000-8000-0000000000ed"
C = "00000000-0000-4000-8000-0000000000ec"
R = "00000000-0000-4000-8000-0000000000eb"


def definition(path, name):
    tree = ast.parse((ROOT / path).read_text())
    found = [deepcopy(n) for n in tree.body
             if isinstance(n, ast.FunctionDef) and n.name == name]
    assert len(found) == 1
    found[0].decorator_list = []
    return compile(ast.Module(body=found, type_ignores=[]), path, "exec")


class Scope:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class Cursor(Scope):
    def __init__(self, conn):
        self.conn = conn
        self.row = None
        self.rowcount = 0

    def execute(self, sql, params):
        self.row, self.rowcount = None, 0
        self.conn.sql.append(sql)
        if sql.startswith("SELECT set_config"):
            return
        if sql.startswith("SELECT r.card_id, c.overlay"):
            self.row = (C, self.conn.overlay)
        elif sql.startswith("SELECT count(*) FROM spine.event_staging"):
            self.row = (sum(e['literal'] == 'redirect.deflection_sealed'
                            for e in self.conn.events),)
        elif sql.startswith("UPDATE spine.cards SET overlay = 'contact_attempted'"):
            if self.conn.overlay == 'engaged':
                self.conn.overlay = 'contact_attempted'
                self.rowcount = 1
        elif sql.startswith("UPDATE spine.cards SET overlay = 'handoff_confirmed'"):
            if self.conn.overlay == 'contact_attempted':
                self.conn.overlay = 'handoff_confirmed'
                self.rowcount = 1
        elif sql.startswith("SELECT overlay FROM spine.cards"):
            self.row = (self.conn.overlay,)
        elif sql.startswith("INSERT INTO spine.event_staging"):
            literal = re.search(r"'(redirect\.[a-z_]+)'", sql).group(1)
            self.conn.events.append({'literal': literal,
                                     'payload': json.loads(params[-1])})
            self.rowcount = 1
        else:
            raise AssertionError(f'Unscripted SQL: {sql}')

    def fetchone(self):
        return self.row


class Connection(Scope):
    def __init__(self, overlay, legacy_seal=False):
        self.overlay = overlay
        self.events = ([{'literal': 'redirect.deflection_sealed',
                         'payload': {'fixture': 'synthetic older engagement'}}]
                       if legacy_seal else [])
        self.sql = []

    def cursor(self):
        return Cursor(self)

    def transaction(self):
        return Scope()


def main():
    before = {p: sha256((ROOT / p).read_bytes()).hexdigest() for p in SOURCES}
    render = {'uuid': uuid, 'DeflectionSealOut': SimpleNamespace,
              'os': SimpleNamespace(environ={'SPINE_TENANT_ID': T})}
    release = {'json': json, 'has_visible_character': has_visible_character,
               'assert_session_tenant': lambda *a, **kw: None}
    exec(definition(SOURCES[0], 'deflection_rendered'), render)
    exec(definition(SOURCES[1], 'confirm_handoff'), release)
    scenarios = (
        ('engaged_confirmation_without_render', 'engaged', False, ('confirm',)),
        ('engaged_render_only', 'engaged', False, ('render',)),
        ('engaged_render_then_confirm', 'engaged', False, ('render', 'confirm')),
        ('engaged_duplicate_render_then_confirm', 'engaged', False,
         ('render', 'render', 'confirm')),
        ('attempted_without_held_seal', 'contact_attempted', False,
         ('render', 'confirm')),
        ('no_overlay_render', 'none', False, ('render',)),
        ('confirmed_render', 'handoff_confirmed', False, ('render',)),
        ('synthetic_reengagement_with_legacy_seal', 'engaged', True, ('render',)),
        ('duplicate_confirmation', 'contact_attempted', False,
         ('confirm', 'confirm')),
    )
    cases = []
    for name, overlay, old_seal, actions in scenarios:
        conn = Connection(overlay, old_seal)
        render['_conn'] = lambda: conn
        steps = []
        for action in actions:
            start = len(conn.events)
            try:
                if action == 'render':
                    out = render['deflection_rendered'](uuid.UUID(R))
                    result = vars(out)
                else:
                    release['confirm_handoff'](
                        conn, tenant_id=T, card_id=C,
                        actor_ref='op.fictional-reviewer',
                        reason='Fictional rehearsal confirmation; no contact occurred.')
                    result = {'returned': None}
                outcome = {'kind': 'returned', 'result': result}
            except Exception as exc:
                outcome = {'kind': type(exc).__name__, 'message': str(exc)}
                if hasattr(exc, 'status_code'):
                    outcome['status_code'] = exc.status_code
            steps.append({'action': action, 'outcome': outcome,
                          'overlay_after': conn.overlay,
                          'new_staged_events': deepcopy(conn.events[start:])})
        cases.append({'scenario': name, 'initial_overlay': overlay,
                      'synthetic_legacy_seal': old_seal, 'steps': steps,
                      'final_overlay': conn.overlay,
                      'staged_events': conn.events,
                      'sql_statement_count': len(conn.sql)})
    after = {p: sha256((ROOT / p).read_bytes()).hexdigest() for p in SOURCES}
    assert before == after
    print(json.dumps({'scope': __doc__, 'cases': cases,
                      'source_sha256': before, 'sources_unchanged': True,
                      'limits': 'Nine scripted scenarios, not nine end-to-end tests. '
                      'No actual render, authentication, SQL transaction, standing '
                      'artifact, send, human confirmation or proof fold was exercised. '
                      'The reengagement initial state is a fixture, not an implemented '
                      'reengagement performer. No product or safeguard changed.'}, indent=2))


if __name__ == '__main__':
    main()
