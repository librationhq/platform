"""Attack round one on #847 (#502 slice 1): the SMS adapter, its loopback transport, against a provider fake in its
own process.

Each test here is a finding: it fails on the candidate (BLOCKING) or is marked as an expected failure naming what it
waits for (OPEN). The provider is the candidate's own fake, extended by subclassing in
`sms_provider_fake_attack_r1.py` with the fates the candidate's fake cannot produce; everything the candidate's fake
checks before a fate still runs first, in its own process, with its own ledger.

Fictional data only: numbers `+1 201 555 0100` to `0199`, the candidate's placeholder credential. No database.
"""
import threading
import time

from packages.spine.notify.provider import SendAmbiguous
from packages.spine.tests.sms_provider_fake_attack_r1 import AttackFakeProvider
from packages.spine.tests.test_sms_adapter import ACCOUNT, SECRET, SENDER, TO, WORDS, _Case

#: How long a send is waited for before the test gives up on it entirely (a cap on the suite, not the bound under
#: test, which is `CPU_LIMIT`).
GIVE_UP = 120.0
#: The most CPU one send may cost: 1.5 s, the total deadline this was found against, and 0.75 s of slack.
CPU_LIMIT = 2.25


class _AttackCase(_Case):
    def fake(self, fates=None, **kw):
        fake = AttackFakeProvider(account=ACCOUNT, secret=SECRET, sender=SENDER, fates=fates, **kw)
        self.addCleanup(fake.stop)
        return fake

    def timed_send(self, adapter, endpoint=TO, body=WORDS):
        """`(returned id or None, raised exception or None, CPU seconds the send's own thread used)`, waiting for
        the send to END (up to `GIVE_UP`) so that the failure can say how much it really took. The parse runs on
        that thread and holds it; the waits for the fake's process, which are not under test, cost it nothing."""
        box = {}

        def run():
            started = time.thread_time()
            try:
                box["ref"] = adapter.send(endpoint=endpoint, body=body,
                                          client_ref="00000000-0000-4000-8000-000000000142")
            except Exception as exc:  # noqa: BLE001 — the witness inspects whatever was raised
                box["exc"] = exc
            box["took"] = time.thread_time() - started

        worker = threading.Thread(target=run, daemon=True)
        worker.start()
        worker.join(GIVE_UP)
        if worker.is_alive():
            self.fail(f"the send had not ended after {GIVE_UP} s")
        return box.get("ref"), box.get("exc"), box["took"]


class TheDeadlineHoldsWhileTheAnswerIsParsed(_AttackCase):
    def test_an_ACCEPT_whose_head_holds_one_WIDE_header_line_ends_within_the_total_deadline(self):
        """FINDING A1-QUADRATIC-HEAD (BLOCKING). `wire_transport._FIELD`
        (`packages/spine/notify/wire_transport.py:144`) ends a field value with a lazy `([^\\r\\n]*?)` followed by
        `[ \\t]*\\Z`. On a value with a long run of spaces inside it, that backtracks quadratically: one 64,000-space
        line costs about 11 s of CPU on the attacker's machine (measured: 16,000 spaces 0.68 s, 32,000 2.69 s,
        65,000 11.2 s). `_head` runs it AFTER the last read, where no deadline is checked, and the regular
        expression engine holds the interpreter lock throughout, so neither the socket timeouts nor anything else
        in the process can end it. The PR's table says parsing is "CPU only. The reply is capped at 64 KiB": the
        cap bounds the bytes, not the work.

        The provider here accepts (its ledger holds the id before a byte is answered) and answers ONE well-formed
        201, complete by its Content-Length, under the 64 KiB cap. Either truthful outcome is allowed (the id, or
        ambiguous); what is not allowed is ending many seconds after the total deadline the adapter was given."""
        fake = self.fake({TO: {"fate": "wide_header", "width": 64000}})
        ref, exc, took = self.timed_send(self.adapter(fake.port))
        [row] = fake.rows()
        self.assertEqual(row["decision"], "accepted")
        if exc is None:
            self.assertEqual(ref, row["sid"])
        else:
            self.assertIs(type(exc), SendAmbiguous, f"raised {type(exc).__name__}: {exc}")
        self.assertLess(
            took, CPU_LIMIT,
            f"one complete answer held the send's thread {took:.1f} s: the head's field parse is quadratic and "
            "outside the deadline")


if __name__ == "__main__":
    import unittest
    unittest.main()
