"""Independent public receipt contract and store move law; no production imports.

PR59 retains the PR58 public model; receipt replay is not full AC3.
Carrier-delivered replay also retries the existing queued-sibling consequence;
that separate side effect is asserted at the real-store boundary. Ruling71 (2026-09-24)
selects SMS/email fake wires and their accept states. Email MX evidence,
bounce demotion, and consent-first complaints retain the existing public
contract. The older ARCHITECTURE SMS label history is not renamed here.
The eight states below are admissible store origins, not eight organic
provider histories. The ratified twelve conditions are not enumerated here.

DL-1 (2026-09-30, ruling 149) adds the store's move law for G-A3's ordered
pairs: 0089's edge list and 0006's ceiling, transcribed from the migrations'
text as canon, never read from a product mover (`_DLR_MOVE`, `_move`,
`_ACCEPT_STATE`). Until DL-1 this header said "no edge census"; it has one now.
NAMED_CONDITIONS is the seam for AC-3's twelve and is empty: the founder
publishes them, and this model invents none.
"""
from dataclasses import dataclass

CHANNELS = ("sms", "email")
STATES = ("queued", "sending", "dispatched", "gateway_accepted",
          "carrier_delivered", "outcome_ambiguous", "endpoint_suppressed",
          "failed")
EVENTS = ("delivered", "failed", "complaint", "unknown_receipt_word")

#: The one state no Phase 1 row may hold: §5.6a's ceiling (0006's CHECK)
#: lets only a channel with first-party evidence claim read.
READ = "confirmed_read"

#: Every (from, to) a delivery row may walk, as 0089's trigger lists them.
#: A same-state write is lawful too (the trigger's identity clause).
STORE_EDGES = frozenset({
    ("queued", "sending"), ("queued", "endpoint_suppressed"),
    ("sending", "dispatched"), ("sending", "gateway_accepted"),
    ("sending", "failed"), ("sending", "outcome_ambiguous"),
    ("gateway_accepted", "carrier_delivered"), ("gateway_accepted", "failed"),
    ("gateway_accepted", READ), ("carrier_delivered", READ),
    ("dispatched", "gateway_accepted"), ("dispatched", "failed"),
    ("dispatched", READ), ("dispatched", "outcome_ambiguous"),
})

#: The rung of evidence a state claims. `failed`, `outcome_ambiguous` and
#: `endpoint_suppressed` are off the ladder and claim none.
RUNG = {"queued": 0, "sending": 1, "dispatched": 2, "gateway_accepted": 3,
        "carrier_delivered": 4, READ: 5}

#: The rung each channel's accept earns (§5.6a's table, ruling 71's wires).
ACCEPT = {"sms": "gateway_accepted", "email": "dispatched"}

#: AC-3's twelve named per-channel conditions, to be asserted as members of
#: the generated coverage. EMPTY: the founder publishes the list (ruling 149
#: of 2026-09-30); nothing here drafts, guesses or stands in for it.
NAMED_CONDITIONS = ()


def store_move(channel, frm, to):
    """None when the store admits writing `to` over a row at `frm`, else
    the refusal that must name itself: "edge" (the trigger's list) or
    "ceiling" (the CHECK, which judges only what the trigger admitted)."""
    if frm == to:
        return None
    if (frm, to) not in STORE_EDGES:
        return "edge"
    if to == READ and channel in CHANNELS:
        return "ceiling"
    return None


def upward(frm, to):
    """The move claims a rung of evidence above the one the row held."""
    return to in RUNG and (frm not in RUNG or RUNG[to] > RUNG[frm])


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
