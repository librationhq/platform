"""ONE TABLE SAYS WHOSE FAULT AN ERROR IS (`packages/spine/work.py`).

HOW IT CAN FAIL, each held here without a database:
  T1  an SQLSTATE sits in the wrong column: a healthy item is given up, or an
      item that can never succeed holds up everything behind it.
  T2  the table drifts away from the three answers the product already gives
      (the intake queue's, the beat's, the ride-back's) and nobody notices.
      Every difference is named below; only the fold reads the new table.
  T3  a refusal our own migrations raise ON PURPOSE stops the chain: then a
      malformed event could hold it for good.
  T4  the chain organ swallows a stopped fold, or ends the beat for it.
  T5  what the fold remembers grows with the events that stopped it.
  T6  a release broken for every event makes every fold try all that waits.
"""
import re
import types
import unittest
import uuid
from pathlib import Path
from unittest import mock

import psycopg
from psycopg.pq import TransactionStatus

from packages.spine import ride_back, worker
from packages.spine.intake import damper
from packages.spine.store import fold
from packages.spine.tests import (
    test_batch53o_store_fold_envelope_3196_3198 as fakes)
from packages.spine.work import Fault, whose_fault

MIGRATIONS = Path(__file__).resolve().parents[3] / "db" / "migrations"

#: Every class of SQLSTATE the driver knows, each in one column; a full code
#: stands beside its class where the two differ.
TABLE = {
    Fault.PASSING: "08 24 25 28 2B 3B 40 53 55 57 58 F0 HV",
    Fault.RELEASE: "0A 26 27 2D 2F 38 39 3F 42 XX 55000",
    Fault.ITEM: ("02 03 09 0B 0F 0L 0P 0Z 10 20 21 22 23 34 3D 44 54 72 P0"),
}
#: Errors that carry no SQLSTATE.
PLAIN = {
    Fault.PASSING: (psycopg.OperationalError, psycopg.InternalError,
                    psycopg.InterfaceError, OSError, TimeoutError,
                    ConnectionResetError, MemoryError),
    Fault.ITEM: (psycopg.Error, psycopg.DatabaseError, psycopg.DataError,
                 psycopg.IntegrityError, psycopg.ProgrammingError,
                 psycopg.NotSupportedError, ValueError, KeyError, TypeError,
                 AttributeError, RecursionError, AssertionError,
                 fold._Refused),
}


def _conn(**state):
    return types.SimpleNamespace(**{
        "closed": False, "broken": False, "info": types.SimpleNamespace(
            transaction_status=TransactionStatus.IDLE), **state})


def _errors():
    """(the row of TABLE it belongs to, an instance), for all of them."""
    codes = psycopg.errors._sqlcodes
    exact = {c for row in TABLE.values() for c in row.split() if len(c) == 5}
    for code, cls in codes.items():
        if len(code) == 5 and code.upper() == code and cls.sqlstate == code:
            yield (code if code in exact else code[:2]), cls("fictional")
    for classes in PLAIN.values():
        for cls in classes:
            yield cls.__name__, cls("fictional")


class TheFaultTable(unittest.TestCase):
    def _differs(self, other):
        """{row: what the table says} wherever `other` answers differently
        from "not the item's own"."""
        out = {}
        for row, exc in _errors():
            said = whose_fault(exc, _conn())
            if other(exc) is not (said is not Fault.ITEM):
                out.setdefault(row, set()).add(said)
        return out

    # ── T1 ───────────────────────────────────────────────────────────────
    def test_every_error_the_driver_knows_has_its_column(self):
        want = {row: fault for fault, rows in TABLE.items()
                for row in rows.split()}
        want |= {cls.__name__: fault for fault, classes in PLAIN.items()
                 for cls in classes}
        got = {}
        for row, exc in _errors():
            got.setdefault(row, set()).add(whose_fault(exc, _conn()))
        self.assertEqual(got, {row: {f} for row, f in want.items()})

    def test_a_code_the_driver_has_no_class_for_is_read_by_its_class(self):
        for code, want in (("42ZZZ", Fault.RELEASE), ("54ZZZ", Fault.ITEM),
                           ("57ZZZ", Fault.PASSING), ("ZZZZZ", Fault.ITEM)):
            exc = psycopg.errors.get_base_exception(code)("fictional")
            exc.sqlstate = code
            self.assertIs(whose_fault(exc, _conn()), want, code)

    def test_only_a_connection_that_says_so_is_gone(self):
        for exc in (ValueError("x"), psycopg.errors.CheckViolation("x"),
                    psycopg.errors.AdminShutdown("x")):
            for dead in (_conn(closed=True), _conn(broken=True)):
                self.assertIs(whose_fault(exc, dead), Fault.GONE)
            for alive in (_conn(), None, object(), mock.MagicMock()):
                self.assertIsNot(whose_fault(exc, alive), Fault.GONE)

    # ── T2 ───────────────────────────────────────────────────────────────
    def test_the_differences_from_the_intake_queue_s_answer(self):
        """The queue calls a row too large for the server the world's fault,
        and a missing table or column the row's. A missing right (42501) is
        the row's for neither."""
        differs = self._differs(damper._is_not_the_row)
        self.assertEqual(differs, {
            "54": {Fault.ITEM},
            **{row: {Fault.RELEASE} for row in ("0A", "26", "3F", "42")}})
        self.assertTrue(damper._is_not_the_row(
            psycopg.errors.InsufficientPrivilege("x")))

    def test_the_differences_from_the_beat_s_answer(self):
        """The beat ends on these and on no other; the table never says that
        a pass must end, only whose fault it was."""
        conn, fatal = _conn(), {}
        for row, exc in _errors():
            if worker._is_fatal_world(conn, exc):
                fatal.setdefault(row, set()).add(whose_fault(exc, conn))
        self.assertEqual(fatal, {
            **{row: {Fault.RELEASE} for row in ("2D", "XX")},
            **{row: {Fault.PASSING} for row in (
                "24", "25", "2B", "InternalError", "InterfaceError",
                "OSError", "TimeoutError", "ConnectionResetError",
                "MemoryError")}})

    def test_the_differences_from_the_ride_back_s_answer(self):
        """It calls the connection dead on every operational error; the
        table asks the connection."""
        dead = {}
        for row, exc in _errors():
            if ride_back._conn_dead(_conn(), exc):
                dead.setdefault(row, set()).add(whose_fault(exc, _conn()))
        self.assertEqual(dead, {
            "54": {Fault.ITEM},
            **{row: {Fault.RELEASE} for row in (
                "27", "2F", "38", "39", "55000")},
            **{row: {Fault.PASSING} for row in (
                "08", "28", "3B", "40", "53", "55", "57", "58", "F0", "HV",
                "OperationalError", "InterfaceError")}})

    def test_all_four_agree_on_a_connection_that_is_gone(self):
        conn = _conn(closed=True)
        for _, exc in _errors():
            self.assertIs(whose_fault(exc, conn), Fault.GONE)
            self.assertTrue(damper._is_not_the_row(exc, conn=conn))
            self.assertTrue(worker._is_fatal_world(conn, exc))
            self.assertTrue(ride_back._conn_dead(conn, exc))

    # ── T3 ───────────────────────────────────────────────────────────────
    def test_what_our_own_triggers_refuse_is_the_event_s_own_fault(self):
        """A file that puts a trigger on the staged or the sealed events may
        raise on purpose only what files the event."""
        on_the_chain = re.compile(
            r"ON\s+spine\.(events|event_staging)\s+FOR\s+EACH\s+ROW", re.I)
        raised = re.compile(r"ERRCODE\s*=\s*'(\w+)'", re.I)
        seen = set()
        for path in sorted(MIGRATIONS.glob("[0-9]*.sql")):
            text = path.read_text(encoding="utf-8")
            if not on_the_chain.search(text):
                continue
            for word in raised.findall(text):
                exc = psycopg.errors.lookup(word)("fictional")
                self.assertIs(whose_fault(exc, _conn()), Fault.ITEM,
                              f"{path.name} raises {word}")
                seen.add(path.name[:4])
        self.assertGreaterEqual(seen, {"0127", "0130", "0131"})


class TheChainOrgan(unittest.TestCase):
    """T4: `worker._seal` around a fold that stopped."""

    def _seal(self, cause, *, sign=None, checkpoint=None):
        stop = fold.FoldStopped("fictional-staging-id", cause,
                                {"sealed": 2, "quarantined": 1})
        stop.__cause__ = cause
        with (mock.patch.object(worker, "fold_staging", side_effect=stop),
              mock.patch.object(worker, "_unanchored_cards",
                                return_value=["card"]),
              mock.patch.object(worker, "checkpoint_card",
                                side_effect=checkpoint),
              mock.patch("packages.spine.store.anchor.checkpoint_tenant",
                         return_value=True)):
            with self.assertRaises(worker._Partial) as got:
                worker._seal(_conn(), tenant_id=str(uuid.uuid4()), sign=sign)
        # what `organ` looks for, to end the whole beat
        self.assertIsNone(worker._find_fatal_world_error(got.exception))
        return got.exception.report, str(got.exception)

    SAID = "the fold stopped at staged event fictional-staging-id: "

    def test_the_stop_is_said_and_never_ends_the_beat(self):
        for cause in (psycopg.errors.QueryCanceled("x"),
                      psycopg.errors.InternalError_("x"), MemoryError("x")):
            self.assertEqual(self._seal(cause), (
                {"sealed": 2, "quarantined": 1, "anchored": 0,
                 "anchoring": "unconfigured"},
                self.SAID + type(cause).__name__))

    def test_what_did_fold_is_still_anchored(self):
        cause = psycopg.errors.QueryCanceled("x")
        report, said = self._seal(cause, sign=lambda q: q)
        self.assertEqual((report["anchored"], report["tenant_anchored"], said),
                         (1, 1, self.SAID + "QueryCanceled"))
        report, said = self._seal(cause, sign=lambda q: q,
                                  checkpoint=ValueError("no authority"))
        self.assertEqual((report["anchored"], said), (
            0, self.SAID + "QueryCanceled; ValueError: no authority"))


class _RefusingConn(fakes._FakeFoldConn):
    """The fold's stand-in, on a release that refuses every event."""
    refused = 0

    def cursor(self):
        cur = super().cursor()
        execute = cur.execute

        def refuse(sql, params=()):
            if sql.startswith("INSERT INTO spine.events"):
                self.refused += 1
                raise psycopg.errors.UndefinedColumn("fictional")
            return execute(sql, params)
        cur.execute = refuse
        return cur


class WhatTheFoldRemembers(unittest.TestCase):
    def test_one_entry_per_campus_however_many_events_stopped_it(self):  # T5
        self.enterContext(mock.patch.dict(fold._STOPS, clear=True))
        for n in range(1000):
            conn = _RefusingConn(txn_now=fakes.BASE_TS,
                                 clock_times=[fakes.BASE_TS])
            conn.staging = [{
                "tenant_id": fakes.T1, "staging_id": f"s{n}", "card_id": "c",
                "literal": "notice.drafted", "payload": {}, "folded": False,
                "created_at": fakes.BASE_TS, "staging_seq": n}]
            with self.assertRaises(fold.FoldStopped):
                fold.fold_staging(conn, tenant_id=fakes.T1)
        self.assertEqual({k: v[:2] for k, v in fold._STOPS.items()},
                         {fakes.T1: ("s999", 1)})

    def test_a_look_past_the_refused_event_is_not_repeated_at_once(self):  # T6
        self.enterContext(mock.patch.dict(fold._STOPS, clear=True))
        clock = self.enterContext(mock.patch.object(fold, "time"))
        conn = _RefusingConn(txn_now=fakes.BASE_TS,
                             clock_times=[fakes.BASE_TS])
        conn.staging = [{
            "tenant_id": fakes.T1, "staging_id": f"s{n}", "card_id": "c",
            "literal": "notice.drafted", "payload": {}, "folded": False,
            "created_at": fakes.BASE_TS, "staging_seq": n} for n in range(50)]
        tried = {}
        for minute in range(0, 31, 2):
            clock.monotonic.return_value = minute * 60.0
            conn.refused = 0
            with self.assertRaises(fold.FoldStopped) as got:
                fold.fold_staging(conn, tenant_id=fakes.T1)
            self.assertIn("staged event s0:", str(got.exception))
            tried[minute] = conn.refused
        self.assertEqual(tried, {minute: 50 if minute in (10, 20, 30) else 1
                                 for minute in range(0, 31, 2)})
        self.assertEqual((conn.events, conn.quarantine), ([], []))


if __name__ == "__main__":
    unittest.main()
