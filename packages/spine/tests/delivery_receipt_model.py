"""Independent public receipt contract and store move law; no production imports.

PR59 retains the PR58 public model; receipt replay is not full AC3.
Carrier-delivered replay also retries the existing queued-sibling consequence;
that separate side effect is asserted at the real-store boundary. Ruling71 (2026-09-24)
selects SMS/email fake wires and their accept states. Email MX evidence,
bounce demotion, and consent-first complaints retain the existing public
contract. The older ARCHITECTURE SMS label history is not renamed here.
The eight states below are admissible store origins, not eight organic
provider histories. The ratified twelve conditions are not enumerated here.

G-A3 (ruling 149 of 2026-09-30) adds the store's move law for the ordered
pairs: 0089's edge list and history columns and 0006's ceiling, transcribed
from the migrations' text as canon, never read from a product mover
(`_DLR_MOVE`, `_move`, `_ACCEPT_STATE`). Until G-A3 this header said "no edge
census"; it has one now. Correcting "Ruling71 ... selects SMS/email fake
wires and their accept states" above: ruling 71 chose the channel pair, and
the accept rungs appear only in its option's description, so ACCEPT below is
the send path as built, not ruling 71's. "Upward" and "coercion" here mean
the store's own ladder and edge list, not canon's evidence table; whether the
SMS accept rung matches canon's table is not what these witnesses can see.
NAMED_CONDITIONS is the seam for AC-3's twelve and is empty: the founder
publishes them, and this model invents none.
"""
from dataclasses import dataclass

CHANNELS = ("sms", "email")
STATES = ("queued", "sending", "dispatched", "gateway_accepted",
          "carrier_delivered", "outcome_ambiguous", "endpoint_suppressed",
          "failed")
EVENTS = ("delivered", "failed", "complaint", "unknown_receipt_word")

#: No sms or email row may hold read: 0006's ceiling CHECK is
#: `state <> 'confirmed_read' OR channel IN ('in_app','push','voice')`.
READ = "confirmed_read"
READ_CHANNELS = ("in_app", "push", "voice")

#: The columns 0089's first guard keeps from ever changing: who was
#: messaged, on what channel, at what address, under which notice, the
#: capability token for their page, and the row's own id, tenant and birth.
HISTORY = frozenset({"recipient_ref", "channel", "endpoint", "notice_id",
                     "page_token", "delivery_id", "tenant_id", "created_at"})

#: Every (from, to) a delivery row may walk, as the trigger lists them:
#: 0089's fourteen, and since AC-10 (2026-10-11) 0130's out of
#: `outcome_ambiguous` — the reconcile onto the accept rung, and the resend
#: back to `queued`. Since 0144 (#512, founder ruling 161) `sending →
#: gateway_accepted` is gone (no accept earns the ceiling) and the reconcile
#: lands at `dispatched` on both channels. A same-state write is lawful too
#: (the trigger's identity clause).
STORE_EDGES = frozenset({
    ("queued", "sending"), ("queued", "endpoint_suppressed"),
    ("sending", "dispatched"),
    ("sending", "failed"), ("sending", "outcome_ambiguous"),
    ("gateway_accepted", "carrier_delivered"), ("gateway_accepted", "failed"),
    ("gateway_accepted", READ), ("carrier_delivered", READ),
    ("dispatched", "gateway_accepted"), ("dispatched", "failed"),
    ("dispatched", READ), ("dispatched", "outcome_ambiguous"),
    ("outcome_ambiguous", "dispatched"), ("outcome_ambiguous", "queued"),
})

#: The edges the trigger admits for ONE channel only (0130, round 2: door
#: 5074's A5): the reconcile lands on the row's own channel's accept rung.
#: Any other channel walking one of these is refused by the edge sentence.
#: (`outcome_ambiguous → queued`'s own trigger — once per row, live notice —
#: reads the chain and the notice, which no single ordered pair can carry;
#: `test_ac10_crash_replay` witnesses it, and the pair walk here meets it
#: only on its admitted face: a fresh row under a live notice.)
#: Since 0144 both channels reconcile onto `dispatched`, so 0130's two
#: channel-checked edges collapse into one edge of `STORE_EDGES` that no
#: channel is refused; the map is kept, empty, for the next channel-checked
#: edge, and `store_move` still reads it.
CHANNEL_EDGES = {}

#: The store's own ladder of evidence, from the wire's first answer up. The
#: pre-wire states (`queued`, `sending`) and the three fates (`failed`,
#: `outcome_ambiguous`, `endpoint_suppressed`) claim no rung.
RUNG = {"dispatched": 0, "gateway_accepted": 1, "carrier_delivered": 2, READ: 3}

#: The accept rung the send path records as built (`send.py`). It is neither
#: canon's evidence table nor ruling 71, which chose the channel pair. When
#: the send path's SMS rung changes, this constant and the SMS branch of
#: `expected()` change with it.
ACCEPT = {"sms": "dispatched", "email": "dispatched"}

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
    if CHANNEL_EDGES.get((frm, to), channel) != channel:
        return "edge"
    if to == READ and channel not in READ_CHANNELS:
        return "ceiling"
    return None


def upward(frm, to):
    """The move claims a rung of the store's ladder above the row's own."""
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
        # #512 (founder ruling 161): the carrier's "delivered" earns the
        # ceiling; its "failed", before or after a "delivered", is recorded.
        # A row moved before #512 keeps its `carrier_delivered` identity.
        if event == "delivered" and state in ("dispatched", "gateway_accepted"):
            return Answer(True, "gateway_accepted")
        if event == "delivered" and state == "carrier_delivered":
            return Answer(True, "carrier_delivered")
        if event == "failed" and state in (
                "dispatched", "gateway_accepted", "failed"):
            return Answer(True, "failed")
    else:
        if event == "delivered" and state in ("dispatched", "gateway_accepted"):
            return Answer(True, "gateway_accepted")
        if event in ("failed", "complaint") and state in (
                "dispatched", "gateway_accepted", "failed"):
            return Answer(True, "failed", suppress)
    return Answer(False, state, suppress)
