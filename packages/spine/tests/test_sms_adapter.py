"""#502 slice 1: the Twilio-shaped SMS adapter against a provider fake in its own process.

Each test is the witness of a named failure (the design's FAILURE-MODES and the attacker's REFUTATION), written red
first against a skeleton adapter. The adapter object runs in this process; the provider fake
(`sms_provider_fake.py`) runs in its own, on a loopback listener, and keeps a ledger of what it received, decided
and answered. Every test states two things: what the adapter raises (or returns), and what the fake's ledger then
shows. The honesty rule they hold together:

- an id is returned only when the provider's ledger accepted that message with that id;
- `SendRefused` only when the provider's ledger holds no accepted message for the send, or the adapter refused
  before building a byte;
- `SendNotAttempted` only when nothing was written to the socket;
- everything else is `SendAmbiguous`.

Nothing here is wired: no product code constructs the adapter (slice 2). No database. Fictional data only:
numbers `+1 201 555 0100` to `+1 201 555 0199`, a placeholder credential that is not a key.
"""
import base64
import contextlib
import io
import json
import logging
import os
import socket
import threading
import time
import traceback
import unittest
from unittest import mock
from urllib.parse import urlencode

from packages.spine.notify.provider import SendAmbiguous, SendRefused
from packages.spine.notify import wire_transport
from packages.spine.notify.twilio_shape import TwilioShapedSms
from packages.spine.notify.wire_transport import SendNotAttempted
from packages.spine.tests.sms_provider_fake import FakeProvider
from packages.spine.tests.own_work import noted_sleeps
from packages.spine.tests import work_count
from packages.spine.tests.timed_wire import NEVER, TimedWire, transport_clock

ACCOUNT = "fictional-account"
SECRET = "fictional-secret-placeholder"
SENDER = "+12015550100"
TO = "+12015550142"
WORDS = "Fictional drill: the Loop Hall fire door is closed for repair."

#: What a send to the fake's own process is given: the most the adapter takes. An answer ends the send at once, so
#: these seconds only end a hang. The deadline itself is witnessed on `TimedWire`, whose clock no machine can stall.
PATIENT = {"connect_seconds": 30.0, "total_seconds": 30.0}
#: Ends a send that nothing bounds.
HANG_SECONDS = 120.0
#: The deadlines of the tests on `TimedWire`.
FAST = {"connect_seconds": 0.5, "total_seconds": 1.5}
#: How far past its deadline a send may still come back, and so the most it may compute: the seconds of `TimedWire` and
#: of a real provider hold the waits alone. It is the CPU time of the thread that sends, which no busy machine spends.
SLACK = 0.75

SID = "SM" + "0123456789abcdef" * 2
ACCEPTED = json.dumps({"sid": SID, "status": "queued"}).encode()


def _asm(*parts):
    """A shape assembled at run time, so the fictional-register scan of the tracked tree never sees it whole
    (`test_pii.py`'s precedent)."""
    return "".join(parts)


#: 555, but not 01xx: outside the fictional register, so a real person's shape.
NOT_FICTIONAL = _asm("+1", "201", "555", "12", "34")
#: The attacker's P7: a loopback-looking configuration whose real host is elsewhere.
SMUGGLED_PORT = _asm("8080", "@", "evil", ".example")
SMUGGLED_URL = _asm("http://127.0.0.1:8080", "@", "evil", ".example/")

# The adapter's closed vocabulary, as the tests expect it.
NOT_REACHED = "not attempted: the provider could not be reached"
NOT_BUILT = "not attempted: the request could not be built"
OUTSIDE_REGISTER = "not sent: the endpoint is outside the fictional register"
NOT_DIALABLE = "not sent: the endpoint is not a dialable number with an area code"
DEADLINE = "no complete answer within the deadline"
ENDED = "the connection ended without a complete answer"
MALFORMED = "the answer was not a well-formed HTTP reply"
NO_ID = "an accepting answer without a message id"


class _Case(unittest.TestCase):
    def fake(self, fates=None, **kw):
        fake = FakeProvider(account=ACCOUNT, secret=SECRET, sender=SENDER,
                            fates=fates, **kw)
        self.addCleanup(fake.stop)
        return fake

    def adapter(self, port, **kw):
        args = {"account": ACCOUNT, "secret": SECRET, "sender": SENDER, **PATIENT}
        args.update(kw)
        return TwilioShapedSms(port=port, **args)

    def send(self, adapter, endpoint=TO, body=WORDS):
        """`(returned id or None, raised exception or None, seconds taken)`; the seconds judge nothing here,
        and the adapter may neither sleep nor compute for longer than `SLACK`.

        The send runs in its own thread, so that a blocking call nothing bounds is a FAILURE here, never a hung
        suite. (A thread left blocked ends when the test's cleanup kills the fake and its connection with it.)"""
        box = {}

        def run():
            started, computed = time.monotonic(), time.thread_time()
            try:
                box["ref"] = adapter.send(endpoint=endpoint, body=body,
                                          client_ref="00000000-0000-4000-8000-000000000142")
            except Exception as exc:  # noqa: BLE001 — the witness inspects whatever was raised
                box["exc"] = exc
            box["took"], box["computed"] = time.monotonic() - started, time.thread_time() - computed

        worker = threading.Thread(target=run, daemon=True)
        with noted_sleeps() as slept:
            worker.start()
            worker.join(HANG_SECONDS)
        if worker.is_alive():
            self.fail("the send did not end: a blocking call is unbounded")
        self.assertEqual(slept, [], "the adapter spent its deadline asleep")
        self.assertLess(box["computed"], SLACK, "the adapter computed past its deadline")
        return box.get("ref"), box.get("exc"), box["took"]

    def on_the_wire(self, arrivals=(), *, connects_at=0.0, reads=True, **kw):
        """One send over a `TimedWire`: `(returned id or None, raised exception or None, the wire)`. Whatever the
        provider does, every blocking call must have been given the time left on the one deadline (the connect no
        more than its own), none may start once that time is spent, what had already arrived is taken without
        waiting, and the send may compute for no longer than `SLACK`."""
        args = {**FAST, **kw}
        adapter, slept = self.adapter(9, **args), []

        def once():
            wire = TimedWire(arrivals, connects_at=connects_at, reads=reads)
            ref = exc = None
            with wire(), noted_sleeps() as asleep:
                try:
                    ref = adapter.send(endpoint=TO, body=WORDS, client_ref="00000000-0000-4000-8000-000000000142")
                except Exception as raised:  # noqa: BLE001 — the witness inspects whatever was raised
                    exc = raised
            slept.extend(asleep)
            return ref, exc, wire

        (ref, exc, wire), computed = work_count.least_cpu(once, SLACK, alarm=10)
        self.assertEqual(slept, [], "the adapter spent its deadline asleep")
        self.assertLess(computed, SLACK, "the adapter computed past its deadline")
        for operation, timeout, began in wire.calls:
            left = args["total_seconds"] - began
            if left < 1e-9:
                self.assertEqual((operation, timeout), ("recv", 0.0), "a call that waits began after the deadline")
            else:
                limit = min(left, args["connect_seconds"]) if operation == "connect" else left
                self.assertAlmostEqual(timeout, limit, msg=f"{operation} was not given the time left")
        return ref, exc, wire

    def assertRaisedExactly(self, exc, kind, text):
        self.assertIsNotNone(exc, "the adapter returned where it had to raise")
        self.assertIs(type(exc), kind, f"raised {type(exc).__name__}: {exc}")
        self.assertEqual(str(exc), text)
        # Nothing a library raised is passed on: no chained exception travels with it.
        self.assertIsNone(exc.__context__)
        self.assertIsNone(exc.__cause__)

    def refused_at_construction(self, **kw):
        """The `ValueError` construction raised, or a failure if it built an adapter."""
        try:
            self.adapter(kw.pop("port", 9), **kw)
        except ValueError as exc:
            return exc
        self.fail("the adapter was built from a configuration it must refuse")

    def fated(self, fate, **extra):
        return self.fake({TO: {"fate": fate, **extra}})


class AnswersThatMeanYes(_Case):
    def test_an_ACCEPT_returns_the_id_the_providers_ledger_holds(self):
        fake = self.fated("accept")
        ref, exc, _ = self.send(self.adapter(fake.port))
        self.assertIsNone(exc)
        [row] = fake.rows()
        self.assertEqual((row["decision"], row["sid"], row["to_number"],
                          row["from_number"], row["body"]),
                         ("accepted", ref, TO, SENDER, WORDS.encode()))
        self.assertEqual(fake.connections(), 1)
        # The request said it would not reuse the connection, as the receiving side recorded it.
        self.assertEqual(row["asked_close"], 1)

    def test_a_200_or_202_carrying_a_message_id_is_an_accept_too(self):
        for status in (200, 202):
            with self.subTest(status=status):
                fake = self.fated("accept", status=status)
                ref, exc, _ = self.send(self.adapter(fake.port))
                self.assertIsNone(exc, f"{type(exc).__name__}: {exc}")
                self.assertEqual(ref, fake.rows()[0]["sid"])

    def test_a_1xx_is_SKIPPED_and_the_final_201_is_the_answer(self):
        # The attacker's P3: http.client takes a 103 for the final status and leaves the 201 unread.
        for interim in (100, 103):
            with self.subTest(interim=interim):
                fake = self.fated("interim", status=interim)
                ref, exc, _ = self.send(self.adapter(fake.port))
                self.assertIsNone(exc, f"{type(exc).__name__}: {exc}")
                self.assertEqual(ref, fake.rows()[0]["sid"])

    def test_every_FRAMING_that_is_complete_is_final(self):
        for fate in ("close_delimited", "chunked"):
            with self.subTest(fate=fate):
                fake = self.fated(fate)
                ref, exc, _ = self.send(self.adapter(fake.port))
                self.assertIsNone(exc, f"{type(exc).__name__}: {exc}")
                self.assertEqual(ref, fake.rows()[0]["sid"])

    def test_a_complete_answer_on_a_socket_the_provider_HOLDS_OPEN_returns_at_once(self):
        # The attacker's P6: a read-to-EOF transport waits out its whole deadline on a complete 201. Here the
        # provider never closes, and no second of the send's time may pass.
        for name, answer in {
                "length": b"HTTP/1.1 201 Created\r\nContent-Length: %d\r\n\r\n%b" % (len(ACCEPTED), ACCEPTED),
                "chunked": b"HTTP/1.1 201 Created\r\nTransfer-Encoding: chunked\r\n\r\n%x\r\n%b\r\n0\r\n\r\n"
                           % (len(ACCEPTED), ACCEPTED)}.items():
            with self.subTest(framing=name):
                ref, exc, wire = self.on_the_wire([(0.0, answer)])
                self.assertIsNone(exc, f"{type(exc).__name__}: {exc}")
                self.assertEqual((ref, wire.now), (SID, 0.0))

    def test_a_SLOW_answer_that_completes_inside_the_deadline_is_an_accept(self):
        answer = b"HTTP/1.1 201 Created\r\nContent-Length: %d\r\n\r\n%b" % (len(ACCEPTED), ACCEPTED)
        gap = 1.4 / len(answer)
        ref, exc, wire = self.on_the_wire([(gap * i, answer[i:i + 1]) for i in range(len(answer))])
        self.assertIsNone(exc, f"{type(exc).__name__}: {exc}")
        self.assertEqual(ref, SID)
        self.assertGreater(wire.now, 1.3)  # not vacuous: the answer took nearly all of the time there was

    def test_TWO_answers_on_one_connection_the_first_is_the_answer_and_nothing_more_is_read(self):
        fake = self.fated("twice")
        ref, exc, _ = self.send(self.adapter(fake.port))
        self.assertIsNone(exc, f"{type(exc).__name__}: {exc}")
        [row] = fake.rows()
        self.assertEqual((row["decision"], row["sid"]), ("accepted", ref))
        self.assertEqual(fake.connections(), 1)

    def test_signed_words_that_are_NOT_ASCII_reach_the_provider_byte_exact(self):
        words = "Fictional drill — leave Hall B now. 避難 café."
        fake = self.fated("accept")
        ref, exc, _ = self.send(self.adapter(fake.port), body=words)
        self.assertIsNone(exc, f"{type(exc).__name__}: {exc}")
        [row] = fake.rows()
        self.assertEqual((row["sid"], row["body"]), (ref, words.encode("utf-8")))

    def test_a_body_AT_the_providers_limit_is_accepted(self):
        fake = self.fated("accept")
        ref, exc, _ = self.send(self.adapter(fake.port), body="x" * 1600)
        self.assertIsNone(exc, f"{type(exc).__name__}: {exc}")
        self.assertEqual(ref, fake.rows()[0]["sid"])


class AnswersThatMeanNo(_Case):
    def test_a_4xx_REFUSAL_is_SendRefused_with_its_status_and_numeric_code_only(self):
        fake = self.fated("refuse")
        ref, exc, _ = self.send(self.adapter(fake.port))
        self.assertRaisedExactly(exc, SendRefused,
                                 "refused by the provider: HTTP 400, code 21211")
        [row] = fake.rows()
        self.assertEqual((row["decision"], row["sid"]), ("refused", None))

    def test_a_refusal_CODE_that_is_not_a_bounded_integer_never_reaches_the_text(self):
        fake = self.fated("refuse_string_code")
        ref, exc, _ = self.send(self.adapter(fake.port))
        self.assertRaisedExactly(exc, SendRefused, "refused by the provider: HTTP 400")

    def test_a_WRONG_credential_is_refused_and_the_ledger_says_it_did_not_match(self):
        fake = self.fake()
        ref, exc, _ = self.send(self.adapter(fake.port, secret="fictional-other-placeholder"))
        self.assertRaisedExactly(exc, SendRefused,
                                 "refused by the provider: HTTP 401, code 20003")
        [row] = fake.rows()
        self.assertEqual((row["credential_ok"], row["decision"]), (0, "refused"))

    def test_a_sender_the_account_does_not_OWN_is_refused(self):
        fake = self.fake()
        ref, exc, _ = self.send(self.adapter(fake.port, sender="+12015550101"))
        self.assertRaisedExactly(exc, SendRefused,
                                 "refused by the provider: HTTP 400, code 21606")

    def test_a_body_OVER_the_providers_limit_is_refused(self):
        fake = self.fake()
        ref, exc, _ = self.send(self.adapter(fake.port), body="x" * 1601)
        self.assertRaisedExactly(exc, SendRefused,
                                 "refused by the provider: HTTP 400, code 21617")

    def test_ONLY_307_and_308_are_refusals_and_no_redirect_is_followed(self):
        for status, kind, text, decision in (
                (307, SendRefused, "refused by the provider: HTTP 307", "not_processed"),
                (308, SendRefused, "refused by the provider: HTTP 308", "not_processed"),
                (302, SendAmbiguous, "a redirect that may follow processing: HTTP 302", "accepted"),
                (303, SendAmbiguous, "a redirect that may follow processing: HTTP 303", "accepted")):
            with self.subTest(status=status):
                fake = self.fated("redirect", status=status)
                ref, exc, _ = self.send(self.adapter(fake.port))
                self.assertRaisedExactly(exc, kind, text)
                self.assertEqual([r["decision"] for r in fake.rows()], [decision])
                self.assertEqual(fake.connections(), 1)


class AnswersThatMeanNobodyKnows(_Case):
    def test_a_429_is_AMBIGUOUS_never_a_refusal(self):
        # A refusal ends page delivery for good (the attacker's P-BLIP); a throttle is not that.
        fake = self.fated("throttle")
        ref, exc, _ = self.send(self.adapter(fake.port))
        self.assertRaisedExactly(exc, SendAmbiguous,
                                 "throttled by the provider, outcome not certain: HTTP 429")

    def test_a_5xx_is_AMBIGUOUS_because_the_provider_may_have_accepted_first(self):
        fake = self.fated("server_error")
        ref, exc, _ = self.send(self.adapter(fake.port))
        self.assertRaisedExactly(exc, SendAmbiguous,
                                 "provider error after the request: HTTP 500")
        self.assertEqual(fake.rows()[0]["decision"], "accepted")

    def assertCutAtTheDeadline(self, exc, wire):
        self.assertRaisedExactly(exc, SendAmbiguous, DEADLINE)
        self.assertAlmostEqual(wire.now, FAST["total_seconds"])

    def test_a_STALL_before_any_byte_is_ambiguous_inside_the_total_deadline(self):
        ref, exc, wire = self.on_the_wire()
        self.assertCutAtTheDeadline(exc, wire)

    def test_an_answer_DRIBBLED_past_the_deadline_is_ambiguous_and_the_deadline_holds(self):
        # A per-read timeout never fires on a byte-by-byte answer (understand/client.py's measurement).
        answer = b"HTTP/1.1 201 Created\r\nContent-Length: %d\r\n\r\n%b" % (len(ACCEPTED), ACCEPTED)
        self.assertGreater(len(answer) * 0.07, 2 * FAST["total_seconds"])
        ref, exc, wire = self.on_the_wire([(0.07 * i, answer[i:i + 1]) for i in range(len(answer))])
        self.assertCutAtTheDeadline(exc, wire)

    def test_a_provider_that_TRICKLES_bytes_without_end_is_cut_at_the_deadline(self):
        # Every read returns within a fraction of a millisecond, so no read's own timeout ever fires: only the
        # rule that no read starts once the time is spent can end the call (a read floored at any positive
        # timeout would go on for as long as the provider keeps trickling).
        head = b"HTTP/1.1 201 Created\r\nContent-Type: application/json\r\nConnection: close\r\n\r\n"
        ref, exc, wire = self.on_the_wire([(0.0, head)] + [(0.0007 * i, b" ") for i in range(1, 9000)])
        self.assertCutAtTheDeadline(exc, wire)

    def test_the_KERNEL_ends_a_read_and_a_write_at_the_time_left(self):
        """The same two bounds on a real socket whose peer neither reads nor writes. The transport's clock stands
        still with a quarter second left, so only the timeout it gave the kernel can end the call, however late
        this machine is."""
        for name, request in {"a silent provider": b"x", "one that never reads": b"x" * (8 << 20)}.items():
            with self.subTest(name), transport_clock(lambda: 0.0):
                ours, theirs = socket.socketpair()
                self.addCleanup(theirs.close)
                self.addCleanup(ours.close)
                raised = []

                def exchange(connection=wire_transport.Connection(ours, 0.25), request=request, raised=raised):
                    try:
                        connection.exchange(request)
                    except Exception as exc:  # noqa: BLE001 — asserted below
                        raised.append((type(exc), str(exc)))

                worker = threading.Thread(target=exchange, daemon=True)
                worker.start()
                worker.join(HANG_SECONDS)
                self.assertEqual(raised, [(wire_transport.Unknown, DEADLINE)])

    def test_a_body_CUT_short_of_its_content_length_is_ambiguous(self):
        fake = self.fated("close_mid_body")
        ref, exc, _ = self.send(self.adapter(fake.port))
        self.assertRaisedExactly(exc, SendAmbiguous, ENDED)
        self.assertEqual(fake.rows()[0]["decision"], "accepted")

    def test_a_CLOSE_DELIMITED_body_that_never_closes_is_never_taken_as_complete(self):
        # The attacker's P4: a close-delimited body is complete only at the far end's close. This one looks
        # complete (a whole JSON accept with its sid) and never closes: the deadline must leave it ambiguous.
        head = b"HTTP/1.1 201 Created\r\nContent-Type: application/json\r\nConnection: close\r\n\r\n"
        ref, exc, wire = self.on_the_wire([(0.0, head + ACCEPTED)])
        self.assertCutAtTheDeadline(exc, wire)
        ref, exc, wire = self.on_the_wire([(0.0, head + ACCEPTED), (1.0, b"")])
        self.assertEqual((ref, exc), (SID, None))  # not vacuous: with its close the same body is an accept

    def test_an_accepting_status_WITHOUT_a_message_id_is_ambiguous(self):
        for as_json in (True, False):
            with self.subTest(as_json=as_json):
                fake = self.fated("wrong_shape", json=as_json)
                ref, exc, _ = self.send(self.adapter(fake.port))
                self.assertRaisedExactly(exc, SendAmbiguous, NO_ID)
                self.assertEqual(fake.rows()[0]["decision"], "accepted")

    def test_GARBAGE_in_place_of_a_status_line_is_ambiguous(self):
        fake = self.fated("garbage")
        ref, exc, _ = self.send(self.adapter(fake.port))
        self.assertRaisedExactly(exc, SendAmbiguous, MALFORMED)

    def test_a_provider_that_ACCEPTS_then_DIES_is_ambiguous_and_its_ledger_keeps_the_accept(self):
        fake = self.fated("accept_then_die")
        ref, exc, _ = self.send(self.adapter(fake.port))
        self.assertRaisedExactly(exc, SendAmbiguous, ENDED)
        self.assertNotEqual(fake.wait_dead(), 0)
        [row] = fake.rows()
        self.assertEqual((row["decision"], row["answered"]), ("accepted", 0))


class NothingLeft(_Case):
    def test_a_provider_that_DIES_on_reading_is_ambiguous_then_its_port_is_NOT_ATTEMPTED(self):
        fake = self.fated("die")
        adapter = self.adapter(fake.port)
        ref, exc, _ = self.send(adapter)
        self.assertRaisedExactly(exc, SendAmbiguous, ENDED)
        self.assertNotEqual(fake.wait_dead(), 0)
        [row] = fake.rows()
        self.assertEqual((row["decision"], row["answered"]), (None, 0))
        # The listener is really gone (the parent closed its copy): the next send never leaves.
        # The port is free between the fake's death and this connect, a few milliseconds. It cannot be held
        # meanwhile: measured here, a second socket bound to a live listener's port (SO_REUSEPORT) makes connects
        # to that port hang. Another process that bound and listened on exactly this port in that window would
        # make this assertion fail with a connection it should not have had, which names its cause; it could
        # never make the assertion pass falsely.
        ref, exc, _ = self.send(adapter)
        self.assertRaisedExactly(exc, SendNotAttempted, NOT_REACHED)
        self.assertEqual(len(fake.rows()), 1)

    def test_a_provider_that_NEVER_READS_a_large_request_ends_at_the_deadline_as_ambiguous(self):
        # The write side's bound: a peer that never reads fills the socket's buffers and `sendall` blocks until
        # its bound ends it. Bytes may have left, so ambiguous, never "not attempted".
        ref, exc, wire = self.on_the_wire(reads=False)
        self.assertRaisedExactly(exc, SendAmbiguous, DEADLINE)
        self.assertEqual([call[0] for call in wire.calls], ["connect", "sendall"])
        self.assertAlmostEqual(wire.now, FAST["total_seconds"])

    def test_a_CONNECT_that_never_completes_is_not_attempted_at_the_connect_deadline(self):
        """A black-holed connect cannot be produced on this machine's loopback (measured: a full accept queue
        with backlog 0 resets the 129th connect at once; another address in 127/8 is refused by the sandbox).
        So the kernel's own contract for a black-holed SYN is emulated on the wire: `connect` waits for the
        socket's timeout, then raises `TimeoutError`. Only the adapter's own bound can end it in time."""
        ref, exc, wire = self.on_the_wire(connects_at=NEVER)
        self.assertRaisedExactly(exc, SendNotAttempted, NOT_REACHED)
        self.assertEqual(wire.calls, [("connect", FAST["connect_seconds"], 0.0)])
        self.assertAlmostEqual(wire.now, FAST["connect_seconds"])

    def test_NOTHING_LISTENING_is_not_attempted(self):
        # The port stays HELD for the whole test, bound and never listening, so no other process can take it.
        # (Measured here: a connect to such a port times out rather than being refused; on Linux it is refused.
        # Either way nothing is written, and the connect deadline ends the wait. How long the adapter gives its
        # connect is read on `TimedWire`, in the test before this one, and not off this machine's clock.)
        probe = socket.socket()
        probe.bind(("127.0.0.1", 0))
        self.addCleanup(probe.close)
        port = probe.getsockname()[1]
        ref, exc, _ = self.send(self.adapter(port, connect_seconds=FAST["connect_seconds"]))
        self.assertRaisedExactly(exc, SendNotAttempted, NOT_REACHED)

    def test_signed_words_that_cannot_be_ENCODED_are_not_attempted_and_never_shown(self):
        # The attacker's P8b: http.client raises before any byte with the whole body as `exc.object`.
        fake = self.fake()
        words = "Fictional drill, leave now \ud800 /n/fictional-token-0142"
        ref, exc, _ = self.send(self.adapter(fake.port), body=words)
        self.assertRaisedExactly(exc, SendNotAttempted, NOT_BUILT)
        self.assertNotIn("fictional-token-0142", repr(exc.args))
        self.assertEqual((fake.rows(), fake.connections()), ([], 0))


class TheProductsOwnWalls(_Case):
    def test_a_number_OUTSIDE_the_fictional_register_is_refused_before_a_byte_is_built(self):
        fake = self.fake()
        ref, exc, _ = self.send(self.adapter(fake.port), endpoint=NOT_FICTIONAL)
        self.assertRaisedExactly(exc, SendRefused, OUTSIDE_REGISTER)
        self.assertEqual((fake.rows(), fake.connections()), ([], 0))

    def test_a_fictional_number_WITHOUT_an_area_code_is_refused_as_a_provider_would(self):
        # The corpus writes `+15550142` and `555-0142`; a real provider refuses both (general knowledge).
        fake = self.fake()
        # Built at run time: these are refused on purpose, and the tree's check holds literals to the dialable form.
        for endpoint in (_asm("+1", "555", "0142"), _asm("555", "-0142"), _asm("+1-", "555", "-0142"),
                         _asm("+1 201 ", "555", " 0142"), _asm("(201) ", "555", "-0142")):
            with self.subTest(endpoint=endpoint):
                ref, exc, _ = self.send(self.adapter(fake.port), endpoint=endpoint)
                self.assertRaisedExactly(exc, SendRefused, NOT_DIALABLE)
        self.assertEqual((fake.rows(), fake.connections()), ([], 0))

    def test_an_endpoint_that_is_not_text_is_refused_before_a_byte(self):
        fake = self.fake()
        for endpoint in (None, 12015550142, b"+12015550142"):
            with self.subTest(endpoint=endpoint):
                ref, exc, _ = self.send(self.adapter(fake.port), endpoint=endpoint)
                self.assertRaisedExactly(exc, SendRefused, OUTSIDE_REGISTER)
        self.assertEqual(fake.connections(), 0)

    def test_the_configuration_carries_a_PORT_and_nothing_that_could_name_a_host(self):
        fake = self.fake()
        for bad in ("8080", SMUGGLED_PORT, 0, 65536, -1, 8080.0, True, None):
            with self.subTest(port=bad):
                self.refused_at_construction(port=bad)
        for name in ("host", "url", "endpoint", "base_url"):
            with self.subTest(keyword=name), self.assertRaises(TypeError):
                self.adapter(fake.port, **{name: SMUGGLED_URL})

    def test_a_SENDER_outside_the_register_or_without_an_area_code_is_refused_at_construction(self):
        for sender in (NOT_FICTIONAL, _asm("+1", "555", "0100"), _asm("555", "-0100")):
            with self.subTest(sender=sender):
                exc = self.refused_at_construction(sender=sender)
                self.assertNotIn(sender, str(exc))

    def test_PROXY_variables_are_never_honoured(self):
        # The attacker's P1: urllib sent a loopback request to the proxy.
        proxy = socket.socket()
        proxy.bind(("127.0.0.1", 0))
        proxy.listen(8)
        proxy.setblocking(False)
        self.addCleanup(proxy.close)
        where = f"http://127.0.0.1:{proxy.getsockname()[1]}"
        names = ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy")
        fake = self.fated("accept")
        with mock.patch.dict(os.environ, {n: where for n in names}):
            os.environ.pop("NO_PROXY", None)
            os.environ.pop("no_proxy", None)
            ref, exc, _ = self.send(self.adapter(fake.port))
        self.assertIsNone(exc, f"{type(exc).__name__}: {exc}")
        self.assertEqual(ref, fake.rows()[0]["sid"])
        with self.assertRaises(BlockingIOError):
            proxy.accept()


class Secrets(_Case):
    BAD_CREDENTIALS = ("fictional-secret\n", "fictional secret", "fictional-sécret", "", "​",
                       "fictional\r\nX-Injected: 1")

    def test_a_credential_that_would_make_a_BAD_HEADER_is_refused_without_being_shown(self):
        # The attacker's P8a: http.client's header check raises with the value in its text.
        for secret in self.BAD_CREDENTIALS:
            with self.subTest(secret=repr(secret)):
                exc = self.refused_at_construction(secret=secret)
                if secret.strip():
                    self.assertNotIn(secret.strip(), str(exc))
        for account in ("fictional account", "fictional:account", "", "fictional/../account"):
            with self.subTest(account=account):
                exc = self.refused_at_construction(account=account)
                if account:
                    self.assertNotIn(account, str(exc))

    def test_the_adapter_says_NOTHING_of_its_account_sender_or_secret_when_shown(self):
        # Shown only after it has proved it holds a working credential: hiding what it never held is vacuous.
        fake = self.fated("accept")
        adapter = self.adapter(fake.port)
        ref, exc, _ = self.send(adapter)
        self.assertIsNone(exc, f"{type(exc).__name__}: {exc}")
        self.assertEqual(ref, fake.rows()[0]["sid"])
        for shown in (repr(adapter), str(adapter)):
            for hidden in (ACCOUNT, SECRET, SENDER):
                self.assertNotIn(hidden, shown)
        self.assertEqual(adapter.wire, "fake")

    def test_NO_raised_text_no_output_no_log_and_no_ledger_column_carries_the_secret_or_the_number(self):
        """Every fate, every raised text with its traceback, everything printed and logged, and the fake's
        ledger file are searched for the placeholder raw, for base64 of `account:secret` (what Basic auth
        actually carries), and for the number in its raw, digits-only and form-encoded spellings."""
        endpoints = {
            "+12015550140": "accept", "+12015550141": "refuse", "+12015550142": "refuse_string_code",
            "+12015550143": "throttle", "+12015550144": "server_error", "+12015550145": "stall",
            "+12015550146": "close_mid_body", "+12015550147": "wrong_shape", "+12015550148": "garbage",
            "+12015550149": "twice", "+12015550139": "refuse_numeric_code",
            "+12015550150": "accept_then_die"}
        # The stalled one is recorded, then left unanswered at once; a deadline's own text comes from a silent wire.
        fake = self.fake({e: {"fate": f, "seconds": 0} for e, f in endpoints.items()})
        adapter = self.adapter(fake.port)
        wrong = self.adapter(fake.port, secret="fictional-other-placeholder")
        out, err = io.StringIO(), io.StringIO()
        records = []

        class Keep(logging.Handler):
            def emit(self, record):
                records.append(self.format(record))

        handler = Keep(logging.DEBUG)
        root = logging.getLogger()
        old_level = root.level
        root.addHandler(handler)
        root.setLevel(logging.DEBUG)
        self.addCleanup(root.removeHandler, handler)
        self.addCleanup(root.setLevel, old_level)
        raised = []
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            for endpoint in endpoints:
                for which in (adapter, wrong):
                    if endpoint.endswith("50") and which is wrong:
                        continue  # the dead fake has nothing more to say
                    _, exc, _ = self.send(which, endpoint=endpoint)
                    if exc is not None:
                        raised.append(exc)
            _, exc, _ = self.on_the_wire()
            self.assertEqual(str(exc), DEADLINE)
            raised.append(exc)
            for secret in self.BAD_CREDENTIALS:
                try:
                    self.adapter(9, secret=f"{SECRET}{secret}")
                except Exception as exc:  # noqa: BLE001
                    raised.append(exc)
            _, exc, _ = self.send(adapter, body=f"{WORDS} \ud800")
            raised.append(exc)
        self.assertNotEqual(fake.wait_dead(), 0)  # its last act is in the ledger before the ledger is read
        self.assertGreaterEqual(len(raised), 12)
        # Not vacuous: the sweep covers real traffic, every scripted fate reached the provider.
        self.assertEqual({r["to_number"] for r in fake.rows()}, set(endpoints))
        self.assertEqual({r["decision"] for r in fake.rows() if r["credential_ok"]} - {None},
                         {"accepted", "refused", "throttled", "stalled"})
        texts = [out.getvalue(), err.getvalue(), *records]
        for exc in raised:
            if exc is None:
                continue
            self.assertIn(type(exc), (SendRefused, SendAmbiguous, SendNotAttempted, ValueError))
            texts += [str(exc), repr(exc), repr(exc.args),
                      "".join(traceback.format_exception(exc))]
        basic = base64.b64encode(f"{ACCOUNT}:{SECRET}".encode()).decode()
        forbidden = [SECRET, basic]
        for endpoint in endpoints:
            forbidden += [endpoint, endpoint[1:], endpoint.replace("+", "%2B")]
        joined = "\n".join(texts)
        for needle in forbidden:
            self.assertNotIn(needle, joined)
        ledger = fake.every_cell()
        self.assertIn("refused", ledger)  # not vacuous: the ledger was read
        self.assertNotIn(SECRET, ledger)
        self.assertNotIn(basic, ledger)
        # Every file of the ledger, the write-ahead file included: rows not yet checkpointed live there.
        raw = b"".join(path.read_bytes() for path in fake.ledger_path.parent.iterdir()
                       if path.name.startswith(fake.ledger_path.name))
        self.assertIn(WORDS.encode(), raw)  # not vacuous: the rows are in the bytes read
        self.assertNotIn(SECRET.encode(), raw)
        self.assertNotIn(basic.encode(), raw)



class AnswersAReaderMustNotTrust(_Case):
    """Round one's review found the adapter correct on each of these and its witnesses blind to them: a mutant
    that broke any one passed every test. Each test here is the witness that mutant turns red."""

    def test_a_REFUSAL_code_that_spells_the_number_is_dropped_by_its_bound(self):
        fake = self.fated("refuse_numeric_code")
        ref, exc, _ = self.send(self.adapter(fake.port))
        self.assertRaisedExactly(exc, SendRefused, "refused by the provider: HTTP 400")

    def test_an_accepting_status_whose_JSON_is_NOT_AN_OBJECT_is_ambiguous_never_an_exception(self):
        for value in ([{"sid": "SM" + "0" * 32}], "SM" + "0" * 32, 201, None, True):
            with self.subTest(value=value):
                fake = self.fated("json_not_object", value=value)
                ref, exc, _ = self.send(self.adapter(fake.port))
                self.assertRaisedExactly(exc, SendAmbiguous, NO_ID)

    def test_a_message_id_of_the_WRONG_SHAPE_is_no_message_id(self):
        for sid in ("SM" + "0123456789ABCDEF" * 2, "SM" + "g" * 32, "SM" + "0" * 31, "SM" + "0" * 33,
                    "MM" + "0" * 32, "SM" + "0" * 32 + "\n"):
            with self.subTest(sid=sid):
                fake = self.fated("bad_sid", sid=sid)
                ref, exc, _ = self.send(self.adapter(fake.port))
                self.assertRaisedExactly(exc, SendAmbiguous, NO_ID)

    def test_a_LENGTH_together_with_CHUNKED_framing_is_malformed(self):
        fake = self.fated("length_and_chunked")
        ref, exc, _ = self.send(self.adapter(fake.port))
        self.assertRaisedExactly(exc, SendAmbiguous, MALFORMED)

    def test_CHUNK_DATA_without_its_CRLF_is_malformed(self):
        fake = self.fated("chunk_without_crlf")
        ref, exc, _ = self.send(self.adapter(fake.port))
        self.assertRaisedExactly(exc, SendAmbiguous, MALFORMED)

    def test_a_101_is_NOT_skipped_as_an_interim_answer(self):
        fake = self.fated("switching")
        ref, exc, _ = self.send(self.adapter(fake.port))
        self.assertRaisedExactly(exc, SendAmbiguous, "an unexpected answer: HTTP 101")

    def test_a_MALFORMED_header_line_is_never_skipped(self):
        fake = self.fated("bad_header_line")
        ref, exc, _ = self.send(self.adapter(fake.port))
        self.assertRaisedExactly(exc, SendAmbiguous, MALFORMED)

    def test_only_HTTP_1_0_and_1_1_are_read(self):
        for version in ("HTTP/2.0", "HTTP/1.2", "HTTP/0.9", "HTTPS/1.1", "http/1.1"):
            with self.subTest(version=version):
                fake = self.fated("other_version", version=version)
                ref, exc, _ = self.send(self.adapter(fake.port))
                self.assertRaisedExactly(exc, SendAmbiguous, MALFORMED)

    def test_an_answer_past_the_REPLY_CAP_is_ambiguous_even_when_it_carries_an_id(self):
        fake = self.fated("big_reply")
        ref, exc, _ = self.send(self.adapter(fake.port))
        self.assertRaisedExactly(exc, SendAmbiguous, "the answer exceeded the size limit")

    def assertNoBodyWaitedFor(self, status, text):
        ref, exc, wire = self.on_the_wire([(0.0, b"HTTP/1.1 %d X\r\nContent-Length: 40\r\n\r\n" % status)])
        self.assertRaisedExactly(exc, SendAmbiguous, text)
        self.assertEqual(wire.now, 0.0, "the send waited for a body that no such answer has")

    def test_a_204_has_NO_BODY_to_read_even_when_one_follows(self):
        fake = self.fated("no_content_with_length", status=204)
        ref, exc, _ = self.send(self.adapter(fake.port))
        self.assertRaisedExactly(exc, SendAmbiguous, NO_ID)
        self.assertNoBodyWaitedFor(204, NO_ID)

    def test_a_304_has_NO_BODY_to_wait_for_whatever_its_length_says(self):
        fake = self.fated("no_content_with_length", status=304, send_body=False)
        ref, exc, _ = self.send(self.adapter(fake.port))
        self.assertRaisedExactly(exc, SendAmbiguous, "a redirect that may follow processing: HTTP 304")
        self.assertNoBodyWaitedFor(304, "a redirect that may follow processing: HTTP 304")

    def test_a_chunked_answer_is_complete_only_when_its_TRAILERS_end(self):
        answer = (b"HTTP/1.1 201 Created\r\nTransfer-Encoding: chunked\r\n\r\n%x\r\n%b\r\n0\r\nX-Trailer: 1\r\n"
                  % (len(ACCEPTED), ACCEPTED))
        ref, exc, wire = self.on_the_wire([(0.0, answer)])
        self.assertRaisedExactly(exc, SendAmbiguous, DEADLINE)
        ref, exc, wire = self.on_the_wire([(0.0, answer), (1.0, b"\r\n")])
        self.assertEqual((ref, exc), (SID, None))

    def test_a_RESET_where_a_close_delimited_body_should_close_is_never_its_end(self):
        fake = self.fated("reset_after_close_delimited")
        ref, exc, _ = self.send(self.adapter(fake.port))
        self.assertRaisedExactly(exc, SendAmbiguous, ENDED)
        self.assertEqual(fake.rows()[0]["decision"], "accepted")


class ARequestAProviderWillTake(_Case):
    def test_a_request_far_LARGER_than_one_socket_write_reaches_the_provider_WHOLE(self):
        # One `send` would write part of it (measured: loopback takes about 343 KB before the writer waits); the
        # provider then waits for the rest of its Content-Length. `sendall` writes it all, and the provider
        # reads it whole and refuses it for its length.
        fake = self.fake()
        size = 2 * 1024 * 1024
        ref, exc, _ = self.send(self.adapter(fake.port), body="x" * size)
        self.assertRaisedExactly(exc, SendRefused, "refused by the provider: HTTP 400, code 21617")
        self.assertEqual(fake.rows()[0]["body_units"], size)


class TheFakeIsAsStrictAsAProvider(_Case):
    """Raw requests, so that the fake's own strictness is witnessed apart from the adapter's: each is one a
    provider would refuse (general knowledge, not verified today), answered with the provider's error shape."""

    def post(self, fake, *, to=TO, body=WORDS, content_type="application/x-www-form-urlencoded", host=True):
        form = urlencode((("To", to), ("From", SENDER), ("Body", body))).encode("ascii")
        basic = base64.b64encode(f"{ACCOUNT}:{SECRET}".encode()).decode()
        head = [f"POST /2010-04-01/Accounts/{ACCOUNT}/Messages.json HTTP/1.1",
                f"Authorization: Basic {basic}", f"Content-Length: {len(form)}", "Connection: close"]
        if host:
            head.append(f"Host: 127.0.0.1:{fake.port}")
        if content_type is not None:
            head.append(f"Content-Type: {content_type}")
        with socket.create_connection(("127.0.0.1", fake.port), timeout=60) as c:
            c.sendall(("\r\n".join(head) + "\r\n\r\n").encode() + form)
            data = b""
            while chunk := c.recv(65536):
                data += chunk
        status = int(data.split(b" ", 2)[1])
        body = json.loads(data.partition(b"\r\n\r\n")[2] or b"null")
        return status, body

    def test_the_fake_REFUSES_what_a_provider_would_refuse(self):
        fake = self.fake()
        astral = "\U0001F6A8"  # outside the Basic Multilingual Plane: two units in the provider's count
        cases = {
            "no content type": ({"content_type": None}, 20001),
            "json content type": ({"content_type": "application/json"}, 20001),
            "no host": ({"host": False}, 20001),
            "a service code (N11)": ({"to": _asm("+1911", "555", "0142")}, 21211),
            "a code whose middle digit is 9": ({"to": _asm("+1291", "555", "0142")}, 21211),
            "the code 555": ({"to": _asm("+1555", "555", "0142")}, 21211),
            "801 astral characters (1602 units)": ({"body": astral * 801}, 21617),
            "1600 astral characters (3200 units)": ({"body": astral * 1600}, 21617),
            "800 astral and one more unit (1601 units)": ({"body": astral * 800 + "x"}, 21617),
        }
        for name, (kw, code) in cases.items():
            with self.subTest(name):
                status, body = self.post(fake, **kw)
                self.assertEqual((status, body["code"], body["status"]), (400, code, 400))

    def test_the_fake_TAKES_a_body_of_exactly_1600_units_however_they_are_spelled(self):
        fake = self.fake()
        for body in ("\U0001F6A8" * 800, "x" * 1600, "\u00e9" * 1600):
            with self.subTest(units=len(body.encode("utf-16-le")) // 2):
                status, answer = self.post(fake, body=body)
                self.assertEqual(status, 201)
                self.assertEqual(fake.rows()[-1]["body_units"], 1600)


class TheAreaCodeIsDialable(_Case):
    """The product's own gate, before any byte: an ALLOW-LIST of geographic area codes
    (`twilio_shape.GEOGRAPHIC_AREA_CODES`), and every other code refused (general knowledge, not verified against
    the numbering authority; #550 and #855 own establishing it). Numbers are built at run time from the area code
    and the fictional `555 0142`."""

    #: A sample of every class the allow-list refuses.
    REFUSED_AREAS = {
        "toll-free 800": "800", "toll-free 833": "833", "toll-free 888": "888",
        "premium rate 900": "900",
        "personal communications 500": "500", "personal communications 521": "521",
        "personal communications 533": "533",
        "government 710": "710", "interexchange carrier 700": "700", "inbound international 456": "456",
        "Canadian non-geographic 600": "600", "Canadian non-geographic 622": "622",
        "service code 211": "211", "service code 911": "911",
        "middle digit 9 (291)": "291", "the code 555": "555",
        "begins with 0": "001", "begins with 1": "101",
        "unassigned 200": "200", "unassigned 370": "370",
        "geographic but not chosen (305)": "305",
    }

    @staticmethod
    def number(area, line="0142"):
        return "+1" + area + "555" + line

    #: THE WALL, WRITTEN OUT A SECOND TIME, ON PURPOSE. The allow-list is a wall, not a tunable: it decides which
    #: numbers a started product could ever dial. A literal copy here makes any change to it a deliberate edit in
    #: two places, and a swap that keeps the list's size (round three's review: 202 for 566, or for 880) turns this
    #: red. Whether the numbering authority treats `555 0100` to `0199` as fictional under each of these twelve is
    #: #855's and #550's to establish; this pin holds the list until they do.
    ADMITTED = frozenset({"201", "202", "206", "212", "213", "303", "312", "415", "512", "617", "818", "909"})

    def test_the_admitted_list_is_EXACTLY_the_twelve_written_here(self):
        from packages.spine.notify.twilio_shape import GEOGRAPHIC_AREA_CODES
        self.assertEqual(GEOGRAPHIC_AREA_CODES, self.ADMITTED)

    def test_EVERY_admitted_area_code_is_texted(self):
        from packages.spine.notify.twilio_shape import GEOGRAPHIC_AREA_CODES, is_dialable_fictional_number
        self.assertEqual(len(GEOGRAPHIC_AREA_CODES), 12)
        fake = self.fake()
        for area in sorted(GEOGRAPHIC_AREA_CODES):
            with self.subTest(area=area):
                self.assertTrue(is_dialable_fictional_number(self.number(area)))
                ref, exc, _ = self.send(self.adapter(fake.port), endpoint=self.number(area))
                self.assertIsNone(exc, f"{type(exc).__name__}: {exc}")
                self.assertEqual(ref, fake.rows()[-1]["sid"])

    def test_every_REFUSED_class_is_refused_before_a_byte(self):
        from packages.spine.notify.twilio_shape import is_dialable_fictional_number
        fake = self.fake()
        for name, area in self.REFUSED_AREAS.items():
            with self.subTest(name):
                self.assertFalse(is_dialable_fictional_number(self.number(area)))
                ref, exc, _ = self.send(self.adapter(fake.port), endpoint=self.number(area))
                self.assertRaisedExactly(exc, SendRefused, NOT_DIALABLE)
        self.assertEqual((fake.rows(), fake.connections()), ([], 0))

    def test_the_PUBLIC_rule_refuses_what_the_register_refuses(self):
        from packages.spine.notify.twilio_shape import is_dialable_fictional_number
        for endpoint in (NOT_FICTIONAL, _asm("+1", "555", "0142"), _asm("555", "-0142"), None, b"+12015550142",
                         "\uff0b" + TO[1:]):
            with self.subTest(endpoint=repr(endpoint)):
                self.assertFalse(is_dialable_fictional_number(endpoint))

    def test_a_SENDER_whose_area_code_is_not_admitted_is_refused_at_construction(self):
        for name, area in self.REFUSED_AREAS.items():
            with self.subTest(name):
                self.refused_at_construction(sender=self.number(area, "0100"))

    #: Refused codes for the agreement test: two that a size-keeping swap could put on the list (566, 880), and one
    #: of each refused class (toll-free, premium, N11, 555, inbound international, personal communications,
    #: government, a geographic code not chosen).
    AGREEMENT_REFUSED = ("566", "880", "800", "900", "911", "555", "456", "500", "710", "305")

    @staticmethod
    def spellings(area):
        """The ways a caller could plausibly write one number under `area`: only the first is the dialable form."""
        full_width = str.maketrans("0123456789", "".join(chr(0xFF10 + d) for d in range(10)))
        e164 = "+1" + area + "555" + "0142"
        return (e164,
                "+1 " + area + " 555" + " 0142", "+1-" + area + "-555-0142", "+1 (" + area + ") 555-0142",
                "(" + area + ") 555-0142", "1" + area + "555" + "0142", area + "555" + "0142",
                e164 + " ", " " + e164, e164 + "\n", "\t" + e164,
                e164.translate(full_width), "+1" + area.translate(full_width) + "555" + "0142",
                e164 + ";ext=1", e164 + " x1", e164 + "#",
                "+1" + area + "555" + "12" + "34")  # the 555 exchange outside the fictional hundred

    def test_the_EXPORTED_RULE_and_BOTH_of_the_adapters_gates_agree_over_one_population(self):
        """One population, driven through all three public entries: the exported rule the on-call roster's door will
        use; the adapter's send, through the separate-process fake (admitted means sent and in the fake's ledger,
        refused means `SendRefused` and zero connections to the fake); and the adapter's construction with the value
        as its sender (admitted means built, refused means `ValueError`). Every member gets one answer from all
        three, and a disagreement names the member. Then the admitted members must be exactly the twelve E.164
        numbers: three entries drifting together would agree with each other and still fail here."""
        from packages.spine.notify.twilio_shape import is_dialable_fictional_number
        population = []
        for area in sorted(self.ADMITTED) + list(self.AGREEMENT_REFUSED):
            population += self.spellings(area)
        # The non-text and malformed values, built from TO at run time: too short, too long, a list, a letter O.
        population += [None, int(TO[1:]), TO.encode(), "", "+1", TO[:-2], TO + "00",
                       [TO], TO[:9] + " " + TO[9:], TO[:9] + "O" + TO[10:]]
        fake = self.fake()
        disagreements, admitted = [], []
        for member in population:
            rule = is_dialable_fictional_number(member)
            before = fake.connections()
            ref, exc, _ = self.send(self.adapter(fake.port), endpoint=member)
            reached = fake.connections() - before
            if exc is None and reached == 1 and fake.rows()[-1]["sid"] == ref:
                send = True
            elif type(exc) is SendRefused and reached == 0:
                send = False
            else:
                send = f"neither: {type(exc).__name__ if exc else 'an id'}, {reached} connection(s)"
            try:
                self.adapter(9, sender=member)
                sender = True
            except ValueError:
                sender = False
            if not (rule is send is sender):
                disagreements.append(f"{member!r}: rule {rule}, send {send}, sender {sender}")
            elif rule:
                admitted.append(member)
        self.assertEqual(disagreements, [], "the exported rule and the adapter's gates disagree")
        self.assertEqual(sorted(admitted), sorted("+1" + area + "555" + "0142" for area in self.ADMITTED))
        self.assertGreater(len(population), 350)  # not vacuous: the population is what it says

    def test_an_endpoint_that_is_NOT_ASCII_is_refused_before_a_byte_never_as_a_library_exception(self):
        fake = self.fake()
        # Built from TO at run time: a fullwidth plus, two Arabic-Indic digits, a no-break space, a zero-width
        # space.
        for endpoint in ("\uff0b" + TO[1:], TO[:-2] + "\u0664\u0662", TO[:8] + "\u00a0" + TO[8:],
                         TO + "\u200b"):
            with self.subTest(endpoint=repr(endpoint)):
                ref, exc, _ = self.send(self.adapter(fake.port), endpoint=endpoint)
                self.assertRaisedExactly(exc, SendRefused, OUTSIDE_REGISTER)
        self.assertEqual(fake.connections(), 0)


class TheDeadlinesAreSane(_Case):
    def test_each_deadline_is_held_to_its_closed_range_at_construction(self):
        from packages.spine.notify.twilio_shape import DEADLINE_CEILING, DEADLINE_FLOOR
        self.assertEqual((DEADLINE_FLOOR, DEADLINE_CEILING), (0.25, 30.0))
        for connect, total in ((0.25, 0.25), (0.25, 30.0), (30.0, 30.0), (5, 20), (5.0, 20.0)):
            with self.subTest(connect=connect, total=total):
                self.adapter(9, connect_seconds=connect, total_seconds=total)
        for connect, total in ((0.2499, 1.0), (1.0, 30.0001), (1e-9, 1.0), (1.0, 1e9), (1.0, 1e10),
                               (2.0, 1.0), (0, 1.0), (-1.0, 1.0), (float("nan"), 1.0), (1.0, float("inf")),
                               (True, 1.0), ("1", 2.0), (None, 2.0)):
            with self.subTest(connect=connect, total=total):
                self.refused_at_construction(connect_seconds=connect, total_seconds=total)

    def test_a_connect_that_completes_only_AT_the_deadline_is_not_attempted(self):
        # The connect is given the whole total, and completes just as it is spent: nothing has been written, and
        # no time is left to write in.
        ref, exc, wire = self.on_the_wire(connects_at=0.5, connect_seconds=0.5, total_seconds=0.5)
        self.assertRaisedExactly(exc, SendNotAttempted, NOT_REACHED)
        self.assertEqual(wire.calls, [("connect", 0.5, 0.0)])


class AFaultOfTheAdaptersOwn(_Case):
    def test_an_UNEXPECTED_exception_in_the_transport_is_the_fixed_adapter_fault_with_nothing_chained(self):
        class Faulty(TwilioShapedSms):
            def _exchange(self, request):  # the adapter's own seam
                raise ZeroDivisionError(f"{TO} {SECRET} {request[:40]!r}")

        adapter = Faulty(port=9, account=ACCOUNT, secret=SECRET, sender=SENDER, **PATIENT)
        ref, exc, _ = self.send(adapter)
        self.assertRaisedExactly(exc, SendAmbiguous, "adapter fault: ZeroDivisionError")


if __name__ == "__main__":
    unittest.main()
