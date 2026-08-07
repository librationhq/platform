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
"""
from __future__ import annotations


class SendRefused(Exception):
    """The provider refused before accepting — the send FAILED, cleanly."""


class SendAmbiguous(Exception):
    """The transport died after the bytes left — the outcome is UNKNOWN."""
