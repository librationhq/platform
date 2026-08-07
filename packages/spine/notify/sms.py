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


class SendRefused(Exception):
    """The provider refused before accepting — the send FAILED, cleanly."""


class SendAmbiguous(Exception):
    """The transport died after the bytes left — the outcome is UNKNOWN."""


class SmsAdapter(Protocol):
    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        """Deliver `body` to `endpoint`; return the provider's message ref.
        Raise `SendRefused` on a clean refusal, `SendAmbiguous` on a
        transport death after dispatch."""
        ...
