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
import logging
import os
import socket
import threading
import time
import traceback
import unittest
from unittest import mock

from packages.spine.notify.provider import SendAmbiguous, SendRefused
from packages.spine.notify.twilio_shape import TwilioShapedSms
from packages.spine.notify.wire_transport import SendNotAttempted
from packages.spine.tests.sms_provider_fake import FakeProvider

ACCOUNT = "fictional-account"
SECRET = "fictional-secret-placeholder"
SENDER = "+12015550100"
TO = "+12015550142"
WORDS = "Fictional drill: the Loop Hall fire door is closed for repair."

#: Short deadlines so a stall costs a second, not twenty.
FAST = {"connect_seconds": 0.5, "total_seconds": 1.5}
#: How far past the total deadline a call may still return (scheduling slack).
SLACK = 0.75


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
    def setUp(self):
        self._waits = {}

    def fake(self, fates=None, **kw):
        fake = FakeProvider(account=ACCOUNT, secret=SECRET, sender=SENDER,
                            fates=fates, **kw)
        self.addCleanup(fake.stop)
        return fake

    def adapter(self, port, **kw):
        args = {"account": ACCOUNT, "secret": SECRET, "sender": SENDER, **FAST}
        args.update(kw)
        adapter = TwilioShapedSms(port=port, **args)
        self._waits[id(adapter)] = args["total_seconds"] + SLACK
        return adapter

    def send(self, adapter, endpoint=TO, body=WORDS):
        """`(returned id or None, raised exception or None, seconds taken)`.

        The send runs in its own thread and is waited for no longer than the adapter's total deadline plus
        `SLACK`: a blocking call the deadline does not reach is a FAILURE here, never a hung suite. (A thread left
        blocked ends when the test's cleanup kills the fake and its connection with it.)"""
        box = {}

        def run():
            started = time.monotonic()
            try:
                box["ref"] = adapter.send(endpoint=endpoint, body=body,
                                          client_ref="00000000-0000-4000-8000-000000000142")
            except Exception as exc:  # noqa: BLE001 — the witness inspects whatever was raised
                box["exc"] = exc
            box["took"] = time.monotonic() - started

        worker = threading.Thread(target=run, daemon=True)
        worker.start()
        worker.join(self._waits[id(adapter)])
        if worker.is_alive():
            self.fail("the send did not end within its total deadline: a blocking call is unbounded")
        return box.get("ref"), box.get("exc"), box["took"]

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
        # The attacker's P6: a read-to-EOF transport waits out its whole deadline on a complete 201.
        fake = self.fated("hold_open")
        ref, exc, took = self.send(self.adapter(fake.port, total_seconds=3.0))
        self.assertIsNone(exc, f"{type(exc).__name__}: {exc}")
        self.assertEqual(ref, fake.rows()[0]["sid"])
        self.assertLess(took, 1.0)

    def test_a_SLOW_answer_that_completes_inside_the_deadline_is_an_accept(self):
        fake = self.fated("slow_accept", gap=0.002)
        ref, exc, _ = self.send(self.adapter(fake.port, total_seconds=5.0))
        self.assertIsNone(exc, f"{type(exc).__name__}: {exc}")
        self.assertEqual(ref, fake.rows()[0]["sid"])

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

    def test_a_STALL_before_any_byte_is_ambiguous_inside_the_total_deadline(self):
        fake = self.fated("stall")
        ref, exc, took = self.send(self.adapter(fake.port))
        self.assertRaisedExactly(exc, SendAmbiguous, DEADLINE)
        self.assertLess(took, FAST["total_seconds"] + SLACK)
        self.assertEqual(fake.rows()[0]["decision"], "stalled")

    def test_an_answer_DRIBBLED_past_the_deadline_is_ambiguous_and_the_deadline_holds(self):
        # A per-read timeout never fires on a byte-by-byte answer (understand/client.py's measurement).
        fake = self.fated("slow_accept", gap=0.05)
        ref, exc, took = self.send(self.adapter(fake.port))
        self.assertRaisedExactly(exc, SendAmbiguous, DEADLINE)
        self.assertLess(took, FAST["total_seconds"] + SLACK)
        self.assertEqual(fake.rows()[0]["decision"], "accepted")

    def test_a_provider_that_TRICKLES_bytes_without_end_is_cut_at_the_deadline(self):
        # Every read returns within a fraction of a millisecond, so no read's own timeout ever fires: only the
        # rule that no read starts once the time is spent can end the call (a read floored at any positive
        # timeout would go on for as long as the provider keeps trickling).
        fake = self.fated("trickle")
        ref, exc, took = self.send(self.adapter(fake.port))
        self.assertRaisedExactly(exc, SendAmbiguous, DEADLINE)
        self.assertLess(took, FAST["total_seconds"] + SLACK)
        self.assertEqual(fake.rows()[0]["decision"], "accepted")

    def test_a_body_CUT_short_of_its_content_length_is_ambiguous(self):
        fake = self.fated("close_mid_body")
        ref, exc, _ = self.send(self.adapter(fake.port))
        self.assertRaisedExactly(exc, SendAmbiguous, ENDED)
        self.assertEqual(fake.rows()[0]["decision"], "accepted")

    def test_a_CLOSE_DELIMITED_body_that_never_closes_is_never_taken_as_complete(self):
        # The attacker's P4: a close-delimited body is complete only at the far end's close. This one looks
        # complete (a whole JSON accept with its sid) and never closes: the deadline must leave it ambiguous.
        fake = self.fated("cut_close_delimited")
        ref, exc, took = self.send(self.adapter(fake.port))
        self.assertRaisedExactly(exc, SendAmbiguous, DEADLINE)
        self.assertLess(took, FAST["total_seconds"] + SLACK)
        self.assertEqual(fake.rows()[0]["decision"], "accepted")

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
        ref, exc, _ = self.send(adapter)
        self.assertRaisedExactly(exc, SendNotAttempted, NOT_REACHED)
        self.assertEqual(len(fake.rows()), 1)

    def test_a_provider_that_NEVER_READS_a_large_request_ends_at_the_deadline_as_ambiguous(self):
        # The write side's bound. Measured here: a peer that never reads stops the writer after about 343 KB
        # of loopback buffer; 8 MiB of signed words cannot fit, so `sendall` blocks until its bound ends it.
        # Bytes may have left, so ambiguous, never "not attempted".
        fake = self.fake(never_read=True)
        ref, exc, took = self.send(self.adapter(fake.port), body="x" * (8 << 20))
        self.assertRaisedExactly(exc, SendAmbiguous, DEADLINE)
        self.assertLess(took, FAST["total_seconds"] + SLACK)
        self.assertGreater(took, FAST["total_seconds"] - 0.1)
        self.assertEqual((fake.rows(), fake.connections()), ([], 1))

    def test_a_CONNECT_that_never_completes_is_not_attempted_at_the_connect_deadline(self):
        """A black-holed connect cannot be produced on this machine's loopback (measured: a full accept queue
        with backlog 0 resets the 129th connect at once; another address in 127/8 is refused by the sandbox).
        So the kernel's own contract for a black-holed SYN is emulated on the socket: `connect` waits for the
        socket's timeout, then raises `TimeoutError`; with no timeout set it waits 30 s. Only the adapter's own
        bound can end it in time."""
        def black_hole(sock, address):
            limit = sock.gettimeout()
            time.sleep(30.0 if limit is None else limit)
            raise TimeoutError("timed out")

        with mock.patch.object(socket.socket, "connect", black_hole):
            ref, exc, took = self.send(self.adapter(9))
        self.assertRaisedExactly(exc, SendNotAttempted, NOT_REACHED)
        self.assertLess(took, FAST["connect_seconds"] + SLACK)

    def test_NOTHING_LISTENING_is_not_attempted(self):
        probe = socket.socket()
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
        probe.close()
        ref, exc, took = self.send(self.adapter(port))
        self.assertRaisedExactly(exc, SendNotAttempted, NOT_REACHED)
        self.assertLess(took, FAST["connect_seconds"] + SLACK)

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
        for endpoint in ("+15550142", "555-0142", "+1-555-0142", "+1 201 555 0142",
                         "(201) 555-0142"):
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
        for sender in (NOT_FICTIONAL, "+15550100", "555-0100"):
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
            "+12015550149": "twice", "+12015550150": "accept_then_die"}
        fake = self.fake({e: {"fate": f} for e, f in endpoints.items()})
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
            for secret in self.BAD_CREDENTIALS:
                try:
                    self.adapter(9, secret=f"{SECRET}{secret}")
                except Exception as exc:  # noqa: BLE001
                    raised.append(exc)
            _, exc, _ = self.send(adapter, body=f"{WORDS} \ud800")
            raised.append(exc)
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
        with open(fake.ledger_path, "rb") as f:
            raw = f.read()
        self.assertNotIn(SECRET.encode(), raw)
        self.assertNotIn(basic.encode(), raw)


if __name__ == "__main__":
    unittest.main()
