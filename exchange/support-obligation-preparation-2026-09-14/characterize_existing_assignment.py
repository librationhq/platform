"""Run selected current assignment functions with scripted SQL responses.

This characterizes Python control flow, NOT PostgreSQL, authorization, locks,
delivery, clinical classification or a proposed support implementation. No
database/provider/application bootstrap. Prints deterministic JSON to stdout.
"""
from __future__ import annotations

import ast
from dataclasses import fields
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from packages.spine.reasons import has_visible_character
from packages.spine.statespec.model import (
    Base, CardState, Overlay, TERMINALS, terminals_unblocked,
)

SOURCES = (
    "packages/spine/assign/store.py",
    "packages/spine/reasons.py",
    "packages/spine/statespec/model.py",
    "packages/spine/route/apply.py",
    "packages/spine/triage/release.py",
    "db/migrations/0002_sealed_store.sql",
    "db/migrations/0003_cards_and_tuple.sql",
    "ARCHITECTURE.md",
)
SELECTED = (
    "_require_an_instant", "_refuse_a_terminal_card",
    "_require_operator_exists", "_stage", "reassign", "acknowledge",
)


class Scope:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class Cursor(Scope):
    def __init__(self, conn):
        self.conn = conn
        self.row = None

    def execute(self, sql, params):
        self.conn.statements.append(sql)
        self.row = None
        if sql.startswith("SELECT base, resolve FROM spine.cards"):
            self.row = ("active", "owner_assigned")
        elif sql.startswith("SELECT active FROM spine.operators"):
            self.row = (True,)
        elif sql.startswith("UPDATE spine.assignment_states SET state = 'reassigned'"):
            if self.conn.assignment_state == "assigned":
                self.row = ("fictional-old-assignment", "fictional-human-a")
        elif sql.startswith("SELECT state FROM spine.assignment_states"):
            self.row = (self.conn.assignment_state,)
        elif sql.startswith("INSERT INTO spine.event_staging"):
            self.conn.staged.append({"literal": params[2], "payload": json.loads(params[3])})
        elif sql.startswith("INSERT INTO spine.assignment_states"):
            self.row = ("fictional-new-assignment",)
        elif sql.startswith("UPDATE spine.assignment_states SET state = 'assignee_acknowledged'"):
            self.row = ("fictional-human-a",)
        elif sql.startswith("SELECT wo_id, state FROM spine.work_orders"):
            self.row = None
        else:
            raise AssertionError(f"Unscripted SQL: {sql}")

    def fetchone(self):
        return self.row


class Connection:
    def __init__(self, assignment_state):
        self.assignment_state = assignment_state
        self.statements = []
        self.staged = []
        self.requested_card_actions = []

    def transaction(self):
        return Scope()

    def cursor(self):
        return Cursor(self)


def capture_action(conn, tenant_id, card_id, action, payload, **kwargs):
    conn.requested_card_actions.append({"action": action, **kwargs})


def main():
    before = {p: sha256((ROOT / p).read_bytes()).hexdigest() for p in SOURCES}
    path = ROOT / SOURCES[0]
    tree = ast.parse(path.read_text())
    functions = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in SELECTED]
    assert {n.name for n in functions} == set(SELECTED)
    env = {
        "datetime": datetime, "json": json,
        "has_visible_character": has_visible_character,
        "_TERMINAL_BASES": tuple(sorted(b.value for b in TERMINALS)),
        "commit_action": capture_action,
    }
    exec(compile(ast.Module(body=functions, type_ignores=[]), str(path), "exec"), env)
    now = datetime(2026, 1, 1, tzinfo=timezone.utc)
    attempts = []
    for state in ("assigned", "assignee_acknowledged"):
        conn = Connection(state)
        try:
            result = env["reassign"](
                conn, tenant_id="fictional-tenant", card_id="fictional-card",
                new_assignee_ref="fictional-human-b", by="fictional-dispatcher",
                reason="Fictional control-flow probe.", now=now,
                ack_deadline=now + timedelta(minutes=1),
            )
            outcome = {"returned": result}
        except ValueError as exc:
            outcome = {"exception": "ValueError", "reason": str(exc)}
        attempts.append({"starting_assignment_state": state, **outcome,
                         "staged": conn.staged, "sql": conn.statements})
    conn = Connection("assigned")
    env["acknowledge"](conn, tenant_id="fictional-tenant", card_id="fictional-card", now=now)
    guards = {
        "otherwise_empty_active_card": terminals_unblocked(CardState(base=Base.ACTIVE)),
        "engaged_emergency": terminals_unblocked(CardState(base=Base.ACTIVE, overlay=Overlay.ENGAGED)),
        "open_existing_escalation": terminals_unblocked(CardState(base=Base.ACTIVE, stale_pending=True)),
    }
    after = {p: sha256((ROOT / p).read_bytes()).hexdigest() for p in SOURCES}
    assert before == after
    assert attempts[0]["returned"] == "fictional-new-assignment"
    assert [x["literal"] for x in attempts[0]["staged"]] == ["assign.reassigned", "assign.assigned"]
    assert attempts[1]["exception"] == "ValueError" and not attempts[1]["staged"]
    assert [x["action"] for x in conn.requested_card_actions] == ["resolve_ack"]
    assert guards == {"otherwise_empty_active_card": True, "engaged_emergency": False,
                      "open_existing_escalation": False}
    print(json.dumps({
        "scope": "Current Python functions extracted unchanged by AST; scripted SQL responses. No SQL execution, transaction/lock test, authorization test or support implementation.",
        "selected_functions": list(SELECTED),
        "reassignment_attempts": attempts,
        "acknowledgment": {"staged": conn.staged, "requested_card_actions": conn.requested_card_actions,
                            "sql": conn.statements},
        "card_state_fields": [f.name for f in fields(CardState)],
        "actual_terminal_predicate": guards,
        "interpretation_limit": "The actual predicate has no support input today. This does not show a real support card closing: that proposed object does not exist. The acknowledgment records a requested resolve_ack call, not an executed card update.",
        "source_sha256": before, "sources_unchanged": before == after,
    }, indent=2))


if __name__ == "__main__":
    main()
