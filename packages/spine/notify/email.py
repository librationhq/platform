"""The EMAIL adapter SEAM (G-23 D3) — the fallback channel's boundary.

Mirrors `sms.py` deliberately: the worker takes any object with this
`send` shape, and NOTHING in this repo can reach a mailbox. The real SES
adapter lands at the wire gate (founder credentials + a verified domain),
and will be witnessed the understand-client way against a local fake that
stalls, refuses, and dies mid-call.

**WHAT AN EMAIL PROVIDER'S "YES" IS WORTH, WHICH IS LESS THAN SMS's.** A
returned message id means the provider ACCEPTED the message for delivery,
nothing more — SES bounces arrive asynchronously, minutes or hours later,
long after this call returned success. So an accepted email is
`dispatched`, §5.6a's own cell for "ESP accept" (ARCHITECTURE.md:799),
and never anything stronger. **THIS PARAGRAPH USED TO SAY
`gateway_accepted`, AND THE WORKER OBEYED THE PARAGRAPH.** That rung
belongs to the RECIPIENT MX's SMTP 250 — their mail server, not our
vendor's — and it is earned later, at `record_dlr`, off the bounce/DLR
webhook, where a bounce can also DEMOTE the row back to `failed`.
Migration 0088 gave `dispatched` the inbound edge it had never had (0006
minted the state as the column DEFAULT; 0070's edge list gave it four
ways out and no way in, which is how a rung canon assigns can sit
unreachable for eighteen migrations while prose asserts a different one).
§5.6a is blunter still for this channel than for SMS: confirmed-read is
**"never claimed"** for email (SMS at least has the link-tap proxy).
0006's honesty ceiling already refuses `confirmed_read` on an email row
in the database, and the apply harness witnesses that refusal by name —
this docstring is not the guard, the CHECK is.

**A SUBJECT IS PART OF THE MESSAGE, SO IT IS PART OF THE SEAM.** An email
with no subject line reads as junk and gets filtered, which would make the
fallback channel a fallback in name only. The subject is passed
separately rather than folded into the body because a provider needs it
separately, and because the day the founder rules on notice CONTENT
(still a named founder item) the two will be composed under the same
minimality law and must stay distinguishable.
"""
from __future__ import annotations

from typing import Protocol

# The provider-boundary vocabulary is shared across channels — see
# `provider.py` for why one set of exception types is a correctness
# requirement and not a tidiness preference.
from packages.spine.notify.provider import (  # noqa: F401
    SendAmbiguous, SendRefused)


class EmailAdapter(Protocol):
    #: WHICH WIRE THIS IS (ruling 71; N2b) — `sms.py`'s rule: `"fake"` on
    #: a fake, `"ses"` on the real SES adapter when it lands at the wire
    #: gate; declared, never defaulted.
    wire: str

    def send(self, *, endpoint: str, subject: str, body: str,
             client_ref: str) -> str:
        """Deliver `body` to `endpoint`; return the provider's message ref.
        Raise `SendRefused` on a clean refusal, `SendAmbiguous` on a
        transport death after dispatch. The returned ref means ACCEPTED,
        never delivered and never read."""
        ...
