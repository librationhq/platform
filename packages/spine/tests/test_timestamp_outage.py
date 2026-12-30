"""An outage of the timestamp authority costs a beat its timestamps and nothing
else; an OSError of the database connection still ends the beat.

Driven through `worker.beat` with real `openssl`, a real local test authority and
the in-memory store of `test_worker_seal_trusted_ca`. No database."""
from __future__ import annotations

import contextlib
import copy
import errno
import hashlib
import itertools
import os
import pathlib
import signal
import socket
import ssl
import subprocess
import sys
import tempfile
import types
import unittest
import urllib.request
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.proof import export as proof_export  # noqa: E402
from packages.spine.store import anchor  # noqa: E402
from packages.spine.tests import test_worker_seal_trusted_ca as made  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402

LATER = ("_draft_work_orders", "sweep_stale", "_appeal_clock",
         "_record_request_clock", "_mark_beat")


def _wrapping_http_signer(_query: bytes) -> bytes:
    """A signer over HTTP whose authority does not listen: a real URLError, wrapped."""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    try:
        urllib.request.urlopen(f"http://127.0.0.1:{port}/", b"", timeout=5)
    except OSError as exc:
        raise RuntimeError("the authority did not answer") from exc
    raise AssertionError("nothing listens there")


def _tls_signer(_query: bytes) -> bytes:
    """TLS numbers its errors its own way: this 1 is not the system's EPERM."""
    raise ssl.SSLError(1, "no trust in 127.0.0.1")


class _Conn(made._StubConn):
    #: (statement, error, closes): what the connection raises at that statement
    lost = None
    #: a list takes each of the terminal's moves, once its payload could be built
    moved = None

    def _reaches(self, statement):
        if self.lost and self.lost[0] in statement:
            self.closed = self.lost[2]
            raise self.lost[1]

    def cursor(self):
        cur = super().cursor()
        execute = cur.execute

        def run(sql, params=()):
            self._reaches(" ".join(sql.split()))
            return execute(sql, params)
        cur.execute = run
        return cur

    def fold_staged(self, tenant):
        self._reaches("the fold")
        return super().fold_staged(tenant)

    def commit_terminal_action(self, tenant, card, action, payload_fn, **expect):
        if self.moved is None:
            return super().commit_terminal_action(tenant, card, action, payload_fn, **expect)
        payload_fn(types.SimpleNamespace(prior_terminal=types.SimpleNamespace(value="resolved")))
        self.moved.append(action)


class TimestampOutage(unittest.TestCase):
    _patch_worker_boundaries = made.WorkerSealTrustedCaTests._patch_worker_boundaries

    @classmethod
    def setUpClass(cls):
        """One authority and one anchored chain for all tests: each costs dozens
        of `openssl` runs. A test beats a copy of the chain, never the chain."""
        cls.dir = cls.enterClassContext(tempfile.TemporaryDirectory())
        cls.tsa = os.path.join(cls.dir, "authority")
        os.mkdir(cls.tsa)
        _generate_local_tsa(cls.tsa, name="Outage Test")
        cls.sign = staticmethod(anchor.local_tsa_signer(cls.tsa))
        cls.pin = cls.sign.pin
        cls._anchored = cls.conn(card_ready=False)
        with mock.patch.object(worker, "fold_staging",
                               lambda conn, *, tenant_id: conn.fold_staged(tenant_id)):
            worker._seal(cls._anchored, tenant_id=made.T_2344, sign=cls.sign,
                         trusted_ca_pem=cls.pin)

    def setUp(self):
        self._patch_worker_boundaries(None)

    @staticmethod
    def conn(**kw):
        """A chain with nothing anchored, and one event still to fold."""
        conn = _Conn(made.T_2344, made._initial_chain(made.T_2344), **kw)
        conn.staging.append({
            "tenant_id": made.T_2344, "card_id": made.CARD_A,
            "literal": "notice.approved", "actor_type": "human",
            "actor_ref": "registrar@example.edu", "payload": {}})
        return conn

    def anchored(self):
        """A chain with nothing to fold or anchor, and one card to close."""
        conn = copy.deepcopy(self._anchored)
        conn.cards = made._StubConn(made.T_2344, []).cards
        return conn

    def beat(self, conn, **kw):
        for name in LATER:
            getattr(worker, name).reset_mock()
        return worker.beat(conn, **{
            "tenant_id": made.T_2344, "sign": self.sign,
            "trusted_ca_pem": self.pin, "now": made.DOMAIN_TIME, **kw})

    def assert_later_organs_ran(self):
        for name in LATER:
            getattr(worker, name).assert_called_once()

    # What an outage takes away, each undone when the `with` ends.
    def no_directory(self):
        away = self.tsa + ".away"
        os.rename(self.tsa, away)
        stack = contextlib.ExitStack()
        stack.callback(os.rename, away, self.tsa)
        return stack

    def no_openssl(self):
        empty = os.path.join(self.dir, "empty")
        os.makedirs(empty, exist_ok=True)
        return mock.patch.dict(os.environ, PATH=empty)

    def no_scratch(self):
        return mock.patch.object(tempfile, "tempdir",
                                 os.path.join(self.dir, "missing"))

    def broken_openssl(self, end):
        """An `openssl` that is there, starts and ends without an answer."""
        there = tempfile.mkdtemp(dir=self.dir)
        with open(os.path.join(there, "openssl"), "w") as f:
            f.write(f"#!/bin/sh\n{end}\n")
        os.chmod(f.name, 0o755)
        return mock.patch.dict(os.environ, PATH=there)

    def openssl_killed_at(self, word, times, *, after=0, code=-signal.SIGKILL):
        """`times` calls of `openssl` that name `word` end with `code` and say
        nothing; the first `after` of them still answer."""
        real, calls = subprocess.run, itertools.count()

        def run(argv, **kw):
            if word in argv and after <= next(calls) < after + times:
                r = subprocess.CompletedProcess(argv, code, *["" if kw.get("text") else b""] * 2)
                if kw.get("check"):
                    r.check_returncode()
                return r
            return real(argv, **kw)
        return mock.patch.object(subprocess, "run", run)

    def openssl_hangs(self):
        return mock.patch.object(
            subprocess, "run", side_effect=subprocess.TimeoutExpired("openssl", 30))

    def disk_full(self):
        return mock.patch.object(
            anchor, "open", create=True,
            side_effect=OSError(errno.ENOSPC, "No space left on device", self.dir))

    def assert_costs_only_the_timestamps(self, outage, named, **kw):
        conn = self.conn()
        with outage, self.assertLogs(anchor.log, "WARNING") as logs:
            out = self.beat(conn, **kw)
        self.assertEqual(out["errors"]["chain"], "TimestampOutage")
        self.assertTrue(logs.output[0].endswith(f"timestamp outage: {named}"), logs.output)
        said = "".join(logs.output) + str(out)
        for secret in (self.dir, "127.0.0.1", "openssl"):
            self.assertNotIn(secret, said)
        self.assertEqual((out["chain"]["sealed"], out["chain"]["anchored"]), (1, 0))
        self.assertEqual(conn.checkpoints, [])
        self.assert_later_organs_ran()
        return conn

    def test_the_authoritys_directory_is_gone_and_comes_back(self):
        conn = self.assert_costs_only_the_timestamps(self.no_directory(), "ENOENT")
        again = self.beat(conn)
        self.assertEqual(again["errors"], {})
        self.assertEqual((again["chain"]["anchored"], again["chain"]["tenant_anchored"]), (1, 1))

    def test_a_signer_that_cannot_reach_its_authority(self):
        for sign, named in ((_wrapping_http_signer, "URLError"), (_tls_signer, "SSLError")):
            with self.subTest(named):
                self.assert_costs_only_the_timestamps(
                    contextlib.nullcontext(), named, sign=sign)

    def test_the_scratch_directory_is_gone(self):
        self.assert_costs_only_the_timestamps(self.no_scratch(), "ENOENT")

    def test_an_outage_is_no_error_where_nothing_is_configured_to_anchor(self):
        with self.no_openssl():
            out = self.beat(self.conn(), sign=None)
        self.assertEqual(out["errors"], {})
        self.assertEqual((out["chain"]["sealed"], out["chain"]["anchoring"]), (1, "unconfigured"))

    def _begins_after(self, module, name, outage):
        """`outage` begins the moment `module.name` has returned."""
        real = getattr(module, name)
        stack = self.enterContext(contextlib.ExitStack())

        def then_gone(*args, **kw):
            answer = real(*args, **kw)
            stack.enter_context(outage())
            return answer
        patched = mock.patch.object(module, name, then_gone)
        return patched, stack

    def test_an_outage_that_begins_after_the_pin_was_read(self):
        """The signer's own query, the second look at a signed head, the pin's file."""
        for outage, conn, named in (
                (self.no_openssl, self.conn(), "ENOENT"),
                (self.no_openssl, self.anchored(), "ENOENT"),
                (self.openssl_hangs, self.anchored(), "TimeoutExpired"),
                (self.no_scratch, self.anchored(), "ENOENT"),
                (self.disk_full, self.anchored(), "ENOSPC")):
            with self.subTest(outage=outage.__name__, checkpoints=len(conn.checkpoints)):
                conn.cards.clear()
                before = len(conn.checkpoints)
                patched, stack = self._begins_after(
                    anchor, "_resolve_trusted_ca_pem", outage)
                with patched, stack, self.assertLogs(anchor.log, "WARNING") as logs:
                    out = self.beat(conn)
                self.assertEqual(out["errors"]["chain"], "TimestampOutage")
                self.assertTrue(logs.output[0].endswith(f"timestamp outage: {named}"), logs.output)
                self.assertEqual(len(conn.checkpoints), before)
                self.assert_later_organs_ran()

    def test_an_emergency_is_paged_while_openssl_is_gone_or_broken(self):
        """The beat checks its pin before its first organ: no outage there may
        keep the emergency organ, the pages or the clocks from running."""
        for how, outage in (
                ("gone", self.no_openssl()),
                ("its library is gone", self.broken_openssl("exit 127")),
                ("killed", self.broken_openssl("kill -9 $$")),
                ("killed at its second call", self.openssl_killed_at("storeutl", 9))):
            with self.subTest(how):
                self.assert_an_emergency_is_paged(outage)

    def assert_an_emergency_is_paged(self, outage):
        conn, order = self.conn(), []
        organs = {"_handoff": worker, "beat": made.page_delivery,
                  "sweep_stale": worker, "_page_lane": worker}
        with contextlib.ExitStack() as stack:
            for name, module in organs.items():
                stack.enter_context(mock.patch.object(
                    module, name, side_effect=lambda *_a, _n=name, **_k: order.append(_n) or {}))
            stack.enter_context(outage)
            out = worker.beat(conn, tenant_id=made.T_2344, sign=self.sign,
                              trusted_ca_pem=self.pin, now=made.DOMAIN_TIME)
        self.assertEqual(order, ["_handoff", "beat", "sweep_stale", "_page_lane", "beat"])
        self.assertIn("TimestampOutage", out["errors"]["chain"])
        self.assertIn("TimestampOutage", out["errors"]["terminal"])
        self.assertEqual(out["chain"]["sealed"], 1)

    def test_a_pin_that_could_not_be_checked_is_never_taken_as_good(self):
        """Well-formed PEM that is no certificate: only `openssl` can tell."""
        self.pin = (b"-----BEGIN CERTIFICATE-----\nMAMCAQE=\n"
                    b"-----END CERTIFICATE-----\n")
        for comes_back in (False, True):
            with self.subTest(comes_back=comes_back):
                conn = self.conn()
                with contextlib.ExitStack() as gone:
                    gone.enter_context(self.no_openssl())
                    if comes_back:
                        worker._retention_clock.side_effect = lambda *_a, **_k: gone.close()
                    out = self.beat(conn)
                worker._retention_clock.side_effect = None
                self.assertIn("chain", out["errors"])
                self.assertIn("terminal", out["errors"])
                self.assertEqual(conn.checkpoints, [])
                self.assertEqual(conn.cards[made.CARD_A]["base"], "resolved_pending_proof")
        worker._handoff.reset_mock()
        with self.assertRaisesRegex(ValueError, "invalid X.509"):
            self.beat(self.conn())
        worker._handoff.assert_not_called()

    def test_a_signed_row_openssl_could_not_check_is_not_passed_over(self):
        """The signed rows are what betrays a chain rewritten at rest. One that is
        skipped because `openssl` died gets the rewritten chain signed anew."""
        for word in ("-verify", "-token_out"):
            with self.subTest(word):
                conn = self.anchored()
                conn.cards.clear()
                conn.events[1]["row_hash"] = hashlib.sha256(b"rewritten").digest()
                conn.staging = [dict(self.conn().staging[0], card_id=None)]
                before = len(conn.checkpoints)
                with self.openssl_killed_at(word, 1):
                    out = self.beat(conn)
                self.assertEqual(out["errors"], {"chain": "TimestampOutage"})
                self.assertIn("no longer matches", self.beat(conn)["errors"]["chain"])
                self.assertEqual(len(conn.checkpoints), before)

    def test_an_outage_in_the_terminal_holds_every_card_it_would_close_or_return(self):
        """All four of the terminal's moves in one beat, with the outage beginning
        before the export is verified, before the seal, and inside the seal."""
        card = made.CARD_A
        worker._corrected.return_value = {card: ["correction-1"]}
        worker._verdict_errors.return_value = [card]
        worker.ride_back.terminal_close_candidates.return_value = {
            card: "00000000-0000-4000-8000-0000002344a5"}
        for outage, module, name, layer in (
                (self.no_openssl, proof_export, "parse_export_bytes", "export"),
                (self.no_openssl, worker, "verify_export_for_terminal_seal", "seal"),
                (self.no_openssl, worker, "merkle_root", "seal"),  # past the seal's own look at the pin
                (self.no_scratch, worker, "merkle_root", "seal")):
            with self.subTest(outage=outage.__name__, after=name):
                conn = self.anchored()
                conn.moved = []
                patched, stack = self._begins_after(module, name, outage)
                with patched, stack:
                    out = self.beat(conn)
                held = out["terminal"]["held"]
                self.assertEqual([(h["card_id"], h["layer"]) for h in held], [(card, layer)] * 4)
                for hold in held:
                    self.assertIn("TimestampOutage", hold["detail"])
                self.assertEqual(conn.moved, [])
                self.assert_later_organs_ran()
        self.beat(conn)
        self.assertEqual(conn.moved, ["seal_proof", "reterminalize",
                                      "reopen_verdict_error", "close_unverified"])

    def test_each_call_that_makes_a_timestamp_may_die(self):
        """The query, the authority's answer and the look at that answer."""
        for word in ("-query", "-config", "-verify"):
            for code in (-signal.SIGKILL, -signal.SIGTERM, 126, 127, 137):
                with self.subTest(word, code=code):
                    self.assert_costs_only_the_timestamps(
                        self.openssl_killed_at(word, 1, code=code), "ChildProcessError")

    def test_a_check_that_died_is_no_verdict_on_the_record(self):
        """Each call the terminal's check of the chain makes dies once. Read as an
        answer it calls a good token false, or closes the card past that call."""
        for copies, calls in ((1, 6), (2, 11)):
            for dies in range(calls + 1):
                with self.subTest(copies=copies, dies=dies):
                    conn = self.anchored()
                    conn.checkpoints = [
                        dict(c, checkpoint_id=c["checkpoint_id"][:-4] + f"{n}{i:03x}")
                        for n in range(copies) for i, c in enumerate(conn.checkpoints)]
                    conn.moved = []
                    patched, stack = self._begins_after(
                        proof_export, "parse_export_bytes",
                        lambda: self.openssl_killed_at("openssl", 1, after=dies))
                    with patched, stack:
                        out = self.beat(conn)
                    self.assertEqual(
                        [(h["card_id"], h["layer"], h["detail"].partition(":")[0])
                         for h in out["terminal"]["held"]],
                        # the first call past the check is the seal's own
                        [(made.CARD_A, "export" if dies < calls else "seal", "TimestampOutage")])
                    self.assertEqual(conn.moved, [])
                    self.assert_later_organs_ran()
                    self.beat(conn)
                    self.assertEqual(conn.moved, ["seal_proof"])

    def test_an_outage_right_after_a_closing_still_folds_it(self):
        conn = self.anchored()
        patched, stack = self._begins_after(worker, "commit_action", self.no_openssl)
        with patched, stack:
            out = self.beat(conn)
        self.assertEqual(out["terminal"]["resolved"], 1)
        self.assertEqual(out["errors"], {"terminal": "TimestampOutage"})
        self.assertEqual((conn.staging, conn.events[-1]["literal"]), ([], "card.proof_finalized"))
        self.assert_later_organs_ran()
        again = self.beat(conn)
        self.assertEqual(again["errors"], {})
        self.assertEqual((again["chain"]["anchored"], again["chain"]["tenant_anchored"]), (1, 1))

    def test_a_lost_database_during_the_chain_or_the_terminal_still_ends_the_beat(self):
        """An OSError the CONNECTION raises is the database's, also while it still
        looks open: calling every OSError of either organ harmless fails here."""
        reset, gone = ConnectionResetError("reset"), psycopg.OperationalError("gone")
        for at, error, closes, *terminal in (
                ("the fold", reset, False),
                ("SELECT DISTINCT e.card_id", reset, False),
                ("SELECT event_id, seq, row_hash", reset, False),
                ("INSERT INTO spine.card_merkle", reset, False),
                ("INSERT INTO spine.checkpoints", reset, False),
                ("SELECT seq, row_hash, card_id", reset, False),
                ("ORDER BY seq_to DESC", reset, False),
                ("ORDER BY seq_to DESC", gone, True),
                ("SELECT event_id, tenant_id, seq", reset, False, "its export"),
                ("ORDER BY issued_at DESC, checkpoint_id DESC", reset, False, "its seal"),
                ("INSERT INTO spine.checkpoints", reset, False, "after a closing")):
            with self.subTest(at=at, error=type(error).__name__, terminal=terminal):
                conn = self.anchored() if terminal else self.conn()
                conn.lost = at, error, closes
                with self.assertRaises(type(error)):
                    self.beat(conn)
                worker.sweep_stale.assert_not_called()

    def test_a_connection_that_closed_while_the_signer_failed_ends_the_beat(self):
        conn = self.conn()

        def sign(_query):
            conn.closed = True
            raise ConnectionRefusedError("no authority either")
        with mock.patch.object(worker, "fold_staging", side_effect=worker.fold_staging) as fold, \
                self.assertRaises(psycopg.OperationalError):
            self.beat(conn, sign=sign)
        fold.assert_called_once()  # never again on a connection that is gone
        worker.sweep_stale.assert_not_called()


if __name__ == "__main__":
    unittest.main()
