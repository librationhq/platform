"""The SMS adapter SEAM (G-23 D1) — the boundary where bytes would leave.

The worker (`send.py`) takes any object with this `send` shape. The REAL
Twilio adapter lands at the wire gate (founder credentials + the runway) —
and will be witnessed the understand-client way, against a local fake HTTP
server that stalls, refuses, and dies mid-call. Until then NOTHING in this
repo can reach a phone: there is no provider, no credential, no network
call anywhere behind this Protocol.

The two exception types are the seam's honest vocabulary, and the split is
load-bearing (§5.7's provider boundary):

  * `SendRefused` — the provider SAID NO, cleanly, before accepting. The
    delivery is `failed`; nothing may dress it as delivered.
  * `SendAmbiguous` — the transport DIED after the bytes left and before
    an answer. Accept-vs-never-arrived cannot be known, so the delivery is
    `outcome_ambiguous` — the only honest state; a reconcile pass
    (`delivery.resent_on_ambiguity` is its ratified literal) decides
    later, never the worker in the moment.
"""
from __future__ import annotations

from typing import Protocol

# **THESE MOVED, AND THE RE-EXPORT IS THE POINT.** D1 defined both here
# when SMS was the only seam. D3 added email, and `send.py` catches by
# TYPE — so a second `SendRefused` defined in another module would be an
# `except` clause that silently fails to match, leaving a provider death
# handled for one channel and unhandled for the next. One definition, in
# `provider.py`; re-exported here so every existing import keeps working
# and nothing had to be edited to prove it.
from packages.spine.notify.provider import (  # noqa: F401
    SendAmbiguous, SendRefused)


class SmsAdapter(Protocol):
    #: WHICH WIRE THIS IS, sealed on every answer out of `sending` so the
    #: export says who answered (ruling 71; N2b): `"fake"` on a fake, and
    #: `"twilio"` on the real Twilio adapter when it lands at the wire
    #: gate. Declared, never defaulted — a seam without it is refused
    #: before any row moves (`send._drive_queued`), and a default HERE
    #: would be inherited by any fake that subclassed this Protocol,
    #: sealing "twilio" over a fake's accept.
    wire: str

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        """Deliver `body` to `endpoint`; return the provider's message ref.
        Raise `SendRefused` on a clean refusal, `SendAmbiguous` on a
        transport death after dispatch."""
        ...
