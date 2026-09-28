"""Independent public receipt contract; no production imports or edge census.

PR59 retains the PR58 public model; receipt replay is not full AC3.
Carrier-delivered replay also retries the existing queued-sibling consequence;
that separate side effect is asserted at the real-store boundary. Ruling71 (2026-09-24)
selects SMS/email fake wires and their accept states. Email MX evidence,
bounce demotion, and consent-first complaints retain the existing public
contract. The older ARCHITECTURE SMS label history is not renamed here.
The eight states below are admissible store origins, not eight organic
provider histories. The ratified twelve conditions are not enumerated here.
"""
from dataclasses import dataclass

CHANNELS = ("sms", "email")
STATES = ("queued", "sending", "dispatched", "gateway_accepted",
          "carrier_delivered", "outcome_ambiguous", "endpoint_suppressed",
          "failed")
EVENTS = ("delivered", "failed", "complaint", "unknown_receipt_word")


@dataclass(frozen=True)
class Answer:
    admitted: bool
    state: str
    suppress: bool = False


def expected(channel, state, event):
    """Decide from the meaning of evidence, independently of the mover.

    A repeated SAME fact does not change history. A contradictory or
    premature fact refuses. A recognized email complaint honors consent
    before deciding whether its delivery state can move; refusal need not
    roll back that separately durable suppression.
    """
    if channel not in CHANNELS or state not in STATES:
        raise ValueError("outside this bounded model")
    if event not in ("delivered", "failed", "complaint"):
        return Answer(False, state)
    suppress = channel == "email" and event == "complaint"
    if channel == "sms":
        if event == "delivered" and state in (
                "gateway_accepted", "carrier_delivered"):
            return Answer(True, "carrier_delivered")
        if event == "failed" and state in ("gateway_accepted", "failed"):
            return Answer(True, "failed")
    else:
        if event == "delivered" and state in ("dispatched", "gateway_accepted"):
            return Answer(True, "gateway_accepted")
        if event in ("failed", "complaint") and state in (
                "dispatched", "gateway_accepted", "failed"):
            return Answer(True, "failed", suppress)
    return Answer(False, state, suppress)
