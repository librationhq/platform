"""#946, the founder's answer R4 A of 2 December 2026, with the addition he kept: "a definite refusal for one
recipient is a 'no' and does not stop the round's other pages". This module witnesses the DECLARATION that carries
that addition: where the Twilio-shaped adapter classifies an answer, it declares a definite refusal for one recipient
(the wall's two refusals, and a complete 400 whose provider code is on `twilio_shape.ONE_RECIPIENT_CODES`) on the
same `SendRefused`, and every exception it raises keeps its class, its whole text and its empty chain.

Failure modes named before the code, each a row below:
  D1 a refusal about the account, the sender, the body or the request (401, 404, 405, a 400 whose code is not on the
     list, a 4xx with no code, 307, 308) is declared for one recipient;
  D2 the invalid-number refusal, or a wall refusal, is not declared;
  D3 an exception changes class or text, gains a chained context, or carries anything more than the declaration
     (a part of the number, the code as an attribute);
  D4 an answer that is not a refusal (a throttle, a server error, a redirect, an id-less accept, a deadline) is
     declared, or raised as a refusal.

The public entry is the adapter's own: `open_send` then the open send's `send()`, as page delivery and the notice
drive call it (`provider.opened`). Answers the provider fake can give to this adapter's well-formed request come
from the fake, in its own process. The fake DECLARES more error codes than it can be made to answer to a well-formed
request (a 405 needs another method; a 21602 an empty body): those rows are driven through the adapter's own
classification by a connection that answers the code's status and code (the `_connect` seam), and every code the
fake declares has its row, collected from the fake's module. Each expected column is written by hand. No database.

Fictional data only: numbers in `555 01xx` under area codes 201 and 617, a placeholder credential that is not a key.
"""
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.notify import twilio_shape  # noqa: E402
from packages.spine.notify import wire_transport as transport  # noqa: E402
from packages.spine.notify.provider import (  # noqa: E402
    SendAmbiguous, SendNotAttempted, SendRefused)
from packages.spine.notify.twilio_shape import TwilioShapedSms  # noqa: E402
from packages.spine.tests import sms_provider_fake as fake_module  # noqa: E402
from packages.spine.tests.sms_provider_fake import FakeProvider  # noqa: E402
from packages.spine.tests.timed_wire import TimedWire  # noqa: E402

ACCOUNT = "fictional-account-946"
SECRET = "fictional-secret-placeholder-946"
SENDER = "+12015550100"
OTHER_SENDER = "+12015550101"
TO = "+16175550142"
BODY = "Fictional drill: a page for the on-call, ref 946."
#: The most the adapter takes: an answer ends the send at once, so these seconds only end a hang.
PATIENT = {"connect_seconds": 30.0, "total_seconds": 30.0}


def _built(*parts):
    """A number the adapter must refuse, assembled at run time (the dialable-numbers law's own rule)."""
    return "".join(parts)


#: In the fictional register (555 01xx), under an area code that is not on `GEOGRAPHIC_AREA_CODES`.
NOT_DIALABLE_TO = _built("+1", "999", "555", "0142")
#: 555, but not 01xx: outside the fictional register.
OUTSIDE_TO = _built("+1", "617", "555", "12", "34")

#: THE FAKE'S ERROR CODES, each with the status the fake answers it with, and what the adapter must make of it:
#: (status, class, whole text, declared for one recipient). Written by hand; keyed by the fake's own names.
FAKE_CODES = {
    "AUTH_FAILED": (401, SendRefused, "refused by the provider: HTTP 401, code 20003", False),
    "METHOD_NOT_ALLOWED": (405, SendRefused, "refused by the provider: HTTP 405, code 20004", False),
    "NOT_FOUND": (404, SendRefused, "refused by the provider: HTTP 404, code 20404", False),
    "TOO_MANY": (429, SendAmbiguous, "throttled by the provider, outcome not certain: HTTP 429", None),
    "INVALID_TO": (400, SendRefused, "refused by the provider: HTTP 400, code 21211", True),
    "BODY_REQUIRED": (400, SendRefused, "refused by the provider: HTTP 400, code 21602", False),
    "FROM_NOT_OWNED": (400, SendRefused, "refused by the provider: HTTP 400, code 21606", False),
    "BODY_TOO_LONG": (400, SendRefused, "refused by the provider: HTTP 400, code 21617", False),
    "INVALID_PARAMETER": (400, SendRefused, "refused by the provider: HTTP 400, code 21609", False),
    "BAD_REQUEST": (400, SendRefused, "refused by the provider: HTTP 400, code 20001", False),
}
#: The fake's upper-case integers that are not error codes.
FAKE_NOT_CODES = {"BODY_LIMIT", "REQUEST_LIMIT"}

#: EVERY ROW OF THE ADAPTER'S TABLE (its docstring's "EVERY OUTCOME, ONE RULE") produced from the fake, plus the
#: wall (the row about time, no answer within the deadline, has a test of its own): label -> (how, class or None for an id, whole text, declared). `how` is (fates, adapter keyword changes,
#: endpoint, where), `where` "open" or "send".
FATE_ROWS = {
    "wall: outside the register": (
        ({}, {}, OUTSIDE_TO, "open"), SendRefused, twilio_shape.OUTSIDE_REGISTER, True),
    "wall: not dialable": (
        ({}, {}, NOT_DIALABLE_TO, "open"), SendRefused, twilio_shape.NOT_DIALABLE, True),
    "2xx with its id": (({TO: {"fate": "accept"}}, {}, TO, "send"), None, None, None),
    "2xx without an id": (
        ({TO: {"fate": "wrong_shape"}}, {}, TO, "send"), SendAmbiguous, twilio_shape.NO_ID, None),
    "302": (({TO: {"fate": "redirect", "status": 302}}, {}, TO, "send"), SendAmbiguous,
            "a redirect that may follow processing: HTTP 302", None),
    "303": (({TO: {"fate": "redirect", "status": 303}}, {}, TO, "send"), SendAmbiguous,
            "a redirect that may follow processing: HTTP 303", None),
    "307": (({TO: {"fate": "redirect", "status": 307}}, {}, TO, "send"), SendRefused,
            "refused by the provider: HTTP 307", False),
    "308": (({TO: {"fate": "redirect", "status": 308}}, {}, TO, "send"), SendRefused,
            "refused by the provider: HTTP 308", False),
    "429 from the fake": (({TO: {"fate": "throttle"}}, {}, TO, "send"), SendAmbiguous,
                          "throttled by the provider, outcome not certain: HTTP 429", None),
    "400 invalid number from the fake": (({TO: {"fate": "refuse"}}, {}, TO, "send"), SendRefused,
                                         "refused by the provider: HTTP 400, code 21211", True),
    "400 with a code that is not a number": (({TO: {"fate": "refuse_string_code"}}, {}, TO, "send"), SendRefused,
                                             "refused by the provider: HTTP 400", False),
    "401 from the fake (the account)": (({}, {"secret": "fictional-wrong-placeholder"}, TO, "send"), SendRefused,
                                        "refused by the provider: HTTP 401, code 20003", False),
    "400 from the fake (the sender)": (({}, {"sender": OTHER_SENDER}, TO, "send"), SendRefused,
                                       "refused by the provider: HTTP 400, code 21606", False),
    "5xx": (({TO: {"fate": "server_error"}}, {}, TO, "send"), SendAmbiguous,
            "provider error after the request: HTTP 500", None),
    "a malformed answer": (({TO: {"fate": "garbage"}}, {}, TO, "send"), SendAmbiguous, transport.MALFORMED, None),
}

#: Statuses with no code, and a code on the list under other statuses: (status, body, class, text, declared).
STUB_ROWS = {
    "a 4xx with no code": (403, b"{}", SendRefused, "refused by the provider: HTTP 403", False),
    "a 4xx whose body is not JSON": (400, b"no", SendRefused, "refused by the provider: HTTP 400", False),
    "the invalid-number code under 404": (404, json.dumps({"code": 21211}).encode(), SendRefused,
                                          "refused by the provider: HTTP 404, code 21211", False),
    "the invalid-number code under 500": (500, json.dumps({"code": 21211}).encode(), SendAmbiguous,
                                          "provider error after the request: HTTP 500", None),
    "the invalid-number code under 429": (429, json.dumps({"code": 21211}).encode(), SendAmbiguous,
                                          "throttled by the provider, outcome not certain: HTTP 429", None),
    "the invalid-number code as text": (400, json.dumps({"code": "21211"}).encode(), SendRefused,
                                        "refused by the provider: HTTP 400", False),
}


class _Answering:
    """A connection that answers one complete reply, written nothing to any socket."""

    def __init__(self, status, body):
        self.reply = transport.Reply(status=status, body=body)

    def exchange(self, request):
        return self.reply

    def close(self):
        pass


class _StubbedSms(TwilioShapedSms):
    """The adapter, its every rule its own, whose connection answers a status and body chosen by the test (the
    `_connect` seam: the connection, writing nothing)."""

    answer = None

    def _connect(self):
        return _Answering(*self.answer)


def _raised(adapter, endpoint):
    """What the adapter does with one send, as page delivery calls it: `(where, exception or id)`."""
    try:
        open_send = adapter.open_send(endpoint=endpoint, body=BODY, client_ref="ref-946")
    except Exception as exc:  # noqa: BLE001 — the row's own class is asserted
        return "open", exc
    try:
        return "send", open_send.send()
    except Exception as exc:  # noqa: BLE001
        return "send", exc


class RefusalForOneRecipient(unittest.TestCase):
    def assert_raised(self, label, got, where, cls, text, declared):
        got_where, exc = got
        self.assertEqual(got_where, where, label)
        if cls is None:
            self.assertRegex(exc, r"\ASM[0-9a-f]{32}\Z", label)
            return
        self.assertIs(type(exc), cls, label)
        self.assertEqual(str(exc), text, label)
        self.assertEqual(exc.args, (text,), label)
        self.assertIsNone(exc.__cause__, label)
        self.assertIsNone(exc.__context__, label)
        if cls is SendRefused:
            self.assertIs(exc.for_one_recipient, declared, label)
            # Nothing else rides on it: no part of the number, no code, no status as an attribute.
            self.assertEqual(vars(exc), {"for_one_recipient": True} if declared else {}, label)
            for part in (TO[2:], TO[-4:], NOT_DIALABLE_TO[-7:], OUTSIDE_TO[-7:]):
                self.assertNotIn(part, repr(exc) + str(vars(exc)), label)
        else:
            self.assertEqual(vars(exc), {}, label)
            self.assertFalse(hasattr(exc, "for_one_recipient"), label)

    def test_the_class_default_is_not_a_no(self):
        """A refusal no adapter declares (any other seam's) is not a "no"."""
        self.assertIs(SendRefused.for_one_recipient, False)
        self.assertIs(SendRefused("the carrier refused this number").for_one_recipient, False)
        self.assertEqual(vars(SendRefused("x")), {})

    def test_the_list_is_the_invalid_number_code_alone(self):
        self.assertEqual(twilio_shape.ONE_RECIPIENT_CODES, frozenset({fake_module.INVALID_TO}))
        self.assertEqual(fake_module.INVALID_TO, 21211)

    def test_every_code_the_fake_declares_and_every_listed_code_has_its_row(self):
        """A code the fake adds later, or a code added to the list, fails here until its row is decided."""
        ints = {name for name, value in vars(fake_module).items()
                if name.isupper() and type(value) is int}
        self.assertEqual(ints - FAKE_NOT_CODES, set(FAKE_CODES))
        codes = {getattr(fake_module, name) for name in FAKE_CODES}
        self.assertLessEqual(set(twilio_shape.ONE_RECIPIENT_CODES), codes)
        for name, (status, cls, text, declared) in sorted(FAKE_CODES.items()):
            with self.subTest(code=name):
                code = getattr(fake_module, name)
                adapter = _StubbedSms(port=9, account=ACCOUNT, secret=SECRET, sender=SENDER, **PATIENT)
                adapter.answer = (status, json.dumps({"code": code, "message": "fictional"}).encode())
                self.assert_raised(name, _raised(adapter, TO), "send", cls, text, declared)

    def test_statuses_and_shapes_around_the_list(self):
        for label, (status, body, cls, text, declared) in sorted(STUB_ROWS.items()):
            with self.subTest(row=label):
                adapter = _StubbedSms(port=9, account=ACCOUNT, secret=SECRET, sender=SENDER, **PATIENT)
                adapter.answer = (status, body)
                self.assert_raised(label, _raised(adapter, TO), "send", cls, text, declared)

    def test_every_row_of_the_adapters_table_from_the_fake(self):
        with FakeProvider(account=ACCOUNT, secret=SECRET, sender=SENDER, fates={}) as plain:
            for label, ((row_fates, kw, to, where), cls, text, declared) in sorted(FATE_ROWS.items()):
                with self.subTest(row=label):
                    if row_fates:
                        with FakeProvider(account=ACCOUNT, secret=SECRET, sender=SENDER,
                                          fates=row_fates) as fake:
                            adapter = TwilioShapedSms(port=fake.port, **{
                                "account": ACCOUNT, "secret": SECRET, "sender": SENDER, **PATIENT, **kw})
                            got = _raised(adapter, to)
                    else:
                        adapter = TwilioShapedSms(port=plain.port, **{
                            "account": ACCOUNT, "secret": SECRET, "sender": SENDER, **PATIENT, **kw})
                        got = _raised(adapter, to)
                    self.assert_raised(label, got, where, cls, text, declared)

    def test_no_answer_within_the_deadline_is_never_a_refusal(self):
        """The table's one row about time, on a wire whose clock the test holds: the provider never answers."""
        adapter = TwilioShapedSms(port=9, account=ACCOUNT, secret=SECRET, sender=SENDER, **PATIENT)
        with TimedWire()() as wire:
            got = _raised(adapter, TO)
        self.assert_raised("no answer", got, "send", SendAmbiguous, transport.DEADLINE, None)
        self.assertEqual(wire.now, 30.0)

    def test_not_attempted_is_never_a_refusal(self):
        """The two "not attempted" rows: nothing listens (reached nobody), and a body that cannot be built."""
        listener = __import__("socket").socket()
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
        listener.close()
        adapter = TwilioShapedSms(port=port, account=ACCOUNT, secret=SECRET, sender=SENDER, **PATIENT)
        where, exc = _raised(adapter, TO)
        self.assertEqual((where, type(exc), str(exc)), ("open", SendNotAttempted, transport.NOT_REACHED))
        self.assertFalse(hasattr(exc, "for_one_recipient"))
        try:
            adapter.open_send(endpoint=TO, body="\ud800", client_ref="ref-946")
        except SendNotAttempted as built:
            self.assertEqual(str(built), transport.NOT_BUILT)
            self.assertFalse(hasattr(built, "for_one_recipient"))
        else:
            self.fail("an unencodable body was not refused as not built")


if __name__ == "__main__":
    unittest.main()
