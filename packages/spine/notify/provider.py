"""The PROVIDER BOUNDARY's shared vocabulary — one set of exceptions for
every channel, because the worker must catch one set and not two.

D1 defined these inside `sms.py` when SMS was the only seam. D3 adds
email, and two same-named-but-distinct exception classes would be a real
hazard rather than a tidiness complaint: `send.py` catches by type, so a
second `SendRefused` living in another module is an `except` clause that
silently does not match — a provider death handled for one channel and
unhandled for the next. They live here now; `sms.py` re-exports them so
every existing import keeps working and nothing had to be touched to
prove it.

The split is load-bearing (§5.7's provider boundary) and is the same for
any transport:

  * `SendRefused` — the provider SAID NO, cleanly, before accepting. The
    delivery is `failed`; nothing may dress it as delivered.
  * `SendAmbiguous` — the transport DIED after the bytes left and before
    an answer. Accept-vs-never-arrived cannot be known, so the delivery is
    `outcome_ambiguous` — the only honest state; a reconcile pass decides
    later, never the worker in the moment.
  * `SendNotAttempted` (#502) — nothing left: the row stays owed.
"""
from __future__ import annotations


class SendRefused(Exception):
    """The provider refused before accepting — the send FAILED, cleanly."""

    #: (#946) True only where the adapter that classified the answer declares it A DEFINITE REFUSAL FOR ONE
    #: RECIPIENT (that one number is no good), set on the instance (`twilio_shape.ONE_RECIPIENT_CODES`). Every
    #: other refusal, and every refusal of a seam that declares nothing, keeps this default. Page delivery reads it:
    #: a refusal for one recipient is a "no" and stops none of the round's other pages.
    for_one_recipient = False


class SendAmbiguous(Exception):
    """The transport died after the bytes left — the outcome is UNKNOWN."""


class SendNotAttempted(Exception):
    """The send PROVABLY never left: the provider could not be reached, or the request could not be built, and
    nothing was written to a socket (#502). The third word of the vocabulary, beside `SendRefused` (the provider
    said no) and `SendAmbiguous` (nobody knows). It is NOT a refusal: a refusal is final in page delivery and
    `failed` in the notice drive, and a blip of the wire must never be either. A caller may try it again without
    risking a duplicate; the row stays owed. Slice 1 defined it in `wire_transport.py`, which re-exports it."""


#: What a "not attempted" becomes once the record already says the send was handed to the wire: the schema has no
#: way back out of `sending` (0144's edge list) or out of a page attempt's intent, so the outcome is recorded as
#: the one honest state left. Reached only when the time ran out between the connect and the first byte, or by a
#: seam that cannot open before the record moves (`opened`, below).
AFTER_THE_RECORD_MOVED = "not attempted after the record moved: the outcome is recorded as not certain"


class _Later:
    """A seam with only `send`: nothing can be opened before the record moves, so the whole call happens at
    `send()`, exactly as before #502."""

    def __init__(self, seam, kwargs):
        self._seam, self._kwargs = seam, kwargs

    def send(self) -> str:
        return self._seam.send(**self._kwargs)

    def close(self) -> None:
        pass


class _Opened:
    """An open send, and the rule that a "not attempted" after the record moved is recorded as not certain."""

    def __init__(self, inner):
        self._inner = inner

    def send(self) -> str:
        try:
            try:
                return self._inner.send()
            except SendNotAttempted:
                pass
        finally:
            self._inner.close()
        raise SendAmbiguous(AFTER_THE_RECORD_MOVED)  # outside the `except`: nothing chained to it

    def close(self) -> None:
        self._inner.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


def opened(seam, **kwargs) -> _Opened:
    """ASK THE WIRE FIRST, THEN MOVE THE RECORD (#502 slice 2). Returns an open send whose `send()` writes the
    request and returns the provider's ref, or raises `SendRefused` or `SendAmbiguous`; `close()` ends it unwritten.

    Raises, BEFORE the caller writes anything: `SendRefused` when the seam refuses the send outright (the product's
    fictional-register wall), and `SendNotAttempted` when nothing could be written (the provider could not be
    reached; the request could not be built). The caller then leaves its row owed: a delivery `queued`, a page with
    no attempt, an ask `approved`.

    A seam declares that it can open first by a method `open_send` on its CLASS (`twilio_shape.TwilioShapedSms`);
    asked of the class, so a test double that answers every attribute is never taken for one. Any other seam is
    called whole at `send()`, as before."""
    if getattr(type(seam), "open_send", None) is None:
        return _Opened(_Later(seam, kwargs))
    return _Opened(seam.open_send(**kwargs))
