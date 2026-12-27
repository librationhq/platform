"""#2917 · a contest the queue could not file keeps the report it contests.

A member contests how her report was handled. In a flood the contest waits in the queue, and
one the drain cannot file is set aside in `spine.staging_quarantine` for a named human. Until
that human reconciles it, the erasure at the end of the retention time must keep the report
and say that it does.

No database: the product's own statement runs here on SQLite, over the rows of each case.
The same path on PostgreSQL, door to erasure, is `test_pg_2917_*` in
`test_retention_854_clock_pg`. Fictional data only (`example.edu`).
"""
from __future__ import annotations

from contextlib import closing
from datetime import timedelta
import json
import pathlib
import re
import sqlite3
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import retention  # noqa: E402
from packages.spine.intake.damper import INTAKE_SOURCE  # noqa: E402
from packages.spine.store import envelope  # noqa: E402
from packages.spine.tests import test_batch54b_store_assign_wo_3266_3270 as shred  # noqa: E402
from packages.spine.tests import test_retention_854_clock as clock  # noqa: E402

T, CARD, HERS = clock.T1, clock.CARD_1, clock.REP_1
#: another person's report on the same card, and a report on another card
SIBLING = "00000000-0000-4000-8000-000000000a51"
ELSEWHERE = "00000000-0000-4000-8000-0000000fffff"
OTHER_CAMPUS = "00000000-0000-4000-8000-000000000002"
DUE = clock.FIXED_T0 + timedelta(days=1)


def _asks_the_quarantine(sql: str) -> bool:
    return "FROM spine.staging_quarantine q" in sql and "'appeal.opened'" in sql


def _jsonb_typeof(text):
    kinds = {dict: "object", list: "array", str: "string", bool: "boolean", type(None): "null"}
    return None if text is None else kinds.get(type(json.loads(text)), "number")


def _jsonb_minus(text, *keys):
    """PostgreSQL's `jsonb - text[]`, its error on a scalar included."""
    if text is None:
        return None
    value = json.loads(text)
    if isinstance(value, dict):
        return json.dumps({k: v for k, v in value.items() if k not in keys})
    if isinstance(value, list):
        return json.dumps([v for v in value if v not in keys])
    raise ValueError("cannot delete from scalar")


def _on_sqlite(sql: str, params, rows) -> bool:
    """Run the product's statement over `rows`: (tenant, staging_row, reconciled_at)."""
    def regexp_replace(text, pattern, by, flags=""):
        return None if text is None else re.sub(
            pattern, by, text, count=0 if "g" in flags else 1,
            flags=re.IGNORECASE if "i" in flags else 0)

    with closing(sqlite3.connect(":memory:")) as db:
        db.create_function("regexp_replace", -1, regexp_replace)
        db.create_function("btrim", 2, lambda s, chars: s.strip(chars))
        db.create_function(
            "strpos", 2, lambda s, part: None if None in (s, part) else s.find(part) + 1)
        db.create_function("jsonb_typeof", 1, _jsonb_typeof)
        db.create_function("jsonb_minus", -1, _jsonb_minus)
        db.executescript(
            "ATTACH ':memory:' AS spine;"
            "CREATE TABLE spine.reports (tenant_id, card_id, report_id);"
            "CREATE TABLE spine.staging_quarantine (tenant_id, staging_row, reconciled_at);")
        db.executemany("INSERT INTO spine.reports VALUES (?, ?, ?)", [
            (T, CARD, HERS), (T, CARD, SIBLING), (T, clock.CARD_2, ELSEWHERE)])
        db.executemany("INSERT INTO spine.staging_quarantine VALUES (?, ?, ?)", [
            (tenant, json.dumps(row), done) for tenant, row, done in rows])
        for postgres, sqlite in (
                ("E' \\t\\r\\n'", "' \t\r\n'"), ("::uuid", ""), ("::text", ""), ("%s", "?")):
            sql = sql.replace(postgres, sqlite)
        sql = re.sub(r"(\(q\.[^()]*\)) - ARRAY\[([^]]*)\]", r"jsonb_minus(\1, \2)", sql)
        return bool(db.execute(sql, params).fetchone()[0])


def _from_the_queue(contest) -> dict:
    """What the drain sets aside (`damper._drain_locked`), with this under `appeal`."""
    return {"source": INTAKE_SOURCE, "overflow_id": "00000000-0000-4000-8000-000000000b01",
            "payload": {"source_channel": "member_web", "reporter_ref": None,
                        "verification_tier": "unverified", "content_text": "Smoke upstairs.",
                        "provenance": {"source": "member_web", "chain": "direct"},
                        "occurred_at": None, "appeal": contest}}


class ASetAsideContestKeepsTheReport(unittest.TestCase):

    def _sweep(self, rows):
        """One pass over her due report, with `rows` set aside. The destruction itself is a
        double: this asks whether the pass reaches for it."""
        conn = clock._ScriptedConn([
            (lambda sql, _p: _asks_the_quarantine(sql),
             lambda sql, params: [(_on_sqlite(sql, params, rows),)]),
            (lambda sql, _p: "SHOW transaction_isolation" in sql, [("read committed",)]),
            (lambda sql, _p: "spine.current_tenant()" in sql, [(T,)]),
            (lambda sql, _p: "pg_try_advisory_xact_lock" in sql, [(True,)]),
            (lambda sql, _p: "FROM spine.cards" in sql and "FOR SHARE" in sql,
             [("received", "none")]),
            (lambda sql, _p: "SELECT DISTINCT r.card_id" in sql, [(CARD, "member-a@example.edu")]),
            (lambda sql, _p: "SELECT dek_id FROM spine.dek_registry" in sql, [(clock.DEK_1,)]),
            (lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE" in sql,
             [(clock.DEK_1, "report_content", None)]),
            (lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
             [(HERS, "Her words.", "received", "none")]),
            (lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql,
             [(clock.CLK_1,)]),
            (lambda sql, _p: "FROM spine.retention_clocks" in sql and "FOR UPDATE" in sql,
             [(clock.CLK_1, f"report:{HERS}", "report_content", "pol-7d", clock.FIXED_T0,
               "running")]),
            (lambda sql, _p: "INSERT INTO spine.retention_pauses" in sql, [(clock.PAUSE_1,)]),
        ])
        with patch("packages.spine.retention.shred_envelope") as destroy:
            report = retention.sweep_retention(conn, tenant_id=T, now=DUE)
        return conn, destroy, report

    def assertKept(self, rows):
        conn, destroy, report = self._sweep(rows)
        destroy.assert_not_called()
        self.assertEqual(report["held"], 1)
        self.assertEqual(report["held_details"][0]["reasons"], ["active_appeal"])
        return conn

    def assertErased(self, rows):
        conn, destroy, report = self._sweep(rows)
        destroy.assert_called_once()
        self.assertEqual(report, {"shredded": 1})
        return conn

    def test_a_contest_that_names_the_card_or_a_report_on_it_keeps_the_report(self):
        digits = HERS.replace("-", "")
        for label, contest in (
                ("the door's own row", {"where": None, "when": None, "report_id": HERS}),
                ("another person's report on her card", {"report_id": SIBLING}),
                ("the card", {"card_id": CARD}),
                ("card and report", {"card_id": CARD, "report_id": HERS}),
                ("a report, inside emergency", {"emergency": {"report_id": HERS}}),
                ("a card, inside emergency", {"emergency": {"card_id": CARD}}),
                ("upper case", {"report_id": HERS.upper()}),
                ("32 digits", {"report_id": digits}),
                ("braces", {"report_id": "{" + HERS + "}"}),
                ("urn", {"report_id": f"urn:uuid:{HERS}"}),
                ("urn and white space", {"report_id": f" urn:uuid: {HERS}\t"}),
                ("a subject reference", {"report_id": f"report:{HERS}"}),
                ("a list", {"report_id": [HERS]}),
                ("inside any other key", {"note": [{"where": HERS}]}),
                ("a report, and a place", {"where": "Loop Hall", "when": "Monday",
                                           "report_id": HERS}),
                ("text, not an object", HERS),
                ("a list, not an object", [HERS])):
            with self.subTest(label):
                self.assertKept([(T, _from_the_queue(contest), None)])

    def test_an_event_of_the_appeal_that_the_fold_set_aside_keeps_the_report(self):
        for literal in ("appeal.opened", "appeal.routed"):
            with self.subTest(literal):
                self.assertKept([(T, {"literal": literal, "card_id": f"urn:uuid:{CARD}",
                                      "payload": {}}, None)])

    def test_ids_typed_as_a_place_or_a_time_hold_nobodys_report(self):
        """`where` and `when` are what a member typed about an object she could not name. An
        open or a queued contest is not read for ids there, so neither is this one."""
        ids = f"{HERS} {SIBLING} {CARD}"
        for label, contest in (
                ("the place", {"where": ids, "when": None, "report_id": None}),
                ("the time", {"where": None, "when": ids, "report_id": None}),
                ("both", {"where": ids, "when": ids, "report_id": None})):
            with self.subTest(label):
                self.assertErased([(T, _from_the_queue(contest), None)])

    def test_nothing_else_that_is_set_aside_stops_an_erasure(self):
        report = _from_the_queue(None)
        del report["payload"]["appeal"]
        report["payload"]["content_text"] = f"My reference is {HERS}."
        for label, row in (
                ("nothing", None),
                ("reconciled", (T, _from_the_queue({"report_id": HERS}), "2026-10-02")),
                ("another campus", (OTHER_CAMPUS, _from_the_queue(
                    {"card_id": CARD, "report_id": HERS}), None)),
                ("another card", (T, _from_the_queue({"report_id": ELSEWHERE}), None)),
                ("no object: she asked about a place", (T, _from_the_queue(
                    {"where": "Loop Hall", "when": "Monday", "report_id": None}), None)),
                ("a value that names no report", (T, _from_the_queue(
                    {"report_id": "not-an-id"}), None)),
                ("a value that is not text", (T, _from_the_queue({"report_id": 7}), None)),
                ("a number", (T, _from_the_queue(7), None)),
                ("no contest at all", (T, _from_the_queue(None), None)),
                ("an ordinary report", (T, report, None)),
                ("the copy cut after a re-admission", (T, {
                    "source": INTAKE_SOURCE, "overflow_id": HERS,
                    "payload": {"source_channel": "member_web"}}, None)),
                ("another event of the card", (T, {
                    "literal": "report.triaged", "card_id": CARD, "payload": {}}, None))):
            with self.subTest(label):
                self.assertErased([row] if row else [])

    def test_the_destruction_asks_the_same_question_after_the_same_reads(self):
        """`shred_envelope` is the last gate, for every caller. It must refuse what the sweep
        holds, or one of them is wrong; and both must look at the queue first, or a contest
        that is set aside between the two reads is seen in neither place."""
        sweep = self._sweep([])[0].executed
        gate = shred._EnvHoldFakeConn(session_tenant=T)
        with gate.cursor() as cur:
            envelope._assert_slice_not_held_or_paused(
                cur, tenant_id=T, dek_id=clock.DEK_1,
                canonical_person="member-a@example.edu", card_id=CARD)
        asked = []
        for statements in (sweep, gate.executed):
            sqls = [" ".join(sql.split()) for sql, _params in statements]
            [at] = [n for n, sql in enumerate(sqls) if _asks_the_quarantine(sql)]
            [queue] = [n for n, sql in enumerate(sqls) if "FROM spine.intake_overflow" in sql]
            self.assertLess(queue, at)
            asked.append(statements[at])
        self.assertEqual(asked[0], asked[1])


if __name__ == "__main__":
    unittest.main()
