"""Current SMS-to-intake signal characterization, with scripted dependencies.

Executes unchanged selected function bodies, without decorators/HTTP registration.
The submit_report replacement bypasses the damper: admitted mode calls actual
intake_report with fixed normal priority, queued mode returns a scripted queue
result. SQL, session checks and envelope commitments are fake. No send occurs.
Prints JSON only. This is not a real API/DB/queue/provider or clinical test.
"""
from __future__ import annotations

import ast
from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import sys
from types import SimpleNamespace
from typing import Any

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from packages.spine.intake.tripwire import TRIPWIRE_VERSION, tripwire_hit
from packages.spine.reasons import has_visible_character

SOURCES = (
    "packages/spine/api/app.py", "packages/spine/intake/intake.py",
    "packages/spine/intake/tripwire.py", "packages/spine/intake/damper.py",
    "packages/spine/reasons.py", "web/src/SafetyLine.tsx",
    "web/src/EmergencyHelp.tsx", "ARCHITECTURE.md",
)


def definitions(path, names):
    tree = ast.parse((ROOT / path).read_text())
    nodes = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            copied = deepcopy(node)
            copied.decorator_list = []
            nodes.append(copied)
        elif isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id in names for target in node.targets
        ):
            nodes.append(deepcopy(node))
    return compile(ast.Module(body=nodes, type_ignores=[]), path, "exec")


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
        self.row = None
        if sql.startswith("SELECT set_config"):
            return
        if sql.startswith("SELECT EXISTS"):
            self.row = (False,)
        elif sql.startswith("INSERT INTO spine.cards"):
            self.conn.overlay = params[1]
            self.row = ("fictional-card",)
        elif sql.startswith("INSERT INTO spine.reports"):
            self.conn.report_priority = params[-1]
            self.row = ("fictional-report",)
        elif sql.startswith("INSERT INTO spine.event_staging"):
            self.conn.intake_event = json.loads(params[-1])
        else:
            raise AssertionError(f"Unscripted SQL: {sql}")

    def fetchone(self):
        return self.row


class Connection(Scope):
    def __init__(self):
        self.overlay = None
        self.report_priority = None
        self.intake_event = None
        self.submitted = None

    def transaction(self):
        return Scope()

    def cursor(self):
        return Cursor(self)


class FixedDatetime(datetime):
    @classmethod
    def now(cls, tz=None):
        return cls(2026, 1, 1, tzinfo=timezone.utc)


def main():
    before = {p: sha256((ROOT / p).read_bytes()).hexdigest() for p in SOURCES}
    intake = {
        "datetime": FixedDatetime, "timezone": timezone, "Any": Any,
        "TRIPWIRE_VERSION": TRIPWIRE_VERSION, "tripwire_hit": tripwire_hit,
        "has_visible_character": has_visible_character,
        "ensure_envelope": lambda *a, **kw: ("fictional-dek", b"fictional-salt"),
        "content_commitment": lambda *a, **kw: {"probe": "not a real commitment"},
    }
    exec(definitions(SOURCES[1], {"_ALLOWED_CHANNELS", "_ALLOWED_TIERS", "PRIORITY_ORDER", "intake_report"}), intake)
    sms = {
        "os": SimpleNamespace(environ={"SPINE_TENANT_ID": "fictional-tenant"}),
        "SmsInboundIn": SimpleNamespace, "SmsInboundOut": SimpleNamespace,
        "assert_session_tenant": lambda *a, **kw: None,
        "_witnessed_tier": lambda: "unverified",
        "_server_provenance": lambda: {"source": "member_sms", "chain": "relay"},
        "_safety_line_elevated": lambda: False, "tripwire_hit": tripwire_hit,
    }
    names = {"SMS_CHANNEL", "SMS_SAFETY_LINE", "SMS_EMERGENCY_REDIRECT", "SMS_EMERGENCY_KEYWORDS", "sms_inbound"}
    exec(definitions(SOURCES[0], names), sms)
    rows = []
    for disposition in ("admitted", "overflowed"):
        for word in (*sms["SMS_EMERGENCY_KEYWORDS"], "smoke"):
            conn = Connection()
            sms["_conn"] = lambda: conn

            def submit(c, **kwargs):
                c.submitted = deepcopy(kwargs)
                if disposition == "overflowed":
                    return {"disposition": "overflowed"}
                result = intake["intake_report"](c, intake_priority="normal", **kwargs)
                return {"disposition": "admitted", **result}

            sms["submit_report"] = submit
            result = sms["sms_inbound"](SimpleNamespace(body=word, from_number="555-0101"))
            rows.append({
                "input": word, "scripted_admission": disposition,
                "actual_lexicon_hit": tripwire_hit(word),
                "returned_emergency_redirect": result.emergency_redirect,
                "returned_disposition": result.disposition,
                "submitted_keyword_names": sorted(conn.submitted),
                "submitted_provenance": conn.submitted["provenance"],
                "captured_card_overlay": conn.overlay,
                "captured_report_priority": conn.report_priority,
                "captured_tripwire_event": (conn.intake_event or {}).get("tripwire"),
            })
    assert len(rows) == 10
    for row in rows:
        assert row["returned_emergency_redirect"] is True
        if row["scripted_admission"] == "admitted":
            assert row["captured_card_overlay"] == ("engaged" if row["input"] == "smoke" else "none")
    after = {p: sha256((ROOT / p).read_bytes()).hexdigest() for p in SOURCES}
    assert before == after
    print(json.dumps({
        "scope": __doc__.strip(),
        "tripwire_version": TRIPWIRE_VERSION,
        "cases": rows,
        "limits": "Fixed priority normal is a harness input, not the real damper's computed priority. Four SMS keywords and one lexical positive control under two scripted dispositions only. No actual queue, DB, HTTP validation, carrier reply, rendering, received/accepted service claim, or clinical classification.",
        "source_sha256": before, "sources_unchanged": True,
    }, indent=2))


if __name__ == "__main__":
    main()
